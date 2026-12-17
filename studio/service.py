"""Server-side lesson selection, workflow invocation and grading for the local studio."""
from base64 import b64encode
import json
from pathlib import Path
import re
import subprocess
import sys
from uuid import uuid4

from schemas.lesson import LessonBundle, TeacherBrief
from verifier.answer_checks import item_digest
from verifier.worker import solver

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
RECORDINGS = ROOT / "logs" / "replays"
FILES = ("example_slides.pptx", "example_mapping.csv", "example_lesson.json", "example_parabola.png", "run.json")


class StudioError(Exception):
    """A message suitable for display without including provider output."""


def recordings():
    return sorted(folder.name for folder in RECORDINGS.glob("*")
                  if re.fullmatch(r"[A-Za-z0-9_-]{1,80}", folder.name)
                  and all((folder / f"{task}.json").is_file()
                          for task in ("lesson_blueprint", "assessment_items")))


def open_lesson(folder: Path):
    files = {name: (folder / name).read_bytes() for name in FILES}
    lesson = json.loads(files["example_lesson.json"])
    bundle = LessonBundle.model_validate(lesson)
    report = json.loads(files["run.json"])
    items = bundle.diagnostics + bundle.tiered_exercises + bundle.worked_examples
    if (bundle.mode_label != report["mode"] or not report["layout"]["passed"]
            or any(i.verification.item_digest != item_digest(i)
                   for i in items if i.verification and i.verification.status == "COMPUTATION_PASS")):
        raise StudioError("The lesson has changed. Generate it again.")
    return dict(lesson=lesson, report=report, version=uuid4().hex,
                files={name: b64encode(content).decode("ascii") for name, content in files.items()})


def generate(form: dict):
    mode = form["mode"]
    if mode not in {"MOCK", "REPLAY", "LIVE_FREE"}:
        raise StudioError("Choose a valid lesson mode.")
    unique = uuid4().hex
    run_id = unique
    brief = TeacherBrief()
    if mode == "LIVE_FREE":
        minutes = int(form["duration"])
        if not 40 <= minutes <= 60:
            raise StudioError("Choose a duration between 40 and 60 minutes.")
        brief = TeacherBrief(class_level=form["level"], duration_mins=minutes,
                             learning_goals=form["goals"].strip()[:600],
                             differentiation_focus=form["focus"].strip()[:400])
    elif mode == "REPLAY":
        run_id = form["recording"]
        if run_id not in recordings():
            raise StudioError("Select a recording with both a plan and an assessment.")
        saved = RECORDINGS / run_id / "teacher_brief.json"
        if saved.is_file():
            brief = TeacherBrief.model_validate_json(saved.read_bytes())

    folder = ARTIFACTS / "studio" / unique
    folder.mkdir(parents=True)
    path = folder / "brief.json"
    path.write_text(brief.model_dump_json(), "utf-8")
    args = [sys.executable, "-B", "-m", "orchestrator.workflow", "--mode", mode, "--run-id", run_id,
            "--output", str(folder), "--brief", str(path)]
    if mode == "LIVE_FREE":
        args.append("--record")
        archive = RECORDINGS / run_id
        archive.mkdir(parents=True)
        (archive / "teacher_brief.json").write_bytes(path.read_bytes())
    if mode == "MOCK" and form.get("inject"):
        args.append("--inject-test-error")
    result = subprocess.run(args, cwd=ROOT, timeout=650, capture_output=True,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if result.returncode:
        if mode == "REPLAY":
            raise StudioError("Replay failed. Check the recording, prompt version and local receipts.")
        if mode == "LIVE_FREE":
            raise StudioError("Live generation stopped. Check your OpenRouter settings, connection, quota and response format. "
                              "You can open the sample or replay a recording.")
        raise StudioError("Could not create the sample. Check the Conda environment and four MCP servers.")
    return open_lesson(folder)


def grade(current, event):
    if current["version"] != event["version"]:
        raise StudioError("This question belongs to an earlier lesson. Reopen the exercise.")
    bundle = LessonBundle.model_validate(current["lesson"])
    question = next((q for q in bundle.diagnostics + bundle.tiered_exercises
                     if q.item_id == event["id"] and item_digest(q) == event["digest"]), None)
    if not question or not question.verification or question.verification.status != "COMPUTATION_PASS":
        raise StudioError("This question needs review before grading.")
    return solver.run(question, str(event["answer"])[:350])
