"""Tests for EDB curriculum evidence store and provenance checks."""

from __future__ import annotations

from pathlib import Path

from curriculum.store import CurriculumEvidenceStore


def test_curriculum_store_loads_and_validates_real_edb_ids() -> None:
    meta_path = (
        Path(__file__).resolve().parent.parent / "curriculum" / "edb_202611" / "metadata.jsonl"
    )
    store = CurriculumEvidenceStore(meta_path)
    try:
        hits = store.search("discriminant nature of roots", limit=4)
        assert any(rec.evidence_id == "EDB_202611_CP_U1_LO1_5" for rec in hits)

        check = store.validate_ids(["EDB_202611_CP_U1_LO1_5", "FAKE_ID_999"])
        assert check["all_valid"] is False
        assert check["missing_ids"] == ["FAKE_ID_999"]
    finally:
        store.close()
