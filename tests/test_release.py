"""Regressions from the independent G0 review, including stale proofs and MCQ errors."""
import json
from pathlib import Path

import pytest

from curriculum import gate
from curriculum.store import CurriculumEvidenceStore
from mcp_servers.assessment.server import grade_interactive_response, verify_stem_item
from mcp_servers.curriculum.server import build_curriculum_mapping
from schemas.assessment import ItemSpec
from schemas.lesson import LessonBundle
from verifier.answer_checks import grade_response, verify_stem_item as verify
from verifier.worker import SolverWorker


@pytest.fixture()
def bundle():
    raw = json.loads((Path(__file__).parent / "fixtures/mock_lesson_fixture.json").read_text("utf-8"))
    return LessonBundle(brief={}, release_status="READY", **raw)


def item(kind, params, answer, options=None):
    return ItemSpec(item_id="test", item_kind="worked_example", item_type="quadratic_" + kind,
                    question_text="Evaluate the given coefficients.", evidence_ids=["test"],
                    parameters=params, proposed_answer=answer, options=options, step_by_step_solution="")


@pytest.mark.parametrize("abc, answer, ok", [
    ((1, -5, 6), "Two distinct non-real roots", False),
    ((1, -5, 6), "Not two distinct real roots", False),
    ((1, 0, 1), "Two nonreal roots", True),
    ((1, 0, 1), "Two complex roots", False),
    ((1, 0, 1), "Two non-real roots", True),
    ((1, -2, 1), "Two equal real roots", True),
])
def test_nature(abc, answer, ok):
    result = verify(item("nature_of_roots", dict(zip("abc", abc)), answer))
    assert (result.status == "COMPUTATION_PASS") == ok


@pytest.mark.parametrize("answer", ["-sqrt(2), sqrt(2)", "{sqrt(8)/2,-sqrt(2)}",
                                    "(-sqrt(2),sqrt(2))", "x = sqrt(2) or x = -sqrt(2)"])
def test_radicals(answer):
    assert verify(item("solve_roots", dict(a=1,b=0,c=-2), answer)).status == "COMPUTATION_PASS"


def test_constraints_and_duplicate_equations():
    roots = dict(r1=2, r2=3, leading_coeff=2)
    assert verify(item("form_equation_from_roots", roots, "x^2-5x+6=0")).status == "COMPUTATION_FAIL"
    first = "2x^2-10x+12=0"
    assert verify(item("form_equation_from_roots", roots, first)).status == "COMPUTATION_PASS"
    assert verify(item("form_equation_from_roots", roots, first,
                       [first, "2(x-2)(x-3)=0"])).status == "COMPUTATION_FAIL"
    assert verify(item("discriminant_value", dict(a=0,b=2,c=1), "4")).status == "COMPUTATION_FAIL"
    assert verify(item("discriminant_value", dict(a=1,b=0,c=1), "-4", ["-4", "?"])).status == "COMPUTATION_FAIL"


def test_parameter_out_of_scope(bundle):
    advanced = bundle.tiered_exercises[2]
    for update in [dict(parameter_domain="integer"), dict(condition="no_real_roots"), dict(b="k/k")]:
        changed = advanced.model_copy(update={"parameters": {**advanced.parameters, **update}})
        assert verify(changed).status != "COMPUTATION_PASS"


@pytest.mark.parametrize("replacement", ["= 0.5", "= 0 + 3", "= 10"])
def test_nonzero_rhs_is_not_the_verified_equation(bundle, replacement):
    ex = bundle.tiered_exercises[0]
    ex.question_text = ex.question_text.replace("= 0", replacement)
    assert verify(ex).status == "COMPUTATION_FAIL"


def test_wrong_root_condition_in_question(bundle):
    ex = bundle.tiered_exercises[2]
    ex.question_text = ex.question_text.replace("two distinct real roots", "no real roots")
    assert verify(ex).status == "COMPUTATION_FAIL"


def test_stale_proof_cannot_grade_or_release(bundle):
    mid = bundle.diagnostics[1]
    old = verify_stem_item(mid.model_dump_json())
    key = json.loads(old)["item_digest"]
    assert json.loads(grade_interactive_response(item_id=mid.item_id, item_digest=key,
                                                student_response=chr(65 + mid.options.index("25"))))["is_correct"]
    assert not json.loads(grade_interactive_response(item_id=mid.item_id, item_digest="unknown",
                                                    student_response="A"))["graded"]
    mid.proposed_answer = "-7"
    changed = {**mid.model_dump(), "verification": json.loads(old)}
    assert not json.loads(grade_interactive_response(json.dumps(changed), "-7"))["graded"]
    row = json.loads(build_curriculum_mapping(json.dumps([changed])))["rows"][0]
    assert row["computation_status"] == "COMPUTATION_FAIL"
    assert row["release_status"] == "DRAFT_WITH_WARNINGS"
    assert gate.evaluate_bundle(bundle).release_status != "READY"


def test_equivalent_answers_and_question_mismatch(bundle):
    ex = bundle.tiered_exercises[0]
    ex.options = None
    assert grade_response(ex, "x = 3, 2")["is_correct"]
    assert not grade_response(ex, "x = 2")["is_correct"]
    assert grade_response(bundle.diagnostics[2], "k=6 or k=-6")["is_correct"]
    ex.question_text = "Solve x^2 - 1 = 0."
    assert verify(ex).status == "COMPUTATION_FAIL"


def test_curriculum_queries_and_objectives(bundle):
    store = CurriculumEvidenceStore()
    try:
        for query in ("1.5", "LO 1.5"):
            assert [r.official_label for r in store.search(query)] == ["1.5"]
        assert [r.evidence_id for r in store.search("photosynthesis")] == ["EDB_BIOLOGY_PHOTOSYNTHESIS"]
        assert not store.search("xylophone")
        assert store.search("discriminant AND roots")
        assert not store.search("LO 9.9")
    finally:
        store.close()
    result = json.loads(build_curriculum_mapping(json.dumps([o.model_dump() for o in bundle.blueprint.objectives])))
    assert len(result["rows"]) == 3
    assert all(r["computation_status"] == "NOT_APPLICABLE" for r in result["rows"])


def test_content_gate_checks_current_content_and_review(bundle):
    assert bundle.release_status != "READY"
    draft = gate.evaluate_bundle(bundle, "graph")
    assert len(draft.mapping_table) == 10 and all(r.release_status != "READY" for r in draft.mapping_table)
    approved = {draft.review_digest, *(r.review_digest for r in draft.mapping_table)}
    checked = gate.evaluate_bundle(bundle, "graph", approved)
    assert not checked.warnings
    assert checked.release_status != "READY"  # Slides must be reviewed before issuing READY.
    assert gate.LESSON_REVIEW_PENDING in gate.evaluate_bundle(checked, "other graph", approved).warnings
    checked.diagnostics[1].step_by_step_solution = "Wrong text"
    assert gate.CONTENT_REVIEW_PENDING in gate.evaluate_bundle(checked, "graph", approved).warnings


@pytest.mark.parametrize("mutate,reason", [
    (lambda b: b.diagnostics.pop(), "diagnostic"),
    (lambda b: b.tiered_exercises.pop(), "tiers"),
    (lambda b: setattr(b.brief, "duration_mins", 60), "duration"),
    (lambda b: setattr(b.diagnostics[1], "item_id", b.diagnostics[0].item_id), "Duplicate"),
    (lambda b: b.diagnostics[0].evidence_ids.append("FAKE"), "invalid source"),
])
def test_gate_rejects_missing_or_invalid_content(bundle, mutate, reason):
    mutate(bundle)
    result = gate.evaluate_bundle(bundle)
    assert any(reason in warning for warning in result.warnings)


def test_timeout_fails_closed(bundle):
    worker = SolverWorker(timeout=0)
    try:
        assert worker.run(bundle.diagnostics[0]).status == "REVIEW_REQUIRED"
    finally:
        worker.close()
