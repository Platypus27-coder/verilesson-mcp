"""Generate subject visuals (Matplotlib parabola) and editable PPTX courseware."""

from __future__ import annotations

from pathlib import Path
from hashlib import sha256
from typing import BinaryIO
from tempfile import TemporaryDirectory
from math import isfinite

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.util import Inches, Pt

from pptx.enum.text import MSO_AUTO_SIZE, MSO_ANCHOR
from curriculum.gate import evaluate_bundle
from courseware.layout_audit import audit_pptx_layout
from schemas.lesson import LessonBundle
from schemas.evidence import VerificationGateStatus as Status
from topics.registry import DEFAULT_ID, TOPICS, topic_for_brief
from topics.visuals import VISUALS


def render_parabola_png(
    output_path: Path,
    a: float = 1.0,
    b: float = -4.0,
    c: float = 3.0,
    title: str | None = None,
) -> Path:
    """Render a clean parabola y = ax^2 + bx + c with vertex and real x-intercepts."""
    if a == 0 or not all(isfinite(v) for v in (a, b, c)):
        raise ValueError("A parabola requires finite coefficients and nonzero a.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    h = -b / (2.0 * a)
    k = a * h * h + b * h + c
    disc = b * b - 4.0 * a * c

    span = max(2, 1.65 * np.sqrt(abs(disc)) / (2 * abs(a)))
    xs = np.linspace(h - span, h + span, 400)
    ys = a * xs**2 + b * xs + c

    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=180)
    ax.axhline(0, color="#64748b", linewidth=1.0)
    ax.axvline(0, color="#64748b", linewidth=1.0)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.plot(xs, ys, color="#1d4ed8", linewidth=2.4, label=f"y = {a:g}x² {b:+g}x {c:+g}")
    ax.scatter([h], [k], color="#dc2626", zorder=5, label=f"Vertex ({h:g}, {k:g})")

    if disc > 0:
        r1 = (-b - np.sqrt(disc)) / (2.0 * a)
        r2 = (-b + np.sqrt(disc)) / (2.0 * a)
        ax.scatter([r1, r2], [0.0, 0.0], color="#059669", zorder=6, label=f"x-intercepts ({r1:g}, {r2:g})")
    elif disc == 0:
        ax.scatter([h], [0.0], color="#059669", zorder=6, label=f"Repeated root ({h:g}, 0)")

    ax.set_title(title or f"Discriminant Δ = {disc:g}", fontsize=11, fontweight="bold")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.legend(loc="best", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
    return output_path


INK, PAPER, TEAL, MUTED = "112D41", "F7FAF9", "007968", "435D6D"


def render_topic_png(output_path: Path, topic_id: str) -> Path:
    topic = TOPICS[topic_id]
    title, x_label, y_label, style, series = VISUALS[topic.visual]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=180)
    try:
        for index, (label, points) in enumerate(series.items()):
            x, y = zip(*points)
            if style == "bars":
                group_width = .8 / len(series)
                offset = (index - (len(series)-1)/2) * group_width
                ax.bar(np.arange(len(x)) + offset, y, width=group_width * .92, label=label)
                ax.set_xticks(np.arange(len(x)), x)
            elif style == "points":
                ax.scatter(x, y, label=label)
            else:
                ax.plot(x, y, linewidth=2.2, label=label)
        if style == "equal":
            ax.set_aspect("equal")
        ax.grid(alpha=.24)
        ax.set(title=title, xlabel=x_label, ylabel=y_label)
        ax.legend()
        fig.tight_layout()
        fig.savefig(output_path)
    finally:
        plt.close(fig)
    return output_path


def _text(slide, text, x, y, w, h, size=19, color=INK, bold=False, url=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    run = tf.paragraphs[0].add_run()
    run.text = text
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    if url:
        run.hyperlink.address = url
    return box


def _render(bundle: LessonBundle, image: Path | BinaryIO, path: Path | BinaryIO, *, preview=False, demo=False):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13+1/3), Inches(7.5)
    bp = bundle.blueprint
    topic = topic_for_brief(bundle.brief)
    def reference(label):
        return topic.objective_prefix + label
    rows = {row.item_id: row for row in bundle.mapping_table}
    events = {event.item_id: event for event in bundle.recovery}

    def page(section, heading, *, graph=False, cover=False):
        slide = prs.slides.add_slide(prs.slide_layouts[8 if graph else 6])
        if graph:
            # Retain the native PICTURE placeholder, replacing the template's 4:3 text layout.
            for ph in list(slide.placeholders):
                if ph.placeholder_format.type != PP_PLACEHOLDER.PICTURE:
                    ph.element.getparent().remove(ph.element)
        background = slide.background.fill
        background.solid()
        background.fore_color.rgb = RGBColor.from_string(INK if cover else PAPER)
        accent = "76E4CB" if cover else TEAL
        _text(slide, section.upper(), .72, .36, 11.9, .36, 13, accent, True)
        _text(slide, heading, .72, 1.35 if cover else .79, 11.9, 2.3 if cover else .88,
              41 if cover else 30, "FFFFFF" if cover else INK, True)
        status = "REVIEW PREVIEW" if preview else bundle.release_status.value
        label = f"{bundle.mode_label}    /    DEMO COPY" if demo else bundle.mode_label
        footer = _text(slide, f"VeriLesson    /    {label}    /    {status}",
                       .72, 6.89, 10.6, .28, 11, accent, True)
        if preview:
            footer.name = "VeriLesson release status"
        _text(slide, f"{len(prs.slides):02d}", 12.03, 6.89, .5, .28, 12, accent, True)
        return slide

    slide = page(f"{topic.source.region}   /   {topic.source.stage} {topic.subject}", bp.lesson_title, cover=True)
    _text(slide, bundle.brief.learning_unit, .72, 3.95, 11.8, .68, 23, "FFFFFF")
    _text(slide, f"{bp.duration_mins} minutes     /     {bundle.brief.class_level}     /     {topic.source.part}",
          .72, 4.84, 11.8, .52, 17, "76E4CB")
    if bundle.warnings:
        warning = ("Injected test case. Demo only." if any(e.injected for e in bundle.recovery)
                   else "Teacher review required. See presenter notes before classroom use.")
        _text(slide, warning,
              .72, 5.75, 11.9, .6, 16, "FFC89D")
    textbook_note = [f"{topic.textbook}: {topic.textbook_url}"] if topic.textbook else []
    slide.notes_slide.notes_text_frame.text = "\n".join(bundle.warnings + textbook_note + [
        f"{a.duration_mins} min • {a.title}\n{a.teacher_actions}\n{a.student_actions}" for a in bp.activities])

    for start in range(0, len(bp.objectives), 3):
        slide = page("Lesson plan", "What will we learn?")
        for i, obj in enumerate(bp.objectives[start:start+3]):
            y = 1.98 + i*1.53
            row = rows[obj.objective_id]
            _text(slide, f"{obj.objective_id}   /   {reference(', '.join(row.official_labels))}",
                  .72, y, 11.8, .33, 13, TEAL, True)
            _text(slide, obj.statement, .72, y+.38, 11.8, 1.06, 19)
        slide.notes_slide.notes_text_frame.text = "\n".join(
            bp.key_concepts + bp.challenging_areas + bp.common_misconceptions + [bp.differentiation_strategy])

    def question(item):
        row = rows[item.item_id]
        worked = item.item_kind == "worked_example"
        stage = item.diagnostic_stage or (f"3-Tier Exercises   /   {item.tier}" if item.tier else "Worked example")
        event = events.get(item.item_id)
        badge = notes = ""
        if event and (event.injected or event.outcome != "UNCHANGED"):
            badge = "    /    " + ("Injected test case" if event.injected else event.outcome.replace("_", " "))
            notes = f"{event.outcome}  {event.template_id or ''}\n" + "\n".join(
                f"{s.action} — {s.status.value} — key {s.answer}  {' '.join(s.reasons)}" for s in event.steps)
        slide = page(f"{item.item_id}    /    {reference(', '.join(row.official_labels))}{badge}", stage)
        if row.computation_status != Status.COMPUTATION_PASS:
            _text(slide, "Question withheld for teacher review.", .72, 2.4, 11.8, 1.2, 24)
            slide.notes_slide.notes_text_frame.text = "\n".join([*item.verification.failure_reasons, notes])
            return
        _text(slide, item.question_text, .72, 1.92, 11.8, 1.38, 25, INK, True)
        if worked:
            _text(slide, "Reasoning", .72, 3.64, 11.8, .4, 16, TEAL, True)
            _text(slide, item.step_by_step_solution, .72, 4.14, 11.8, 2.12, 21)
        elif item.options:
            for i, option in enumerate(item.options):
                x, y = .72 + 6.02*(i % 2), 3.51 + .79*(i//2)
                _text(slide, chr(65+i), x, y, .45, .72, 18, TEAL, True)
                _text(slide, option, x+.54, y, 5.35, .72, 17)
        else:
            _text(slide, "Show your reasoning before comparing answers.", .72, 4, 11.8, .8, 19, MUTED)
        slide.notes_slide.notes_text_frame.text = "\n".join(filter(None, [
            "Answer key — " + item.proposed_answer, item.step_by_step_solution,
            item.diagnostic_purpose, item.misconception_targeted, item.feedback_correct, item.feedback_incorrect, notes]))

    def diagnostic(stage):
        for item in bundle.diagnostics:
            if item.diagnostic_stage == stage:
                question(item)

    diagnostic("Pre-test")
    quadratic = topic.id == DEFAULT_ID
    slide = page("Graphical method    /    LO 1.3 and 1.5" if quadratic else "Subject explorer",
                 "Where does the curve meet the x-axis?" if quadratic else VISUALS[topic.visual][0], graph=True)
    pic = next(iter(slide.placeholders)).insert_picture(str(image) if isinstance(image, Path) else image)
    iw, ih = pic.image.size
    scale = min(7.05/iw, 4.75/ih)
    pic.width, pic.height = Inches(iw*scale), Inches(ih*scale)
    pic.left, pic.top = Inches(.64), Inches(1.85 + (4.75-ih*scale)/2)
    pic.crop_left = pic.crop_right = pic.crop_top = pic.crop_bottom = 0
    _text(slide, "Δ = b² − 4ac" if quadratic else "Compare the cases", 8.15, 2.2, 4.5, .74, 27, TEAL, True)
    _text(slide, ("Count the x-intercepts. How does the sign of Δ predict the number of real roots?"
                  if quadratic else topic.concept),
          8.15, 3.1, 4.5, 2.24, 21)
    _text(slide, "What changes when Δ = 0?" if quadratic else topic.explore, 8.15, 5.52, 4.5, .87, 17, MUTED)
    for item in bundle.worked_examples:
        question(item)
    diagnostic("Mid-test")
    for item in bundle.tiered_exercises:
        question(item)
    diagnostic("Post-test")

    for start in range(0, len(bundle.mapping_table), 5):
        slide = page(f"Teacher reference    /    {topic.source.authority}, {topic.version}", "Curriculum mapping")
        for i, row in enumerate(bundle.mapping_table[start:start+5]):
            y = 1.9 + .95*i
            _text(slide, row.item_id, .72, y, 2.48, .8, 15, INK, True)
            for j, (label, url, pdf, printed) in enumerate(zip(
                    row.official_labels, row.source_urls, row.pdf_pages, row.printed_pages)):
                width = 5.65 / len(row.official_labels)
                _text(slide, f"{reference(label)} · p. {printed}", 3.25+j*width, y, width-.08, .8, 13,
                      TEAL, url=f"{url}#page={pdf}")
            mapping_status = row.computation_status.value
            if not preview:
                mapping_status += "\n" + row.alignment_status.value
            _text(slide, mapping_status,
                  9.05, y, 3.65, .8, 12, MUTED)
        slide.notes_slide.notes_text_frame.text = "\n".join(
            f"{row.item_id} — {row.item_label} — {row.provenance_status.value}"
            for row in bundle.mapping_table[start:start+5])
    prs.save(str(path) if isinstance(path, Path) else path)


def compile_courseware(bundle: LessonBundle, output_path: Path, image: Path) -> LessonBundle:
    """Recheck the current lesson and publish only after auditing the actual file."""
    if not image.is_file():
        raise FileNotFoundError(f"Required graph missing: {image.name}")
    checked = evaluate_bundle(bundle, sha256(image.read_bytes()).hexdigest())
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output_path.parent) as folder:
        tmp = Path(folder) / "lesson.pptx"
        _render(checked, image, tmp)
        report = audit_pptx_layout(tmp)
        if not report["passed"]:
            raise ValueError(f"Slide audit failed: {report['issues']}")
        tmp.replace(output_path)
    checked.pptx_path = str(output_path)
    return checked


def build_editable_lesson_pptx(bundle: LessonBundle, output_path: Path, parabola_png_path: Path) -> Path:
    compile_courseware(bundle, output_path, parabola_png_path)
    return output_path
