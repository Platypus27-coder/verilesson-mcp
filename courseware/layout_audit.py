"""Geometric bounds, text-box editability, and overflow heuristic audit for PPTX."""

from __future__ import annotations

from pathlib import Path
import textwrap
from typing import Any, BinaryIO

from pptx import Presentation
from pptx.enum.shapes import PP_PLACEHOLDER


def audit_pptx_layout(pptx_path: Path | BinaryIO) -> dict[str, Any]:
    """Inspect slide bounds, shape overlaps, text box editability, and image presence."""
    prs = Presentation(str(pptx_path) if isinstance(pptx_path, Path) else pptx_path)
    slide_w = prs.slide_width
    slide_h = prs.slide_height

    issues: list[str] = []
    editable_text_boxes = 0
    picture_shapes = 0

    for slide_idx, slide in enumerate(prs.slides, start=1):
        boxes: list[tuple[str, int, int, int, int]] = []
        for shape in slide.shapes:
            left = int(shape.left)
            top = int(shape.top)
            right = left + int(shape.width)
            bottom = top + int(shape.height)

            if left < 0 or top < 0 or right > slide_w or bottom > slide_h:
                issues.append(f"Slide {slide_idx}: shape '{shape.name}' exceeds slide boundaries.")

            if shape.has_text_frame:
                editable_text_boxes += 1
                text = shape.text_frame.text.strip()
                sizes = [run.font.size.pt for p in shape.text_frame.paragraphs
                         for run in p.runs if run.font.size]
                font = max(sizes, default=14)
                width = max(1, int(shape.width.pt / (font * .51)))
                lines = sum(max(1, len(textwrap.wrap(line, width))) for line in text.splitlines())
                if len(text) > 1200 or lines * font * 1.12 > shape.height.pt + 2:
                    issues.append(
                        f"Slide {slide_idx}: shape '{shape.name}' has {len(text)} chars (overflow risk)."
                    )

            is_pic = shape.shape_type == 13 or (
                shape.is_placeholder and shape.placeholder_format.type == PP_PLACEHOLDER.PICTURE
            )
            if is_pic:
                try:
                    if not shape.image.blob:
                        raise ValueError("Missing image.")
                except (AttributeError, KeyError, ValueError):
                    issues.append(f"Slide {slide_idx}: empty or broken picture placeholder.")
                else:
                    if shape.is_placeholder:
                        picture_shapes += 1
                    if any(abs(getattr(shape, "crop_" + side)) > 1e-4
                           for side in ("top", "bottom", "left", "right")):
                        issues.append(f"Slide {slide_idx}: picture is cropped.")

            boxes.append((shape.name, left, top, right, bottom))

        for i in range(len(boxes)):
            n1, l1, t1, r1, b1 = boxes[i]
            for j in range(i + 1, len(boxes)):
                n2, l2, t2, r2, b2 = boxes[j]
                if l1 < r2 and r1 > l2 and t1 < b2 and b1 > t2:
                    # Only flag meaningful overlap (>10pt)
                    ox = min(r1, r2) - max(l1, l2)
                    oy = min(b1, b2) - max(t1, t2)
                    if ox > 127000 and oy > 127000:
                        issues.append(f"Slide {slide_idx}: overlap between '{n1}' and '{n2}'.")

    return {
        "slide_count": len(prs.slides),
        "editable_text_boxes": editable_text_boxes,
        "picture_shapes": picture_shapes,
        "issue_count": len(issues),
        "issues": issues,
        "passed": len(issues) == 0 and editable_text_boxes > 0 and picture_shapes > 0,
    }
