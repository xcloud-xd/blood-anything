#!/usr/bin/env python3
"""Parity tracker for rust-anything -> blood-anything.

Machine-readable manifest + status report. Not a markdown checklist.
Exit 0 by default; --strict exits 1 when pending/blocked items remain.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MANIFEST = REPO / "parity" / "manifest.json"
ALLOWED = {"done", "adapted", "pending", "not_applicable", "blocked"}


def load_manifest() -> dict:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if data.get("version") != 1:
        raise ValueError("manifest.version must be 1")
    if data.get("source_root") != "rust-anything":
        raise ValueError("manifest.source_root must be rust-anything")
    items = data.get("items")
    if not isinstance(items, list) or not items:
        raise ValueError("manifest.items must be a non-empty list")
    ids: set[str] = set()
    for it in items:
        for key in ("id", "source", "target", "status", "reason"):
            if not isinstance(it.get(key), str) or not it[key].strip():
                raise ValueError(f"item missing/empty {key}: {it!r}")
        if it["id"] in ids:
            raise ValueError(f"duplicate id: {it['id']}")
        ids.add(it["id"])
        if it["status"] not in ALLOWED:
            raise ValueError(f"invalid status {it['status']} for {it['id']}")
    return data


def summarize(data: dict) -> dict:
    items = data["items"]
    counts = {k: 0 for k in ["done", "adapted", "pending", "not_applicable", "blocked"]}
    for it in items:
        counts[it["status"]] += 1
    next_items = [it for it in items if it["status"] in {"pending", "blocked"}]
    return {
        "version": data["version"],
        "mission": data["mission"],
        "total": len(items),
        "counts": counts,
        "next": next_items,
        "ok_for_strict": len(next_items) == 0,
    }


def render_text(report: dict) -> str:
    c = report["counts"]
    lines = [
        "blood-anything parity (rust-anything -> blood-anything)",
        f"total={report['total']} done={c['done']} adapted={c['adapted']} pending={c['pending']} blocked={c['blocked']} n/a={c['not_applicable']}",
    ]
    if report["next"]:
        lines.append("next:")
        for it in report["next"]:
            lines.append(f"- [{it['status']}] {it['id']}: {it['source']} -> {it['target']} :: {it['reason']}")
    else:
        lines.append("next: none")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true", help="emit JSON report")
    ap.add_argument("--strict", action="store_true", help="exit 1 if pending/blocked remain")
    args = ap.parse_args(argv)

    try:
        report = summarize(load_manifest())
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_text(report), end="")

    if args.strict and not report["ok_for_strict"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
