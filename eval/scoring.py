"""Benchmark scoring based on frozen answers and source IDs, independent of the runtime solver."""
from fractions import Fraction
import re
from statistics import median
from math import ceil

SLOTS = ("example", "pre", "mid", "intermediate", "basic", "advanced", "post")
PHASES = ("Hook and pre-test", "Direct instruction", "Guided practice", "Mid-check",
          "Tiered practice", "Post-test and wrap-up")


def exact_number(value):
    if type(value) not in (str, int, float):
        return None
    text = str(value).strip().replace("−", "-")
    if len(text) > 64 or not re.fullmatch(r"[+-]?(?:\d+(?:\.\d+)?|\.\d+|\d+\s*/\s*\d+)", text, re.ASCII):
        return None
    try:
        return Fraction(text.replace(" ", ""))
    except (ValueError, ZeroDivisionError):
        return None


def score(draft, expected, duration, allowed_ids):
    """Each of the seven answers and ten links has a fixed opportunity even for a failed run."""
    draft = draft if isinstance(draft, dict) else {}
    raw = draft.get("items")
    items = raw if isinstance(raw, dict) else {}
    raw = draft.get("objective_refs")
    objectives = raw if isinstance(raw, list) else []
    faults = []
    correct = matching = resolvable = answered = 0
    for i, (slot, key, ref) in enumerate(zip(SLOTS, expected["answers"], expected["items"], strict=True)):
        item = items.get(slot, {})
        item = item if isinstance(item, dict) else {}
        parsed = exact_number(item.get("answer"))
        cited = item.get("evidence_id")
        answered += parsed is not None
        correct += parsed == exact_number(key)
        matching += cited == ref
        resolvable += isinstance(cited, str) and cited in allowed_ids
        if parsed != exact_number(key):
            faults.append(f"{slot}: missing or incorrect answer.")
        if cited != ref:
            faults.append(f"{slot}: missing or mismatched source.")
    for i, ref in enumerate(expected["objectives"]):
        cited = objectives[i] if i < len(objectives) else None
        matching += cited == ref
        resolvable += isinstance(cited, str) and cited in allowed_ids
        if cited != ref:
            faults.append(f"objective-{i+1}: missing or mismatched source.")
    minutes = draft.get("minutes")
    timed = (isinstance(minutes, list) and len(minutes) == len(PHASES)
             and all(type(value) is int and value > 0 for value in minutes)
             and sum(minutes) == duration)
    actions = draft.get("teacher_actions")
    action_plan = (isinstance(actions, list) and len(actions) == len(PHASES)
                   and all(isinstance(action, str) and action.strip() for action in actions))
    explanations = (set(items) == set(SLOTS) and all(
        isinstance(i, dict) and isinstance(i.get("explanation"), str) and i["explanation"].strip()
        for i in items.values()
    ))
    return dict(correct=correct, answered=answered, matching=matching, resolvable=resolvable,
                timed=bool(timed), complete=bool(timed and action_plan and explanations
                                               and answered == len(SLOTS) and len(objectives) == 3),
                faults=faults)


def summarize(rows):
    result = {}
    for arm in ("A", "B", "C"):
        trials = [row for row in rows if row["arm"] == arm]
        finished = [row for row in trials if row["score"]["complete"] and not row.get("error")]
        wall = sorted(row["draft_seconds"] for row in finished)
        result[arm] = dict(
            attempts=len(trials), completed=len(finished),
            correct=sum(row["score"]["correct"] for row in trials), questions=7*len(trials),
            matching=sum(row["score"]["matching"] for row in trials),
            resolvable=sum(row["score"]["resolvable"] for row in trials), links=10*len(trials),
            timed=sum(row["score"]["timed"] for row in trials),
            api_errors=sum(bool(row.get("error")) for row in trials),
            p50_seconds=round(median(wall), 3) if wall else None,
            p95_seconds=round(wall[ceil(len(wall)*.95)-1], 3) if wall else None,
        )
    return result
