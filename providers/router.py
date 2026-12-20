"""Mode-specific adapters. LIVE and REPLAY share a prompt-bound run format."""
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
from contextlib import closing
from typing import Any

import requests

from providers.mock_adapter import MockLLMAdapter
from providers.openrouter_adapter import InvalidCompletion, OpenRouterFreeAdapter, OpenRouterRateLimited, listed_free_models
from providers.quota_guard import ZeroBudgetGuard, ZeroBudgetViolationError
from providers.replay_adapter import ReplayLLMAdapter


class ReplayUnavailable(ValueError):
    """No matching real recording. Never substitute a mock."""


def _can_try_next_model(error: requests.HTTPError) -> bool:
    response = error.response
    if response is None:
        return False
    if response.status_code in {404, 408, 500, 502, 503, 504}:
        return True
    if response.status_code == 400:
        # NVIDIA's free endpoint may return HTTP 400 for a model outage.
        try:
            data = response.json()["error"]
            message = str(data.get("message", "")) + str((data.get("metadata") or {}).get("raw", ""))
            return re.search(r"\bDEGRADED\b", message, flags=re.IGNORECASE) is not None
        except (ValueError, KeyError, AttributeError, TypeError):
            return False
    return False


class FreeLLMRouter:
    def __init__(self, root_dir: Path, mode_override: str | None = None, run_id: str = "",
                 record: bool = False) -> None:
        self.root_dir = root_dir
        self.guard = ZeroBudgetGuard.from_yaml(root_dir / "configs" / "llm_free.yaml")
        if mode_override is not None:
            self.guard.mode = mode_override
        self.guard.validate_policy()
        if run_id and not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", run_id):
            raise ValueError("Invalid run ID.")
        self.guard.run_id = run_id
        self.guard.ledger = root_dir / "logs" / "quota.sqlite"
        self.record = record
        self.recordings = root_dir / "logs" / "replays" / run_id

    def prompt_version(self, task: str) -> int:
        if self.guard.mode != "REPLAY":
            return 1 if task == "topic_parameters" else 3
        try:
            entry = json.loads((self.recordings / (task + ".json")).read_text("utf-8"))
            return entry.get("prompt_version", 1)
        except (OSError, ValueError, AttributeError) as exc:
            raise ReplayUnavailable("REPLAY_UNAVAILABLE: missing or invalid recording.") from exc

    def _matches_recording(self, entry, task):
        if "record_hash" in entry or "run_id" in entry:
            data = {k: v for k, v in entry.items() if k != "record_hash"}
            return (entry.get("run_id") == self.guard.run_id and entry.get("task") == task
                    and entry.get("record_hash") == sha256(json.dumps(data, sort_keys=True).encode()).hexdigest())
        # Earlier local captures have no embedded run ID. Check their provider receipt instead.
        if not self.guard.ledger.is_file():
            return False
        with closing(sqlite3.connect(self.guard.ledger.as_uri() + "?mode=ro", uri=True)) as db:
            receipts = db.execute("SELECT metrics FROM calls WHERE run=? AND metrics IS NOT NULL",
                                  (self.guard.run_id,))
            return any(all(entry.get(k) == v for k, v in json.loads(row[0]).items()) for row in receipts)

    def _matches_replay_model(self, entry, task: str) -> bool:
        model = entry.get("model_id")
        provider = self.guard.providers["openrouter"]
        previous = provider.get("replay_model_ids", [])
        if (not isinstance(model, str) or not model.endswith(":free")
                or not isinstance(previous, list) or model not in (*self.guard.openrouter_models(), *previous)):
            return False
        # Older captures are single-model. New pairs are bound by run, prompt and routing version.
        sibling = {"lesson_blueprint": "assessment_items", "assessment_items": "lesson_blueprint"}.get(task)
        if sibling:
            path = self.recordings / (sibling + ".json")
            if path.is_file():
                recorded = json.loads(path.read_text("utf-8"))
                return isinstance(recorded, dict) and (recorded.get("model_id") == model or (
                    entry.get("routing_version") == recorded.get("routing_version") == 1
                    and self._matches_recording(recorded, sibling)))
        return True

    def _live_completion(self, system_prompt, user_prompt, topic, validate):
        models = listed_free_models(self.guard, self.guard.openrouter_models(topic))
        if not models:
            raise ZeroBudgetViolationError("No qualified OpenRouter model has confirmed zero pricing.")
        for index, model in enumerate(models):
            adapter = OpenRouterFreeAdapter(self.guard, self.root_dir / ".env", model_id=model)
            last = index == len(models) - 1
            try:
                return adapter.chat_json(system_prompt, user_prompt, max_tokens=4096, validate=validate)
            except requests.HTTPError as exc:
                if last or not _can_try_next_model(exc):
                    raise
            except (InvalidCompletion, OpenRouterRateLimited, requests.Timeout, requests.ConnectionError,
                    requests.exceptions.ChunkedEncodingError):
                if last:
                    raise

    def generate_json(self, task: str, system_prompt: str, user_prompt: str, *,
                      topic: str = "", validate=None) -> dict[str, Any]:
        mode = self.guard.mode
        fixtures = self.root_dir / "tests" / "fixtures"
        if task == "smoke_test_quadratic" and mode == "REPLAY":
            replay = ReplayLLMAdapter(fixtures / "replay_smoke_run.json")
            return {"mode_label": "REPLAY (recorded real run)", "data": replay.get_record(task)}
        if task not in {"lesson_blueprint", "assessment_items", "topic_parameters"}:
            raise ValueError(f"Unknown task: {task}")
        if mode == "MOCK":
            if task == "topic_parameters":
                raise ValueError("Use the curated sample for offline topic parameters.")
            mock = MockLLMAdapter(fixtures / "mock_lesson_fixture.json")
            data = mock.get_blueprint() if task == "lesson_blueprint" else mock.get_items()
            return {"mode_label": "MOCK", "data": data}

        fingerprint = sha256(json.dumps([task, system_prompt, user_prompt]).encode()).hexdigest()
        path = self.recordings / (task + ".json")
        if mode == "REPLAY":
            if not self.guard.run_id or not path.is_file():
                raise ReplayUnavailable(f"REPLAY_UNAVAILABLE: no recorded {task} for this run.")
            try:
                entry = json.loads(path.read_text("utf-8"))
                bound = isinstance(entry, dict) and self._matches_recording(entry, task)
                model_matches = bound and self._matches_replay_model(entry, task)
            except (ValueError, sqlite3.Error, OSError) as exc:
                raise ReplayUnavailable("REPLAY_UNAVAILABLE: unreadable recording.") from exc
            if (not model_matches or entry.get("input_hash") != fingerprint
                    or entry.get("status_code") != 200 or entry.get("error") is not None
                    or entry.get("mode_label") != "LIVE_FREE" or not entry.get("request_id")
                    or entry.get("estimated_cost_usd") != 0 or not isinstance(entry.get("data"), dict)):
                raise ReplayUnavailable("REPLAY_UNAVAILABLE: incompatible prompt, model or metadata.")
            return {**entry, "mode_label": "REPLAY (recorded real run)"}

        if self.record and path.exists():
            raise ValueError("Recording already exists. Choose a new run ID.")
        resp = self._live_completion(system_prompt, user_prompt, topic, validate)
        result = {**asdict(resp.metrics), "mode_label": mode, "input_hash": fingerprint,
                  "data": resp.parsed_json}
        if self.record:
            result.update(run_id=self.guard.run_id, task=task, prompt_version=self.prompt_version(task), routing_version=1)
            result["record_hash"] = sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()
            self.recordings.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8") as out:
                json.dump(result, out, ensure_ascii=False)
        return result
