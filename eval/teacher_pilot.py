"""Summarise the pre-specified teacher pilot from anonymised CSVs."""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

SEQUENCES = {
    "S1": (("BASELINE", "Q1"), ("VERILESSON", "Q2")),
    "S2": (("VERILESSON", "Q1"), ("BASELINE", "Q2")),
    "S3": (("BASELINE", "Q2"), ("VERILESSON", "Q1")),
    "S4": (("VERILESSON", "Q2"), ("BASELINE", "Q1")),
}
CONDITIONS = ("BASELINE", "VERILESSON")
STATUSES = {"ACCEPTED", "TIME_LIMIT", "TECHNICAL_FAILURE", "WITHDRAWN"}
SESSION_FIELDS = ("teacher_id", "sequence", "period", "task", "condition", "mode", "model",
                  "first_draft_s", "end_s", "status", "attempts", "first_reviewed", "final_reviewed")
ISSUE_FIELDS = ("teacher_id", "period", "stage", "issue_id", "code", "severity")


def read_csv(path, fields):
    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if tuple(reader.fieldnames or ()) != fields:
            raise ValueError(f"Unexpected headers in {path.name}.")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed row in {path.name}.")
            yield {key: value.strip() for key, value in row.items()}


def index_sessions(rows):
    sessions = defaultdict(dict)
    sequences = {}
    for row in rows:
        teacher, sequence = row["teacher_id"], row["sequence"]
        period, end, attempts = int(row["period"]), int(row["end_s"]), int(row["attempts"])
        first = int(row["first_draft_s"]) if row["first_draft_s"] else None
        if (not re.fullmatch(r"T[0-9]{3,5}", teacher) or sequence not in SEQUENCES or period not in (1, 2)
                or SEQUENCES[sequence][period-1] != (row["condition"], row["task"])
                or sequences.setdefault(teacher, sequence) != sequence or period in sessions[teacher]):
            raise ValueError("Invalid or duplicated counterbalanced assignment.")
        if (row["status"] not in STATUSES or row["mode"] not in {"LIVE", "REPLAY", "OFFLINE"}
                or not row["model"] or not 0 <= end <= 1500 or attempts < 0
                or (first is not None and not 0 <= first <= end)
                or (row["status"] == "ACCEPTED" and (first is None or attempts < 1))
                or (row["status"] == "TIME_LIMIT" and end != 1500)):
            raise ValueError("Invalid session values.")
        if any(row[f"{stage}_reviewed"] not in {"0", "1"} for stage in ("first", "final")):
            raise ValueError("Review flags must be 0 or 1.")
        if row["first_reviewed"] == "1" and first is None:
            raise ValueError("A first review requires a first draft.")
        if row["status"] == "WITHDRAWN" and any(row[f"{stage}_reviewed"] == "1" for stage in ("first", "final")):
            raise ValueError("Withdrawn sessions cannot have review flags.")
        sessions[teacher][period] = {**row, "end_s": end, "first_draft_s": first}
    return sessions


def index_issues(rows, sessions):
    errors, critical, seen = Counter(), Counter(), set()
    for row in rows:
        teacher, period, stage = row["teacher_id"], int(row["period"]), row["stage"]
        session = sessions.get(teacher, {}).get(period)
        key = teacher, period, stage
        issue_key = (*key, row["issue_id"])
        if (not session or stage not in {"first", "final"} or session[f"{stage}_reviewed"] != "1"
                or not re.fullmatch(r"E[0-9]+", row["issue_id"]) or issue_key in seen
                or row["code"] not in {"MATH", "KEY", "SOURCE", "DESIGN", "FILE"}
                or row["severity"] not in {"CRITICAL", "MINOR"}):
            raise ValueError("Invalid issue, duplicate or review missing for its snapshot.")
        seen.add(issue_key)
        errors[key] += 1
        critical[key] += row["severity"] == "CRITICAL"
    return errors, critical


def analyse(session_path, issue_path):
    sessions = index_sessions(read_csv(session_path, SESSION_FIELDS))
    errors, critical = index_issues(read_csv(issue_path, ISSUE_FIELDS), sessions)
    rows = [row for periods in sessions.values() for row in periods.values()]
    output = {
        "live_status_counts": {arm: dict(sorted(Counter(r["status"] for r in rows
                                       if r["condition"] == arm and r["mode"] == "LIVE").items()))
                               for arm in CONDITIONS},
        "non_live_rows": sum(row["mode"] != "LIVE" for row in rows),
        "different_model_pairs": 0,
    }
    accepted_differences = []
    first_draft_differences = []
    snapshots = {stage: [] for stage in ("first", "final")}
    for teacher, periods in sessions.items():
        if len(periods) != 2 or any(row["mode"] != "LIVE" or row["status"] == "WITHDRAWN"
                                   for row in periods.values()):
            continue
        arms = {row["condition"]: (period, row) for period, row in periods.items()}
        b, v = (arms[arm][1] for arm in CONDITIONS)
        output["different_model_pairs"] += v["model"] != b["model"]
        if v["status"] == b["status"] == "ACCEPTED":
            accepted_differences.append(v["end_s"] - b["end_s"])
        if v["first_draft_s"] is not None and b["first_draft_s"] is not None:
            first_draft_differences.append(v["first_draft_s"] - b["first_draft_s"])
        for stage in snapshots:
            if v[f"{stage}_reviewed"] == b[f"{stage}_reviewed"] == "1":
                keys = [(teacher, arms[arm][0], stage) for arm in CONDITIONS]
                snapshots[stage].append([(errors[key], critical[key]) for key in keys])
    output["time"] = {
        interval: {"pairs": len(differences),
                   "median_verilesson_minus_baseline_s": median(differences) if differences else None}
        for interval, differences in (("acceptance", accepted_differences), ("first_draft", first_draft_differences))
    }
    output["errors"] = {}
    for stage, pairs in snapshots.items():
        output["errors"][stage] = {
            "reviewed_pairs": len(pairs),
            **{arm: dict(total=sum(pair[i][0] for pair in pairs),
                         critical=sum(pair[i][1] for pair in pairs))
               for i, arm in enumerate(CONDITIONS)},
        }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sessions", type=Path)
    parser.add_argument("issues", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(analyse(args.sessions, args.issues), indent=2))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
