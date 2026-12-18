"""Deterministic offline MOCK adapter for CI, MCP tests, and quota-free dev."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from schemas.lesson import TeacherBrief


def adapt_sample(data: dict, brief: TeacherBrief) -> None:
    """Adapt only the timing and scaffolding of the labelled offline sample."""
    if not 40 <= brief.duration_mins <= 60:
        raise ValueError("Sample lessons last 40 to 60 minutes.")
    if "activities" in data:
        data["duration_mins"] = brief.duration_mins
        extra = brief.duration_mins - 40
        durations = (5, 10 + extra // 3, 8 + extra // 3, 12 + extra - 2 * (extra // 3), 5)
        for activity, minutes in zip(data["activities"], durations, strict=True):
            activity["duration_mins"] = minutes
        practice = data["activities"][3]
        if brief.class_level == "Foundation":
            practice["teacher_actions"] = "Model a, b and c in a table. Provide a partially completed formula and pair learners for substitution checks."
            practice["student_actions"] = "Label the coefficients, substitute with brackets and check the sign of the discriminant with a partner."
            data["differentiation_strategy"] = "Use integer factors first. Supply a formula card and guide the class from the sign of Δ to the repeated-root condition."
            data["objectives"][2].update(statement="Find both parameter values for a repeated real root using Δ = 0.",
                                         evidence_ids=["EDB_202611_CP_U1_LO1_5"])
            data["challenging_areas"][1] = "Remembering both signs when solving a square equation."
        elif brief.class_level == "Extended":
            practice["teacher_actions"] = "Ask learners to justify strict inequalities and compare algebraic and graphical arguments."
            practice["student_actions"] = "Derive the parameter intervals independently and explain why neither endpoint is included."
            data["differentiation_strategy"] = "Require a proof of each boundary case. Use LO 8.3 to justify the extension and peer-check the sign diagram."
        return

    if brief.class_level == "Foundation":
        advanced = next(i for i in data["tiered_exercises"] if i["tier"] == "Advanced")
        advanced.update(
            question_text="Find k so that x^2 + kx + 4 = 0 has a repeated real root.",
            parameters=dict(a=1, b="k", c=4, param="k", required_distinct_real_roots=1),
            options=["k = 4", "k = -4", "k = -4 or k = 4", "k = 0"],
            proposed_answer="k = -4 or k = 4", evidence_ids=["EDB_202611_CP_U1_LO1_5"],
            step_by_step_solution="A repeated root needs Δ = 0. Solve k² − 16 = 0 to get k = −4 or k = 4.",
            feedback_correct="Both values give a repeated root.",
            feedback_incorrect="Use Δ = 0 and include both signs of the square root.",
        )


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
