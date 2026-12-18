"""MCP-4: editable_courseware (stdio MCP server)."""

from __future__ import annotations

import json
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from courseware.builder import compile_courseware, render_parabola_png, render_topic_png
from topics.registry import DEFAULT_ID
from courseware.layout_audit import audit_pptx_layout
from schemas.lesson import LessonBundle

mcp = MCPServer("verilesson-editable-courseware")


@mcp.tool()
def generate_subject_visuals(
    a: float = 1.0,
    b: float = -5.0,
    c: float = 6.0,
    output_path: str = "artifacts/parabola.png",
    topic_id: str = DEFAULT_ID,
) -> str:
    """Render a registered visual, or a custom parabola for quadratic equations."""
    path = Path(output_path)
    out = (render_parabola_png(path, a=a, b=b, c=c) if topic_id == DEFAULT_ID
           else render_topic_png(path, topic_id))
    return json.dumps({"parabola_png_path": str(out)}, ensure_ascii=False)


@mcp.tool()
def compile_editable_pptx(
    bundle_json: str,
    parabola_png_path: str,
    output_path: str = "artifacts/example_slides.pptx",
) -> str:
    """Compile an editable PPTX with native text boxes and picture placeholders."""
    bundle = LessonBundle.model_validate_json(bundle_json)
    if not Path(parabola_png_path).is_file():
        return json.dumps({"status": "MISSING_GRAPH", "message": "A graph is required before export."})
    checked = compile_courseware(bundle, Path(output_path), Path(parabola_png_path))
    return json.dumps({"pptx_path": checked.pptx_path, "bundle": checked.model_dump(mode="json")}, ensure_ascii=False)


@mcp.tool()
def audit_pptx_layout_tool(pptx_path: str) -> str:
    """Audit PPTX shape bounds, overlaps, editable text boxes, and image placeholders."""
    report = audit_pptx_layout(Path(pptx_path))
    return json.dumps(report, ensure_ascii=False)


if __name__ == "__main__":
    mcp.run(transport="stdio")
