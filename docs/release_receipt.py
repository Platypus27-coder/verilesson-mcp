"""Verify the public receipt against both Git objects and the local checkout."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ROOT / "docs/release_receipt.json"
PUBLIC = (
    "competition/phase5/run_judge_demo.bat",
    "competition/phase5/run_judge_demo.ps1",
    "competition/phase5/VeriLesson-Pitch.pptx",
    "competition/phase5/VeriLesson-Competition-Demo.mp4",
    "competition/phase5/VeriLesson-Competition-Demo.en.srt",
)


def artifacts(commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Expected a full Git commit ID")
    rows = []
    for name in PUBLIC:
        blob = subprocess.check_output(["git", "cat-file", "blob", f"{commit}:{name}"], cwd=ROOT)
        if blob != (ROOT / name).read_bytes():
            raise ValueError(f"Checkout differs from tested Git bytes for {name}. Check line endings.")
        rows.append({"path": name, "sha256": sha256(blob).hexdigest()})
    return rows


def verify(receipt):
    expected = artifacts(receipt["testedCommit"])
    if receipt["artifacts"] != expected:
        raise ValueError("Receipt does not match the five public artifacts")
    return len(expected)


if __name__ == "__main__":
    receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
    print(f'{verify(receipt)} public artifacts match Git and checkout at {receipt["testedCommit"]}.')
