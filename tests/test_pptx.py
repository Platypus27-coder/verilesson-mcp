"""Tests for editable PPTX generation, text/image edit roundtrip, and layout audit."""

from __future__ import annotations

import json
import pytest
from pptx.enum.shapes import PP_PLACEHOLDER
from pathlib import Path

from pptx import Presentation

from courseware.builder import build_editable_lesson_pptx, render_parabola_png
from courseware.layout_audit import audit_pptx_layout
from curriculum.store import CurriculumEvidenceStore
from schemas.assessment import ItemSpec
from schemas.evidence import CurriculumMappingRow, VerificationGateStatus
from schemas.lesson import LessonBlueprint, LessonBundle, TeacherBrief
from verifier.answer_checks import verify_stem_item


def test_editable_pptx_roundtrip_and_layout_audit(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parent.parent
    fixture = json.loads((root / "tests" / "fixtures" / "mock_lesson_fixture.json").read_text(encoding="utf-8"))
    store = CurriculumEvidenceStore(root / "curriculum" / "edb_202611" / "metadata.jsonl")

    worked = [ItemSpec.model_validate(x) for x in fixture["worked_examples"]]
    tiered = [ItemSpec.model_validate(x) for x in fixture["tiered_exercises"]]
    diags = [ItemSpec.model_validate(x) for x in fixture["diagnostics"]]
    for item in worked + tiered + diags:
        item.verification = verify_stem_item(item)

    mapping = []
    for item in worked + tiered + diags:
        recs = [store.records[eid] for eid in item.evidence_ids]
        mapping.append(
            CurriculumMappingRow(
                item_id=item.item_id,
                item_kind=item.item_kind,
                item_label=item.question_text[:60],
                evidence_ids=item.evidence_ids,
                official_labels=[r.official_label for r in recs],
                source_urls=[r.source_url for r in recs],
                printed_pages=[r.printed_page for r in recs],
                provenance_status=VerificationGateStatus.PROVENANCE_VALID,
                computation_status=item.verification.status,
                release_status=VerificationGateStatus.READY,
            )
        )

    bundle = LessonBundle(
        brief=TeacherBrief(),
        release_status=VerificationGateStatus.READY,
        evidence_records=list(store.records.values()),
        blueprint=LessonBlueprint.model_validate(fixture["blueprint"]),
        worked_examples=worked,
        tiered_exercises=tiered,
        diagnostics=diags,
        mapping_table=mapping,
    )
    store.close()

    png_path = render_parabola_png(tmp_path / "parabola.png", a=1, b=-5, c=6)
    pptx_path = build_editable_lesson_pptx(bundle, tmp_path / "lesson.pptx", png_path)

    audit = audit_pptx_layout(pptx_path)
    assert audit["passed"] is True, audit

    # Verify native editability: reopen, edit a text box, save, and reopen again.
    prs = Presentation(str(pptx_path))
    index = next(i for i, slide in enumerate(prs.slides) if any(
        s.has_text_frame and "3-Tier Exercises" in s.text for s in slide.shapes))
    slide_with_box = prs.slides[index]
    edited = False
    for shape in slide_with_box.shapes:
        if shape.has_text_frame and "3-Tier Exercises" in shape.text_frame.text:
            shape.text_frame.paragraphs[0].text = "Teacher Edited Heading"
            edited = True
            break
    assert edited is True
    edited_path = tmp_path / "lesson_edited.pptx"
    prs.save(str(edited_path))

    reopened = Presentation(str(edited_path))
    assert any(
        shape.has_text_frame and "Teacher Edited Heading" in shape.text_frame.text
        for shape in reopened.slides[index].shapes
    )

    text = ["\n".join(s.text for s in slide.shapes if s.has_text_frame) for slide in prs.slides]
    assert "DRAFT_WITH_WARNINGS" in text[0] and all("READY" not in s for s in text)
    assert any(worked[0].step_by_step_solution in s for s in text)
    assert all("Ans:" not in s and "Answer key" not in s for s in text)
    assert any("Answer key" in slide.notes_slide.notes_text_frame.text for slide in prs.slides)
    appendix = "\n".join(s for s in text if "Curriculum mapping" in s)
    for obj in bundle.blueprint.objectives:
        assert obj.objective_id in appendix
    assert any(run.hyperlink.address and "#page=" in run.hyperlink.address
               for slide in prs.slides for s in slide.shapes if s.has_text_frame
               for para in s.text_frame.paragraphs for run in para.runs)
    picture = next(s for slide in prs.slides for s in slide.shapes
                   if s.is_placeholder and s.placeholder_format.type == PP_PLACEHOLDER.PICTURE)
    assert picture.image.blob == png_path.read_bytes()
    assert picture.crop_left == picture.crop_right == picture.crop_top == picture.crop_bottom == 0
    picture.crop_right = .03
    cropped = tmp_path / "cropped.pptx"
    prs.save(cropped)
    assert not audit_pptx_layout(cropped)["passed"]
    with pytest.raises(FileNotFoundError):
        build_editable_lesson_pptx(bundle, tmp_path / "missing.pptx", tmp_path / "missing.png")
    assert not (tmp_path / "missing.pptx").exists()


def test_reject_degenerate_graph_and_empty_placeholder(tmp_path):
    with pytest.raises(ValueError):
        render_parabola_png(tmp_path / "bad.png", 0, 2, 1)
    prs = Presentation()
    prs.slides.add_slide(prs.slide_layouts[8])
    path = tmp_path / "blank.pptx"
    prs.save(path)
    result = audit_pptx_layout(path)
    assert result["picture_shapes"] == 0 and not result["passed"]
