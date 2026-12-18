"""Typed DSL ItemSpec and assessment schemas for deterministic SymPy verification."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from schemas.evidence import VerificationGateStatus


TierLevel = Literal["Basic", "Intermediate", "Advanced"]
DiagnosticStage = Literal["Pre-test", "Mid-test", "Post-test"]

SupportedDSLType = Literal[
    "quadratic_solve_roots",
    "quadratic_discriminant_value",
    "quadratic_nature_of_roots",
    "quadratic_parameter_root_count",
    "quadratic_form_equation_from_roots",
    "topic_numeric",
    "freeform_open_ended",
]


class VerificationProof(BaseModel):
    """Audit trail produced by the independent local SymPy solver (no LLM code exec)."""

    status: VerificationGateStatus
    item_digest: str | None = None
    solver_engine: str = "sympy_typed_dsl"
    dsl_type: str
    computed_answer: str | None = None
    suggested_answer: str | None = None
    checks_passed: list[str] = Field(default_factory=list)
    failure_reasons: list[str] = Field(default_factory=list)
    repair_attempts: int = Field(default=0, ge=0, le=2)
    duplicate_option_indices: list[int] = Field(default_factory=list)


class RecoveryStep(BaseModel):
    action: Literal["ORIGINAL", "INJECTED_TEST_CASE", "SOLVER_KEY", "DEDUPLICATE_OPTIONS",
                    "SHORT_ANSWER", "TEMPLATE"]
    status: VerificationGateStatus
    answer: str
    options: list[str] | None
    computed: str | None
    digest: str
    reasons: list[str]


class RecoveryEvent(BaseModel):
    item_id: str
    outcome: Literal["UNCHANGED", "REPAIRED", "TEMPLATE_FALLBACK", "REVIEW_REQUIRED"]
    attempts: int = Field(ge=0, le=2)
    injected: bool
    template_id: str | None
    steps: list[RecoveryStep] = Field(min_length=1, max_length=4)
    final_digest: str


Scalar = int | float | str


class Parameters(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Coefficients(Parameters):
    a: Scalar
    b: Scalar
    c: Scalar
    domain: Literal["real"] = "real"


class SymbolicCoefficients(Coefficients):
    param: str = Field(default="k", pattern="^[a-wyz]$")
    parameter_domain: Literal["real"] = "real"


class RootCount(SymbolicCoefficients):
    required_distinct_real_roots: int | None = Field(default=None, ge=0, le=2)
    condition: Literal["two_distinct_real_roots", "one_repeated_real_root",
                       "no_real_roots", "has_real_roots"] | None = None


class GivenRoots(Parameters):
    r1: Scalar
    r2: Scalar
    leading_coeff: Scalar = 1
    domain: Literal["real"] = "real"


PARAMETERS = {
    "quadratic_solve_roots": Coefficients,
    "quadratic_nature_of_roots": Coefficients,
    "quadratic_parameter_root_count": RootCount,
    "quadratic_discriminant_value": SymbolicCoefficients,
    "quadratic_form_equation_from_roots": GivenRoots,
}


class GeneratedItem(BaseModel):
    """Structured item specification validated before deterministic verification."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, str_strip_whitespace=True, strict=True)
    item_id: str = Field(min_length=1, max_length=80)
    item_kind: Literal["worked_example", "tiered_exercise", "diagnostic"]
    item_type: SupportedDSLType
    tier: TierLevel | None = None
    diagnostic_stage: DiagnosticStage | None = None
    diagnostic_purpose: str | None = None
    misconception_targeted: str | None = None
    evidence_ids: list[str] = Field(..., min_length=1)
    question_text: str
    objective_ids: list[str] = Field(default_factory=list)
    parameters: dict[str, Scalar] = Field(default_factory=dict)
    options: list[str] | None = Field(default=None, max_length=8)
    proposed_answer: str
    step_by_step_solution: str
    feedback_correct: str = ""
    feedback_incorrect: str = ""


class ItemSpec(GeneratedItem):
    verification: VerificationProof | None = None
