"""Lesson blueprint, teacher brief, and end-to-end bundle schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from schemas.assessment import ItemSpec, RecoveryEvent
from schemas.evidence import CurriculumMappingRow, EvidenceRecord, VerificationGateStatus


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, str_min_length=1)


class TeacherBrief(StrictModel):
    """Aggregate class-level teacher request (strictly no student PII)."""

    curriculum_id: str = "HK_EDB_SS_MATH_CP"
    curriculum_version: str = "2009 (with updates in Nov 2026)"
    textbook_version: str | None = None
    chapter: str | None = None
    learning_unit: str = "1. Quadratic equations in one unknown"
    target_labels: list[str] = Field(default_factory=lambda: ["1.1", "1.4", "1.5"])
    class_level: Literal["Foundation", "Mixed", "Extended"] = "Mixed"
    duration_mins: int = Field(default=45, ge=30, le=90)
    learning_goals: str = (
        "Relate the discriminant of a quadratic equation to the nature of its roots "
        "and apply quadratic solving strategies accurately."
    )
    differentiation_focus: str = "Provide 3-tier practice and 3-stage diagnostic checks."

    @field_validator("curriculum_version")
    @classmethod
    def normalize_version(cls, value):
        return "2009 (with updates in Nov 2026)" if value == "November 2026" else value


class LessonObjective(StrictModel):
    """Measurable learning objective tied to verified curriculum evidence."""

    objective_id: str
    statement: str
    bloom_level: Literal["Remember", "Understand", "Apply", "Analyze", "Evaluate"]
    evidence_ids: list[str] = Field(..., min_length=1)


class LessonActivity(StrictModel):
    """Timed classroom activity step."""

    phase: Literal["Hook / Pre-test", "Direct Instruction", "Guided Practice", "Mid-check", "Tiered Practice", "Post-test & Wrap-up"]
    title: str
    duration_mins: int = Field(..., ge=1)
    teacher_actions: str
    student_actions: str
    objective_ids: list[str] = Field(..., min_length=1)


class LessonBlueprint(StrictModel):
    """Structured instructional design produced by Lesson Planner MCP."""

    lesson_title: str
    duration_mins: int
    objectives: list[LessonObjective] = Field(..., min_length=1)
    key_concepts: list[str] = Field(..., min_length=1)
    challenging_areas: list[str] = Field(..., min_length=1)
    common_misconceptions: list[str] = Field(..., min_length=1)
    activities: list[LessonActivity] = Field(..., min_length=1)
    differentiation_strategy: str


class LessonBundle(BaseModel):
    """Complete Evidence-Carrying Lesson output artifact."""

    brief: TeacherBrief
    release_status: VerificationGateStatus = VerificationGateStatus.DRAFT_WITH_WARNINGS
    review_digest: str | None = None
    mode_label: Literal["MOCK", "LIVE_FREE", "REPLAY (recorded real run)", "MANUAL"] = "MANUAL"
    warnings: list[str] = Field(default_factory=list)
    evidence_records: list[EvidenceRecord] = Field(default_factory=list)
    blueprint: LessonBlueprint
    worked_examples: list[ItemSpec]
    tiered_exercises: list[ItemSpec]
    diagnostics: list[ItemSpec]
    recovery: list[RecoveryEvent] = Field(default_factory=list)
    mapping_table: list[CurriculumMappingRow] = Field(default_factory=list)
    pptx_path: str | None = None

    @field_validator("release_status")
    @classmethod
    def inbound_is_draft(cls, value):
        # Only the local gate may promote a freshly evaluated bundle.
        return VerificationGateStatus.DRAFT_WITH_WARNINGS
