"""Offline judge isolation, injected-error gate and public evidence checks."""
from concurrent.futures import Future
import json
from pathlib import Path
from queue import SimpleQueue
import socket
import subprocess
import sys
from types import SimpleNamespace

import pytest

from app import judge_progress
from docs import release_receipt
from studio import reviews, service

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("mode", ["LIVE_FREE", "REPLAY", "LIVE", ""])
def test_launcher_refuses_other_modes_before_creating_files(monkeypatch, tmp_path, mode):
    monkeypatch.setenv("VERILESSON_JUDGE_ONLY", "1")
    monkeypatch.setattr(service, "ARTIFACTS", tmp_path)
    with pytest.raises(service.StudioError, match="offline"):
        service.generate(dict(mode=mode, topic="quadratics"))
    assert not list(tmp_path.iterdir())


def test_offline_setting_is_process_local(monkeypatch):
    monkeypatch.delenv("VERILESSON_JUDGE_ONLY", raising=False)
    assert not service.judge_only()
    with pytest.raises(service.StudioError, match="offline"):
        service.generate(dict(mode="LIVE_FREE"), progress=lambda _: None)


def test_injected_judge_run_never_unlocks(tmp_path, monkeypatch):
    monkeypatch.setattr(reviews, "REVIEW_STORE", tmp_path / "reviews.sqlite")
    monkeypatch.setenv("VERILESSON_JUDGE_ONLY", "1")

    def sample(form):
        assert form == dict(mode="MOCK", topic="quadratics", inject=True)
        return service.open_lesson(service.ARTIFACTS / "repair_demo")

    monkeypatch.setattr(service, "generate", sample)
    demo = service.generate_judge_lesson("challenge")
    assert demo["judge_demo"] and demo["report"]["usage"]["calls"] == 0
    event, = [r for r in demo["lesson"]["recovery"] if r["injected"]]
    assert [(s["answer"], s["status"]) for s in event["steps"]] == [
        ("-7", "COMPUTATION_FAIL"), ("25", "COMPUTATION_PASS")]
    review = service.review_data(demo)
    assert not review["ready"] and "Injected test case. Demo only." in review["blockers"]
    args = dict(version=demo["version"], scope=review["scope"])
    with pytest.raises(service.StudioError, match="warnings"):
        service.review_content(demo, dict(args, target="lesson", decision="approved"))
    with pytest.raises(service.StudioError, match="Complete"):
        service.teaching_download(demo, args)


def test_challenge_rejects_missing_injection(monkeypatch):
    monkeypatch.setattr(service, "generate", lambda _: service.open_lesson(service.ARTIFACTS))
    with pytest.raises(service.StudioError, match="requested demonstration"):
        service.generate_judge_lesson("challenge")


def test_progress_and_failed_job_preserve_active_lesson():
    future, updates = Future(), SimpleQueue()
    state = SimpleNamespace(judge_job=(future, updates, [], {"nonce": "1"}), lessons=["initial"], active=0)
    updates.put({"server": "planner", "tool": "generate_lesson_blueprint"})
    assert judge_progress(state)[0]["server"] == "planner"
    future.set_exception(RuntimeError("internal details"))
    assert judge_progress(state) is None and not hasattr(state, "judge_job")
    assert state.lessons == ["initial"] and state.active == 0
    assert state.response["error"] and "internal details" not in state.response["error"]


def test_receipt_detects_mismatch_and_rejects_extra_files(monkeypatch):
    expected = [{"path": path, "sha256": "a" * 64} for path in release_receipt.PUBLIC]
    monkeypatch.setattr(release_receipt, "artifacts", lambda _: expected)
    for rows in (expected[:-1], expected + [{"path": "private"}], [{**expected[0], "sha256": "b"}] + expected[1:]):
        with pytest.raises(ValueError):
            release_receipt.verify(dict(testedCommit="dummy", artifacts=rows))
    assert release_receipt.verify(dict(testedCommit="dummy", artifacts=expected)) == 5


def test_receipt_rejects_crlf_drift(tmp_path, monkeypatch):
    monkeypatch.setattr(release_receipt, "ROOT", tmp_path)
    monkeypatch.setattr(release_receipt.subprocess, "check_output", lambda *args, **kwargs: b"caption\n")
    for name in release_receipt.PUBLIC:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"caption\n")
    sha = "0" * 40
    assert len(release_receipt.artifacts(sha)) == 5
    (tmp_path / release_receipt.PUBLIC[-1]).write_bytes(b"caption\r\n")
    with pytest.raises(ValueError, match="line endings"):
        release_receipt.artifacts(sha)


def test_qa_denominators_come_from_cohorts():
    reports = [json.loads((ROOT / "eval" / name).read_text("utf-8"))
               for name in ("phase4_summary.json", "extension_summary.json")]
    qa = (ROOT / "docs/review_scenario13_qa.md").read_text("utf-8")
    for group, count in (("metrics", 22), ("on_common_complete_drafts", 20)):
        totals = [sum(r[group]["C"][field] for r in reports)
                  for field in ("correct", "questions", "matching", "links")]
        keys, questions, matches, links = totals
        assert links == count * 10
        assert f"**{keys}/{questions}**" in qa and f"**{matches}/{links}**" in qa


@pytest.mark.skipif(sys.platform != "win32", reason="Windows batch wrapper")
def test_explicit_occupied_port_fails_without_claiming_another_server():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen()
        result = subprocess.run([ROOT / "competition/phase5/run_judge_demo.bat", "-NoBrowser",
                                 "-Port", str(sock.getsockname()[1])], capture_output=True, timeout=20)
        assert result.returncode and b"unavailable" in result.stderr
        assert b"Judge Demo is ready" not in result.stdout
