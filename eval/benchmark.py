"""Paired, budget-guarded benchmark with one-shot, mapped, and verified arms."""
import argparse
from contextlib import closing
from dataclasses import asdict, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from time import perf_counter
from uuid import uuid4

from courseware.builder import compile_courseware, render_topic_png
from curriculum.gate import evaluate_bundle
from curriculum.store import CurriculumEvidenceStore
from providers.openrouter_adapter import OpenRouterFreeAdapter, check_free_catalog
from providers.quota_guard import QuotaExhaustedError, ZeroBudgetGuard, ZeroBudgetViolationError
from schemas.lesson import LessonBundle, TeacherBrief
from topics.lessons import ROLES, cases, lesson_items, lesson_plan
from topics.registry import TOPICS
from eval.scoring import PHASES, SLOTS, score, summarize

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SYSTEM = (
    "Prepare a concise English lesson from the supplied scenario. Use the exact seven assessment stems and the "
    "six ordered lesson phases. Each item needs an exact numerical answer as an integer, decimal or fraction, "
    "one supplied evidence_id, and a short worked explanation. Return ONLY a JSON object with objective_refs "
    "(three evidence IDs, in objective order), minutes (six positive integers summing to the requested duration), "
    "teacher_actions (six short English strings), and items (an object with exactly the seven supplied slot keys, "
    "each holding answer, evidence_id and explanation)."
)


def manifest_paths(suite):
    names = {"phase4": ("briefs.json", "gold.json"),
             "extension": ("extension_briefs.json", "extension_gold.json")}
    return tuple(HERE / name for name in names[suite])


def load_manifest(suite="phase4"):
    return tuple(json.loads(path.read_text("utf-8")) for path in manifest_paths(suite))


def prepare(case, store):
    topic = replace(TOPICS[case["topic"]], examples=case["parameters"],
                    diagnostic_options=None)
    brief = TeacherBrief(curriculum_id=topic.curriculum, curriculum_version=topic.version, learning_unit=topic.unit,
                         target_labels=topic.labels, class_level=case["level"], duration_mins=case["duration"])
    topic_records = [r for r in store.records.values()
                     if r.source_verified and r.source_url == store.records[next(iter(sorted(topic.allowed_evidence)))].source_url]
    evidence = {r.evidence_id: r.quote_excerpt or r.official_objective_summary for r in topic_records}
    stems = {slot: row[5] for slot, row in zip(SLOTS, cases(topic, topic.examples), strict=True)}
    brief_data = dict(topic=topic.title, level=case["level"], duration_minutes=case["duration"],
                      objectives=[obj for _, _, obj in topic.skills], phases=PHASES, stems=stems,
                      evidence=evidence)
    retrievals = [topic.evidence(label) for _, label, _ in topic.skills]
    return topic, brief, brief_data, retrievals


def verified_draft(topic, brief):
    plan = lesson_plan(topic, brief)
    bundle = LessonBundle(brief=brief, blueprint=plan, **lesson_items(topic))
    checked = evaluate_bundle(bundle)
    items = {item.item_id: item for item in checked.worked_examples + checked.diagnostics + checked.tiered_exercises}
    ids = ("EXAMPLE", "PRE", "MID", "INTER", "BASIC", "ADV", "POST")
    draft = dict(objective_refs=[obj.evidence_ids[0] for obj in plan.objectives],
                 minutes=[a.duration_mins for a in plan.activities],
                 teacher_actions=[a.teacher_actions for a in plan.activities], items={})
    for slot, item_id in zip(SLOTS, ids, strict=True):
        item = items[item_id]
        if item.verification.status == "COMPUTATION_PASS":
            draft["items"][slot] = dict(answer=item.proposed_answer, evidence_id=item.evidence_ids[0],
                                         explanation=item.step_by_step_solution)
    return draft, bundle


def run_cloud(payload, run_id, model, root=ROOT):
    guard = ZeroBudgetGuard.from_yaml(root / "configs" / "llm_free.yaml")
    guard.mode, guard.run_id, guard.ledger = "LIVE_FREE", run_id, root / "logs" / "quota.sqlite"
    if guard.providers["openrouter"]["model_id"] != model:
        raise RuntimeError("The pinned model changed during the benchmark.")
    client = OpenRouterFreeAdapter(guard=guard, env_path=root / ".env")
    result = client.chat_json(SYSTEM, json.dumps(payload, ensure_ascii=False, sort_keys=True),
                              max_tokens=3072, temperature=0.0)
    return result.parsed_json, result.raw_content, asdict(result.metrics)


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def run(output, limit, suite="phase4", start=0):
    output.mkdir(parents=True, exist_ok=False)
    cases_to_run, gold = load_manifest(suite)
    cases_to_run = cases_to_run[start:start + limit]
    brief_path, gold_path = manifest_paths(suite)
    guard = ZeroBudgetGuard.from_yaml(ROOT / "configs" / "llm_free.yaml")
    model = guard.providers["openrouter"]["model_id"]
    summary = dict(model=model, suite=suite, planned_briefs=len(cases_to_run),
                   started_utc=datetime.now(timezone.utc).isoformat(),
                   system_prompt=SYSTEM, temperature=0.0, max_tokens=3072,
                   briefs_sha256=sha256(brief_path.read_bytes()).hexdigest(),
                   gold_sha256=sha256(gold_path.read_bytes()).hexdigest())
    save(output / "manifest.json", summary)
    check_free_catalog(guard)
    rows = []
    stem = uuid4().hex[:10]
    quota_stop = False
    with closing(CurriculumEvidenceStore()) as store:
        for index, brief_case in enumerate(cases_to_run, start=start):
            case_id = brief_case["id"]
            path = output / case_id
            path.mkdir()
            started = perf_counter()
            topic, brief, payload, refs = prepare(brief_case, store)
            preparation = perf_counter() - started
            expected = gold[case_id]
            allowed = set(payload["evidence"])
            pair = {}
            for arm in (("A", "B") if index % 2 == 0 else ("B", "A")):
                context = dict(payload)
                if arm == "B":
                    context["retrieved_for_objectives"] = refs
                    context["item_to_objective"] = {slot: i+1 for slot, (_, _, i) in zip(SLOTS, ROLES, strict=True)}
                save(path / f"{arm}-prompt.json", context)
                error = None
                response, raw, metrics = None, None, None
                started = perf_counter()
                try:
                    response, raw, metrics = run_cloud(context, f"eval-{stem}-{case_id}-{arm}", model)
                except (QuotaExhaustedError, ZeroBudgetViolationError) as exc:
                    error, quota_stop = type(exc).__name__, True
                except Exception as exc:
                    error = type(exc).__name__
                elapsed = perf_counter() - started + preparation
                row = dict(case=case_id, arm=arm, draft_seconds=round(elapsed, 5), error=error, metrics=metrics,
                           score=score(response, expected, brief.duration_mins, allowed))
                save(path / f"{arm}-response.json", response)
                if raw is not None:
                    (path / f"{arm}-raw.txt").write_text(raw, encoding="utf-8")
                pair[arm] = row
                rows.append(row)
                if quota_stop:
                    break
            if "B" in pair and not pair["B"]["error"]:
                started = perf_counter()
                response, bundle = verified_draft(topic, brief)
                c_elapsed = perf_counter() - started
                row = dict(case=case_id, arm="C", draft_seconds=round(pair["B"]["draft_seconds"] + c_elapsed, 5),
                           local_seconds=round(c_elapsed, 5), error=None,
                           score=score(response, expected, brief.duration_mins, allowed))
                save(path / "C-response.json", response)
                started = perf_counter()
                try:
                    graphic = render_topic_png(path / "C-visual.png", topic.id)
                    checked = compile_courseware(bundle, path / "C-lesson.pptx", graphic)
                    row["slide_export_seconds"] = round(perf_counter() - started, 5)
                    row["release"] = checked.release_status.value
                except Exception as exc:
                    row["slide_export_error"] = type(exc).__name__
                rows.append(row)
            save(output / "results.json", dict(summary, metrics=summarize(rows), trials=rows, quota_stop=quota_stop))
            print(case_id, " ".join(f"{r['arm']}:{r['score']['correct']}/7" for r in rows if r["case"] == case_id),
                  flush=True)
            if quota_stop:
                break
    print(json.dumps(summarize(rows), indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Explicitly opt in to the configured free API.")
    parser.add_argument("--suite", choices=("phase4", "extension"), default="phase4")
    parser.add_argument("--start", type=int, default=0, help="Zero-based index of the first brief.")
    parser.add_argument("--limit", type=int, help="Number of briefs to run from --start.")
    parser.add_argument("--id", default=uuid4().hex[:10])
    opts = parser.parse_args()
    count = len(load_manifest(opts.suite)[0])
    limit = count - opts.start if opts.limit is None else opts.limit
    if (not opts.live or opts.start < 0 or not 1 <= limit <= count - opts.start
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,50}", opts.id)):
        parser.error("Use --live, a valid range within the suite, and a safe run ID.")
    run(HERE / "results" / opts.id, limit, opts.suite, opts.start)


if __name__ == "__main__":
    main()
