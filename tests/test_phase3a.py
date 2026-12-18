"""Regression cases found during the teacher studio pilot."""
from hashlib import sha256
from io import BytesIO
import json

import pytest
from pptx import Presentation
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.oxml.ns import qn

from courseware.builder import render_parabola_png
from curriculum import gate
from orchestrator.workflow import bind_activities, clear_unused_labels
from schemas.lesson import LessonBundle
from studio.service import ARTIFACTS, FILES, ROOT, StudioError, grade, open_lesson
from verifier.answer_checks import grade_response, verify_stem_item


@pytest.fixture
def lesson():
    raw = json.loads((ROOT / "tests/fixtures/mock_lesson_fixture.json").read_text("utf-8"))
    return LessonBundle(brief={}, **raw)


def test_exact_response_not_rounded_or_truncated(lesson):
    mid = lesson.diagnostics[1]
    assert grade_response(mid, "25.00000000000000000000")["is_correct"]
    assert grade_response(mid, "25.00000000000000000001")["is_correct"] is False
    assert not grade_response(mid, "25 #ignore")["graded"]
    assert grade_response(lesson.diagnostics[0], "x = −3, 2")["is_correct"]
    assert grade_response(lesson.diagnostics[2], "k = ±6")["is_correct"]
    assert not grade_response(lesson.diagnostics[2], "k = ±6+1")["graded"]


@pytest.mark.parametrize("method", ["by factorisation", "by factorization", "using the quadratic formula"])
def test_methods_do_not_invalidate_equation(lesson, method):
    basic = lesson.tiered_exercises[0]
    basic.question_text = f"Solve x² − 5x + 6 = 0 {method}."
    assert verify_stem_item(basic).status == "COMPUTATION_PASS"


@pytest.mark.parametrize("index,question", [
    (1, "Solve 2x² − 3x − 2 = 0."),
    (1, "Compute the discriminant of 2x² − 3x − 2 = 0,5."),
    (2, "Find k so that x² + kx + 9 = 0 has two distinct real roots."),
])
def test_wrong_task_or_equation(lesson, index, question):
    item = lesson.diagnostics[index]
    item.question_text = question
    assert verify_stem_item(item).status == "COMPUTATION_FAIL"


def test_monic_and_displayed_roots(lesson):
    item = lesson.worked_examples[0]
    item.item_type = "quadratic_form_equation_from_roots"
    item.parameters = dict(r1=2, r2=3)
    item.question_text = "Form a monic quadratic equation whose roots are 2 and 3."
    item.proposed_answer = "x^2-5x+6=0"
    assert grade_response(item, "(x-3)(x-2)=0")["is_correct"]
    assert not grade_response(item, "2x^2-10x+12=0")["is_correct"]
    item.question_text = item.question_text.replace("2 and 3", "2 and 4")
    assert verify_stem_item(item).status == "COMPUTATION_FAIL"


def test_only_remove_irrelevant_labels(lesson):
    example = lesson.worked_examples[0]
    example.tier = "Advanced"
    assert clear_unused_labels(example) == {"tier": "Advanced"}
    assert example.tier is None
    assert not clear_unused_labels(lesson.diagnostics[0])
    assert lesson.diagnostics[0].diagnostic_stage == "Pre-test"
    assert not clear_unused_labels(lesson.tiered_exercises[0])
    assert lesson.tiered_exercises[0].tier == "Basic"


def test_foundation_guidance_does_not_require_extra_worksheet(lesson):
    plan = lesson.blueprint.model_dump()
    guided = plan["activities"][2]
    guided.update(teacher_actions="Provide a worksheet.")
    plan["activities"].insert(3, dict(guided, phase="Mid-check"))
    history = bind_activities(plan, {"diagnostics": [], "tiered_exercises": []}, "Foundation")
    assert history[0]["original"] == guided
    updated = plan["activities"][2]
    assert updated["duration_mins"] == guided["duration_mins"]
    assert "Δ = 16" in updated["teacher_actions"]
    assert "√16" in updated["student_actions"]


def test_order_time_and_combined_midcheck(lesson):
    bp = lesson.blueprint
    assert gate.audit_blueprint(bp, [], lesson.brief)["passed"]
    bp.activities[2].title = bp.activities[2].teacher_actions = "Group work"
    assert "Missing mid-check activity." in gate.audit_blueprint(bp, [])["issues"]
    bp.activities.reverse()
    lesson.brief.duration_mins = 50
    assert len(gate.audit_blueprint(bp, [], lesson.brief)["issues"]) == 3


def test_approval_does_not_override_pedagogical_issues(lesson, monkeypatch):
    first = lesson.diagnostics[0]
    first.objective_ids = ["OBJ-2"]
    first.parameters = lesson.tiered_exercises[0].parameters
    first.question_text = lesson.tiered_exercises[0].question_text
    first.proposed_answer = "2, 3"
    first.options = None
    first.tier = "Basic"
    checked = gate.evaluate_bundle(lesson, "visual")
    monkeypatch.setattr(gate, "_reviews", lambda: {checked.review_digest, *(r.review_digest for r in checked.mapping_table)})
    result = gate.evaluate_bundle(checked, "visual")
    assert result.release_status == "DRAFT_WITH_WARNINGS"
    for problem in ["Diagnostics must cover", "evidence does not match", "repeats the equation", "misplaced tier"]:
        assert any(problem in w for w in result.warnings)


@pytest.mark.parametrize("change", ["deck", "missing hashes", "forged approval", "missing warnings"])
def test_unverified_exports_rejected(tmp_path, change):
    for name in FILES:
        (tmp_path / name).write_bytes((ARTIFACTS / name).read_bytes())
    report_path = tmp_path / "run.json"
    report = json.loads(report_path.read_bytes())
    if change == "deck":
        (tmp_path / "example_slides.pptx").write_bytes(b"other content")
    elif change == "missing hashes":
        del report["file_hashes"]
    elif change == "missing warnings":
        report["warnings"] = []
    else:
        path = tmp_path / "example_lesson.json"
        data = json.loads(path.read_bytes())
        data["release_status"] = report["release"] = "READY"
        path.write_bytes(json.dumps(data).encode())
        report["file_hashes"][path.name] = sha256(path.read_bytes()).hexdigest()
    report_path.write_bytes(json.dumps(report).encode())
    with pytest.raises(StudioError):
        open_lesson(tmp_path)


def test_studio_grade_requires_current_question():
    current = open_lesson(ARTIFACTS)
    q = current["lesson"]["diagnostics"][1]
    event = dict(version=current["version"], id=q["item_id"], digest=q["verification"]["item_digest"], answer="25")
    assert grade(current, event)["is_correct"]
    for change in [dict(digest="old"), dict(version="old"), dict(answer="25" + " " * 350 + "+1")]:
        with pytest.raises(StudioError):
            grade(current, {**event, **change})


def test_recording_profiles_and_download_names(monkeypatch, tmp_path):
    import app
    from schemas.lesson import TeacherBrief

    rows = ["legacy", "recent", "broken"]
    monkeypatch.setattr(app, "RECORDINGS", tmp_path)
    monkeypatch.setattr(app, "recordings", lambda: rows)
    for key in rows:
        (tmp_path / key).mkdir()
    brief = TeacherBrief(class_level="Extended", duration_mins=60)
    (tmp_path / "recent/teacher_brief.json").write_text(brief.model_dump_json(), encoding="utf-8")
    (tmp_path / "broken/teacher_brief.json").write_text("{", encoding="utf-8")
    assert app.recording_choices() == [dict(id="legacy", label="legacy"),
                                       dict(id="recent", label="Quadratic equations · Extended · 60 min · recent")]
    assert app.MEDIA_TYPES[".csv"] == "text/csv"


def test_teacher_can_replace_graph_and_reopen(tmp_path):
    deck = Presentation(str(ARTIFACTS / "example_slides.pptx"))
    def graph(prs):
        return next((slide, shape) for slide in prs.slides for shape in slide.shapes
                    if shape.is_placeholder and shape.placeholder_format.type == PP_PLACEHOLDER.PICTURE)
    slide, pic = graph(deck)
    other = render_parabola_png(tmp_path / "replacement.png", a=1, b=2, c=1)
    assert other.read_bytes() != pic.image.blob
    _, rel_id = slide.part.get_or_add_image_part(str(other))
    pic._pic.blipFill.blip.set(qn("r:embed"), rel_id)
    saved = BytesIO()
    deck.save(saved)
    assert graph(Presentation(saved))[1].image.blob == other.read_bytes()
