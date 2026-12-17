"""Independent MCP stdio client contract tests for all 4 VeriLesson MCP servers."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT_DIR = Path(__file__).resolve().parent.parent


async def _list_and_call(module_name: str, tool_name: str, arguments: dict) -> tuple[list[str], str]:
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", module_name],
        cwd=str(ROOT_DIR),
    )
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            listed = await session.list_tools()
            tool_names = [t.name for t in listed.tools]
            result = await session.call_tool(tool_name, arguments=arguments)
            text = result.content[0].text if result.content else ""
            return tool_names, text


def test_all_four_mcp_servers_stdio_discover_and_call(tmp_path: Path) -> None:
    # 1. MCP-1: curriculum_aligner
    tools1, out1 = asyncio.run(
        _list_and_call(
            "mcp_servers.curriculum.server",
            "validate_curriculum_references",
            {"reference_ids": ["EDB_202611_CP_U1_LO1_5"]},
        )
    )
    assert "search_curriculum_nodes" in tools1
    assert "validate_curriculum_references" in tools1
    assert "build_curriculum_mapping" in tools1
    assert json.loads(out1)["all_valid"] is True

    # 2. MCP-2: lesson_planner
    tools2, out2 = asyncio.run(
        _list_and_call(
            "mcp_servers.planner.server",
            "generate_lesson_blueprint",
            {"teacher_brief_json": "{}", "mode": "MOCK"},
        )
    )
    assert "generate_lesson_blueprint" in tools2
    assert "audit_pedagogical_coverage" in tools2
    assert json.loads(out2)["mode_label"] == "MOCK"

    # 3. MCP-3: interactive_assessment
    sample_item = json.dumps(
        {
            "item_id": "MCP3-TEST",
            "item_kind": "tiered_exercise",
            "item_type": "quadratic_discriminant_value",
            "evidence_ids": ["EDB_202611_CP_U1_LO1_5"],
            "question_text": "Compute Delta of 2x^2 - 3x - 2 = 0.",
            "parameters": {"a": 2, "b": -3, "c": -2},
            "proposed_answer": "25",
            "step_by_step_solution": "(-3)^2 - 4(2)(-2) = 25.",
        }
    )
    tools3, out3 = asyncio.run(
        _list_and_call(
            "mcp_servers.assessment.server",
            "verify_stem_item",
            {"item_json": sample_item},
        )
    )
    assert "verify_stem_item" in tools3
    assert "grade_interactive_response" in tools3
    assert json.loads(out3)["status"] == "COMPUTATION_PASS"

    # 4. MCP-4: editable_courseware
    png_out = str(tmp_path / "mcp4_parabola.png")
    tools4, out4 = asyncio.run(
        _list_and_call(
            "mcp_servers.pptx.server",
            "generate_subject_visuals",
            {"a": 1.0, "b": -4.0, "c": 3.0, "output_path": png_out},
        )
    )
    assert "generate_subject_visuals" in tools4
    assert "compile_editable_pptx" in tools4
    assert "audit_pptx_layout_tool" in tools4
    assert Path(json.loads(out4)["parabola_png_path"]).exists()
