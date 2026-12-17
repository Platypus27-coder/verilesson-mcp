"""Offline observations for the G0 review. Run from the project root with python -m docs.review_g0.

This diagnostic calls individual MCP tools with MOCK and REPLAY. No API key is required.
"""

import asyncio
import json
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from schemas.assessment import ItemSpec
from verifier.answer_checks import verify_stem_item

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / "tests/fixtures/mock_lesson_fixture.json").read_text("utf-8"))


def math_examples():
    base = FIXTURE["tiered_exercises"][0]
    for kind, abc, answer, options in [
        ("nature_of_roots", (1, -5, 6), "Two distinct non-real roots", None),
        ("nature_of_roots", (1, 0, 1), "Two nonreal roots", None),
        ("nature_of_roots", (1, 0, 1), "Two complex roots", None),
        ("solve_roots", (1, 0, -2), "-sqrt(2), sqrt(2)", None),
        ("discriminant_value", (0, 2, 1), "4", None),
        ("form_equation_from_roots", None, "x^2-5x+6=0", None),
        ("form_equation_from_roots", None, "2x^2-10x+12=0",
         ["2x^2-10x+12=0", "2(x-2)(x-3)=0"]),
    ]:
        params = dict(zip("abc", abc)) if abc else {"r1": 2, "r2": 3, "leading_coeff": 2}
        item = ItemSpec.model_validate(dict(
            base, item_type="quadratic_" + kind, parameters=params, options=options,
            question_text=f"{kind} for {params}", proposed_answer=answer, step_by_step_solution=""
        ))
        proof = verify_stem_item(item)
        print(kind, params, answer, "=>", proof.status.value, proof.failure_reasons)


@asynccontextmanager
async def server(name):
    params = StdioServerParameters(command=sys.executable, cwd=str(ROOT),
                                   args=["-B", "-m", f"mcp_servers.{name}.server"])
    async with stdio_client(params) as streams, ClientSession(*streams) as session:
        await session.initialize()
        tools = {tool.name for tool in (await session.list_tools()).tools}
        called = set()

        async def call(tool, **args):
            result = await session.call_tool(tool, arguments=args, read_timeout_seconds=20)
            if result.is_error:
                raise ValueError(result.content[0].text[:150])
            called.add(tool)
            return json.loads(result.content[0].text)

        yield call
        print(name, "tools called successfully", len(called), "/", len(tools), sorted(tools - called))


async def inspect_tools(tmp):
    async with server("planner") as call:
        bp = (await call("generate_lesson_blueprint", teacher_brief_json="{}", mode="MOCK"))["blueprint"]
        ids = sorted({e for obj in bp["objectives"] for e in obj["evidence_ids"]})
        print("audit", await call("audit_pedagogical_coverage", blueprint_json=json.dumps(bp),
                                  required_evidence_ids=ids))
        for task in ["lesson_blueprint", "assessment_items"]:
            try:
                from providers.router import FreeLLMRouter, ReplayUnavailable
                FreeLLMRouter(ROOT, mode_override="REPLAY").generate_json(task, "", "")
                print("replay", task, "record found")
            except ReplayUnavailable as exc:
                print("replay missing", exc)
    async with server("assessment") as call:
        exercises = (await call("generate_tiered_exercises", mode="MOCK"))["items"]
        diagnostics = (await call("generate_three_stage_diagnostics", mode="MOCK"))["items"]
        worked = (await call("generate_assessment_items", mode="MOCK",
                             blueprint_json=json.dumps(bp)))["worked_examples"]
        items = worked + exercises + diagnostics
        for item in items:
            item["verification"] = await call("verify_stem_item", item_json=json.dumps(item))
        print("solver", [x["verification"]["status"] for x in items])
        changed = dict(diagnostics[1], proposed_answer="-7")
        print("recomputed", (await call("verify_stem_item", item_json=json.dumps(changed)))["status"])
        for item, answer in [(changed, "-7"), (dict(exercises[0], options=None), "x = 3, 2")]:
            print("grade", answer, await call("grade_interactive_response",
                                              item_json=json.dumps(item), student_response=answer))
        mismatch = dict(exercises[0], question_text="Solve x^2 - 1 = 0.", step_by_step_solution="x = 99")
        print("different wording", await call("verify_stem_item", item_json=json.dumps(mismatch)))
    async with server("curriculum") as call:
        for query in ["1.5", "LO 1.5", "discriminant", "photosynthesis"]:
            try:
                print(query, [r["official_label"] for r in await call("search_curriculum_nodes", query=query)])
            except ValueError as exc:
                print(query, exc)
        refs = (await call("validate_curriculum_references", reference_ids=ids))["valid_records"]
        print("alignment", {r["semantic_alignment"] for r in refs})
        for group in [bp["objectives"], [changed]]:
            result = await call("build_curriculum_mapping", items_json=json.dumps(group))
            print("mapping", [(r["item_id"], r["computation_status"], r["release_status"])
                              for r in result["rows"]])
            assert all(r["release_status"] != "READY" for r in result["rows"])
        mapping = await call("build_curriculum_mapping", items_json=json.dumps(bp["objectives"] + items))
        print("row states", [x["release_status"] for x in mapping["rows"]])
    bundle = dict(brief={}, release_status="DRAFT_WITH_WARNINGS", blueprint=bp,
                  worked_examples=worked, tiered_exercises=exercises, diagnostics=diagnostics,
                  mapping_table=mapping["rows"], evidence_records=refs)
    async with server("pptx") as call:
        image = tmp / "graph.png"
        await call("generate_subject_visuals", output_path=str(image))
        path = tmp / "graph.pptx"
        await call("compile_editable_pptx", bundle_json=json.dumps(bundle),
                   parabola_png_path=str(image), output_path=str(path))
        with ZipFile(path) as deck:
            print(image.name, "media", [n for n in deck.namelist() if n.startswith("ppt/media/")])
        print("audit", await call("audit_pptx_layout_tool", pptx_path=str(path)))

        rejected = await call("compile_editable_pptx", bundle_json=json.dumps(bundle),
                              parabola_png_path=str(tmp / "missing.png"), output_path=str(tmp / "missing.pptx"))
        assert rejected["status"] == "MISSING_GRAPH" and not (tmp / "missing.pptx").exists()
        print("Missing graph rejected")


if __name__ == "__main__":
    math_examples()
    with TemporaryDirectory(prefix="verilesson-review-") as directory:
        asyncio.run(asyncio.wait_for(inspect_tools(Path(directory)), timeout=90))
