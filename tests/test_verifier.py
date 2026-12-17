"""Unit and adversarial tests for the independent SymPy domain verifier."""

from __future__ import annotations

import json
from pathlib import Path

from schemas.assessment import ItemSpec
from schemas.evidence import VerificationGateStatus
from verifier.answer_checks import verify_stem_item


def _make_item(**overrides: object) -> ItemSpec:
    base: dict[str, object] = {
        "item_id": "TEST-01",
        "item_kind": "tiered_exercise",
        "item_type": "quadratic_parameter_root_count",
        "tier": "Advanced",
        "evidence_ids": ["EDB_202611_CP_U1_LO1_5"],
        "question_text": "Find k for two distinct real roots of x^2 + kx + (k+3) = 0.",
        "parameters": {"a": 1, "b": "k", "c": "k + 3", "param": "k", "required_distinct_real_roots": 2},
        "options": ["k < -2 or k > 6", "-2 < k < 6", "k <= -2 or k >= 6", "k > 6"],
        "proposed_answer": "k < -2 or k > 6",
        "step_by_step_solution": "Delta = k^2 - 4k - 12 > 0 => k < -2 or k > 6.",
    }
    base.update(overrides)
    return ItemSpec.model_validate(base)


def test_positive_parameter_root_count() -> None:
    proof = verify_stem_item(_make_item())
    assert proof.status == VerificationGateStatus.COMPUTATION_PASS


def test_boundary_error_rejected() -> None:
    # Replacing strict '>' with '>=' must fail.
    proof = verify_stem_item(_make_item(proposed_answer="k <= -2 or k >= 6"))
    assert proof.status == VerificationGateStatus.COMPUTATION_FAIL


def test_leading_coeff_zero_excluded() -> None:
    # kx^2 + 4x + 1 = 0 has two distinct real roots iff Delta = 16 - 4k > 0 AND k != 0 -> k < 4 and k != 0.
    item_missing_excl = _make_item(
        question_text="Find k for two distinct real roots of kx^2 + 4x + 1 = 0.",
        step_by_step_solution="16 - 4k > 0 and k != 0.",
        parameters={"a": "k", "b": 4, "c": 1, "param": "k", "required_distinct_real_roots": 2},
        options=None,
        proposed_answer="k < 4",
    )
    assert verify_stem_item(item_missing_excl).status == VerificationGateStatus.COMPUTATION_FAIL

    item_exact = _make_item(
        question_text="Find k for two distinct real roots of kx^2 + 4x + 1 = 0.",
        step_by_step_solution="16 - 4k > 0 and k != 0.",
        parameters={"a": "k", "b": 4, "c": 1, "param": "k", "required_distinct_real_roots": 2},
        options=None,
        proposed_answer="k < 4 and k != 0",
    )
    assert verify_stem_item(item_exact).status == VerificationGateStatus.COMPUTATION_PASS


def test_duplicate_equivalent_mcq_options_rejected() -> None:
    item = _make_item(
        options=["k < -2 or k > 6", "k > 6 or k < -2", "-2 < k < 6", "k > 6"],
    )
    proof = verify_stem_item(item)
    assert proof.status == VerificationGateStatus.COMPUTATION_FAIL


def test_unsupported_freeform_never_passes() -> None:
    item = _make_item(item_type="freeform_open_ended", options=None, proposed_answer="Explain in words.")
    proof = verify_stem_item(item)
    assert proof.status == VerificationGateStatus.UNSUPPORTED


def test_mock_fixture_all_items_pass_verifier() -> None:
    fixture = Path(__file__).resolve().parent / "fixtures" / "mock_lesson_fixture.json"
    data = json.loads(fixture.read_text(encoding="utf-8"))
    for group in ("worked_examples", "tiered_exercises", "diagnostics"):
        for raw_item in data[group]:
            item = ItemSpec.model_validate(raw_item)
            proof = verify_stem_item(item)
            assert proof.status == VerificationGateStatus.COMPUTATION_PASS, (item.item_id, proof.failure_reasons)
