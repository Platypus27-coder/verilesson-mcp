"""Exercise typed Live input, recorded replay, and new grading semantics."""
import json
from pathlib import Path
from shutil import copytree

import pytest
import requests

from providers.generation import generate
from providers.live_topics import CASE_IDS, RULES, validate_cases
from providers.router import FreeLLMRouter, ReplayUnavailable
from schemas.assessment import ItemSpec
from schemas.lesson import TeacherBrief
from studio import service
from topics.lessons import lesson_items
from topics.registry import TOPICS
from verifier.answer_checks import grade_response

ROOT = Path(__file__).resolve().parents[1]
CASES = dict(zip(CASE_IDS, [
    [2, 1, 4, 7], [-1, 2, 1, 6], [2, 4, 3], [3, 1, 1],
    [0, 0, 4, 2], [-5, 20], [4, 5],
], strict=True))


@pytest.mark.parametrize("key", [key for key, topic in TOPICS.items() if topic.live])
def test_each_enabled_topic_has_restrictions(key):
    assert {skill for skill, _, _ in TOPICS[key].skills} <= RULES.keys()


@pytest.mark.parametrize("alter", [
    {"pre": [0, 2, 0, 4]}, {"pre": [1, 2]}, {"mid": [2, 9, 129]}, {"advanced": [5, True]},
    {"post": [-5, 20]}, {"basic": [1, 0, 5, 2]}, {"pre": [2, 1, 4, 7]},
    {"post": [0, 5]}, {"unexpected": [2, 3]},
])
def test_live_invalid_input_fails_before_export(alter):
    with pytest.raises((ValueError, ArithmeticError)):
        validate_cases(TOPICS["lines"], {"cases": {**CASES, **alter}})


def test_recorded_provider_only_supplies_inputs(tmp_path, monkeypatch):
    copytree(ROOT / "configs", tmp_path / "configs")
    monkeypatch.setenv("OPENROUTER_API_KEY", "offline-fixture")
    topic = TOPICS["lines"]
    brief = TeacherBrief(learning_unit=topic.unit, target_labels=topic.labels)
    live = FreeLLMRouter(tmp_path, "LIVE_FREE", "typed-live", record=True)
    calls = []
    primary = live.guard.openrouter_models()[0]
    catalog = requests.Response()
    catalog.status_code = 200
    catalog._content = json.dumps({"data": [{"id": primary, "pricing": {"prompt": "0", "completion": "0"}}]}).encode()
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: catalog)

    def post(url, **kwargs):
        payload = kwargs["json"]
        calls.append(payload)
        reply = requests.Response()
        reply.status_code = 200
        reply.headers["x-request-id"] = "offline-request"
        reply._content = json.dumps({"id":"fixture","model":payload["model"],"usage":{"cost":0},
                                     "choices":[{"message":{"content":json.dumps({"cases":CASES})}}]}).encode()
        return reply

    monkeypatch.setattr(requests, "post", post)
    _, plan = generate(live, brief)
    assert not calls
    _, batch = generate(live, brief, plan)
    assert len(calls) == 1
    assert calls[0]["provider"]["max_price"]["request"] == 0
    q = ItemSpec.model_validate(batch.diagnostics[0].model_dump())
    assert grade_response(q, "2")["is_correct"]
    replay = FreeLLMRouter(tmp_path, "REPLAY", "typed-live")
    assert generate(replay, brief, plan)[1] == batch
    with pytest.raises(ReplayUnavailable):
        generate(replay, brief.model_copy(update={"learning_goals": "Another goal."}), plan)
    assert len(calls) == 1


def test_compound_inequality_rejects_wrong_boundaries():
    item = ItemSpec.model_validate(lesson_items(TOPICS["inequalities"])["diagnostics"][0])
    assert grade_response(item, "-2 >= x and x > -5")["is_correct"]
    assert not grade_response(item, "x >= -5 and x <= -2")["is_correct"]
    assert not grade_response(item, "x > -5 or x <= -2")["is_correct"]


def test_recordings_require_accepted_new_topic(tmp_path, monkeypatch):
    monkeypatch.setattr(service, "RECORDINGS", tmp_path)
    entry = tmp_path / "typed"
    entry.mkdir()
    (entry / "topic_parameters.json").write_text("{}", encoding="utf-8")
    assert service.recordings() == []
    (entry / "accepted.json").write_text("{}", encoding="utf-8")
    assert service.recordings() == ["typed"]
