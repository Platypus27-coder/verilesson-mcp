"""Prepare the exact slide content for review and issue a classroom copy."""

from collections.abc import Collection
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile

from pptx import Presentation

from courseware.builder import _render
from courseware.layout_audit import audit_pptx_layout
from curriculum.gate import CONTENT_REVIEW_PENDING, LESSON_REVIEW_PENDING, evaluate_bundle
from schemas.lesson import LessonBundle
from verifier.answer_checks import digest


class ReleaseBlocked(ValueError):
    """The teaching copy requires fresh checks and a complete teacher review."""


@dataclass(frozen=True)
class CoursewareReview:
    scope: str
    content: dict[str, str]
    slides: tuple[str, ...]
    blockers: tuple[str, ...]
    preview: bytes

    def complete(self, approvals: Collection[str]) -> bool:
        return not self.blockers and all(key in approvals for key in (*self.content, *self.slides))


def prepare_review(lesson: LessonBundle, image: bytes, *, demo=False) -> CoursewareReview:
    """Derive the exact review version from verified lesson content and generated slides."""
    checked = evaluate_bundle(lesson, sha256(image).hexdigest())
    blockers = [issue for issue in checked.warnings if issue not in (CONTENT_REVIEW_PENDING, LESSON_REVIEW_PENDING)]
    content = {
        "lesson": checked.review_digest,
        **{f"activity:{index}": digest(activity.model_dump(mode="json"))
           for index, activity in enumerate(checked.blueprint.activities)},
        "visual": sha256(image).hexdigest(),
        **{f"item:{row.item_id}": row.review_digest for row in checked.mapping_table},
    }
    checked.warnings = blockers
    preview = BytesIO()
    _render(checked, BytesIO(image), preview, preview=True, demo=demo)
    layout = audit_pptx_layout(preview)
    if not layout["passed"]:
        blockers = [*blockers, "Slide layout check failed.", *layout["issues"]]
    with ZipFile(preview) as archive:
        # ZIP container timestamps vary between saves. All slide, notes, theme and media bytes are bound.
        parts = {name: sha256(archive.read(name)).hexdigest() for name in sorted(archive.namelist())}
    scope = digest([content, parts])
    slides = tuple(f"slide:{number}" for number in range(1, layout["slide_count"] + 1))
    return CoursewareReview(scope, content, slides, tuple(blockers), preview.getvalue())


def release_courseware(lesson: LessonBundle, image: bytes, scope: str,
                       approvals: Collection[str], *, demo=False) -> bytes:
    """Rebuild the reviewed version and promote only its status labels."""
    review = prepare_review(lesson, image, demo=demo)
    if review.scope != scope:
        raise ReleaseBlocked("This lesson or its slides changed. Review the current version before downloading.")
    if not review.complete(approvals):
        raise ReleaseBlocked("Complete the content and slide reviews and resolve any verification warnings.")
    checked = evaluate_bundle(lesson, sha256(image).hexdigest(),
                              {value for key, value in review.content.items() if key in approvals})
    if checked.warnings:
        raise ReleaseBlocked("The current lesson did not pass the final release check.")
    deck = Presentation(BytesIO(review.preview))
    for slide in deck.slides:
        marker, = (shape for shape in slide.shapes if shape.name == "VeriLesson release status")
        run, = marker.text_frame.paragraphs[0].runs
        label, separator, status = run.text.rpartition("    /    ")
        if not separator or status != "REVIEW PREVIEW":
            raise ReleaseBlocked("The slide release label could not be verified.")
        run.text = f"{label}{separator}READY"
    output = BytesIO()
    deck.save(output)
    if not audit_pptx_layout(output)["passed"]:
        raise ReleaseBlocked("The teaching copy failed the slide layout check.")
    return output.getvalue()
