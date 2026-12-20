"""Fail-closed zero-budget guardrails and quota tracking for cloud LLM calls."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any
import json
import re
import sqlite3
from contextlib import closing, contextmanager
import yaml

PINNED_OPENROUTER_ID = re.compile(r"(?!openrouter/)[a-z0-9-]+/[a-z0-9.-]+:free")


class ZeroBudgetViolationError(RuntimeError):
    """Raised when configuration or model selection could incur paid API charges."""


class QuotaExhaustedError(RuntimeError):
    """Raised when local per-lesson call cap or remote provider quota is reached."""


@dataclass
class GuardedCallMetrics:
    """Non-sensitive telemetry recorded for each LLM invocation (no PII or secrets)."""

    provider: str
    model_id: str
    mode: str
    request_id: str | None
    status_code: int
    elapsed_ms: int
    prompt_tokens: int | None
    completion_tokens: int | None
    total_tokens: int | None
    estimated_cost_usd: float | None
    error: str | None = None
    retries: int = 0


@dataclass
class ZeroBudgetGuard:
    """Enforces V3 zero-budget rules: allowlisted free models only, no paid fallback."""

    mode: str
    allow_paid: bool
    max_paid_spend_usd: float
    max_calls_per_lesson: int
    max_concurrent_requests: int
    failure_policy: str
    providers: dict[str, dict[str, Any]]
    calls_used: int = 0
    run_id: str = ""
    ledger: Path | None = None
    timeout: int = 45
    output_budget: int = 24576
    max_repairs: int = 2
    history: list[GuardedCallMetrics] = field(default_factory=list)

    @classmethod
    def from_yaml(cls, config_path: Path) -> ZeroBudgetGuard:
        """Load and immediately validate zero-budget constraints from YAML config."""
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        llm_cfg = raw.get("llm", {})
        guard = cls(
            timeout=int(llm_cfg.get("request_timeout_seconds", 45)),
            output_budget=int(llm_cfg.get("max_output_tokens_per_lesson", 24576)),
            max_repairs=llm_cfg.get("max_repair_attempts_per_item", 2),
            mode=str(llm_cfg.get("mode", "MOCK")),
            allow_paid=bool(llm_cfg.get("allow_paid", False)),
            max_paid_spend_usd=float(llm_cfg.get("max_paid_spend_usd", 0.0)),
            max_calls_per_lesson=int(llm_cfg.get("max_calls_per_lesson", 6)),
            max_concurrent_requests=int(llm_cfg.get("max_concurrent_requests", 1)),
            failure_policy=str(llm_cfg.get("failure_policy", "STOP_OR_REPLAY")),
            providers=dict(llm_cfg.get("providers", {})),
        )
        guard.validate_policy()
        return guard

    def validate_policy(self) -> None:
        """Fail closed if any setting permits paid usage."""
        if self.allow_paid:
            raise ZeroBudgetViolationError("allow_paid must remain false in V3 prototype.")
        if self.max_paid_spend_usd != 0.0:
            raise ZeroBudgetViolationError("max_paid_spend_usd must be 0.0.")
        if type(self.max_repairs) is not int or not 0 <= self.max_repairs <= 2:
            raise ZeroBudgetViolationError("Expected zero to two repairs per item.")
        if not 1 <= self.max_calls_per_lesson <= 6 or self.max_concurrent_requests != 1:
            raise ZeroBudgetViolationError("Expected at most six sequential calls per lesson.")
        if self.mode not in {"LIVE_FREE", "MOCK", "REPLAY"}:
            raise ZeroBudgetViolationError(f"Unsupported llm.mode: {self.mode}")
        provider = self.providers.get("openrouter", {})
        fallbacks = provider.get("fallback_models", {})
        if not isinstance(fallbacks, dict) or provider.get("model_id") in fallbacks:
            raise ZeroBudgetViolationError("Expected distinct fallback models with qualified topics.")
        per_topic = Counter()
        for model, settings in fallbacks.items():
            if not isinstance(model, str) or not PINNED_OPENROUTER_ID.fullmatch(model):
                raise ZeroBudgetViolationError("Every fallback must be a pinned :free model ID.")
            topics = settings.get("topics") if isinstance(settings, dict) else None
            if (not isinstance(topics, list) or not topics or any(
                    not isinstance(topic, str) or not re.fullmatch(r"[a-z][a-z0-9_-]*", topic) for topic in topics)
                    or type(settings.get("default_reasoning", False)) is not bool):
                raise ZeroBudgetViolationError("Each fallback requires qualified topics and valid reasoning settings.")
            per_topic.update(set(topics))
        if any(count > 2 for count in per_topic.values()):
            raise ZeroBudgetViolationError("At most two free fallbacks are allowed per topic.")

    def openrouter_models(self, topic: str | None = None) -> tuple[str, ...]:
        provider = self.providers["openrouter"]
        return (provider["model_id"], *(model for model, settings in provider.get("fallback_models", {}).items()
                                         if topic is None or topic in settings["topics"]))

    def assert_provider_allowed(self, provider: str, model_id: str) -> None:
        """Ensure the target provider and model are explicitly allowlisted as free."""
        self.validate_policy()
        cfg = self.providers.get(provider)
        if not cfg or not cfg.get("enabled", False):
            raise ZeroBudgetViolationError(f"Provider '{provider}' is not enabled in config.")
        configured_model = str(cfg.get("model_id", ""))
        if not configured_model or configured_model == "SET_VERIFIED_FREE_MODEL_ID":
            raise ZeroBudgetViolationError(f"Provider '{provider}' has no verified model_id.")
        allowed = self.openrouter_models() if provider == "openrouter" else (configured_model,)
        if model_id not in allowed:
            raise ZeroBudgetViolationError(
                f"Model '{model_id}' is outside the pinned free model list."
            )
        if provider == "openrouter" and not PINNED_OPENROUTER_ID.fullmatch(model_id):
            raise ZeroBudgetViolationError(f"OpenRouter model '{model_id}' must be a pinned ':free' ID.")

    def acquire_call_slot(self) -> None:
        """Reserve one call slot before issuing a network request (counts failed calls too)."""
        if self.calls_used >= self.max_calls_per_lesson:
            raise QuotaExhaustedError(
                f"Reached max_calls_per_lesson ({self.max_calls_per_lesson})."
            )
        self.calls_used += 1

    def record(self, metrics: GuardedCallMetrics) -> None:
        """Append call metrics after verifying estimated cost is zero."""
        self.history.append(metrics)
        if metrics.estimated_cost_usd is not None and metrics.estimated_cost_usd != 0.0:
            raise ZeroBudgetViolationError(
                f"Non-zero cost reported ({metrics.estimated_cost_usd}); halting."
            )

    @contextmanager
    def reservation(self, model: str, tokens: int):
        """Durably reserve a slot before HTTP. A crashed run stays blocked."""
        if not self.ledger or not self.run_id:
            raise ZeroBudgetViolationError("LIVE_FREE requires a shared lesson run ID.")
        self.assert_provider_allowed("openrouter", model)
        self.ledger.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.ledger, timeout=5)) as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS calls(
                run TEXT, model TEXT, slot INTEGER, tokens INTEGER, metrics TEXT,
                PRIMARY KEY(run, slot))""")
            conn.execute("BEGIN IMMEDIATE")
            existing = conn.execute("SELECT model, tokens, metrics FROM calls WHERE run=?", (self.run_id,)).fetchall()
            allowed = self.openrouter_models()
            if (tokens < 1 or sum(row[1] for row in existing) + tokens > self.output_budget
                    or any(old_model not in allowed or receipt is None
                           for old_model, _, receipt in existing)):
                raise QuotaExhaustedError("Busy lesson, unexpected model or exhausted output budget.")
            if any(json.loads(receipt).get("error") == ZeroBudgetViolationError.__name__
                   for _, _, receipt in existing):
                raise ZeroBudgetViolationError("The lesson stopped after a budget or model check failed.")
            self.calls_used = len(existing)
            self.acquire_call_slot()
            slot = self.calls_used
            conn.execute("INSERT INTO calls VALUES (?,?,?,?,NULL)", (self.run_id, model, slot, tokens))
            conn.commit()
            metrics = GuardedCallMetrics("openrouter", model, self.mode, None, 0, 0, None, None, None, None)
            try:
                yield metrics
            except Exception as exc:
                metrics.error = type(exc).__name__
                raise
            finally:
                conn.execute("UPDATE calls SET metrics=? WHERE run=? AND slot=?",
                             (json.dumps(asdict(metrics)), self.run_id, slot))
                conn.commit()
                self.record(metrics)
