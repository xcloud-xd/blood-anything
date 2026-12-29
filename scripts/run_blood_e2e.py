#!/usr/bin/env python3
"""Blood port e2e pipeline (W1 MVP).

Real pipeline: record source cases -> blood check/test(/run) -> diff/gate.
No fake PASS. Blocked = honest nonzero with evidence.

Usage:
  python scripts/run_blood_e2e.py --source fixtures/python/hello_cli --case cases/python-hello --blood <blood> --out out/e2e
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def run_cmd(cmd: list[str], cwd: Path | None = None, timeout: int = 120) -> dict:
    try:
        p = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False
        )
        return {
            "command": cmd,
            "cwd": str(cwd) if cwd else None,
            "exit_code": p.returncode,
            "stdout": p.stdout,
            "stderr": p.stderr,
        }
    except FileNotFoundError as e:
        return {
            "command": cmd,
            "cwd": str(cwd) if cwd else None,
            "exit_code": 127,
            "stdout": "",
            "stderr": str(e),
        }
    except subprocess.TimeoutExpired as e:
        return {
            "command": cmd,
            "cwd": str(cwd) if cwd else None,
            "exit_code": 124,
            "stdout": e.stdout or "",
            "stderr": (e.stderr or "") + f"\nTIMEOUT after {timeout}s",
        }


def load_cases(case_dir: Path) -> list[dict]:
    for name in ("cases.jsonl", "case.jsonl"):
        p = case_dir / name
        if p.exists():
            cases = []
            for line in p.read_text(encoding="utf-8-sig").splitlines():
                line = line.strip()
                if line:
                    cases.append(json.loads(line))
            return cases
    raise FileNotFoundError(f"no cases.jsonl in {case_dir}")


def norm(s: str) -> str:
    return s.replace("\r\n", "\n")


def source_cmd_actual(cmd: list[str]) -> list[str]:
    # Use current python for portability when case says "python"
    if cmd and cmd[0].lower() in {"python", "python3"}:
        return [sys.executable] + cmd[1:]
    return cmd


def stage(name: str, status: str, description: str, evidence=None):
    return {
        "name": name,
        "status": status,
        "description": description,
        "evidence": evidence,
    }


def is_clang_blocked(ev: dict) -> bool:
    text = (ev.get("stdout", "") + "\n" + ev.get("stderr", "")).lower()
    return (
        "clang.exe" in text
        or "could not start clang" in text
        or "blood requires clang" in text
    )


def parse_test_counts(stdout: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for key in (
        "listed",
        "picked",
        "executed",
        "passed",
        "failed",
        "skipped",
        "refused",
    ):
        m = re.search(rf"\b{key}=(\d+)", stdout)
        if m:
            counts[key] = int(m.group(1))
    return counts


def blood_test_status(exit_code: int, stdout: str) -> str:
    if exit_code != 0:
        return "FAIL"
    counts = parse_test_counts(stdout)
    executed = counts.get("executed", 0)
    passed = counts.get("passed", 0)
    failed = counts.get("failed", 0)
    if executed <= 0 or failed != 0 or passed != executed:
        return "FAIL"
    return "PASS"


def case_output_ok(exit_code: int, stdout: str, stderr: str, expect: dict) -> bool:
    return (
        exit_code == expect.get("exit_code")
        and norm(stdout) == norm(expect.get("stdout", ""))
        and norm(stderr) == norm(expect.get("stderr", ""))
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--source", required=True, help="Source fixture/project path.")
    parser.add_argument(
        "--case",
        required=True,
        help="Case directory (has cases.jsonl and blood/ package).",
    )
    parser.add_argument(
        "--port",
        help="Blood package dir (default: <case>/blood); e.g. ports/<lang>/<case>/blood.",
    )
    parser.add_argument("--blood", default="blood", help="Blood binary path/name.")
    parser.add_argument("--out", help="Output dir for logs/report.")
    parser.add_argument("--args", nargs=argparse.REMAINDER, help="Unused (compat).")
    args = parser.parse_args(argv)

    source = (
        (REPO / args.source).resolve()
        if not Path(args.source).is_absolute()
        else Path(args.source)
    )
    case_dir = (
        (REPO / args.case).resolve()
        if not Path(args.case).is_absolute()
        else Path(args.case)
    )
    out = (
        (REPO / args.out).resolve()
        if args.out and not Path(args.out).is_absolute()
        else (Path(args.out) if args.out else None)
    )

    if not source.exists():
        print(f"error: source not found: {source}", file=sys.stderr)
        return 1
    if not case_dir.exists():
        print(f"error: case not found: {case_dir}", file=sys.stderr)
        return 1

    if out:
        out.mkdir(parents=True, exist_ok=True)

    blood_path = shutil.which(args.blood)
    p = Path(blood_path or args.blood)
    if p.exists():
        blood_path = str(p.resolve())
    elif blood_path is None:
        blood_path = None
    cases = load_cases(case_dir)
    if args.port:
        blood_pkg = (
            (REPO / args.port).resolve()
            if not Path(args.port).is_absolute()
            else Path(args.port)
        )
    else:
        blood_pkg = case_dir / "blood"
    if not blood_pkg.exists():
        print(f"error: blood port package not found: {blood_pkg}", file=sys.stderr)
        return 1

    report = {
        "tool": "blood-anything/run_blood_e2e.py",
        "status": "FAIL",
        "inputs": {
            "source": str(source),
            "case": str(case_dir),
            "port": str(blood_pkg),
            "blood": args.blood,
            "blood_found": blood_path,
            "out": str(out) if out else None,
            "case_count": len(cases),
        },
        "stages": [],
        "gate": {"pass": False, "fake_green": False, "next": None},
    }

    def write_report():
        if out:
            (out / "e2e-report.json").write_text(
                json.dumps(report, indent=2) + "\n", encoding="utf-8"
            )

    def log(name: str, content: str):
        if out:
            (out / name).write_text(content, encoding="utf-8")

    print("blood-anything e2e (W1 pipeline)")
    print(f"source: {source}")
    print(f"case:   {case_dir}")
    print(f"blood:  {args.blood} -> {blood_path or 'NOT FOUND'}")
    print(f"cases:  {len(cases)}")
    print()

    # 1) record-source
    record_results = []
    record_ok = True
    for c in cases:
        cmd = source_cmd_actual(c["source_cmd"])
        cwd = (
            (REPO / c["fixture"]).resolve()
            if not Path(c["fixture"]).is_absolute()
            else Path(c["fixture"])
        )
        ev = run_cmd(cmd, cwd=cwd)
        expected = c.get("expect", {})
        actual = {
            "exit_code": ev["exit_code"],
            "stdout": norm(ev["stdout"]),
            "stderr": norm(ev["stderr"]),
        }
        exp_norm = {
            "exit_code": expected.get("exit_code"),
            "stdout": norm(expected.get("stdout", "")),
            "stderr": norm(expected.get("stderr", "")),
        }
        ok = actual == exp_norm
        record_results.append(
            {
                "id": c["id"],
                "ok": ok,
                "command": ev["command"],
                "cwd": ev["cwd"],
                "exit_code": ev["exit_code"],
                "expected": exp_norm,
                "actual": actual,
                "stderr": ev["stderr"],
            }
        )
        print(
            f"[record] {c['id']}: {'PASS' if ok else 'FAIL'} (exit {ev['exit_code']})"
        )
        if not ok:
            record_ok = False
            print(f"  expected: {exp_norm}")
            print(f"  actual:   {actual}")
    log("record-source.json", json.dumps(record_results, indent=2) + "\n")
    report["stages"].append(
        stage(
            "record-source",
            "PASS" if record_ok else "FAIL",
            "Run source fixture commands and compare to expected cases.",
            {
                "commands": [r["command"] for r in record_results],
                "exit_code": 0 if record_ok else 1,
                "cases_total": len(record_results),
                "cases_passed": sum(1 for r in record_results if r["ok"]),
                "log": str((out / "record-source.json").resolve()) if out else None,
            },
        )
    )

    # 2) blood-check
    if not blood_path:
        ev = {
            "command": [args.blood, "check"],
            "cwd": str(blood_pkg),
            "exit_code": 127,
            "stdout": "",
            "stderr": f"blood binary not found: {args.blood}",
        }
        log("blood-check.log", json.dumps(ev, indent=2) + "\n")
        report["stages"].append(
            stage(
                "blood-check",
                "BLOCKED",
                "Run `blood check` on port package.",
                {
                    **ev,
                    "log": str((out / "blood-check.log").resolve()) if out else None,
                },
            )
        )
        report["stages"].append(
            stage(
                "blood-test",
                "BLOCKED",
                "Run `blood test --engine vm` on port package.",
                {
                    "command": [args.blood, "test", "--engine", "vm"],
                    "cwd": str(blood_pkg),
                    "exit_code": 127,
                    "stderr": "blocked: blood not found",
                },
            )
        )
        report["stages"].append(
            stage(
                "blood-run",
                "BLOCKED",
                "Run `blood run` on port package.",
                {
                    "command": [args.blood, "run"],
                    "cwd": str(blood_pkg),
                    "exit_code": 127,
                    "stderr": "blocked: blood not found",
                },
            )
        )
        report["stages"].append(
            stage(
                "diff-gate",
                "FAIL",
                "Diff source record vs blood evidence and gate.",
                {"exit_code": 1, "reason": "blood toolchain blocked"},
            )
        )
        report["status"] = "BLOCKED"
        report["gate"]["next"] = (
            "Install/pin blood toolchain (D3) and rerun; see quality-gates.md."
        )
        write_report()
        print()
        print("BLOCKED: blood toolchain not found. No fake PASS.")
        return 2

    check_ev = run_cmd([blood_path, "check"], cwd=blood_pkg)
    log("blood-check.log", (check_ev["stdout"] + check_ev["stderr"]))
    check_status = "PASS" if check_ev["exit_code"] == 0 else "FAIL"
    report["stages"].append(
        stage(
            "blood-check",
            check_status,
            "Run `blood check` on port package.",
            {
                **check_ev,
                "log": str((out / "blood-check.log").resolve()) if out else None,
            },
        )
    )
    print(f"[blood-check] {check_status} (exit {check_ev['exit_code']})")

    # 3) blood-test
    test_ev = run_cmd([blood_path, "test", "--engine", "vm"], cwd=blood_pkg)
    log("blood-test.log", (test_ev["stdout"] + test_ev["stderr"]))
    test_counts = parse_test_counts(test_ev["stdout"])
    test_status = blood_test_status(test_ev["exit_code"], test_ev["stdout"])
    report["stages"].append(
        stage(
            "blood-test",
            test_status,
            "Run `blood test --engine vm` on port package.",
            {
                **test_ev,
                "counts": test_counts,
                "log": str((out / "blood-test.log").resolve()) if out else None,
            },
        )
    )
    print(
        f"[blood-test]  {test_status} (exit {test_ev['exit_code']}, executed={test_counts.get('executed', 0)}, passed={test_counts.get('passed', 0)})"
    )

    # 4) blood-run (attempt; blocked by missing clang is honest BLOCKED)
    run_results = []
    run_blocked = False
    run_failed = False
    for c in cases:
        # derive argv from source_cmd after script name
        src = c["source_cmd"]
        argv_extra = src[2:] if len(src) > 2 else []
        cmd = [blood_path, "run", "main.blood"] + (
            ["--"] + argv_extra if argv_extra else []
        )
        ev = run_cmd(cmd, cwd=blood_pkg)
        case_ok = case_output_ok(
            ev["exit_code"], ev["stdout"], ev["stderr"], c["expect"]
        )
        blocked = (not case_ok) and is_clang_blocked(ev)
        run_results.append(
            {
                "id": c["id"],
                "command": ev["command"],
                "exit_code": ev["exit_code"],
                "stdout": norm(ev["stdout"]),
                "stderr": ev["stderr"],
                "ok": case_ok,
                "blocked": blocked,
            }
        )
        if blocked:
            run_blocked = True
            print(
                f"[blood-run]   {c['id']}: BLOCKED (missing clang/toolchain) (exit {ev['exit_code']})"
            )
        elif case_ok:
            print(f"[blood-run]   {c['id']}: PASS (exit {ev['exit_code']})")
        else:
            run_failed = True
            print(f"[blood-run]   {c['id']}: FAIL (exit {ev['exit_code']})")
    log("blood-run.json", json.dumps(run_results, indent=2) + "\n")
    if run_failed:
        run_status = "FAIL"
    elif run_blocked:
        run_status = "BLOCKED"
    else:
        run_status = "PASS"
    run_evidence = {
        "commands": [r["command"] for r in run_results],
        "exit_code": 0
        if run_status == "PASS"
        else (2 if run_status == "BLOCKED" else 1),
        "results": run_results,
        "log": str((out / "blood-run.json").resolve()) if out else None,
        "note": "BLOCKED means native run/link unavailable (e.g. clang missing); check+vm-test still provide real evidence."
        if run_blocked
        else None,
    }
    report["stages"].append(
        stage(
            "blood-run",
            run_status,
            "Run `blood run main.blood` for each case (native; may be BLOCKED without clang).",
            run_evidence,
        )
    )

    # 5) diff-gate
    required = {
        s["name"]: s["status"]
        for s in report["stages"]
        if s["name"] in {"record-source", "blood-check", "blood-test"}
    }
    gate_pass = all(v == "PASS" for v in required.values()) and len(required) == 3
    diff_status = "PASS" if gate_pass else "FAIL"
    diff_ev = {
        "exit_code": 0 if gate_pass else 1,
        "required": required,
        "blood_run_status": run_status,
        "note": "Gate requires source record match + blood check + blood test (vm). Native blood run reported separately.",
    }
    report["stages"].append(
        stage(
            "diff-gate",
            diff_status,
            "Diff source record vs blood evidence and gate.",
            diff_ev,
        )
    )
    print(f"[diff-gate]  {diff_status}")

    report["gate"]["pass"] = gate_pass
    report["gate"]["fake_green"] = False
    report["status"] = "PASS" if gate_pass else "FAIL"
    if not gate_pass:
        report["gate"]["next"] = (
            "Inspect failing stage logs in --out dir; fix port or case; rerun."
        )
    elif run_blocked:
        report["gate"]["next"] = (
            "Gate passed on check+vm-test+source-record. Native blood run BLOCKED (missing clang); install Clang 16+ to collect native-run evidence."
        )

    write_report()
    print()
    if gate_pass:
        print(
            "PASS: source record + blood check + blood test (vm) verified. No fake green."
        )
        if run_blocked:
            print("NOTE: native blood run BLOCKED (missing clang); reported honestly.")
        return 0
    print("FAIL: gate not satisfied. See report/logs.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
