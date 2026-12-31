"""Run a single traceable lesson through the four independent stdio servers."""
import argparse
import asyncio
from contextlib import AsyncExitStack
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import sys
from time import perf_counter
from uuid import uuid4

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from schemas.lesson import TeacherBrief
from schemas.assessment import ItemSpec, VerificationProof
from schemas.evidence import VerificationGateStatus
from orchestrator.recovery import recover
from providers.quota_guard import ZeroBudgetGuard
from topics.registry import DEFAULT_ID, topic_for_brief

ROOT = Path(__file__).resolve().parents[1]


def vary_answer_positions(diagnostics: list[dict]) -> list[dict]:
    """Rotate a constant key position before verification. Never change option text or the key."""
    positions = []
    for item in diagnostics:
        options = item.get("options") or []
        key = item["proposed_answer"]
        if len(options) < 2 or options.count(key) != 1:
            return []
        # Keep the original order when the wording refers to a letter or ordinal.
        wording = " ".join(str(item.get(k) or "") for k in (
            "question_text", "step_by_step_solution", "feedback_correct", "feedback_incorrect"))
        if re.search(r"\b(?:option|choice|answer)\s*\(?[A-H]\b|\b(?:first|last|second|third|fourth) (?:option|choice)\b",
                     wording, re.I):
            return []
        positions.append(options.index(key))
    if len(positions) < 3 or len(set(positions)) != 1:
        return []
    changes = []
    for i, item in enumerate(diagnostics[1:], 1):
        options = item["options"]
        shift = i % len(options)
        if shift:
            item["options"] = options[shift:] + options[:shift]
            changes.append({"item_id": item["item_id"], "original": options, "reordered": item["options"]})
    return changes


def clear_unused_labels(item: ItemSpec) -> dict:
    """Only remove labels that cannot apply to this item. Never infer missing labels."""
    removed = {}
    for field, kind in (("tier", "tiered_exercise"), ("diagnostic_stage", "diagnostic")):
        if item.item_kind != kind and getattr(item, field) is not None:
            removed[field] = getattr(item, field)
            setattr(item, field, None)
    return removed


def bind_activities(blueprint: dict, batch: dict, level: str = "Mixed") -> list[dict]:
    """Use the actual checked questions in generated assessment phases. Keep raw plans for replay."""
    practice = {
        "Foundation": "Model the first substitution with a coefficient table. Pair learners to check signs before continuing.",
        "Mixed": "Use mid-check responses to assign a starting level. Pair learners to compare methods.",
        "Extended": "Ask for a justification of each boundary case. Compare the algebra with the graph.",
    }
    phases = {
        "Hook / Pre-test": ("Pre-test", "Opening question", "Check which methods the class already uses."),
        "Mid-check": ("Mid-test", "Check for misconceptions", "Discuss one common error before moving on."),
        "Tiered Practice": (None, "Practice by level", practice[level]),
        "Post-test & Wrap-up": ("Post-test", "Exit ticket", "Collect individual answers and explain the key step."),
    }
    changes = []
    for index, activity in enumerate(blueprint["activities"]):
        # A short Foundation lesson cannot depend on an unprovided worksheet.
        # Model substitution with the same parabola as the slide and graph tool.
        if (level == "Foundation" and activity["phase"] == "Guided Practice"
                and any(a["phase"] == "Mid-check" for a in blueprint["activities"])
                and "worksheet" in (activity["teacher_actions"] + activity["student_actions"]).lower()):
            changes.append({"original": activity, "item_ids": [], "resource": "example_parabola.png"})
            blueprint["activities"][index] = dict(
                activity, title="Guided substitution with the graph",
                teacher_actions="Use the two-roots graph. Write x² − 2x − 3 = 0. Model a = 1, b = −2, c = −3. "
                                "Ask pairs to explain why −b = 2 and Δ = 16.",
                student_actions="Copy and complete x = (2 ± √16) / 2. Check both answers against the "
                                "x-intercepts, then substitute each value into the equation.",
            )
            continue
        if activity["phase"] not in phases:
            continue
        stage, title, action = phases[activity["phase"]]
        items = ([i for i in batch["diagnostics"] if i["diagnostic_stage"] == stage]
                 if stage else batch["tiered_exercises"])
        if not items or any(i["verification"]["status"] != "COMPUTATION_PASS" for i in items):
            continue
        refs = ", ".join(i["item_id"] if stage else f"{i['tier']} ({i['item_id']})" for i in items)
        changes.append({"original": activity, "item_ids": [i["item_id"] for i in items]})
        blueprint["activities"][index] = dict(
            activity, title=title, teacher_actions=f"Use {refs}. {action}",
            student_actions=("Answer independently and explain your reasoning." if stage
                             else "Solve the assigned question, then check your method with a partner."),
            objective_ids=list(dict.fromkeys(oid for i in items for oid in i["objective_ids"])),
        )
    return changes


def _usage(run_id: str, mode: str):
    if mode != "LIVE_FREE":
        return {"calls": 0, "cost_usd": 0, "total_tokens": 0}
    db = sqlite3.connect(ROOT / "logs" / "quota.sqlite")
    try:
        entries = [json.loads(m) if m else {} for (m,) in db.execute(
            "SELECT metrics FROM calls WHERE run=? ORDER BY slot", (run_id,))]
    finally:
        db.close()
    def total(key):
        return sum(e[key] for e in entries) if entries and all(e.get(key) is not None for e in entries) else None
    return {"calls": len(entries), "cost_usd": total("estimated_cost_usd"),
            "total_tokens": total("total_tokens"), "requests": entries,
            "reported_cost_usd": sum(e["estimated_cost_usd"] for e in entries if e.get("estimated_cost_usd") is not None),
            "unreported_cost_calls": sum(e.get("estimated_cost_usd") is None for e in entries)}


async def run(brief: TeacherBrief, output: Path, mode="MOCK", run_id="", record=False, inject=False, *, progress=None):
    topic = topic_for_brief(brief)
    if mode not in topic.modes or (inject and topic.id != DEFAULT_ID):
        raise ValueError("This topic does not support the requested mode.")
    if inject and mode != "MOCK":
        raise ValueError("Injected test cases must use MOCK.")
    if mode == "REPLAY" and not run_id:
        raise ValueError("REPLAY requires the ID of a recorded run.")
    if record and mode != "LIVE_FREE":
        raise ValueError("Only LIVE_FREE runs can be recorded.")
    run_id = run_id or uuid4().hex
    policy = ZeroBudgetGuard.from_yaml(ROOT / "configs/llm_free.yaml")
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    trace = []
    async with AsyncExitStack() as stack:
        clients = {}

        async def call(server, tool, **args):
            if progress:
                progress({"server": server, "tool": tool})
            start = perf_counter()
            if server not in clients:
                params = StdioServerParameters(command=sys.executable, cwd=str(ROOT),
                                               args=["-B", "-m", f"mcp_servers.{server}.server"])
                streams = await stack.enter_async_context(stdio_client(params))
                client = await stack.enter_async_context(ClientSession(*streams))
                await client.initialize()
                clients[server] = client
            timeout = 240 if mode == "LIVE_FREE" and tool.startswith("generate_") else 100
            result = await clients[server].call_tool(tool, arguments=args, read_timeout_seconds=timeout)
            data = result.content[0].text
            if result.is_error:
                raise RuntimeError(f"{tool} failed: {data[:180]}")
            obj = json.loads(data)
            if isinstance(obj, dict) and obj.get("status") in {"REPLAY_UNAVAILABLE", "MISSING_GRAPH"}:
                raise ValueError(obj["message"])
            trace.append({"server": server, "tool": tool, "ms": round(1000*(perf_counter()-start))})
            if progress:
                progress(trace[-1].copy())
            return obj

        required = []
        for label in brief.target_labels:
            hits = await call("curriculum", "search_curriculum_nodes", query=topic.evidence(label))
            if len(hits) != 1 or hits[0]["official_label"] != label:
                raise ValueError(f"Unknown objective {label}.")
            required.append(hits[0]["evidence_id"])
        inputs = dict(teacher_brief_json=brief.model_dump_json(), mode=mode, run_id=run_id, record=record)
        plan = await call("planner", "generate_lesson_blueprint", **inputs)
        bp = plan["blueprint"]
        audit = await call("planner", "audit_pedagogical_coverage", blueprint_json=json.dumps(bp),
                           required_evidence_ids=required, teacher_brief_json=inputs["teacher_brief_json"])
        if not audit["passed"]:
            raise ValueError(audit["issues"])
        batch = await call("assessment", "generate_assessment_items", blueprint_json=json.dumps(bp), **inputs)
        label = batch.pop("mode_label")
        if label != plan["mode_label"]:
            raise ValueError("Mixed generation modes.")
        async def verify(item):
            proof = await call("assessment", "verify_stem_item", item_json=item.model_dump_json())
            return VerificationProof.model_validate(proof)

        rotations = vary_answer_positions(batch["diagnostics"]) if mode != "MOCK" else []
        history, used, corrections = [], set(), []
        for group in ("worked_examples", "tiered_exercises", "diagnostics"):
            for index, raw in enumerate(batch[group]):
                item = ItemSpec.model_validate(raw)
                if removed := clear_unused_labels(item):
                    corrections.append(dict(item_id=item.item_id, removed=removed))
                injected = inject and item.item_id == "DIAG-MID-01"
                if injected:
                    item.proposed_answer = "-7"
                checked, event = await recover(item, verify, policy.max_repairs, used, injected=injected)
                if (topic.id != DEFAULT_ID and mode != "MOCK"
                        and checked.verification.status != VerificationGateStatus.COMPUTATION_PASS):
                    raise ValueError(f"AI assessment verification failed for {item.item_id}.")
                history.append(event)
                batch[group][index] = checked.model_dump(mode="json")
        items = batch["worked_examples"] + batch["tiered_exercises"] + batch["diagnostics"]
        changes = bind_activities(bp, batch, brief.class_level) if mode != "MOCK" and topic.id == DEFAULT_ID else []
        if changes:
            audit = await call("planner", "audit_pedagogical_coverage", blueprint_json=json.dumps(bp),
                               required_evidence_ids=required, teacher_brief_json=inputs["teacher_brief_json"])
            if not audit["passed"]:
                raise ValueError(audit["issues"])
        mapping = await call("curriculum", "build_curriculum_mapping", items_json=json.dumps(bp["objectives"]+items))
        bundle = dict(brief=brief.model_dump(), blueprint=bp, mode_label=label, recovery=history,
                      mapping_table=mapping["rows"], **batch)
        image = output / "example_parabola.png"
        deck = output / "example_slides.pptx"
        await call("pptx", "generate_subject_visuals", a=1, b=-2, c=-3, output_path=str(image), topic_id=topic.id)
        compiled = await call("pptx", "compile_editable_pptx", bundle_json=json.dumps(bundle),
                              parabola_png_path=str(image), output_path=str(deck))
        layout = await call("pptx", "audit_pptx_layout_tool", pptx_path=str(deck))
        if not layout["passed"]:
            raise ValueError(layout["issues"])
        final = compiled["bundle"]
        final["pptx_path"] = deck.name
        (output / "example_lesson.json").write_text(json.dumps(final, ensure_ascii=False, indent=2),
                                                    encoding="utf-8", newline="\n")
        rows = final["mapping_table"]
        with (output / "example_mapping.csv").open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: " | ".join(map(str, v)) if isinstance(v, list) else v for k,v in row.items()})
        outputs = [deck, image, output / "example_lesson.json", output / "example_mapping.csv"]
        report = dict(run_id=run_id, mode=label, release=final["release_status"], recovery=history,
                      file_hashes={path.name: sha256(path.read_bytes()).hexdigest() for path in outputs},
                      usage=_usage(run_id, mode), activity_bindings=changes, option_rotations=rotations,
                      warnings=final["warnings"], layout=layout, trace=trace)
        if corrections:
            report["metadata_corrections"] = corrections
        (output / "run.json").write_text(json.dumps(report, indent=2), encoding="utf-8", newline="\n")
        return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["MOCK", "REPLAY", "LIVE_FREE"], default="MOCK")
    parser.add_argument("--run-id", default="")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts")
    parser.add_argument("--brief", type=Path)
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--inject-test-error", action="store_true", help="Demonstrate a labelled MOCK mistake.")
    args = parser.parse_args()
    brief = TeacherBrief.model_validate_json(args.brief.read_text("utf-8")) if args.brief else TeacherBrief()
    result = asyncio.run(run(brief, args.output, args.mode, args.run_id, args.record, args.inject_test_error))
    print(json.dumps({k: result[k] for k in ("run_id", "mode", "release", "usage", "warnings", "layout")}, indent=2))
    for event in result["recovery"]:
        actions = " -> ".join(f"{s['action']} ({s['status']})" for s in event["steps"])
        print(event["item_id"], actions, event["outcome"])


if __name__ == "__main__":
    main()
