from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "parity.py"
MANIFEST = REPO / "parity" / "manifest.json"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )


def test_manifest_has_required_shape() -> None:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert data["version"] == 1
    assert data["source_root"] == "rust-anything"
    ids = [it["id"] for it in data["items"]]
    assert len(ids) == len(set(ids))
    allowed = set(data["rules"]["status_values"])
    for it in data["items"]:
        assert it["status"] in allowed
        assert it["source"]
        assert it["target"]
        assert it["reason"]


def test_parity_report_lists_next_pending() -> None:
    r = run("--json")
    assert r.returncode == 0, r.stdout + r.stderr
    data = json.loads(r.stdout)
    assert data["counts"]["done"] + data["counts"]["adapted"] > 0
    assert "next" in data
    assert isinstance(data["next"], list)


def test_parity_strict_passes_when_no_pending() -> None:
    r = run("--strict")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "next: none" in r.stdout.lower()
