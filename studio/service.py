"""Server-side lesson selection, workflow invocation and grading for the local studio."""
import asyncio
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from uuid import uuid4

from courseware.release import ReleaseBlocked, prepare_review, release_courseware
from curriculum.gate import evaluate_bundle
from schemas.lesson import LessonBundle, TeacherBrief
from verifier.answer_checks import item_digest
from verifier.worker import solver
from topics.registry import DEFAULT_ID, TOPICS, topic_for_brief
from studio.reviews import approvals, decisions, review_store, save_decision, slide_previews

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
RECORDINGS = ROOT / "logs" / "replays"
FILES = ("example_slides.pptx", "example_mapping.csv", "example_lesson.json", "example_parabola.png", "run.json")
JUDGE_TOPICS = (DEFAULT_ID, "forces")


class StudioError(Exception):
    """A message suitable for display without including provider output."""


def recordings():
    available = []
    for folder in RECORDINGS.glob("*"):
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", folder.name):
            continue
        legacy = all((folder / f"{task}.json").is_file() for task in ("lesson_blueprint", "assessment_items"))
        if legacy:
            available.append(folder.name)
        elif (folder / "topic_parameters.json").is_file() and (folder / "accepted.json").is_file():
            # Only complete new-topic captures are offered in Studio.
            available.append(folder.name)
    return sorted(available)


def open_lesson(folder: Path):
    files = {name: (folder / name).read_bytes() for name in FILES}
    lesson = json.loads(files["example_lesson.json"])
    bundle = LessonBundle.model_validate(lesson)
    report = json.loads(files["run.json"])
    items = bundle.diagnostics + bundle.tiered_exercises + bundle.worked_examples
    hashes = {name: sha256(files[name]).hexdigest() for name in FILES if name != "run.json"}
    if (report.get("file_hashes") != hashes or bundle.mode_label != report["mode"]
            or not report["layout"]["passed"] or lesson["release_status"] != report["release"]
            or report.get("warnings") != bundle.warnings or report.get("recovery") != lesson.get("recovery")
            or any(not i.verification or (i.verification.status == "COMPUTATION_PASS"
                   and i.verification.item_digest != item_digest(i)) for i in items)):
        raise StudioError("The lesson has changed. Generate it again.")
    checked = evaluate_bundle(bundle, hashes["example_parabola.png"])
    if (checked.release_status.value != lesson["release_status"]
            or checked.mapping_table != bundle.mapping_table or checked.review_digest != bundle.review_digest
            or checked.evidence_records != bundle.evidence_records or checked.warnings != bundle.warnings):
        raise StudioError("Verification or approval has changed. Regenerate the lesson before export.")
    topic = topic_for_brief(checked.brief)
    return dict(lesson=checked.model_dump(mode="json"), topic=topic.display(),
                report=report, version=uuid4().hex, files=files)


def judge_only():
    return os.environ.get("VERILESSON_JUDGE_ONLY") == "1"


def generate(form: dict, *, progress=None):
    mode = form["mode"]
    if (judge_only() or progress is not None) and mode != "MOCK":
        raise StudioError("This offline session only accepts sample lessons.")
    if mode not in {"MOCK", "REPLAY", "LIVE_FREE"}:
        raise StudioError("Choose a valid lesson mode.")
    unique = uuid4().hex
    run_id = unique
    brief = TeacherBrief()
    topic = TOPICS.get(form.get("topic", DEFAULT_ID))
    if mode != "REPLAY" and (topic is None or mode not in topic.modes or
                             form.get("inject") and topic.id != DEFAULT_ID):
        raise StudioError("This topic is unavailable in the selected mode.")
    if mode in {"LIVE_FREE", "MOCK"}:
        minutes = int(form.get("duration", brief.duration_mins))
        if not 40 <= minutes <= 60:
            raise StudioError("Choose a duration between 40 and 60 minutes.")
        preferences = {}
        if mode == "LIVE_FREE":
            preferences = dict(learning_goals=form["goals"].strip()[:600],
                               differentiation_focus=form["focus"].strip()[:400])
        brief = TeacherBrief(class_level=form.get("level", brief.class_level),
                             duration_mins=minutes, curriculum_id=topic.curriculum,
                             curriculum_version=topic.version, learning_unit=topic.unit,
                             textbook_version=topic.textbook, chapter=topic.unit if topic.textbook else None,
                             target_labels=topic.labels, **preferences)
        if topic.id != DEFAULT_ID and mode == "MOCK":
            brief.learning_goals = " ".join(objective for _, _, objective in topic.skills)
    elif mode == "REPLAY":
        run_id = form["recording"]
        if run_id not in recordings():
            raise StudioError("Select an available lesson recording.")
        saved = RECORDINGS / run_id / "teacher_brief.json"
        if saved.is_file():
            brief = TeacherBrief.model_validate_json(saved.read_bytes())

    folder = ARTIFACTS / "studio" / unique
    folder.mkdir(parents=True)
    path = folder / "brief.json"
    path.write_text(brief.model_dump_json(), "utf-8")
    if progress is not None:
        # Judge jobs run on a worker thread with its own event loop. Only tool
        # names and timings cross back to Streamlit before validation finishes.
        from orchestrator.workflow import run
        asyncio.run(asyncio.wait_for(run(brief, folder, mode, run_id, inject=bool(form.get("inject")),
                                         progress=progress), timeout=650))
        return open_lesson(folder)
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
    lesson = open_lesson(folder)
    if mode == "LIVE_FREE" and topic.id != DEFAULT_ID:
        (archive / "accepted.json").write_text(json.dumps({"topic": topic.id}), "utf-8")
    return lesson


def generate_judge_lesson(topic: str, *, progress=None):
    challenge = topic == "challenge"
    if challenge:
        topic = DEFAULT_ID
    if topic not in JUDGE_TOPICS:
        raise StudioError("Choose the Mathematics or Physics judge demo.")
    form = {"mode": "MOCK", "topic": topic}
    if challenge:
        form["inject"] = True
    current = generate(form) if progress is None else generate(form, progress=progress)
    if challenge != any(e["injected"] for e in current["lesson"]["recovery"]):
        raise StudioError("The run does not match the requested demonstration.")
    current["judge_demo"] = True
    return current


def grade(current, event):
    if current["version"] != event["version"]:
        raise StudioError("This question belongs to an earlier lesson. Reopen the exercise.")
    bundle = LessonBundle.model_validate(current["lesson"])
    question = next((q for q in bundle.diagnostics + bundle.tiered_exercises
                     if q.item_id == event["id"] and item_digest(q) == event["digest"]), None)
    if not question or not question.verification or question.verification.status != "COMPUTATION_PASS":
        raise StudioError("This question needs review before grading.")
    answer = event["answer"]
    if not isinstance(answer, str) or len(answer) > 350:
        raise StudioError("Enter a response of up to 350 characters.")
    return solver.run(question, answer)


def _review(current):
    if "_review" not in current:
        lesson = LessonBundle.model_validate(current["lesson"])
        package = prepare_review(lesson, current["files"]["example_parabola.png"],
                                 demo=current.get("judge_demo", False))
        current.update(_slides=slide_previews(package), _review=package)
    return current["_review"]


def _review_scope(current, package):
    if current.get("judge_demo"):
        return f"demo:{current['version']}:{package.scope}"
    return package.scope


def review_data(current):
    package = _review(current)
    scope = _review_scope(current, package)
    with review_store() as db:
        records = decisions(db, scope)
    return dict(scope=scope, slides=current["_slides"], blockers=package.blockers,
                decisions=records, ready=package.complete(approvals(records)))


def _current_review(current, event):
    package = _review(current)
    scope = _review_scope(current, package)
    if event.get("version") != current["version"] or event.get("scope") != scope:
        raise StudioError("This review belongs to an earlier version. Reopen the current review.")
    return package, scope


def review_content(current, event):
    package, scope = _current_review(current, event)
    target, decision = event.get("target"), event.get("decision")
    if (not isinstance(target, str) or target not in (*package.content, *package.slides)
            or decision not in ("approved", "changes")):
        raise StudioError("Select an item or slide and record a review decision.")
    if decision == "approved" and package.blockers:
        raise StudioError("Resolve the verification warnings before approving this lesson.")
    if current.get("judge_demo"):
        reviewer = "Demo reviewer"
        note = "Demo change request." if decision == "changes" else ""
    else:
        reviewer, note = event.get("reviewer"), event.get("note", "")
    if not isinstance(reviewer, str) or not 1 <= len(reviewer.strip()) <= 80:
        raise StudioError("Enter your name or reviewer ID, up to 80 characters.")
    if not isinstance(note, str) or len(note.strip()) > 600 or (decision == "changes" and not note.strip()):
        raise StudioError("Add a reason for requesting changes, up to 600 characters.")
    with review_store(write=True) as db:
        save_decision(db, scope, target, reviewer.strip(), decision, note.strip())


def teaching_download(current, event):
    package, scope = _current_review(current, event)
    try:
        # Serialize release with review changes and read the trusted record anew on every download.
        with review_store(write=True) as db:
            signed = approvals(decisions(db, scope))
            if not package.complete(signed):
                raise ReleaseBlocked("Complete the content and slide reviews before downloading.")
            lesson = LessonBundle.model_validate(current["lesson"])
            return release_courseware(lesson, current["files"]["example_parabola.png"], package.scope, signed,
                                      demo=current.get("judge_demo", False))
    except ReleaseBlocked as exc:
        raise StudioError(str(exc)) from exc
