"""Summarize a local benchmark without exporting raw prompts or provider request IDs."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

from eval.scoring import SLOTS, exact_number


def extra_near_answers(path, results, gold_path):
    """Sensitivity check for decimal rounding. Never changes the exact-answer scores."""
    gold_bytes = gold_path.read_bytes()
    if sha256(gold_bytes).hexdigest() != results["gold_sha256"]:
        raise ValueError("Gold file differs from the one registered for this run.")
    gold = json.loads(gold_bytes)
    totals = dict(A=0, B=0, C=0)
    tolerance = Fraction(1, 10_000)
    for row in results["trials"]:
        draft = json.loads((path / row["case"] / (row["arm"] + "-response.json")).read_text("utf-8"))
        items = draft.get("items") if isinstance(draft, dict) else None
        if not isinstance(items, dict):
            continue
        for slot, key in zip(SLOTS, gold[row["case"]]["answers"], strict=True):
            item = items.get(slot)
            actual = exact_number(item.get("answer")) if isinstance(item, dict) else None
            if actual is not None and 0 < abs(actual-Fraction(key)) <= tolerance:
                totals[row["arm"]] += 1
    return totals


def public_report(result):
    rows = result["trials"]
    by_case = {}
    for row in rows:
        by_case.setdefault(row["case"], {})[row["arm"]] = row
    valid_triples = sum(set(arms) == {"A", "B", "C"} and all(not r.get("error") for r in arms.values())
                        for arms in by_case.values())
    paired_times = [arms["C"]["draft_seconds"]-arms["A"]["draft_seconds"]
                    for arms in by_case.values() if {"A", "C"} <= arms.keys()
                    and all(arms[name]["score"]["complete"] for name in ("A", "C"))]
    paired_cases = [arms for arms in by_case.values() if {"A", "B", "C"} <= arms.keys()
                    and all(arms[name]["score"]["complete"] and not arms[name].get("error")
                            for name in ("A", "B", "C"))]
    on_common_complete_drafts = {
        arm: dict(correct=sum(arms[arm]["score"]["correct"] for arms in paired_cases),
                  questions=7*len(paired_cases),
                  matching=sum(arms[arm]["score"]["matching"] for arms in paired_cases),
                  links=10*len(paired_cases))
        for arm in ("A", "B", "C")
    }
    c_rows = [r for r in rows if r["arm"] == "C"]
    c_times = [r["local_seconds"] for r in c_rows]
    slide_times = [r["slide_export_seconds"] for r in c_rows if "slide_export_seconds" in r]
    api = [r["metrics"] for r in rows if r.get("metrics")]
    compact = []
    for r in sorted(rows, key=lambda r:(r["case"], r["arm"])):
        entry = {k: r[k] for k in ("case", "arm", "draft_seconds", "error")}
        entry.update({k: r["score"][k] for k in ("correct", "matching", "resolvable", "timed", "complete")})
        if r.get("metrics"):
            entry["request_seconds"] = r["metrics"]["elapsed_ms"] / 1000
            entry["tokens"] = r["metrics"]["total_tokens"]
        if r["arm"] == "C":
            entry["local_seconds"] = r["local_seconds"]
            entry["slide_export_seconds"] = r.get("slide_export_seconds")
        compact.append(entry)
    return {
        **{key:result[key] for key in ("model", "started_utc", "planned_briefs", "temperature",
                                       "max_tokens", "briefs_sha256", "gold_sha256", "quota_stop")},
        "complete_api_triples": valid_triples,
        "common_complete_drafts": len(paired_cases),
        "on_common_complete_drafts": on_common_complete_drafts,
        "verified_api_responses": len(api),
        "reported_cost_usd": sum(r["estimated_cost_usd"] for r in api),
        "reported_tokens": sum(r["total_tokens"] for r in api) if all(r["total_tokens"] is not None for r in api) else None,
        "paired_c_minus_a_p50_seconds": round(median(paired_times), 3) if paired_times else None,
        "paired_completions_a_c": len(paired_times),
        "local_verification_p50_seconds": round(median(c_times), 3) if c_times else None,
        "slides_generated": len(slide_times),
        "slide_export_p50_seconds": round(median(slide_times), 3) if slide_times else None,
        "teacher_time": "not measured",
        "metrics": result["metrics"],
        "trials": compact,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--output", type=Path)
    options = parser.parse_args()
    results = json.loads(options.results.read_text("utf-8"))
    report = public_report(results)
    report["extra_within_0_0001"] = extra_near_answers(
        options.results.parent, results, Path(__file__).with_name("gold.json"))
    text = json.dumps(report, indent=2) + "\n"
    if options.output:
        options.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
