import csv
from pathlib import Path

import pytest

from eval.teacher_pilot import ISSUE_FIELDS, SESSION_FIELDS, analyse

TEMPLATES = Path(__file__).resolve().parents[1] / "competition" / "phase5" / "pilot"


def write_csv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def test_empty_public_templates_have_no_measurements():
    result = analyse(TEMPLATES / "sessions_template.csv", TEMPLATES / "issues_template.csv")
    assert result["time"]["acceptance"] == {"pairs": 0, "median_verilesson_minus_baseline_s": None}
    assert result["time"]["first_draft"]["pairs"] == 0
    assert result["errors"]["first"]["reviewed_pairs"] == 0


def test_paired_timing_filters_failed_and_offline_runs(tmp_path):
    sessions = write_csv(tmp_path / "sessions.csv", SESSION_FIELDS, [
        ("T001", "S1", 1, "Q1", "BASELINE", "LIVE", "same", 150, 650, "ACCEPTED", 1, 1, 1),
        ("T001", "S1", 2, "Q2", "VERILESSON", "LIVE", "same", 200, 500, "ACCEPTED", 1, 1, 1),
        ("T002", "S2", 1, "Q1", "VERILESSON", "LIVE", "same", 280, 1500, "TIME_LIMIT", 1, 1, 0),
        ("T002", "S2", 2, "Q2", "BASELINE", "LIVE", "other", 200, 720, "ACCEPTED", 1, 1, 1),
        ("T003", "S3", 1, "Q2", "BASELINE", "LIVE", "same", 410, 770, "ACCEPTED", 1, 1, 1),
        ("T003", "S3", 2, "Q1", "VERILESSON", "REPLAY", "same", 5, 100, "ACCEPTED", 1, 1, 1),
        ("T004", "S4", 1, "Q2", "VERILESSON", "LIVE", "same", "", 40, "TECHNICAL_FAILURE", 1, 0, 0),
    ])
    issues = write_csv(tmp_path / "issues.csv", ISSUE_FIELDS, [
        ("T001", 1, "first", "E1", "KEY", "CRITICAL"),
        ("T001", 1, "final", "E1", "KEY", "CRITICAL"),
        ("T002", 1, "first", "E1", "DESIGN", "MINOR"),
        ("T002", 2, "final", "E2", "SOURCE", "MINOR"),
        ("T003", 2, "first", "E1", "MATH", "CRITICAL"),
    ])
    report = analyse(sessions, issues)
    assert report["time"]["acceptance"] == {"pairs": 1, "median_verilesson_minus_baseline_s": -150}
    assert report["time"]["first_draft"] == {"pairs": 2, "median_verilesson_minus_baseline_s": 65}
    assert report["live_status_counts"]["VERILESSON"] == {"ACCEPTED": 1, "TIME_LIMIT": 1, "TECHNICAL_FAILURE": 1}
    assert report["non_live_rows"] == report["different_model_pairs"] == 1
    assert report["errors"]["first"] == {"reviewed_pairs": 2,
                                       "BASELINE": {"total": 1, "critical": 1},
                                       "VERILESSON": {"total": 1, "critical": 0}}
    assert report["errors"]["final"] == {"reviewed_pairs": 1,
                                       "BASELINE": {"total": 1, "critical": 1},
                                       "VERILESSON": {"total": 0, "critical": 0}}


@pytest.mark.parametrize("bad_sessions", [
    [("T001", "S1", 1, "Q2", "BASELINE", "LIVE", "same", 10, 25, "ACCEPTED", 1, 0, 0)],
    [("T001", "S1", 1, "Q1", "BASELINE", "LIVE", "same", 10, 25, "ACCEPTED", 1, 0, 0)] * 2,
])
def test_rejects_wrong_task_and_duplicate_assignment(tmp_path, bad_sessions):
    sessions = write_csv(tmp_path / "sessions.csv", SESSION_FIELDS, bad_sessions)
    with pytest.raises(ValueError, match="assignment"):
        analyse(sessions, TEMPLATES / "issues_template.csv")


def test_rejects_issue_for_unreviewed_snapshot(tmp_path):
    sessions = write_csv(tmp_path / "sessions.csv", SESSION_FIELDS, [
        ("T001", "S1", 1, "Q1", "BASELINE", "LIVE", "same", 10, 25, "ACCEPTED", 1, 1, 0),
    ])
    issues = write_csv(tmp_path / "issues.csv", ISSUE_FIELDS, [
        ("T001", 1, "final", "E1", "KEY", "CRITICAL"),
    ])
    with pytest.raises(ValueError, match="review missing"):
        analyse(sessions, issues)
