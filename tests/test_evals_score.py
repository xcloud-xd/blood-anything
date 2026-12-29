from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "evals" / "score.py"


def test_score_reports_known_artifacts() -> None:
    r = subprocess.run(
        [sys.executable, str(SCRIPT), "--json"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    data = json.loads(r.stdout)
    assert data["reports"] == 3
    assert data["all_gate_pass"] is True
    assert data["native_total"] == 11
    assert data["native_pass"] == 11
