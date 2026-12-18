"""Local teacher review records and a browser preview of the reviewed PPTX."""

from contextlib import closing, contextmanager
from io import BytesIO
from pathlib import Path
import sqlite3

from pptx import Presentation

from courseware.release import CoursewareReview

REVIEW_STORE = Path(__file__).resolve().parents[1] / "logs" / "studio-reviews.sqlite3"


@contextmanager
def review_store(*, write=False):
    REVIEW_STORE.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(REVIEW_STORE)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS reviews (
            scope TEXT NOT NULL, target TEXT NOT NULL,
            reviewer TEXT NOT NULL, decision TEXT NOT NULL CHECK(decision IN ('approved', 'changes')),
            note TEXT NOT NULL, reviewed_at TEXT NOT NULL,
            PRIMARY KEY (scope, target)
        )""")
        if write:
            db.execute("BEGIN IMMEDIATE")
        yield db


def decisions(db, scope: str):
    return {
        target: dict(reviewer=reviewer, decision=decision, note=note, reviewed_at=reviewed_at)
        for target, reviewer, decision, note, reviewed_at in db.execute(
            "SELECT target, reviewer, decision, note, reviewed_at FROM reviews WHERE scope = ?", (scope,)
        )
    }


def approvals(records):
    return {target for target, row in records.items() if row["decision"] == "approved"}


def save_decision(db, scope, target, reviewer, decision, note):
    db.execute("""INSERT INTO reviews VALUES (?, ?, ?, ?, ?, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
        ON CONFLICT(scope, target) DO UPDATE SET reviewer = excluded.reviewer, decision = excluded.decision,
        note = excluded.note, reviewed_at = excluded.reviewed_at""", (scope, target, reviewer, decision, note))


def slide_previews(review: CoursewareReview):
    deck = Presentation(BytesIO(review.preview))
    slides = []
    for key, slide in zip(review.slides, deck.slides, strict=True):
        shapes = []
        for shape in slide.shapes:
            box = dict(left=100 * shape.left / deck.slide_width, top=100 * shape.top / deck.slide_height,
                       width=100 * shape.width / deck.slide_width, height=100 * shape.height / deck.slide_height)
            if shape.has_text_frame:
                run = shape.text_frame.paragraphs[0].runs[0]
                font = run.font
                box.update(text=shape.text_frame.text, size=100 * font.size / deck.slide_width,
                           color=str(font.color.rgb), bold=bool(font.bold))
            else:
                box["image"] = True
            shapes.append(box)
        slides.append(dict(id=key, heading=shapes[1]["text"], shapes=shapes,
                           background=str(slide.background.fill.fore_color.rgb),
                           notes=slide.notes_slide.notes_text_frame.text))
    return slides
