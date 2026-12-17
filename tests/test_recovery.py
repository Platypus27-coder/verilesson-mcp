"""Offline regression coverage for the bounded repair loop and presentation audit."""
import asyncio
import json
from pathlib import Path

from pptx import Presentation
import pytest

from curriculum import gate
from curriculum.store import CurriculumEvidenceStore
from orchestrator.recovery import recover, TEMPLATES
from orchestrator.workflow import bind_activities, run, vary_answer_positions
from schemas.assessment import ItemSpec, VerificationProof
from schemas.evidence import VerificationGateStatus
from schemas.lesson import LessonBundle, TeacherBrief
from verifier.answer_checks import grade_response, item_digest, verify_stem_item


@pytest.fixture
def lesson():
    fixture = Path(__file__).parent / "fixtures/mock_lesson_fixture.json"
    return LessonBundle(brief={}, **json.loads(fixture.read_text("utf-8")))


async def verify(item):
    return verify_stem_item(item)


def fix(item, limit=2, used=None, check=verify):
    return asyncio.run(recover(item, check, limit, set() if used is None else used))


def test_correct_key_regrade_and_invalidate_old_proof(lesson):
    mid = lesson.diagnostics[1]
    mid.verification = verify_stem_item(mid)
    mid.proposed_answer = "-7"
    mid.step_by_step_solution = "The result is -7."
    fixed, event = fix(mid)
    assert mid.proposed_answer == "-7" and fixed.proposed_answer == "25"
    assert "-7" not in fixed.step_by_step_solution + fixed.feedback_correct + fixed.feedback_incorrect
    assert grade_response(fixed, "C")["is_correct"]
    assert not grade_response(fixed, "-7")["is_correct"]
    assert not grade_response(mid, "-7")["graded"]
    assert event["outcome"] == "REPAIRED" and event["attempts"] == 1
    assert event["steps"][0]["digest"] != event["final_digest"] == item_digest(fixed)


def test_live_regression_duplicate_and_factoring(lesson):
    item = lesson.diagnostics[0]
    item.question_text = "Solve x^2 - 3x - 4 = 0 by factoring."
    item.parameters = dict(a=1, b=-3, c=-4)
    item.proposed_answer = "-1, 4"
    item.options = ["-1, 4", "1, -4", "2, -2", "4, -1"]
    result, event = fix(item)
    assert event["steps"][0]["status"] == "COMPUTATION_FAIL"
    assert event["steps"][1]["action"] == "DEDUPLICATE_OPTIONS"
    assert result.options == item.options[:3] and result.verification.repair_attempts == 1
    assert grade_response(result, "A")["is_correct"] and grade_response(result, "4, -1")["is_correct"]
    assert not grade_response(result, "D")["graded"]
    result.question_text = "Solve x^2 - 3x - 4 = 0.4 by factoring."
    assert verify_stem_item(result).status == "COMPUTATION_FAIL"


def test_two_repairs_then_stop(lesson):
    item = lesson.diagnostics[1]
    item.options = ["-7", "8"]
    item.proposed_answer = "-7"
    result, event = fix(item)
    assert [s["action"] for s in event["steps"]] == ["ORIGINAL", "SOLVER_KEY", "SHORT_ANSWER"]
    assert result.options is None and result.verification.repair_attempts == 2
    assert grade_response(result, "25")["is_correct"]
    assert not grade_response(result, "A")["graded"]
    assert fix(item, 1)[1]["outcome"] == "TEMPLATE_FALLBACK"
    assert fix(item, 0)[1]["outcome"] == "REVIEW_REQUIRED"
    with pytest.raises(ValueError):
        fix(item, 3)


def test_exact_template_once_and_no_unverified_fallback(lesson):
    item = lesson.diagnostics[1]
    item.parameters["a"] = 0
    used = set()
    fixed, event = fix(item, used=used)
    assert event["outcome"] == "TEMPLATE_FALLBACK" and used == {"delta-01"}
    assert fixed.proposed_answer == "49" and grade_response(fixed, "C")["is_correct"]
    assert fixed.item_id == item.item_id and fixed.objective_ids == item.objective_ids
    assert fix(item, used=used)[1]["outcome"] == "REVIEW_REQUIRED"

    async def reject_template(candidate):
        proof = verify_stem_item(candidate)
        proof.status = VerificationGateStatus.COMPUTATION_FAIL
        return proof

    failed, history = fix(item, check=reject_template)
    assert history["outcome"] == "REVIEW_REQUIRED" and history["template_id"] is None
    assert not grade_response(failed, "49")["graded"]
    item.evidence_ids.append("unrelated")
    assert fix(item)[1]["outcome"] == "REVIEW_REQUIRED"
    post = lesson.diagnostics[2]
    post.parameters.update(a=0, required_distinct_real_roots=2)
    assert fix(post)[1]["outcome"] == "REVIEW_REQUIRED"


def test_timeout_and_unsupported_are_never_substituted(lesson):
    async def timeout(candidate):
        return VerificationProof(status="REVIEW_REQUIRED", dsl_type=candidate.item_type)

    item = lesson.diagnostics[1]
    assert len(fix(item, check=timeout)[1]["steps"]) == 1
    item.item_type = "freeform_open_ended"
    assert fix(item)[0].verification.status == "UNSUPPORTED"


def test_wrong_digest_never_used(lesson):
    async def wrong(candidate):
        return verify_stem_item(lesson.diagnostics[0])

    with pytest.raises(ValueError, match="Proof"):
        fix(lesson.diagnostics[1], check=wrong)


@pytest.mark.parametrize("entry", json.loads(TEMPLATES.read_text("utf-8")), ids=lambda e: e["template_id"])
def test_template_verification_and_solver_key(entry):
    spec = {k: v for k, v in entry.items() if k != "template_id"}
    item = ItemSpec(item_id="check", item_kind="worked_example", **spec)
    store = CurriculumEvidenceStore()
    try:
        assert store.validate_ids(item.evidence_ids)["all_valid"]
    finally:
        store.close()
    assert verify_stem_item(item).status == "COMPUTATION_PASS"
    item.proposed_answer = item.options[0]
    result, event = fix(item)
    assert event["outcome"] == "REPAIRED" and event["attempts"] == 1
    assert grade_response(result, spec["proposed_answer"])["is_correct"]


def test_symbolic_boundary(lesson):
    item = lesson.tiered_exercises[2]
    item.proposed_answer = "k <= -2 or k >= 6"
    fixed, event = fix(item)
    assert event["outcome"] == "REPAIRED"
    assert grade_response(fixed, "k < -2 or k > 6")["is_correct"]
    assert not grade_response(fixed, item.proposed_answer)["is_correct"]


def test_activity_links_use_final_items_and_preserve_time(lesson):
    plan = lesson.blueprint.model_dump()
    plan["activities"][2].update(phase="Mid-check", teacher_actions="Unrelated question")
    for item in lesson.diagnostics + lesson.tiered_exercises:
        item.verification = verify_stem_item(item)
    lesson.diagnostics[0].verification.status = VerificationGateStatus.REVIEW_REQUIRED
    initial = [a["duration_mins"] for a in plan["activities"]]
    pre = dict(plan["activities"][0])
    history = bind_activities(plan, lesson.model_dump(mode="json"))
    assert history[0]["original"]["teacher_actions"] == "Unrelated question"
    assert plan["activities"][0] == pre
    assert lesson.diagnostics[1].item_id in plan["activities"][2]["teacher_actions"]
    assert all(i.item_id in plan["activities"][3]["teacher_actions"] for i in lesson.tiered_exercises)
    assert [a["duration_mins"] for a in plan["activities"]] == initial


def test_same_letter_rotation_keeps_grading_consistent(lesson):
    data = lesson.model_dump(mode="json")["diagnostics"]
    assert not vary_answer_positions(data)
    for item in data:
        item["options"].remove(item["proposed_answer"])
        item["options"].insert(0, item["proposed_answer"])
    data[1]["feedback_correct"] = "Option A is correct."
    assert not vary_answer_positions(data)
    data[1]["feedback_correct"] = "Correct."
    changes = vary_answer_positions(data)
    assert len(changes) == 2
    assert all(sorted(c["original"]) == sorted(c["reordered"]) for c in changes)
    for raw, letter in zip(data, "ADC"):
        item = ItemSpec.model_validate(raw)
        assert grade_response(item, letter)["is_correct"]
        assert grade_response(item, item.proposed_answer)["is_correct"]
        assert grade_response(item, "A")["is_correct"] == (letter == "A")


def test_injected_flow_is_visible_and_cannot_be_approved(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="MOCK"):
        asyncio.run(run(TeacherBrief(), tmp_path, mode="LIVE_FREE", inject=True))
    report = asyncio.run(run(TeacherBrief(), tmp_path, inject=True))
    assert report["usage"]["calls"] == 0
    raw = json.loads((tmp_path / "example_lesson.json").read_text("utf-8"))
    assert raw["recovery"] == report["recovery"]
    bundle = LessonBundle.model_validate(raw)
    assert bundle.diagnostics[1].verification.repair_attempts == 1
    assert bundle.diagnostics[1].proposed_answer == "25"
    prs = Presentation(tmp_path / "example_slides.pptx")
    assert any("Injected test case" in s.text for s in prs.slides[0].shapes if s.has_text_frame)
    assert any("SOLVER_KEY" in s.notes_slide.notes_text_frame.text for s in prs.slides)
    draft = gate.evaluate_bundle(bundle, "graph")
    approvals = {draft.review_digest, *(r.review_digest for r in draft.mapping_table)}
    monkeypatch.setattr(gate, "_reviews", lambda: approvals)
    assert gate.evaluate_bundle(bundle, "graph").release_status != "READY"
    bundle.diagnostics[1].proposed_answer = "-7"
    changed = gate.evaluate_bundle(bundle, "graph")
    assert any("outdated" in s for s in changed.warnings)
    assert changed.diagnostics[1].verification.status == "COMPUTATION_FAIL"
