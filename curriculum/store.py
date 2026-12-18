"""Local SQLite FTS5 lexical search and provenance validator over EDB metadata."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from schemas.evidence import EvidenceRecord
from topics.registry import SOURCES


METADATA_PATH = Path(__file__).resolve().parent / "edb_202611" / "metadata.jsonl"


class CurriculumEvidenceStore:
    """In-memory/local SQLite FTS5 index built strictly from verified EDB metadata."""

    def __init__(self, metadata_path: Path = METADATA_PATH) -> None:
        self.metadata_path = metadata_path
        self.records: dict[str, EvidenceRecord] = {}
        self.conn = sqlite3.connect(":memory:")
        self._load()

    def _load(self) -> None:
        self.conn.execute(
            """
            CREATE VIRTUAL TABLE evidence_fts USING fts5(
                evidence_id UNINDEXED,
                official_label,
                learning_unit,
                official_objective_summary,
                quote_excerpt
            )
            """
        )
        paths = [self.metadata_path]
        if self.metadata_path.resolve() == METADATA_PATH:
            paths.extend(source.metadata for source in SOURCES.values() if source.metadata != METADATA_PATH)
        for path in paths:
            self._load_source(path)
        self.conn.commit()

    def _load_source(self, path: Path) -> None:
        provenance = json.loads(path.with_name("provenance.json").read_text("utf-8"))
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = EvidenceRecord.model_validate_json(line)
            if rec.evidence_id in self.records:
                raise ValueError(f"Duplicate evidence ID: {rec.evidence_id}")
            if any(getattr(rec, k) != provenance[k] for k in ("source_sha256", "source_url", "source_version")):
                raise ValueError(f"Source mismatch: {rec.evidence_id}")
            self.records[rec.evidence_id] = rec
            self.conn.execute(
                "INSERT INTO evidence_fts VALUES (?, ?, ?, ?, ?)",
                (
                    rec.evidence_id,
                    rec.official_label,
                    rec.learning_unit,
                    rec.official_objective_summary,
                    rec.quote_excerpt,
                ),
            )

    def search(self, query: str, limit: int = 8) -> list[EvidenceRecord]:
        """Search curriculum records lexically using SQLite FTS5 BM25 ranking."""
        if not 1 <= limit <= 50:
            raise ValueError("limit must be between 1 and 50.")
        query = query.strip()
        if query in self.records:
            return [self.records[query]]
        label = re.fullmatch(r"(?:LO\s*)?(\d+\.\d+)", query, re.I)
        exact = [r for r in self.records.values() if r.official_label.casefold() == query.casefold()]
        if exact:
            return exact[:limit]
        if label:
            return [r for r in self.records.values() if r.official_label == label[1]][:limit]
        tokens = [t for t in re.findall(r"\w+", query) if t.upper() not in {"AND", "OR", "NOT", "NEAR"}]
        if not tokens:
            return []
        cleaned = " OR ".join(f'"{token}"' for token in tokens[:32])
        rows = self.conn.execute(
            "SELECT evidence_id FROM evidence_fts WHERE evidence_fts MATCH ? ORDER BY bm25(evidence_fts) LIMIT ?",
            (cleaned, limit),
        ).fetchall()
        results = [self.records[row[0]] for row in rows if row[0] in self.records]
        return results

    def validate_ids(self, evidence_ids: list[str]) -> dict[str, object]:
        """Check whether every requested evidence_id exists and has source_verified=True."""
        valid: list[EvidenceRecord] = []
        missing: list[str] = []
        unverified: list[str] = []
        for eid in evidence_ids:
            rec = self.records.get(eid)
            if rec is None:
                missing.append(eid)
            elif not rec.source_verified:
                unverified.append(eid)
            else:
                valid.append(rec)
        return {
            "all_valid": len(missing) == 0 and len(unverified) == 0 and len(valid) > 0,
            "valid_records": [r.model_dump() for r in valid],
            "missing_ids": missing,
            "unverified_ids": unverified,
        }

    def close(self) -> None:
        self.conn.close()
