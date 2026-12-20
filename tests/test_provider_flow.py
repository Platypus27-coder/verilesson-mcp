"""No cloud access. Exercise real prompt construction and quota accounting with stubbed HTTP."""
import json
from pathlib import Path
import shutil
import sqlite3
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
    catalog = Mock()
    catalog.status_code = 200
    catalog.json.side_effect = lambda: {"data": [
        {"id": model, "pricing": {"prompt": "0", "completion": "0"}}
        for model in FreeLLMRouter(tmp_path).guard.openrouter_models()]}
    monkeypatch.setattr(requests, "get", Mock(return_value=catalog))
    return post


def response(model, data=None, status=200, usage=None):
    reply = requests.Response()
    reply.status_code = status
    reply._content = json.dumps({"id": "offline", "model": model, "usage": usage,
                                 "choices": [{"message": {"content": json.dumps(data or {})}}]}).encode()
    return reply


def with_fallback(tmp_path, topics, *, default_reasoning=False):
    path = tmp_path / "configs/llm_free.yaml"
    config = yaml.safe_load(path.read_text("utf-8"))
    provider = config["llm"]["providers"]["openrouter"]
    backup = "testing/qualified-backup:free"
    provider["fallback_models"] = {backup: dict(topics=topics, default_reasoning=default_reasoning)}
    path.write_text(yaml.safe_dump(config), "utf-8")
    return provider["model_id"], backup


@pytest.mark.parametrize("failure", [429, 503, "degraded", "timeout", "interrupted", "invalid"])
def test_qualified_failover_keeps_explicit_price_and_audit(http, tmp_path, failure):
    primary, backup = with_fallback(tmp_path, ["probability"], default_reasoning=True)
    invalid = response(primary, {"wrong": True}, usage={"cost": 0})
    http_error = response(primary, status=400 if failure == "degraded" else failure)
    if failure == "degraded":
        http_error._content = b'{"error":{"metadata":{"raw":"Model is DEGRADED"}}}'
    interruptions = {"invalid": invalid, "timeout": requests.Timeout(),
                     "interrupted": requests.exceptions.ChunkedEncodingError()}
    http.side_effect = [interruptions.get(failure, http_error),
                        response(backup, {"answer": 5}, usage={"cost": 0})]

    def validate(data):
        if data != {"answer": 5}:
            raise ValueError("Invalid data")

    router = FreeLLMRouter(tmp_path, "LIVE_FREE", "fallback", record=True)
    result = router.generate_json("topic_parameters", "lesson", "data", topic="probability", validate=validate)
    assert result["model_id"] == backup
    payloads = [call.kwargs["json"] for call in http.call_args_list]
    assert [payload["model"] for payload in payloads] == [primary, backup]
    assert all(payload["provider"]["max_price"] == {"prompt": 0, "completion": 0, "request": 0}
               for payload in payloads)
    assert payloads[0]["reasoning"] == {"enabled": False} and "reasoning" not in payloads[1]
    with sqlite3.connect(router.guard.ledger) as db:
        receipts = [json.loads(row[0]) for row in db.execute("SELECT metrics FROM calls ORDER BY slot")]
    assert receipts[0]["error"] and receipts[1]["error"] is None
    assert receipts[1]["estimated_cost_usd"] == 0
    replay = FreeLLMRouter(tmp_path, "REPLAY", "fallback")
    assert replay.generate_json("topic_parameters", "lesson", "data")["data"] == {"answer": 5}
    assert http.call_count == 2


@pytest.mark.parametrize("failure", [400, 401, 402, 403, "unknown-cost", "nonzero-cost", "wrong-model"])
def test_failover_stops_on_request_and_budget_errors(http, tmp_path, failure):
    primary, backup = with_fallback(tmp_path, ["probability"])
    error = response(primary, status=failure) if isinstance(failure, int) else response(
        backup if failure == "wrong-model" else primary,
        usage={"cost": .01 if failure == "nonzero-cost" else 0} if failure != "unknown-cost" else None)
    http.return_value = error
    router = FreeLLMRouter(tmp_path, "LIVE_FREE", "blocked")
    with pytest.raises((QuotaExhaustedError, requests.HTTPError, ZeroBudgetViolationError)):
        router.generate_json("topic_parameters", "lesson", "data", topic="probability")
    http.assert_called_once()


def test_fallback_is_topic_bound_and_skips_nonfree_catalog_rows(http, tmp_path):
    primary, backup = with_fallback(tmp_path, ["lines"])
    requests.get.return_value.json.side_effect = None
    requests.get.return_value.json.return_value = {"data": [
        {"id": primary, "pricing": {"prompt": "0", "completion": "1"}},
        {"id": backup, "pricing": {"prompt": "0", "completion": "0"}}]}
    router = FreeLLMRouter(tmp_path, "LIVE_FREE", "catalog-change")
    with pytest.raises(ZeroBudgetViolationError):
        router.generate_json("topic_parameters", "lesson", "data", topic="probability")
    http.assert_not_called()
    http.return_value = response(backup, {"answer": 5}, usage={"cost": 0})
    result = router.generate_json("topic_parameters", "lesson", "data", topic="lines")
    assert result["model_id"] == backup
    http.assert_called_once()


def test_quadratic_replay_uses_the_original_mixed_model_pair(http, tmp_path):
    primary, backup = with_fallback(tmp_path, ["quadratics"])
    fixtures = json.loads((ROOT / "tests/fixtures/mock_lesson_fixture.json").read_text("utf-8"))
    blueprint = fixtures.pop("blueprint")
    http.side_effect = [response(primary, blueprint, usage={"cost": 0}), response(primary, status=503),
                        response(backup, fixtures, usage={"cost": 0})]
    router = FreeLLMRouter(tmp_path, "LIVE_FREE", "mixed-model", record=True)
    brief = TeacherBrief()
    _, plan = generate(router, brief)
    _, batch = generate(router, brief, plan)
    replay = FreeLLMRouter(tmp_path, "REPLAY", "mixed-model")
    assert generate(replay, brief)[1] == plan
    assert generate(replay, brief, plan)[1] == batch
    assert http.call_count == 3


def test_attempt_budget_is_shared_across_models_and_tasks(http, tmp_path):
    primary, backup = with_fallback(tmp_path, ["quadratics"])
    http.side_effect = [response(primary, status=503), response(backup, {"answer": 5}, usage={"cost": 0})]
    router = FreeLLMRouter(tmp_path, "LIVE_FREE", "bounded")
    router.guard.max_calls_per_lesson = 2
    router.generate_json("lesson_blueprint", "lesson", "data", topic="quadratics")
    with pytest.raises(QuotaExhaustedError):
        router.generate_json("assessment_items", "quiz", "data", topic="quadratics")
    assert http.call_count == 2


@pytest.mark.parametrize("model", ["testing/paid", "openrouter/free:free", "~testing/latest:free"])
def test_configuration_rejects_paid_or_dynamic_fallbacks(http, tmp_path, model):
    _, backup = with_fallback(tmp_path, ["quadratics"])
    path = tmp_path / "configs/llm_free.yaml"
    path.write_text(path.read_text("utf-8").replace(backup, model), "utf-8")
    with pytest.raises(ZeroBudgetViolationError):
        FreeLLMRouter(tmp_path, "LIVE_FREE", "invalid-config")
    http.assert_not_called()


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
    reply.status_code = 200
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
