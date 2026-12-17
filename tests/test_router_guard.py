"""Tests for zero-budget provider guardrails, MOCK, and REPLAY modes."""

from __future__ import annotations

from pathlib import Path

import pytest

from providers.quota_guard import ZeroBudgetGuard, ZeroBudgetViolationError
from providers.router import FreeLLMRouter


def test_guard_rejects_paid_and_non_free_models() -> None:
    root = Path(__file__).resolve().parent.parent
    guard = ZeroBudgetGuard.from_yaml(root / "configs" / "llm_free.yaml")

    guard.allow_paid = True
    with pytest.raises(ZeroBudgetViolationError):
        guard.validate_policy()

    guard.allow_paid = False
    guard.max_paid_spend_usd = 0.01
    with pytest.raises(ZeroBudgetViolationError):
        guard.validate_policy()

    guard.max_paid_spend_usd = 0.0
    with pytest.raises(ZeroBudgetViolationError):
        guard.assert_provider_allowed("openrouter", "openrouter/auto")
    with pytest.raises(ZeroBudgetViolationError):
        guard.assert_provider_allowed("openrouter", "openai/gpt-4o")


def test_router_mock_and_replay_modes_offline() -> None:
    root = Path(__file__).resolve().parent.parent
    mock_router = FreeLLMRouter(root, mode_override="MOCK")
    bp = mock_router.generate_json("lesson_blueprint", "", "")
    assert bp["mode_label"] == "MOCK"
    assert len(bp["data"]["objectives"]) >= 1

    replay_router = FreeLLMRouter(root, mode_override="REPLAY")
    rep = replay_router.generate_json("smoke_test_quadratic", "", "")
    assert rep["mode_label"] == "REPLAY (recorded real run)"
    assert rep["data"]["replay_label"] == "REPLAY (recorded real run)"
