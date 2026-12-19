"""MCP-2: lesson_planner (stdio MCP server)."""

from __future__ import annotations

import json
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from providers.router import FreeLLMRouter, ReplayUnavailable
from providers.generation import generate
from curriculum.gate import audit_blueprint
from schemas.lesson import LessonBlueprint, TeacherBrief

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

mcp = MCPServer("verilesson-lesson-planner")


@mcp.tool()
def generate_lesson_blueprint(teacher_brief_json: str, mode: str = "MOCK", run_id: str = "",
                              record: bool = False) -> str:
    """Generate a blueprint grounded in approved curriculum records."""
    brief = TeacherBrief.model_validate_json(teacher_brief_json)
    try:
        label, bp = generate(FreeLLMRouter(ROOT_DIR, mode, run_id, record), brief)
    except ReplayUnavailable as exc:
        return json.dumps({"status": "REPLAY_UNAVAILABLE", "message": str(exc)})
    audit = audit_blueprint(bp, [], brief)
    if not audit["passed"]:
        raise ValueError(audit["issues"])
    return json.dumps({"mode_label": label, "blueprint": bp.model_dump()}, ensure_ascii=False)


@mcp.tool()
def audit_pedagogical_coverage(blueprint_json: str, required_evidence_ids: list[str],
                               teacher_brief_json: str = "{}") -> str:
    """Compare coverage with the original brief, not just the generated duration."""
    return json.dumps(audit_blueprint(LessonBlueprint.model_validate_json(blueprint_json),
                                     required_evidence_ids, TeacherBrief.model_validate_json(teacher_brief_json)))


if __name__ == "__main__":
    mcp.run(transport="stdio")
