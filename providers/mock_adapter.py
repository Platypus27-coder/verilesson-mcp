"""Deterministic offline MOCK adapter for CI, MCP tests, and quota-free dev."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class MockLLMAdapter:
    """Returns fixed schema-valid JSON fixtures without making network requests."""

    def __init__(self, fixture_path: Path) -> None:
        self.fixture_path = fixture_path
        self._data: dict[str, Any] = json.loads(fixture_path.read_text(encoding="utf-8"))

    def get_blueprint(self) -> dict[str, Any]:
        return dict(self._data["blueprint"])

    def get_items(self) -> dict[str, Any]:
        return {
            "worked_examples": list(self._data["worked_examples"]),
            "tiered_exercises": list(self._data["tiered_exercises"]),
            "diagnostics": list(self._data["diagnostics"]),
        }
