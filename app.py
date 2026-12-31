"""Local teacher workspace. Start with python -m streamlit run app.py."""
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import SimpleQueue
import sqlite3
import subprocess
from time import sleep

import streamlit as st

from schemas.lesson import TeacherBrief
from studio.service import (ARTIFACTS, JUDGE_TOPICS, RECORDINGS, StudioError, generate, generate_judge_lesson,
                            grade, judge_only, open_lesson, recordings, review_content, review_data, teaching_download)
from topics.registry import catalog, TOPICS, topic_for_brief
from topics.visuals import COMPARISONS

UI = Path(__file__).parent / "studio"
MEDIA_TYPES = {
    ".csv": "text/csv",
    ".json": "application/json",
    ".png": "image/png",
}


def download_links(files):
    """Use Streamlit's session-managed media route for real attachment downloads."""
    attachments = {name: content for name, content in files.items() if Path(name).suffix in MEDIA_TYPES}
    if not attachments:
        return {}
    manager = st.runtime.get_instance().media_file_mgr
    return {
        name: manager.add(content, MEDIA_TYPES[Path(name).suffix], f"lesson-{name}",
                          file_name=("VeriLesson-subject-visual.png" if name == "example_parabola.png"
                                     else "VeriLesson-" + name.removeprefix("example_")),
                          is_for_static_download=True)
        for name, content in attachments.items()
    }


def profile_label(brief):
    return f"{brief['class_level']} · {brief['duration_mins']} min"


def recording_choices():
    choices = []
    for key in recordings():
        label = key
        try:
            brief = TeacherBrief.model_validate_json((RECORDINGS / key / "teacher_brief.json").read_bytes())
            title = topic_for_brief(brief).title
            label = f"{title} · {profile_label(brief.model_dump())} · {key[:10]}"
        except FileNotFoundError:
            pass  # Legacy recordings use the default brief.
        except (OSError, ValueError):
            continue
        choices.append(dict(id=key, label=label))
    return choices


@st.cache_resource
def judge_workers():
    return ThreadPoolExecutor(max_workers=2, thread_name_prefix="judge")


def handle_action():
    state = st.session_state
    event = state.studio.action
    if not event or "judge_job" in state or state.response.get("nonce") == event.get("nonce"):
        return
    result = dict(nonce=event["nonce"])
    try:
        if event["type"] == "judge":
            updates = SimpleQueue()
            future = judge_workers().submit(generate_judge_lesson, event.get("topic"), progress=updates.put)
            state.judge_job = (future, updates, [], result)
            return
        if event["type"] == "generate":
            lesson = generate(event)
            if judge_only():
                lesson["judge_demo"] = True
            state.lessons.append(lesson)
            state.active = len(state.lessons) - 1
        elif event["type"] == "switch":
            index = int(event["index"])
            if 0 <= index < len(state.lessons):
                state.active = index
        elif event["type"] == "grade":
            result["grade"] = grade(state.lessons[state.active], event)
        elif event["type"] == "review":
            review_content(state.lessons[state.active], event)
        elif event["type"] == "export":
            content = teaching_download(state.lessons[state.active], event)
            result["download"] = b64encode(content).decode("ascii")
    except StudioError as exc:
        result["error"] = str(exc)
    except sqlite3.Error:
        result["error"] = "The local review records are unavailable. Try again before exporting."
    except (ValueError, KeyError, OSError, subprocess.SubprocessError):
        result["error"] = "Could not complete this action. Check your input and try again."
    state.response = result


def judge_progress(state):
    future, updates, events, result = state.judge_job
    if not future.done():
        while not updates.empty():
            events.append(updates.get_nowait())
        return events
    del state.judge_job
    try:
        lesson = future.result()
    except Exception:
        # Never send raw tool exceptions, arguments or paths to the browser.
        result["error"] = "The offline run stopped. Check the Conda setup and try again."
    else:
        state.lessons.append(lesson)
        state.active = len(state.lessons) - 1
    state.response = result
    return None


def main():
    st.set_page_config(page_title="VeriLesson · Lesson Studio", page_icon="📘", layout="wide")
    st.html("""<style>
    header[data-testid="stHeader"], [data-testid="stStatusWidget"] {display:none}
    .stMainBlockContainer {padding:0!important; max-width:none!important}
    .stMainBlockContainer > div > .stVerticalBlock {gap:0}
    </style>""")
    render = st.components.v2.component(
        "lesson_studio", css=(UI / "style.css").read_text("utf-8"),
        js=(UI / "studio.js").read_text("utf-8"), html='<div id="workspace" lang="en"></div>'
    )

    state = st.session_state
    if "lessons" not in state:
        try:
            sample = open_lesson(ARTIFACTS)
        except (StudioError, ValueError, KeyError, OSError, TypeError):
            st.error("The saved sample is missing or no longer passes verification.")
            if not st.button("Rebuild offline sample"):
                return
            try:
                with st.spinner("Verifying the offline sample…"):
                    sample = generate({"mode": "MOCK"})
            except (StudioError, ValueError, KeyError, OSError, TypeError, subprocess.SubprocessError):
                st.error("Rebuild failed. Check the local environment and MCP servers.")
                return
        if judge_only():
            sample["judge_demo"] = True
        state.lessons = [sample]
        state.active = 0
        state.response = {}

    if "judge_job" in state:
        events = judge_progress(state)
        if events is not None:
            render(key="studio", on_action_change=handle_action, data={"progress": events})
            sleep(0.4)
            st.rerun()

    current = state.lessons[state.active]
    topic = TOPICS[current["topic"]["id"]]
    try:
        review = review_data(current)
    except (sqlite3.Error, OSError, ValueError):
        st.error("The review preview or local records could not be opened. Reopen Studio or regenerate this lesson.")
        return
    visual_url = st.runtime.get_instance().media_file_mgr.add(
        current["files"]["example_parabola.png"], "image/png", "subject-explorer")
    render(key="studio", on_action_change=handle_action, data={
        "lesson": current["lesson"], "topic": current["topic"], "report": current["report"],
        "version": current["version"], "files": download_links(current["files"]), "teacherReview": review,
        "response": state.response, "recordings": [] if judge_only() else recording_choices(),
        "defaultBrief": TeacherBrief().model_dump(), "active": state.active,
        "openJudge": judge_only() or st.query_params.get("judge") == "1",
        "judgeOnly": judge_only(),
        "judgeDemo": current.get("judge_demo", False),
        "judgeTopics": [TOPICS[key].display() for key in JUDGE_TOPICS],
        "catalog": catalog(), "comparison": COMPARISONS.get(topic.visual, []),
        "visualUrl": visual_url,
        "history": [dict(title=entry["lesson"]["blueprint"]["lesson_title"],
                         profile=profile_label(entry["lesson"]["brief"]),
                         mode=entry["report"]["mode"], judge_demo=entry.get("judge_demo", False), injected=any(
                             event["injected"] for event in entry["report"].get("recovery", [])))
                    for entry in state.lessons],
    })


if __name__ == "__main__":
    main()
