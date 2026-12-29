"""Tests for pinned Blood toolchain bootstrap/verify (W2, D3)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "bootstrap_blood.py"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )


def test_print_pin_json_reports_all_platform_checksums() -> None:
    r = run("--print-pin", "--json")
    assert r.returncode == 0, r.stderr
    pin = json.loads(r.stdout)
    assert pin["version"] == "0.0.26"
    assert pin["commit"] == "5e39bf1df33b6f948a10ad29dc8060682bf0233d"
    assert set(pin["assets"]) == {
        "windows-x86_64",
        "linux-x86_64",
        "linux-arm64",
        "macos-arm64",
    }
    for key, asset in pin["assets"].items():
        assert len(asset["sha256"]) == 64, key
        assert asset["url"].startswith(
            "https://github.com/anomalyco/blood/releases/download/v0.0.26/"
        )


def test_bad_checksum_fails_and_does_not_install(tmp_path: Path) -> None:
    fake = tmp_path / "blood-0.0.26-windows-x86_64.zip"
    fake.write_bytes(b"not the real release")
    dest = tmp_path / "dest"
    r = run("--platform", "windows-x86_64", "--asset", str(fake), "--dest", str(dest))
    assert r.returncode == 1
    assert "checksum mismatch" in (r.stdout + r.stderr).lower()
    assert not dest.exists() or not any(dest.rglob("blood*"))


def test_missing_asset_reports_blocked_without_fake_install(tmp_path: Path) -> None:
    missing = tmp_path / "nope.zip"
    dest = tmp_path / "dest"
    r = run(
        "--platform", "windows-x86_64", "--asset", str(missing), "--dest", str(dest)
    )
    assert r.returncode == 2
    assert "BLOCKED" in (r.stdout + r.stderr)
    assert not dest.exists()
