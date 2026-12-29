# scripts/ (blood-anything)

Scripts for **blood-anything** — a clone/adaptation of
[`rust-anything`](https://github.com/erkamyaman/rust-anything) for the
**Blood** language. Same structure/intent as rust-anything scripts, adapted to
Blood's toolchain and the evidence-gated porting pipeline:

`profile -> plan -> bridge -> record -> port -> diff -> bench -> shadow -> gate`

**Boundary:** Blood already exists (anomalyco/blood, pre-alpha, `blood check|build|run|test|fmt`).
This repo does not build Blood; these scripts drive/verify porting *to* Blood.
Pinned Blood release: `v0.0.26`, commit `5e39bf1df33b6f948a10ad29dc8060682bf0233d`.

## Scripts

| Script | Purpose | Status |
|---|---|---|
| `check_structure.py` | Checks required mirror dirs/files exist (rust-anything shape -> blood-anything). | runnable |
| `run_blood_e2e.py` | Real W1 pipeline: source record (`cases.jsonl`) -> `blood check` -> `blood test --engine vm` -> native `blood run` (BLOCKED allowed without clang) -> diff/gate; writes `e2e-report.json` + logs. `--port <dir>` overrides Blood package (default `<case>/blood`). | implemented (W1/W2) |
| `bootstrap_blood.py` | Pinned Blood v0.0.26 bootstrap/verify: prints pin metadata, verifies asset SHA256 before extract (mismatch exit 1; missing/download failure exit 2 BLOCKED), runs `blood --version`. | implemented (W2) |
| `blood_toolchain_probe.py` | Probes a `blood` binary (`--version`) and prints pinned metadata. | implemented (W1/W2) |
| `validate_cases.py` | Validates `cases.jsonl` schema (unique id, fixture dir exists, source_cmd list, expect shape). | implemented (W2) |
| `validate_report.py` | Validates `e2e-report.json` gate invariants (no fake green: gate.pass requires required stages PASS and fake_green=false). | implemented (W2) |
| `record_function.py` | Function-level Python recorder: imports module, calls function with JSON spec args/kwargs, captures return/exception + stdout/stderr as JSONL; non-JSON results encoded explicitly. | implemented (W2) |

## Run

From repo root (`C:\Users\Xcloud\Desktop\blood-anything`):

```powershell

python scripts/check_structure.py
python scripts/bootstrap_blood.py --print-pin --json
python scripts/bootstrap_blood.py --platform windows-x86_64 --asset <blood-0.0.26-windows-x86_64.zip> --dest .tools/blood
python scripts/blood_toolchain_probe.py --blood <path/to/blood.exe>
python scripts/validate_cases.py --case cases/python-hello
python scripts/validate_report.py --report docs/plan/gate-reports/artifacts/w1-python-hello/e2e-report.json
python scripts/record_function.py --module <path/to/module.py> --function <name> --spec <spec.json> --out <records.jsonl>
python scripts/run_blood_e2e.py --source fixtures/python/hello_cli --case cases/python-hello --blood <blood.exe> --out docs/plan/gate-reports/artifacts/w1-python-hello
```

Exit codes: 0 = PASS, 1 = FAIL / invalid input / checksum mismatch, 2 = BLOCKED (missing toolchain/asset/download).

## Evidence rule (no fake green)

- A script prints PASS only when the command it names actually ran and exited 0.
- Missing Blood toolchain / missing case / clang missing for native run (`blood-run` BLOCKED) => explicit BLOCKED, never fake PASS.
- Record command + exit status + log/artifact path (see `docs/plan/quality-gates.md`).
