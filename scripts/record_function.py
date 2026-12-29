#!/usr/bin/env python3
"""Function-level Python recording harness (W2.4).

Calls a function from a Python source file for each spec call and records the
return value or raised exception plus captured stdout/stderr as JSONL.

Spec JSON: [{"id": "case-id", "args": [...], "kwargs": {...}}, ...]

Usage:
  python scripts/record_function.py --module path/to/mod.py --function f --spec spec.json --out records.jsonl
"""

from __future__ import annotations

import argparse
import importlib.util
import io
import json
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location("recorded_module", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load module from {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def encode_result(value) -> dict:
    try:
        json.dumps(value)
    except (TypeError, ValueError):
        return {
            "kind": "return",
            "json": False,
            "type": type(value).__name__,
            "repr": repr(value),
        }
    return {"kind": "return", "value": value}


def record_case(fn, case: dict) -> dict:
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    with redirect_stdout(out_buf), redirect_stderr(err_buf):
        try:
            value = fn(*case.get("args", []), **case.get("kwargs", {}))
            result = encode_result(value)
        except Exception as e:  # noqa: BLE001 - recorder captures the exception contract
            result = {"kind": "raise", "type": type(e).__name__, "message": str(e)}
    return {
        "id": case["id"],
        "args": case.get("args", []),
        "kwargs": case.get("kwargs", {}),
        "result": result,
        "stdout": out_buf.getvalue(),
        "stderr": err_buf.getvalue(),
    }


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--module", required=True)
    ap.add_argument("--function", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    module_path = Path(args.module)
    if not module_path.is_file():
        print(f"error: module not found: {module_path}", file=sys.stderr)
        return 1
    try:
        cases = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: bad spec {args.spec}: {e}", file=sys.stderr)
        return 1
    if not isinstance(cases, list):
        print("error: spec must be a JSON list", file=sys.stderr)
        return 1
    try:
        mod = load_module(module_path)
    except Exception as e:  # noqa: BLE001 - report load failures honestly
        print(f"error: cannot import {module_path}: {e}", file=sys.stderr)
        return 1
    fn = getattr(mod, args.function, None)
    if not callable(fn):
        print(
            f"error: function not found or not callable: {args.function}",
            file=sys.stderr,
        )
        return 1
    records = [record_case(fn, c) for c in cases]
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )
    print(f"recorded {len(records)} case(s) -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
