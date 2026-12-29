"""Report-schema gate tests for e2e-report.json artifacts (W2)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "validate_report.py"
ARTIFACT = (
    REPO
    / "docs"
    / "plan"
    / "gate-reports"
    / "artifacts"
    / "w1-python-hello"
    / "e2e-report.json"
)


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )


def test_checked_in_w1_report_passes() -> None:
    r = run("--report", str(ARTIFACT))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "PASS report" in r.stdout


def test_fake_green_true_is_rejected(tmp_path: Path) -> None:
    data = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    data["gate"]["fake_green"] = True
    p = tmp_path / "r.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    r = run("--report", str(p))
    assert r.returncode == 1
    assert "fake_green" in (r.stdout + r.stderr)


def test_gate_pass_with_failing_required_stage_is_rejected(tmp_path: Path) -> None:
    data = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    for s in data["stages"]:
        if s["name"] == "blood-check":
            s["status"] = "FAIL"
    p = tmp_path / "r.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    r = run("--report", str(p))
    assert r.returncode == 1
    assert "blood-check" in (r.stdout + r.stderr)


def test_blood_test_zero_executed_is_rejected(tmp_path: Path) -> None:
    data = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    for s in data["stages"]:
        if s["name"] == "blood-test":
            s["evidence"]["stdout"] = (
                "ok listed=0 picked=0 executed=0 passed=0 failed=0 skipped=0 refused=0\n"
            )
    p = tmp_path / "r.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    r = run("--report", str(p))
    assert r.returncode == 1
    assert "executed" in (r.stdout + r.stderr).lower()
