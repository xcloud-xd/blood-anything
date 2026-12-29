#!/usr/bin/env python3
"""Check blood-anything mirror structure (clone-of-rust-anything, for Blood).

Real, runnable check. Reports missing required paths; exits non-zero on gaps.
No fake green: exit 0 only when every required path exists.

Usage:
  python scripts/check_structure.py
  python scripts/check_structure.py --root . --json out/structure.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Minimal required mirror skeleton (rust-anything shape -> blood-anything).
# Keep this list small and real; expand via ADR/tests when lanes land.
REQUIRED_DIRS = [
    "docs/plan",
    "docs/decisions",
    "skills",
    "scripts",
    "tests",
    "fixtures",
    "cases",
    "ports",
    "templates",
]

REQUIRED_FILES = [
    "AGENTS.md",
    "docs/plan/00-master-plan.md",
    "docs/plan/quality-gates.md",
    "docs/decisions/ADR-0001-project-charter.md",
    "scripts/README.md",
]

# Expected next (reported, not blocking) - mirrors rust-anything surfaces.
OPTIONAL_PATHS = [
    "skills/blood-anything/SKILL.md",
    "skills/blood-anything/whole-app.md",
    "skills/blood-anything/new-app.md",
    "skills/blood-anything/languages/python.md",
    "scripts/run_blood_e2e.py",
    "scripts/check_structure.py",
    ".github/workflows",
    "README.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "LICENSE",
]


def check(root: Path) -> dict:
    required = []
    for rel in REQUIRED_DIRS:
        p = root / rel
        required.append({"path": rel, "kind": "dir", "exists": p.is_dir()})
    for rel in REQUIRED_FILES:
        p = root / rel
        required.append({"path": rel, "kind": "file", "exists": p.is_file()})

    optional = []
    for rel in OPTIONAL_PATHS:
        p = root / rel
        optional.append({"path": rel, "exists": p.exists()})

    missing = [r["path"] for r in required if not r["exists"]]
    return {
        "root": str(root),
        "ok": len(missing) == 0,
        "missing_required": missing,
        "required": required,
        "optional": optional,
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Repo root (default: .)")
    parser.add_argument(
        "--json", dest="json_out", help="Write JSON report to this path"
    )
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: root is not a directory: {root}", file=sys.stderr)
        return 1

    report = check(root)

    for item in report["required"]:
        mark = "OK" if item["exists"] else "MISS"
        print(f"[{mark}] {item['kind']:4} {item['path']}")
    for item in report["optional"]:
        mark = "ok" if item["exists"] else "todo"
        print(f"[{mark}] opt  {item['path']}")

    if report["ok"]:
        print(f"\nPASS structure: {len(report['required'])} required paths present")
    else:
        print(
            f"\nFAIL structure: {len(report['missing_required'])} required path(s) missing"
        )
        for path in report["missing_required"]:
            print(f"  - {path}")

    if args.json_out:
        out = Path(args.json_out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"report: {out}")

    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
