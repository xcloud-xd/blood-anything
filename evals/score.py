#!/usr/bin/env python3
"""Score blood-anything porting evidence.

Reads e2e-report.json artifacts and emits a machine-readable score summary.
No network, no fake PASS.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEFAULT_REPORTS = [
    REPO / "docs/plan/gate-reports/artifacts/w1-python-hello/e2e-report.json",
    REPO / "docs/plan/gate-reports/artifacts/w2-python-calc/e2e-report.json",
    REPO / "docs/plan/gate-reports/artifacts/w2-python-tally/e2e-report.json",
]


def load_report(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    stages = {s["name"]: s for s in data.get("stages", [])}
    native = stages.get("blood-run", {}).get("evidence", {}).get("results", [])
    return {
        "report": str(path),
        "status": data.get("status"),
        "gate_pass": data.get("gate", {}).get("pass"),
        "cases_total": data.get("inputs", {}).get("case_count"),
        "native_results": [
            {
                "id": r.get("id"),
                "status": r.get("status"),
                "ok": r.get("ok"),
                "blocked": r.get("blocked"),
            }
            for r in native
        ],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("reports", nargs="*", help="e2e-report.json paths (defaults to known artifacts)")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    args = ap.parse_args(argv)

    paths = [Path(p) for p in args.reports] if args.reports else DEFAULT_REPORTS
    rows = []
    missing = []
    for p in paths:
        rp = p if p.is_absolute() else (REPO / p)
        if not rp.exists():
            missing.append(str(rp))
            continue
        rows.append(load_report(rp))

    native_total = sum(len(r["native_results"]) for r in rows)
    native_pass = sum(1 for r in rows for n in r["native_results"] if n.get("ok") is True)
    summary = {
        "reports": len(rows),
        "missing": missing,
        "all_gate_pass": all(r.get("gate_pass") is True for r in rows) and not missing,
        "native_pass": native_pass,
        "native_total": native_total,
        "rows": rows,
    }

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(
            f"reports={summary['reports']} all_gate_pass={summary['all_gate_pass']} native={native_pass}/{native_total} missing={len(missing)}"
        )
        for r in rows:
            print(f"- {Path(r['report']).name}: status={r['status']} gate_pass={r['gate_pass']} cases={r['cases_total']}")
        for m in missing:
            print(f"- MISSING: {m}")
    return 0 if summary["all_gate_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
