"""Local teacher workspace. Start with python -m streamlit run app.py."""
from pathlib import Path
import subprocess

import streamlit as st

from schemas.lesson import TeacherBrief
from studio.service import ARTIFACTS, StudioError, generate, grade, open_lesson, recordings

UI = Path(__file__).parent / "studio"


def handle_action():
    state = st.session_state
    event = state.studio.action
    if not event or state.response.get("nonce") == event.get("nonce"):
        return
    result = dict(nonce=event["nonce"])
    try:
        if event["type"] == "generate":
            lesson = generate(event)
            state.lessons.append(lesson)
            state.active = len(state.lessons) - 1
        elif event["type"] == "switch":
            index = int(event["index"])
            if 0 <= index < len(state.lessons):
                state.active = index
        elif event["type"] == "grade":
            result["grade"] = grade(state.lessons[state.active], event)
    except StudioError as exc:
        result["error"] = str(exc)
    except (ValueError, KeyError, OSError, subprocess.SubprocessError):
        result["error"] = "Could not complete this action. Check your input and try again."
    state.response = result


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
        state.lessons = [open_lesson(ARTIFACTS)]
        state.active = 0
        state.response = {}

    render(key="studio", on_action_change=handle_action, data={
        **state.lessons[state.active], "response": state.response, "recordings": recordings(),
        "defaultBrief": TeacherBrief().model_dump(), "active": state.active,
        "history": [dict(title=entry["lesson"]["blueprint"]["lesson_title"],
                         mode=entry["report"]["mode"], injected=any(
                             event["injected"] for event in entry["report"].get("recovery", [])))
                    for entry in state.lessons],
    })


if __name__ == "__main__":
    main()
