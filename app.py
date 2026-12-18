"""Local teacher workspace. Start with python -m streamlit run app.py."""
from pathlib import Path
import subprocess

import streamlit as st

from schemas.lesson import TeacherBrief
from studio.service import ARTIFACTS, RECORDINGS, StudioError, generate, grade, open_lesson, recordings
from topics.registry import catalog, TOPICS, topic_for_brief
from topics.visuals import COMPARISONS

UI = Path(__file__).parent / "studio"
MEDIA_TYPES = {
    ".csv": "text/csv",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".json": "application/json",
    ".png": "image/png",
}


def download_links(files):
    """Use Streamlit's session-managed media route for real attachment downloads."""
    manager = st.runtime.get_instance().media_file_mgr
    return {
        name: manager.add(content, MEDIA_TYPES[Path(name).suffix], f"lesson-{name}",
                          file_name=("VeriLesson-subject-visual.png" if name == "example_parabola.png"
                                     else "VeriLesson-" + name.removeprefix("example_")),
                          is_for_static_download=True)
        for name, content in files.items()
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
        state.lessons = [sample]
        state.active = 0
        state.response = {}

    current = state.lessons[state.active]
    topic = TOPICS[current["topic"]["id"]]
    visual_url = st.runtime.get_instance().media_file_mgr.add(
        current["files"]["example_parabola.png"], "image/png", "subject-explorer")
    render(key="studio", on_action_change=handle_action, data={
        **current, "files": download_links(current["files"]),
        "response": state.response, "recordings": recording_choices(),
        "defaultBrief": TeacherBrief().model_dump(), "active": state.active,
        "catalog": catalog(), "comparison": COMPARISONS.get(topic.visual, []),
        "visualUrl": visual_url,
        "history": [dict(title=entry["lesson"]["blueprint"]["lesson_title"],
                         profile=profile_label(entry["lesson"]["brief"]),
                         mode=entry["report"]["mode"], injected=any(
                             event["injected"] for event in entry["report"].get("recovery", [])))
                    for entry in state.lessons],
    })


if __name__ == "__main__":
    main()
