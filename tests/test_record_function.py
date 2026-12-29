"""Tests for function-level Python recording harness (W2.4)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "record_function.py"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )


def test_records_returns_exceptions_and_streams(tmp_path: Path) -> None:
    mod = tmp_path / "sample.py"
    mod.write_text(
        "def f(a, b=2):\n"
        "    print('out', a)\n"
        "    if a < 0:\n"
        "        raise ValueError('negative')\n"
        "    return {'sum': a + b, 'order': ['x', 'y']}\n",
        encoding="utf-8",
    )
    spec = tmp_path / "spec.json"
    spec.write_text(
        json.dumps(
            [
                {"id": "ok", "args": [1], "kwargs": {"b": 5}},
                {"id": "neg", "args": [-1], "kwargs": {}},
            ]
        ),
        encoding="utf-8",
    )
    out = tmp_path / "records.jsonl"
    r = run(
        "--module", str(mod), "--function", "f", "--spec", str(spec), "--out", str(out)
    )
    assert r.returncode == 0, r.stdout + r.stderr
    lines = [
        json.loads(x) for x in out.read_text(encoding="utf-8").splitlines() if x.strip()
    ]
    assert [x["id"] for x in lines] == ["ok", "neg"]
    ok, neg = lines
    assert ok["result"] == {"kind": "return", "value": {"sum": 6, "order": ["x", "y"]}}
    assert ok["stdout"] == "out 1\n"
    assert neg["result"] == {
        "kind": "raise",
        "type": "ValueError",
        "message": "negative",
    }
    assert neg["stdout"] == "out -1\n"


def test_bad_module_or_spec_fails_nonzero(tmp_path: Path) -> None:
    spec = tmp_path / "spec.json"
    spec.write_text("[]", encoding="utf-8")
    out = tmp_path / "records.jsonl"
    r = run(
        "--module",
        str(tmp_path / "missing.py"),
        "--function",
        "f",
        "--spec",
        str(spec),
        "--out",
        str(out),
    )
    assert r.returncode == 1
    assert "missing.py" in (r.stdout + r.stderr)
