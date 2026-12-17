"""Evidence provenance and curriculum mapping schemas (V3 Section 5)."""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class VerificationGateStatus(str, Enum):
    """Distinct provenance, semantic alignment, computation, and release states."""

    PROVENANCE_VALID = "PROVENANCE_VALID"
    ALIGNMENT_REVIEWED = "ALIGNMENT_REVIEWED"
    ALIGNMENT_PENDING = "ALIGNMENT_PENDING"
    COMPUTATION_PASS = "COMPUTATION_PASS"
    COMPUTATION_FAIL = "COMPUTATION_FAIL"
    UNSUPPORTED = "UNSUPPORTED"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    READY = "READY"
    DRAFT_WITH_WARNINGS = "DRAFT_WITH_WARNINGS"


class EvidenceRecord(BaseModel):
    """Curated official curriculum unit/objective record with verifiable provenance."""

    evidence_id: str = Field(..., min_length=3)
    evidence_kind: Literal["learning_objective", "explanatory_note", "curriculum_guide"]
    official_label: str = Field(..., min_length=1)
    learning_unit: str
    curriculum_part: str
    source_title: str
    source_version: str
    source_url: str
    printed_page: str
    pdf_page: int = Field(..., ge=1)
    official_objective_summary: str
    quote_excerpt: str = Field(..., max_length=400)
    source_sha256: str = Field(..., min_length=16)
    source_verified: bool = False
    semantic_alignment: Literal[
        "PENDING_HUMAN_REVIEW", "ALIGNMENT_REVIEWED", "REJECTED"
    ] = "PENDING_HUMAN_REVIEW"


class CurriculumMappingRow(BaseModel):
    """Row in the Traceable Curriculum Mapping Table required by Scenario (13)."""

    item_id: str
    item_kind: Literal["objective", "worked_example", "tiered_exercise", "diagnostic"]
    item_label: str
    evidence_ids: list[str]
    official_labels: list[str]
    source_urls: list[str]
    printed_pages: list[str]
    provenance_status: VerificationGateStatus
    computation_status: VerificationGateStatus
    alignment_status: VerificationGateStatus = VerificationGateStatus.ALIGNMENT_PENDING
    pdf_pages: list[int] = Field(default_factory=list)
    review_digest: str = ""
    release_status: VerificationGateStatus
