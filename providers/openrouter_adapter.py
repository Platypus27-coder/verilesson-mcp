"""OpenRouter free-tier adapter and Gate G0 smoke test runner."""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import requests

from providers.quota_guard import (
    GuardedCallMetrics,
    QuotaExhaustedError,
    ZeroBudgetGuard,
    ZeroBudgetViolationError,
)


def listed_free_models(guard: ZeroBudgetGuard, models: tuple[str, ...]) -> tuple[str, ...]:
    """Keep only configured IDs whose current public prices are all zero."""
    for model_id in models:
        guard.assert_provider_allowed("openrouter", model_id)
    response = requests.get("https://openrouter.ai/api/v1/models", timeout=20, allow_redirects=False)
    response.raise_for_status()
    if response.status_code != 200:
        raise ZeroBudgetViolationError("OpenRouter pricing could not be verified.")
    prices_by_model = {entry["id"]: entry.get("pricing") for entry in response.json()["data"]}

    def confirmed_free(prices):
        return (isinstance(prices, dict) and {"prompt", "completion"} <= prices.keys()
                and all(type(x) in (int, float, str) and re.fullmatch(r"0(?:\.0+)?", str(x))
                        for x in prices.values()))

    return tuple(model for model in models if confirmed_free(prices_by_model.get(model)))


def check_free_catalog(guard: ZeroBudgetGuard) -> None:
    """Check the primary model for single-model smoke tests and benchmarks."""
    if not listed_free_models(guard, (guard.providers["openrouter"]["model_id"],)):
        raise ZeroBudgetViolationError("Free model not listed or pricing not confirmed.")


class OpenRouterRateLimited(QuotaExhaustedError):
    """The remote endpoint returned HTTP 429."""


class InvalidCompletion(ValueError):
    """An allowed zero-cost completion did not contain the requested data."""


def load_dotenv_file(env_path: Path) -> None:
    """Populate os.environ from a local .env file without overriding existing env vars."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def extract_json_object(text: str) -> dict[str, Any]:
    """Parse a JSON object from raw text or a fenced ```json block."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            raise
        parsed = json.loads(match.group(0))
    if not isinstance(parsed, dict):
        raise ValueError("Expected a JSON object from model response.")
    return parsed


@dataclass
class OpenRouterResponse:
    """Result of a single guarded OpenRouter chat completion call."""

    parsed_json: dict[str, Any]
    raw_content: str
    metrics: GuardedCallMetrics
    rate_limit_headers: dict[str, str]


class OpenRouterFreeAdapter:
    """Calls OpenRouter chat completions strictly for allowlisted ':free' models."""

    def __init__(self, guard: ZeroBudgetGuard, env_path: Path | None = None, *, model_id: str | None = None) -> None:
        if env_path is not None:
            load_dotenv_file(env_path)
        self.guard = guard
        self.cfg = guard.providers.get("openrouter", {})
        self.model_id = model_id if model_id is not None else str(self.cfg.get("model_id", ""))
        self.base_url = str(self.cfg.get("base_url", "https://openrouter.ai/api/v1")).rstrip("/")
        if self.base_url != "https://openrouter.ai/api/v1":
            raise ZeroBudgetViolationError("Unexpected OpenRouter API host.")
        self.guard.assert_provider_allowed("openrouter", self.model_id)

        api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("OPENROUTER_API_KEY is missing from environment/.env.")
        self._api_key = api_key

    def chat_json(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 512,
        temperature: float = 0.0,
        timeout_seconds: int | None = None,
        validate=None,
    ) -> OpenRouterResponse:
        """Issue one guarded JSON-oriented request; never spin-retry on 403/429."""
        if self.guard.mode != "LIVE_FREE":
            raise ZeroBudgetViolationError(
                f"Refusing live API call while llm.mode={self.guard.mode}."
            )
        self.guard.assert_provider_allowed("openrouter", self.model_id)
        if not system_prompt.strip() or not user_prompt.strip():
            raise ValueError("Both prompts are required.")

        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "X-Title": "VeriLesson MCP",
        }
        payload: dict[str, Any] = {
            "model": self.model_id,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "provider": {"max_price": {"prompt": 0, "completion": 0, "request": 0}},
        }
        settings = self.cfg.get("fallback_models", {}).get(self.model_id, {})
        if not settings.get("default_reasoning"):
            payload["reasoning"] = {"enabled": False}

        with self.guard.reservation(self.model_id, max_tokens) as metrics:
            start = time.perf_counter()
            try:
                resp = requests.post(f"{self.base_url}/chat/completions", headers=headers,
                                     json=payload, timeout=timeout_seconds or self.guard.timeout,
                                     allow_redirects=False)
                metrics.status_code = resp.status_code
                metrics.request_id = resp.headers.get("x-request-id")
                if resp.status_code == 429:
                    raise OpenRouterRateLimited("HTTP 429 from OpenRouter.")
                if resp.status_code in (402, 403):
                    raise QuotaExhaustedError(f"HTTP {resp.status_code}. Stop or replay explicitly.")
                resp.raise_for_status()
                try:
                    if resp.status_code != 200:
                        raise ValueError("Unexpected HTTP success status.")
                    body = resp.json()
                    usage = body.get("usage") or {}
                    if not isinstance(usage, dict):
                        raise ValueError("Malformed usage.")
                except (AttributeError, ValueError) as exc:
                    raise ZeroBudgetViolationError("Could not confirm billing on the provider response.") from exc
                metrics.request_id = body.get("id") or metrics.request_id
                metrics.model_id = body.get("model", "")
                metrics.prompt_tokens = usage.get("prompt_tokens")
                metrics.completion_tokens = usage.get("completion_tokens")
                metrics.total_tokens = usage.get("total_tokens")
                cost = usage.get("cost")
                if type(cost) not in (int, float):
                    raise ZeroBudgetViolationError("Unknown cost. Stop to confirm billing.")
                metrics.estimated_cost_usd = float(cost)
                if metrics.model_id != self.model_id or cost != 0 or not isinstance(metrics.request_id, str) or not metrics.request_id:
                    raise ZeroBudgetViolationError("Unexpected model, cost or request ID.")
                try:
                    content = body["choices"][0]["message"]["content"]
                    parsed = extract_json_object(content)
                    if validate is not None:
                        validate(parsed)
                except (ValueError, ArithmeticError, AttributeError, KeyError, IndexError, TypeError):
                    raise InvalidCompletion("The model response did not pass the lesson input checks.") from None
                limits = {k: v for k, v in resp.headers.items()
                          if k.lower().startswith("x-ratelimit") or k.lower() == "retry-after"}
                return OpenRouterResponse(parsed, content, metrics, limits)
            finally:
                metrics.elapsed_ms = int((time.perf_counter() - start) * 1000)


def run_smoke_test() -> None:
    """Run one small JSON smoke test aligned with V3 Section 3.1 checklist."""
    root = Path(__file__).resolve().parent.parent
    guard = ZeroBudgetGuard.from_yaml(root / "configs" / "llm_free.yaml")
    from uuid import uuid4
    guard.ledger = root / "logs" / "quota.sqlite"
    guard.run_id = uuid4().hex
    adapter = OpenRouterFreeAdapter(guard=guard, env_path=root / ".env")

    system_prompt = (
        "You are a mathematics curriculum assistant. "
        "Return ONLY a valid JSON object matching the requested keys, no extra prose."
    )
    user_prompt = (
        "Return a JSON object with keys: "
        "'topic' (string), 'equation' (string), 'discriminant_expression' (string), "
        "'condition_two_distinct_real_roots' (string) "
        "for the equation x^2 + k*x + (k + 3) = 0."
    )

    result = adapter.chat_json(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        max_tokens=400,
        temperature=0.0,
    )
    output = {
        "metrics": {
            "provider": result.metrics.provider,
            "model_id": result.metrics.model_id,
            "mode": result.metrics.mode,
            "request_id": result.metrics.request_id,
            "status_code": result.metrics.status_code,
            "elapsed_ms": result.metrics.elapsed_ms,
            "prompt_tokens": result.metrics.prompt_tokens,
            "completion_tokens": result.metrics.completion_tokens,
            "total_tokens": result.metrics.total_tokens,
            "estimated_cost_usd": result.metrics.estimated_cost_usd,
        },
        "rate_limit_headers": result.rate_limit_headers,
        "parsed_json": result.parsed_json,
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run_smoke_test()
