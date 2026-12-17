"""Real stdio flow, including outputs, contracts and curriculum sources."""
import asyncio
import csv
import json
from pathlib import Path
import re

from orchestrator.workflow import run
from schemas.lesson import TeacherBrief
from schemas.assessment import GeneratedItem
from schemas.evidence import EvidenceRecord
from verifier.answer_checks import verify_stem_item
from schemas.assessment import ItemSpec


def test_full_lesson(tmp_path):
    report = asyncio.run(asyncio.wait_for(run(TeacherBrief(), tmp_path), 90))
    assert report["mode"] == "MOCK"
    assert report["release"] == "DRAFT_WITH_WARNINGS"
    assert {entry["server"] for entry in report["trace"]} == {"planner", "curriculum", "pptx", "assessment"}
    assert report["layout"]["passed"] and report["layout"]["slide_count"] >= 10
    lesson = json.loads((tmp_path / "example_lesson.json").read_text("utf-8"))
    assert (tmp_path / lesson["pptx_path"]).is_file()
    with (tmp_path / "example_mapping.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({row["item_id"] for row in rows}) == 10
    assert sum(r["computation_status"] == "COMPUTATION_PASS" for r in rows) == 7
    assert sum(r["computation_status"] == "NOT_APPLICABLE" for r in rows) == 3
    assert all(r["alignment_status"] == "ALIGNMENT_PENDING" and r["release_status"] != "READY"
               and r["source_urls"].startswith("https://www.edb.gov.hk/") for r in rows)


def test_plan_examples_match_runtime():
    path = Path(__file__).resolve().parents[1] / "plan_v3_zero_budget.md"
    evidence, item = re.findall(r"```json\s+(.*?)\s+```", path.read_text("utf-8"), re.S)
    record = EvidenceRecord.model_validate_json(evidence)
    generated = GeneratedItem.model_validate_json(item)
    assert record.evidence_id in generated.evidence_ids
    assert verify_stem_item(ItemSpec.model_validate(generated.model_dump())).status == "COMPUTATION_PASS"
