"""No cloud access. Exercise real prompt construction and quota accounting with stubbed HTTP."""
import json
from pathlib import Path
import shutil
from unittest.mock import Mock

import pytest
import requests
import yaml

from providers.generation import generate
from providers.openrouter_adapter import check_free_catalog
from providers.quota_guard import QuotaExhaustedError, ZeroBudgetViolationError
from providers.router import FreeLLMRouter, ReplayUnavailable
from schemas.lesson import TeacherBrief

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def http(tmp_path, monkeypatch):
    shutil.copytree(ROOT / "configs", tmp_path / "configs")
    monkeypatch.setenv("OPENROUTER_API_KEY", "offline-test-placeholder")
    post = Mock()
    monkeypatch.setattr(requests, "post", post)
    return post


def response(model, data=None, status=200, usage=None):
    reply = requests.Response()
    reply.status_code = status
    reply._content = json.dumps({"id": "offline", "model": model, "usage": usage,
                                 "choices": [{"message": {"content": json.dumps(data or {})}}]}).encode()
    return reply


def test_shared_quota_and_errors(http, tmp_path):
    for n in range(6):
        router = FreeLLMRouter(tmp_path, "LIVE_FREE", "shared")
        code = [402,403,429,500,500,500][n]
        http.return_value = response("n/a", status=code)
        with pytest.raises(QuotaExhaustedError if code < 500 else requests.HTTPError):
            router.generate_json("lesson_blueprint", "lesson", "data")
        assert router.guard.calls_used == n+1
        assert router.guard.history[-1].status_code == code
        assert router.guard.history[-1].error
    with pytest.raises(QuotaExhaustedError):
        FreeLLMRouter(tmp_path, "LIVE_FREE", "shared").generate_json("assessment_items", "quiz", "data")
    assert http.call_count == 6


def test_concurrent_slot(http, tmp_path):
    router = FreeLLMRouter(tmp_path, "LIVE_FREE", "same")
    model = router.guard.providers["openrouter"]["model_id"]
    with router.guard.reservation(model, 1):
        with pytest.raises(QuotaExhaustedError):
            FreeLLMRouter(tmp_path, "LIVE_FREE", "same").generate_json("assessment_items", "quiz", "data")
    http.assert_not_called()


def test_timeout_recorded(http, tmp_path):
    router = FreeLLMRouter(tmp_path, "LIVE_FREE", "timeout")
    http.side_effect = requests.Timeout()
    with pytest.raises(requests.Timeout):
        router.generate_json("lesson_blueprint", "lesson", "data")
    assert router.guard.history[0].error == "Timeout"


@pytest.mark.parametrize("cost, mismatch", [(None, False), (0, True), (.01, False)])
def test_unknown_cost_or_model_stops(http, tmp_path, cost, mismatch):
    router = FreeLLMRouter(tmp_path, "LIVE_FREE", "check")
    model = router.guard.providers["openrouter"]["model_id"]
    http.return_value = response("other" if mismatch else model, usage={"cost": cost})
    with pytest.raises(ZeroBudgetViolationError):
        router.generate_json("lesson_blueprint", "lesson", "data")
    assert router.guard.history[0].estimated_cost_usd == cost


@pytest.mark.parametrize("historical_capture", [False, True])
def test_prompt_bound_record_and_replay(http, tmp_path, monkeypatch, historical_capture):
    config_path = tmp_path / "configs/llm_free.yaml"
    original = config_path.read_text("utf-8")
    if historical_capture:
        config = yaml.safe_load(original)
        provider = config["llm"]["providers"]["openrouter"]
        provider["model_id"] = provider["replay_model_ids"][0]
        config_path.write_text(yaml.safe_dump(config), "utf-8")
    fixtures = json.loads((ROOT / "tests/fixtures/mock_lesson_fixture.json").read_text("utf-8"))
    bp = fixtures.pop("blueprint")
    router = FreeLLMRouter(tmp_path, "LIVE_FREE", "synthetic", record=True)
    if historical_capture:
        monkeypatch.setattr(router, "prompt_version", lambda task: 2)
    model = router.guard.providers["openrouter"]["model_id"]
    http.side_effect = [response(model, data, usage={"cost": 0}) for data in (bp, fixtures)]
    brief = TeacherBrief()
    _, plan = generate(router, brief)
    _, batch = generate(router, brief, plan)
    for request in http.call_args_list:
        assert request.kwargs["json"]["provider"]["max_price"] == {"prompt": 0, "completion": 0, "request": 0}
        assert not request.kwargs["allow_redirects"]
        system, user = request.kwargs["json"]["messages"]
        assert "properties" in system["content"]
        assert "topic_numeric" not in system["content"]
        assert "allowed_evidence" in user["content"]
    assert "blueprint" in json.loads(user["content"])
    config_path.write_text(original, "utf-8")
    if historical_capture:
        live_guard = FreeLLMRouter(tmp_path, "LIVE_FREE").guard
        assert live_guard.providers["openrouter"]["model_id"] != model
        with pytest.raises(ZeroBudgetViolationError):
            live_guard.assert_provider_allowed("openrouter", model)
    replay = FreeLLMRouter(tmp_path, "REPLAY", "synthetic")
    assert generate(replay, brief)[1] == plan
    assert generate(replay, brief, plan)[1] == batch
    with pytest.raises(ReplayUnavailable):
        generate(replay, TeacherBrief(class_level="Extended"))
    shutil.copytree(replay.recordings, replay.recordings.parent / "copied")
    with pytest.raises(ReplayUnavailable):
        generate(FreeLLMRouter(tmp_path, "REPLAY", "copied"), brief)
    capture = replay.recordings / "lesson_blueprint.json"
    raw = json.loads(capture.read_text("utf-8"))
    raw["data"]["duration_mins"] = 60
    capture.write_text(json.dumps(raw), "utf-8")
    with pytest.raises(ReplayUnavailable):
        generate(replay, brief)
    assert http.call_count == 2


def test_missing_replay_has_no_mock_fallback(http, tmp_path):
    with pytest.raises(ReplayUnavailable):
        generate(FreeLLMRouter(tmp_path, "REPLAY", "empty"), TeacherBrief())
    http.assert_not_called()


@pytest.mark.parametrize("prices", [None, {}, {"prompt": "0"}, {"prompt": "0", "completion": "0.01"},
                                     {"prompt": 0, "completion": 0, "request": 1},
                                     {"prompt": None, "completion": "0"}])
def test_free_price_preflight(http, tmp_path, monkeypatch, prices):
    guard = FreeLLMRouter(tmp_path, "LIVE_FREE", "catalog").guard
    model = guard.providers["openrouter"]["model_id"]
    reply = Mock()
    monkeypatch.setattr(requests, "get", Mock(return_value=reply))
    reply.json.return_value = {"data": [{"id": model, "pricing": prices}]}
    with pytest.raises(ZeroBudgetViolationError):
        check_free_catalog(guard)
    reply.json.return_value = {"data": [{"id": model, "pricing": {"prompt": "0", "completion": "0.0"}}]}
    check_free_catalog(guard)
    http.assert_not_called()


@pytest.mark.parametrize("limit", [-1, 3, 1.5, True])
def test_invalid_repair_limit(limit):
    guard = FreeLLMRouter(ROOT, "MOCK").guard
    guard.max_repairs = limit
    with pytest.raises(ZeroBudgetViolationError):
        guard.validate_policy()
