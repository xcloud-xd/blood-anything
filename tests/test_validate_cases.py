"""Tests for cases.jsonl schema validation gate (W2)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "validate_cases.py"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )


def test_real_python_hello_cases_valid() -> None:
    r = run("--case", "cases/python-hello")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "PASS" in r.stdout


def test_missing_required_field_fails(tmp_path: Path) -> None:
    case_dir = tmp_path / "case"
    case_dir.mkdir()
    case_dir.joinpath("cases.jsonl").write_text(
        json.dumps(
            {
                "id": "x",
                "fixture": "fixtures/python/hello_cli",
                "source_cmd": ["python", "hello.py"],
            }
        )
        + "\n",
        encoding="utf-8",
    )
    r = run("--case", str(case_dir))
    assert r.returncode == 1
    assert "expect" in (r.stdout + r.stderr)


def test_duplicate_id_and_bad_json_fail(tmp_path: Path) -> None:
    case_dir = tmp_path / "case"
    case_dir.mkdir()
    good = {
        "id": "dup",
        "fixture": "fixtures/python/hello_cli",
        "source_cmd": ["python", "hello.py"],
        "expect": {"exit_code": 0, "stdout": "", "stderr": ""},
    }
    case_dir.joinpath("cases.jsonl").write_text(
        json.dumps(good) + "\n" + json.dumps(good) + "\n", encoding="utf-8"
    )
    r = run("--case", str(case_dir))
    assert r.returncode == 1
    assert "duplicate" in (r.stdout + r.stderr).lower()

    case_dir.joinpath("cases.jsonl").write_text("{not json\n", encoding="utf-8")
    r = run("--case", str(case_dir))
    assert r.returncode == 1
    assert "json" in (r.stdout + r.stderr).lower()
