"""Explicitly labeled REPLAY adapter for recorded real cloud LLM runs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class ReplayLLMAdapter:
    """Serves recorded outputs from prior real runs, always tagged as REPLAY."""

    def __init__(self, replay_path: Path) -> None:
        self.replay_path = replay_path
        self._data: dict[str, Any] = json.loads(replay_path.read_text(encoding="utf-8"))

    def get_record(self, key: str) -> dict[str, Any]:
        entry = dict(self._data[key])
        entry["replay_label"] = "REPLAY (recorded real run)"
        return entry
