"""Exercise all sample profiles through the same service as Streamlit. No cloud access."""
from io import BytesIO
from itertools import product
import csv
from pptx import Presentation

from studio.service import generate, grade


def check_lesson(workspace):
    lesson, report = workspace["lesson"], workspace["report"]
    bp, files = lesson["blueprint"], workspace["files"]
    assert sum(a["duration_mins"] for a in bp["activities"]) == lesson["brief"]["duration_mins"]
    assert {call["server"] for call in report["trace"]} == {"assessment", "planner", "curriculum", "pptx"}
    assert report["layout"]["passed"]
    slides = Presentation(BytesIO(files["example_slides.pptx"])).slides
    assert len(slides) == report["layout"]["slide_count"]
    assert all(report["release"] in " ".join(s.text for s in slide.shapes if s.has_text_frame)
               for slide in slides)
    rows = list(csv.DictReader(files["example_mapping.csv"].decode("utf-8-sig").splitlines()))
    assert len(rows) == len(lesson["mapping_table"])
    assert all(r["provenance_status"] == "PROVENANCE_VALID" for r in rows)
    assert {r["item_id"] for r in rows} == {r["item_id"] for r in lesson["mapping_table"]}
    assert all(r["release_status"] == report["release"] for r in rows)
    assert sum(r["computation_status"] == "COMPUTATION_PASS" for r in rows) == 7
    responses = 0
    for q in lesson["diagnostics"] + lesson["tiered_exercises"]:
        event = dict(version=workspace["version"], id=q["item_id"], digest=q["verification"]["item_digest"])
        assert grade(workspace, dict(event, answer=q["proposed_answer"]))["is_correct"]
        if q["options"]:
            marks = [grade(workspace, dict(event, answer=chr(65+i))) for i in range(len(q["options"]))]
            assert all(m["graded"] for m in marks)
            assert sum(m["is_correct"] for m in marks) == 1
            responses += len(marks)
    return responses


def main():
    count = 0
    for level, minutes in product(("Foundation", "Mixed", "Extended"), (40, 45, 50, 60)):
        workspace = generate(dict(mode="MOCK", duration=minutes, level=level))
        lesson, report = workspace["lesson"], workspace["report"]
        assert lesson["brief"]["class_level"] == level and lesson["brief"]["duration_mins"] == minutes
        assert report["usage"]["calls"] == 0
        assert report["release"] == "DRAFT_WITH_WARNINGS"
        assert len(lesson["warnings"]) == 2 and all("pending" in w for w in lesson["warnings"]), lesson["warnings"]
        count += check_lesson(workspace)
        print(level, minutes, report["run_id"], "PASS", flush=True)
    print("12 offline lessons passed.", count, "MCQ options checked.")


if __name__ == "__main__":
    main()
