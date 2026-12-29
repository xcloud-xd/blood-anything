#!/usr/bin/env python3
"""Validate an e2e-report.json against gate invariants (W2).

Exit 0 = report shape/invariants hold; 1 = violation.
No fake green: gate.pass=True requires required stages PASS and fake_green=False.

Usage:
  python scripts/validate_report.py --report docs/plan/gate-reports/artifacts/w1-python-hello/e2e-report.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_STAGES = {
    "record-source",
    "blood-check",
    "blood-test",
    "blood-run",
    "diff-gate",
}
GATE_REQUIRED = {"record-source", "blood-check", "blood-test", "diff-gate"}
VALID_STATUS = {"PASS", "FAIL", "BLOCKED", "TODO"}


def validate(report: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(report, dict):
        return ["report must be a JSON object"]
    if report.get("tool") != "blood-anything/run_blood_e2e.py":
        errors.append(f"unexpected tool: {report.get('tool')!r}")
    if report.get("status") not in VALID_STATUS:
        errors.append(f"invalid status: {report.get('status')!r}")
    inputs = report.get("inputs")
    if (
        not isinstance(inputs, dict)
        or not isinstance(inputs.get("case_count"), int)
        or inputs["case_count"] < 1
    ):
        errors.append("inputs.case_count must be a positive int")

    stages = report.get("stages")
    if not isinstance(stages, list):
        errors.append("stages must be a list")
        stages = []
    by_name: dict[str, dict] = {}
    for s in stages:
        if not isinstance(s, dict):
            errors.append("stage must be an object")
            continue
        name = s.get("name")
        if name not in REQUIRED_STAGES:
            errors.append(f"unknown stage: {name!r}")
            continue
        if name in by_name:
            errors.append(f"duplicate stage: {name}")
        by_name[name] = s
        if s.get("status") not in VALID_STATUS:
            errors.append(f"{name}: invalid status {s.get('status')!r}")
        if not s.get("description"):
            errors.append(f"{name}: missing description")
        if not isinstance(s.get("evidence"), dict):
            errors.append(f"{name}: missing evidence object")
    missing = REQUIRED_STAGES - set(by_name)
    if missing:
        errors.append(f"missing stages: {', '.join(sorted(missing))}")

    gate = report.get("gate")
    if not isinstance(gate, dict):
        errors.append("gate must be an object")
        gate = {}
    if not isinstance(gate.get("pass"), bool):
        errors.append("gate.pass must be bool")
    if gate.get("fake_green") is not False:
        errors.append("gate.fake_green must be false")
    if gate.get("pass") is True:
        for name in sorted(GATE_REQUIRED):
            st = by_name.get(name, {}).get("status")
            if st != "PASS":
                errors.append(f"gate.pass=True but {name} is {st!r}")

    rec = by_name.get("record-source", {}).get("evidence", {})
    if by_name.get("record-source", {}).get("status") == "PASS":
        total = rec.get("cases_total", 0)
        passed = rec.get("cases_passed", 0)
        if not isinstance(total, int) or total < 1 or passed != total:
            errors.append(
                f"record-source PASS but cases_passed={passed} cases_total={total}"
            )

    bt = by_name.get("blood-test", {})
    if bt.get("status") == "PASS":
        stdout = bt.get("evidence", {}).get("stdout", "")
        counts = {
            k: int(m.group(1))
            for k in ("executed", "passed", "failed")
            if (m := re.search(rf"\b{k}=(\d+)", stdout))
        }
        if counts.get("executed", 0) < 1:
            errors.append("blood-test PASS but executed=0")
        elif counts.get("failed", 0) != 0 or counts.get("passed", 0) != counts.get(
            "executed", 0
        ):
            errors.append(f"blood-test PASS but counts inconsistent: {counts}")

    run = by_name.get("blood-run")
    if run and run.get("status") == "PASS":
        results = run.get("evidence", {}).get("results", [])
        if not results or not all(r.get("ok") is True for r in results):
            errors.append("blood-run PASS requires all results ok=True")
    return errors


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--report", required=True)
    args = ap.parse_args(argv)
    p = Path(args.report)
    if not p.is_absolute():
        p = Path(__file__).resolve().parents[1] / p
    if not p.is_file():
        print(f"FAIL report: not found: {p}")
        return 1
    try:
        report = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"FAIL report: invalid JSON: {e}")
        return 1
    errors = validate(report)
    if errors:
        print(f"FAIL report: {len(errors)} violation(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"PASS report: {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
