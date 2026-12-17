"""MCP-3: interactive_assessment (stdio MCP server)."""

from __future__ import annotations

import json
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from providers.router import FreeLLMRouter, ReplayUnavailable
from providers.generation import generate
from curriculum.gate import audit_blueprint
from schemas.lesson import LessonBlueprint, TeacherBrief
from schemas.assessment import ItemSpec
from verifier.worker import solver
from schemas.evidence import VerificationGateStatus

_verified: dict[tuple[str, str], ItemSpec] = {}

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

mcp = MCPServer("verilesson-interactive-assessment")


def _batch(mode: str, run_id: str, teacher_brief_json: str, blueprint_json: str, record: bool):
    brief = TeacherBrief.model_validate_json(teacher_brief_json)
    router = FreeLLMRouter(ROOT_DIR, mode, run_id, record)
    if blueprint_json:
        bp = LessonBlueprint.model_validate_json(blueprint_json)
    elif mode == "MOCK":
        _, bp = generate(router, brief)
    else:
        raise ValueError("Pass the original blueprint and run_id for LIVE_FREE or REPLAY.")
    audit = audit_blueprint(bp, [], brief)
    if not audit["passed"]:
        raise ValueError(audit["issues"])
    label, batch = generate(router, brief, bp)
    return {"mode_label": label, **batch.model_dump()}


@mcp.tool()
def generate_assessment_items(mode: str = "MOCK", run_id: str = "", teacher_brief_json: str = "{}",
                              blueprint_json: str = "", record: bool = False) -> str:
    """Generate examples, tiers and diagnostics in one request per lesson."""
    try:
        return json.dumps(_batch(mode, run_id, teacher_brief_json, blueprint_json, record), ensure_ascii=False)
    except ReplayUnavailable as exc:
        return json.dumps({"status": "REPLAY_UNAVAILABLE", "message": str(exc)})


def _subset(mode, batch_json, name):
    if not batch_json and mode != "MOCK":
        raise ValueError("Pass the output of generate_assessment_items as batch_json.")
    batch = json.loads(batch_json) if batch_json else _batch("MOCK", "", "{}", "", False)
    items = [ItemSpec.model_validate(raw).model_dump() for raw in batch[name]]
    return json.dumps({"mode_label": batch["mode_label"], "items": items}, ensure_ascii=False)


@mcp.tool()
def generate_tiered_exercises(mode: str = "MOCK", batch_json: str = "") -> str:
    """Read the three levels from a single assessment batch."""
    return _subset(mode, batch_json, "tiered_exercises")


@mcp.tool()
def generate_three_stage_diagnostics(mode: str = "MOCK", batch_json: str = "") -> str:
    """Read all diagnostic stages from the same assessment batch."""
    return _subset(mode, batch_json, "diagnostics")


@mcp.tool()
def verify_stem_item(item_json: str) -> str:
    """Run deterministic Typed-DSL SymPy domain verification on an ItemSpec."""
    item = ItemSpec.model_validate_json(item_json)
    proof = solver.run(item)
    if proof.status == VerificationGateStatus.COMPUTATION_PASS:
        if len(_verified) >= 256:
            _verified.pop(next(iter(_verified)))
        _verified[(item.item_id, proof.item_digest)] = item
    return proof.model_dump_json()


@mcp.tool()
def grade_interactive_response(item_json: str = "", student_response: str = "",
                               item_id: str = "", item_digest: str = "") -> str:
    """Grade a verified version by ID, or reverify a standalone item for compatibility."""
    if item_id or item_digest:
        item = _verified.get((item_id, item_digest))
        if item is None or item_json:
            return json.dumps({"graded": False, "is_correct": None, "status": "UNKNOWN_VERSION"})
    else:
        item = ItemSpec.model_validate_json(item_json)
    return json.dumps(solver.run(item, student_response), ensure_ascii=False)


if __name__ == "__main__":
    mcp.run(transport="stdio")
