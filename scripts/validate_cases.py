#!/usr/bin/env python3
"""Validate cases.jsonl schema (W2 gate).

Checks each JSONL case: id (unique non-empty str), fixture (existing dir),
source_cmd (list of non-empty str), expect ({exit_code:int, stdout:str, stderr:str}).
Exit 0 = valid, 1 = invalid/missing.

Usage:
  python scripts/validate_cases.py --case cases/python-hello
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def validate(case_file: Path) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for lineno, raw in enumerate(
        case_file.read_text(encoding="utf-8-sig").splitlines(), start=1
    ):
        line = raw.strip()
        if not line:
            continue
        try:
            c = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"line {lineno}: invalid json: {e}")
            continue
        if not isinstance(c, dict):
            errors.append(f"line {lineno}: case must be a JSON object")
            continue
        cid = c.get("id")
        if not isinstance(cid, str) or not cid.strip():
            errors.append(f"line {lineno}: missing/invalid 'id'")
            cid = f"line {lineno}"
        elif cid in seen:
            errors.append(f"line {lineno}: duplicate id '{cid}'")
        else:
            seen.add(cid)

        fixture = c.get("fixture")
        if not isinstance(fixture, str) or not fixture.strip():
            errors.append(f"{cid}: missing/invalid 'fixture'")
        else:
            fp = Path(fixture)
            if not fp.is_absolute():
                fp = REPO / fp
            if not fp.is_dir():
                errors.append(f"{cid}: fixture dir not found: {fixture}")

        cmd = c.get("source_cmd")
        if (
            not isinstance(cmd, list)
            or not cmd
            or not all(isinstance(x, str) and x for x in cmd)
        ):
            errors.append(f"{cid}: 'source_cmd' must be non-empty list of strings")

        expect = c.get("expect")
        if not isinstance(expect, dict):
            errors.append(f"{cid}: missing/invalid 'expect'")
        else:
            if not isinstance(expect.get("exit_code"), int) or isinstance(
                expect.get("exit_code"), bool
            ):
                errors.append(f"{cid}: expect.exit_code must be int")
            for k in ("stdout", "stderr"):
                if not isinstance(expect.get(k), str):
                    errors.append(f"{cid}: expect.{k} must be string")
    return errors


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--case", required=True, help="Case directory containing cases.jsonl"
    )
    args = ap.parse_args(argv)

    case_dir = Path(args.case)
    if not case_dir.is_absolute():
        case_dir = REPO / case_dir
    case_file = None
    for name in ("cases.jsonl", "case.jsonl"):
        p = case_dir / name
        if p.is_file():
            case_file = p
            break
    if case_file is None:
        print(f"FAIL cases: no cases.jsonl in {case_dir}")
        return 1

    errors = validate(case_file)
    if errors:
        print(f"FAIL cases: {len(errors)} error(s) in {case_file}")
        for e in errors:
            print(f"  - {e}")
        return 1
    count = sum(
        1 for ln in case_file.read_text(encoding="utf-8-sig").splitlines() if ln.strip()
    )
    print(f"PASS cases: {count} valid case(s) in {case_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
