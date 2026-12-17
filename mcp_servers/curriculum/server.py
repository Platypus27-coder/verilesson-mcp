"""MCP-1: curriculum_aligner (stdio MCP server)."""

from __future__ import annotations

import json
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from curriculum.store import CurriculumEvidenceStore
from curriculum.gate import build_rows
from schemas.assessment import ItemSpec
from schemas.lesson import LessonObjective
from schemas.evidence import VerificationGateStatus

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
METADATA_PATH = ROOT_DIR / "curriculum" / "edb_202611" / "metadata.jsonl"

mcp = MCPServer("verilesson-curriculum-aligner")


@mcp.tool()
def search_curriculum_nodes(query: str, limit: int = 8) -> str:
    """Search verified EDB Nov 2026 curriculum evidence records via SQLite FTS5."""
    store = CurriculumEvidenceStore(METADATA_PATH)
    try:
        records = store.search(query=query, limit=limit)
        return json.dumps([r.model_dump() for r in records], ensure_ascii=False)
    finally:
        store.close()


@mcp.tool()
def validate_curriculum_references(reference_ids: list[str]) -> str:
    """Validate that all cited evidence IDs exist and are source_verified."""
    store = CurriculumEvidenceStore(METADATA_PATH)
    try:
        result = store.validate_ids(reference_ids)
        return json.dumps(result, ensure_ascii=False)
    finally:
        store.close()


@mcp.tool()
def build_curriculum_mapping(items_json: str) -> str:
    """Build a Traceable Curriculum Mapping Table from serialized items."""
    items = json.loads(items_json)
    store = CurriculumEvidenceStore(METADATA_PATH)
    try:
        objects = [LessonObjective.model_validate(i) if "objective_id" in i else ItemSpec.model_validate(i)
                   for i in items]
        rows = build_rows(objects, store)
        missing = sum(r.provenance_status != VerificationGateStatus.PROVENANCE_VALID for r in rows)
        ids = [r.item_id for r in rows]
        return json.dumps({"missing_count": missing, "duplicate_ids": sorted({i for i in ids if ids.count(i) > 1}),
                           "rows": [r.model_dump() for r in rows]}, ensure_ascii=False)
    finally:
        store.close()


if __name__ == "__main__":
    mcp.run(transport="stdio")
