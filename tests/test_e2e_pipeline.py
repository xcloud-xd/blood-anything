"""E2E pipeline tests for blood-anything (W1).

RED before implementation: stub returns exit 2 / NOT_IMPLEMENTED.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "run_blood_e2e.py"
BLOOD = Path(
    os.environ.get(
        "BLOOD_BIN",
        r"C:\Users\Xcloud\AppData\Local\Temp\blood-anything\blood-0.0.26\bin\blood.exe",
    )
)
import pytest


def _require_blood() -> None:
    if not BLOOD.exists():
        pytest.skip(f"blood binary not found: {BLOOD} (set BLOOD_BIN)")


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd, cwd=cwd or REPO, capture_output=True, text=True, check=False
    )


def test_e2e_python_hello_produces_passing_report(tmp_path: Path) -> None:
    _require_blood()
    out = tmp_path / "out"
    cmd = [
        sys.executable,
        str(SCRIPT),
        "--source",
        "fixtures/python/hello_cli",
        "--case",
        "cases/python-hello",
        "--blood",
        str(BLOOD),
        "--out",
        str(out),
    ]
    r = run(cmd)
    assert r.returncode == 0, (
        f"expected exit 0, got {r.returncode}\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    )

    report_path = out / "e2e-report.json"
    assert report_path.exists(), (
        f"missing report: {report_path}\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    )
    report = json.loads(report_path.read_text(encoding="utf-8"))

    assert report["status"] == "PASS"
    assert report["gate"]["pass"] is True
    assert report["gate"]["fake_green"] is False

    stages = {s["name"]: s for s in report["stages"]}
    assert stages["record-source"]["status"] == "PASS"
    assert stages["blood-check"]["status"] == "PASS"
    assert stages["blood-test"]["status"] == "PASS"
    # native run may be BLOCKED when no clang; must be reported honestly
    assert stages["blood-run"]["status"] in {"PASS", "BLOCKED"}
    assert stages["diff-gate"]["status"] == "PASS"

    # evidence must include commands + exit codes
    for name in ["record-source", "blood-check", "blood-test", "diff-gate"]:
        ev = stages[name].get("evidence")
        assert ev, f"missing evidence for {name}"
        assert "exit_code" in ev or "commands" in ev


def test_e2e_python_calc_floor_trap_produces_passing_report(
    tmp_path: Path,
) -> None:
    _require_blood()
    out = tmp_path / "out"
    cmd = [
        sys.executable,
        str(SCRIPT),
        "--source",
        "fixtures/python/calc_cli",
        "--case",
        "cases/python-calc",
        "--blood",
        str(BLOOD),
        "--out",
        str(out),
    ]
    r = run(cmd)
    assert r.returncode == 0, (
        f"expected exit 0, got {r.returncode}\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    )
    report = json.loads((out / "e2e-report.json").read_text(encoding="utf-8"))
    assert report["status"] == "PASS"
    assert report["gate"]["pass"] is True
    assert report["gate"]["fake_green"] is False
    stages = {s["name"]: s for s in report["stages"]}
    assert stages["record-source"]["status"] == "PASS"
    assert stages["blood-check"]["status"] == "PASS"
    assert stages["blood-test"]["status"] == "PASS"
    assert stages["blood-run"]["status"] in {"PASS", "BLOCKED"}
    assert stages["diff-gate"]["status"] == "PASS"
    assert stages["record-source"]["evidence"]["cases_passed"] == 4


def _load_module():
    import importlib.util

    spec = importlib.util.spec_from_file_location("run_blood_e2e", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_blood_test_status_requires_executed_tests() -> None:
    mod = _load_module()
    assert (
        mod.blood_test_status(
            0, "ok listed=0 picked=0 executed=0 passed=0 failed=0 skipped=0 refused=0\n"
        )
        == "FAIL"
    )
    assert (
        mod.blood_test_status(
            0, "ok listed=0 picked=4 executed=4 passed=4 failed=0 skipped=0 refused=0\n"
        )
        == "PASS"
    )
    assert (
        mod.blood_test_status(
            0, "ok listed=0 picked=4 executed=4 passed=3 failed=1 skipped=0 refused=0\n"
        )
        == "FAIL"
    )
    assert (
        mod.blood_test_status(
            1, "ok listed=0 picked=4 executed=4 passed=4 failed=0 skipped=0 refused=0\n"
        )
        == "FAIL"
    )


def test_case_output_ok_compares_stderr_too() -> None:
    mod = _load_module()
    expect = {"exit_code": 0, "stdout": "x\n", "stderr": "warn\n"}
    assert mod.case_output_ok(0, "x\n", "warn\n", expect) is True
    assert mod.case_output_ok(0, "x\n", "", expect) is False


def test_e2e_python_tally_error_and_order_produces_passing_report(
    tmp_path: Path,
) -> None:
    _require_blood()
    out = tmp_path / "out"
    cmd = [
        sys.executable,
        str(SCRIPT),
        "--source",
        "fixtures/python/tally_cli",
        "--case",
        "cases/python-tally",
        "--blood",
        str(BLOOD),
        "--out",
        str(out),
    ]
    r = run(cmd)
    assert r.returncode == 0, (
        f"expected exit 0, got {r.returncode}\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    )
    report = json.loads((out / "e2e-report.json").read_text(encoding="utf-8"))
    assert report["status"] == "PASS"
    assert report["gate"]["pass"] is True
    stages = {s["name"]: s for s in report["stages"]}
    assert stages["record-source"]["status"] == "PASS"
    assert stages["record-source"]["evidence"]["cases_passed"] == 5
    assert stages["blood-test"]["status"] == "PASS"
    assert stages["blood-test"]["evidence"]["counts"]["executed"] == 3


def test_e2e_explicit_port_dir_override(tmp_path: Path) -> None:
    _require_blood()
    import shutil

    port = tmp_path / "port"
    shutil.copytree(REPO / "cases" / "python-hello" / "blood", port)
    out = tmp_path / "out"
    cmd = [
        sys.executable,
        str(SCRIPT),
        "--source",
        "fixtures/python/hello_cli",
        "--case",
        "cases/python-hello",
        "--port",
        str(port),
        "--blood",
        str(BLOOD),
        "--out",
        str(out),
    ]
    r = run(cmd)
    assert r.returncode == 0, (
        f"expected exit 0, got {r.returncode}\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    )
    report = json.loads((out / "e2e-report.json").read_text(encoding="utf-8"))
    assert report["inputs"]["port"] == str(port.resolve())
    assert report["gate"]["pass"] is True


def test_e2e_missing_blood_reports_blocked(tmp_path: Path) -> None:
    out = tmp_path / "out"
    cmd = [
        sys.executable,
        str(SCRIPT),
        "--source",
        "fixtures/python/hello_cli",
        "--case",
        "cases/python-hello",
        "--blood",
        "blood-does-not-exist-xyz",
        "--out",
        str(out),
    ]
    r = run(cmd)
    assert r.returncode != 0
    report_path = out / "e2e-report.json"
    assert report_path.exists(), f"missing report: {report_path}\nSTDOUT:\n{r.stdout}"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["gate"]["pass"] is False
    assert report["gate"]["fake_green"] is False
    stages = {s["name"]: s for s in report["stages"]}
    assert stages["blood-check"]["status"] == "BLOCKED"
