"""Release must reflect the exact teaching content and slide approvals in Studio."""

from io import BytesIO

import pytest
from pptx import Presentation

from courseware.release import ReleaseBlocked, prepare_review, release_courseware
from schemas.lesson import LessonBundle
from studio import reviews, service


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.setattr(reviews, "REVIEW_STORE", tmp_path / "review.sqlite3")
    current = service.open_lesson(service.ARTIFACTS)
    data = service.review_data(current)
    event = dict(scope=data["scope"], version=current["version"], reviewer="Teacher A", decision="approved")
    return current, event


def test_studio_releases_only_full_review_and_uses_the_reviewed_slides(workspace):
    current, event = workspace
    with pytest.raises(service.StudioError, match="Complete"):
        service.teaching_download(current, event)
    package = current["_review"]
    assert "activity:0" in package.content and "visual" in package.content
    for target in package.content:
        service.review_content(current, dict(event, target=target))
    with pytest.raises(service.StudioError, match="Complete"):
        service.teaching_download(current, event)
    for target in package.slides:
        service.review_content(current, dict(event, target=target))
    reopened = service.open_lesson(service.ARTIFACTS)
    assert service.review_data(reopened)["ready"]
    reviewed = Presentation(BytesIO(package.preview))
    ready = Presentation(BytesIO(service.teaching_download(current, event)))
    for before, after in zip(reviewed.slides, ready.slides, strict=True):
        assert before.notes_slide.notes_text_frame.text == after.notes_slide.notes_text_frame.text
        for old, new in zip(before.shapes, after.shapes, strict=True):
            if old.name == "VeriLesson release status":
                assert new.text == old.text.replace("REVIEW PREVIEW", "READY")
            elif old.has_text_frame:
                assert new.text == old.text
            else:
                assert new.image.blob == old.image.blob
    service.review_content(current, dict(event, target=package.slides[-1], decision="changes", note="Check source"))
    assert not service.review_data(current)["ready"]
    with pytest.raises(service.StudioError, match="Complete"):
        service.teaching_download(current, event)


@pytest.mark.parametrize("change", [
    {"version": "stale"}, {"scope": "forged"}, {"target": "slide:99"}, {"reviewer": " "},
    {"decision": "changes"}, {"decision": "skip"},
])
def test_studio_rejects_stale_or_invalid_decisions(workspace, change):
    current, event = workspace
    with pytest.raises(service.StudioError):
        service.review_content(current, {**event, "target": "lesson", **change})
    assert not service.review_data(current)["decisions"]


def test_edited_reasoning_invalidates_slide_review(workspace):
    current, event = workspace
    lesson = LessonBundle.model_validate(current["lesson"])
    image = current["files"]["example_parabola.png"]
    package = current["_review"]
    lesson.worked_examples[0].step_by_step_solution = "Two plus two is five."
    assert prepare_review(lesson, image).scope != event["scope"]
    with pytest.raises(ReleaseBlocked, match="changed"):
        release_courseware(lesson, image, event["scope"], {*package.content, *package.slides})


def test_technical_blockers_cannot_be_approved(tmp_path, monkeypatch):
    monkeypatch.setattr(reviews, "REVIEW_STORE", tmp_path / "review.sqlite3")
    current = service.open_lesson(service.ARTIFACTS / "repair_demo")
    data = service.review_data(current)
    assert "Injected test case. Demo only." in data["blockers"]
    with pytest.raises(service.StudioError, match="warnings"):
        service.review_content(current, dict(scope=data["scope"], version=current["version"],
                                            reviewer="Teacher", target="lesson", decision="approved"))
    package = current["_review"]
    with pytest.raises(ReleaseBlocked, match="warnings"):
        release_courseware(LessonBundle.model_validate(current["lesson"]),
                           current["files"]["example_parabola.png"],
                           data["scope"], {*package.content, *package.slides})


def test_draft_deck_never_registered_for_direct_download(workspace):
    from app import download_links

    current, _ = workspace
    assert download_links({"example_slides.pptx": current["files"]["example_slides.pptx"]}) == {}


def test_judge_demo_uses_offline_generation_and_never_shares_approvals(workspace, monkeypatch):
    lesson, event = workspace

    def generate_mock(form):
        assert form == {"mode": "MOCK", "topic": "quadratics"}
        return service.open_lesson(service.ARTIFACTS)

    monkeypatch.setattr(service, "generate", generate_mock)
    with pytest.raises(service.StudioError, match="Mathematics or Physics"):
        service.generate_judge_lesson("trigonometry")
    demo = service.generate_judge_lesson("quadratics")
    other_demo = service.generate_judge_lesson("quadratics")
    demo_review = service.review_data(demo)
    approval = dict(event, scope=demo_review["scope"], version=demo["version"], reviewer="")
    assert demo_review["scope"] != service.review_data(other_demo)["scope"]
    with pytest.raises(service.StudioError, match="Complete"):
        service.teaching_download(demo, approval)

    for target in (*demo["_review"].content, *demo["_review"].slides):
        service.review_content(demo, dict(approval, target=target))
    assert {record["reviewer"] for record in service.review_data(demo)["decisions"].values()} == {"Demo reviewer"}
    assert not service.review_data(lesson)["decisions"]
    assert not service.review_data(other_demo)["decisions"]
    deck = Presentation(BytesIO(service.teaching_download(demo, approval)))
    for slide in deck.slides:
        marker, = (shape for shape in slide.shapes if shape.name == "VeriLesson release status")
        assert marker.text.endswith("DEMO COPY    /    READY")

    service.review_content(demo, dict(approval, target="slide:1", decision="changes"))
    with pytest.raises(service.StudioError, match="Complete"):
        service.teaching_download(demo, approval)
