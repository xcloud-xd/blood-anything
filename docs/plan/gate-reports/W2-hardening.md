# Gate Report W2 (hardening)

- Date: 2026-12-29
- Scope: W2 hardening — pinned Blood bootstrap, case/report schema gates, python playbook/SKILL tighten, lint/secrets checks, CI wiring
- Repo: `C:\Users\Xcloud\Desktop\blood-anything` (not a git repo)

## Evidence (exact)

| Check | Command | Exit | Result / artifact |
|---|---|---:|---|
| Structure gate | `python scripts/check_structure.py` | 0 | `PASS structure: 14 required paths present` |
| Tests (scoped) | `python -m pytest -q tests` | 0 | `20 passed` |
| Lint | `ruff check scripts tests` | 0 | `All checks passed!` (ruff 0.16.10) |
| Secrets scan | `gitleaks dir scripts --no-banner --redact` | 0 | `no leaks found` (gitleaks 8.30.1) |
| Pin metadata | `python scripts/bootstrap_blood.py --print-pin --json` | 0 | v0.0.26 commit `5e39bf1d...` + 4 platform SHA256 |
| Bootstrap verify | `python scripts/bootstrap_blood.py --platform windows-x86_64 --asset "...\blood.zip" --dest "...\verified"` | 0 | `checksum OK: blood.zip sha256=99ce7544...3cbb`; extracted `bin\blood.exe`; `blood 0.0.26 (#2be6ca2d, store vintage #33f2e756)`; `status: OK` |
| Toolchain probe | `python scripts/blood_toolchain_probe.py --blood "...\blood-0.0.26\bin\blood.exe"` | 0 | `status: OK` |
| Case schema | `python scripts/validate_cases.py --case cases/python-hello` | 0 | `PASS cases: 2 valid case(s)` |
| Report schema | `python scripts/validate_report.py --report docs/plan/gate-reports/artifacts/w1-python-hello/e2e-report.json` | 0 | `PASS report` |
| CI YAML parse | `python -c "import yaml; yaml.safe_load(open('.github/workflows/ci.yml', encoding='utf-8')); print('yaml ok')"` | 0 | `yaml ok` |

## TDD evidence

- RED: `python -m pytest -q tests/test_blood_bootstrap.py tests/test_validate_cases.py` before implementation -> exit 1, `6 failed` (scripts missing).
- GREEN: same command after implementation -> exit 0, `6 passed`.
- Report validator (`scripts/validate_report.py` + `tests/test_validate_report.py`) was written together without a separate RED run; mechanisms tested: checked-in report passes, `fake_green=true` rejected, gate.pass with failing `blood-check` rejected.
- Lint fix: `ruff check scripts tests` initially exit 1 (10 errors: 7x PLW1510 missing `check=False`, 3x FURB105 `print("")`); fixed in scripts/tests, rerun exit 0.

## Second slice (W2.5 floor-division trap)

- Source fixture: `fixtures/python/calc_cli/calc.py` (`a // b`, `a % b`; defaults a=7,b=2 when args missing).
- Cases: `cases/python-calc/cases.jsonl` (4: default, `-7 2` -> `-4 1`, `7 -2` -> `-4 -1`, `-7 -2` -> `3 -1`).
- Blood port: `cases/python-calc/blood/{package.blood,main.blood}`. Probe (temp `calcprobe`) confirmed Blood `/` `%` truncate toward zero (`-7/2 == -3`, `-7%2 == -1`); port adjusts remainder sign for Python floor semantics.
- Evidence: `validate_cases.py --case cases/python-calc` exit 0 `PASS cases: 4`; `blood check` exit 0 `ok: check`; `blood test --engine vm` exit 0 `picked=4 executed=4 passed=4`; `run_blood_e2e.py --source fixtures/python/calc_cli --case cases/python-calc --blood <blood> --out docs/plan/gate-reports/artifacts/w2-python-calc` exit 0 (record + check + vm-test PASS, native run PASS 4/4 after Clang 23 install + arg0 fix; see Native PASS section); `validate_report.py --report .../w2-python-calc/e2e-report.json` exit 0.
- pytest now 20 passed (added calc e2e test; first assertion guessed `evidence.cases`, failed, fixed to `evidence.cases_passed == 4`, rerun green).

## Gate hardening (no fake green)

- RED: 3 failed (tests for blood-test `executed=0` rejection, `failed>0`/exit!=0/executed require, and blood-run stderr compare).
- GREEN: `scripts/run_blood_e2e.py` now has `parse_test_counts` + `blood_test_status` (PASS requires exit 0, `executed>0`, `failed=0`, `passed==executed`) and `case_output_ok` (exit+stdout+stderr normalized). `scripts/validate_report.py` enforces record-source case counts and blood-test parsed counts when `gate.pass=True`.
- Targeted `pytest tests/test_e2e_pipeline.py tests/test_validate_report.py` -> exit 0, 9 passed. Real e2e both slices rerun exit 0; artifacts refreshed with blood-test `counts` evidence. `ruff check scripts tests` exit 0; full `pytest` exit 0 `20 passed`.
- W2.4 function harness: `scripts/record_function.py` records Python function calls (args/kwargs from JSON spec) as JSONL return/exception records plus captured stdout/stderr; non-JSON returns encoded as `{kind:"return",json:false,type,repr}`. RED: `tests/test_record_function.py` 2 failed (script missing) -> GREEN 2 passed; targeted `pytest` exit 0; full suite `20 passed`; `ruff check scripts tests` exit 0.
- W2.3 multi-port: `scripts/run_blood_e2e.py --port <dir>` (default `<case>/blood`); RED exit 2 unknown `--port` -> GREEN `test_e2e_explicit_port_dir_override` + tally test; supports `ports/<lang>/<case>/blood/` convention without creating empty scaffolding.
- Third slice (W2.5 error-path + collection order): `fixtures/python/tally_cli/tally.py` + `cases/python-tally/cases.jsonl` (5 cases incl invalid int -> exit 2, stderr `error: invalid int: abc`, Map insertion order `odd=2 even=2`); Blood port uses `parse_or_none` (Option try), `Map` order, `eprintln` + return 2; `validate_cases` exit 0 (5 valid), `blood check` exit 0, `blood test --engine vm` exit 0 (executed=3 passed=3), e2e exit 0 artifacts `w2-python-tally/`, `validate_report` exit 0. Native run PASS (clang 23.1.7 installed after this section was first written; see Native PASS section below).

## Native PASS (clang installed)

- Installed via winget: `LLVM.LLVM 23.1.7` (`winget install --id LLVM.LLVM --exact` exit 0). `clang --version` (with `C:\Program Files\LLVM\bin` prepended to PATH; PATH does not persist across shells): `clang version 23.1.7`, target `x86_64-pc-windows-msvc`, InstalledDir `C:\Program Files\LLVM\bin`. MSVC BuildTools 2022 + Windows Kits 10.0.26100.0 were already present.
- Arg-index trap found by native run: temp probe `argprobe` proved Blood `Env.arg(0)` = first user arg and `std.os.args()` excludes the program name (`a0=Alice a1=Bob bundled=[Alice|Bob]`), unlike Python `sys.argv[1]`. Fixed ports: hello `arg(1)`->`arg(0)`; calc `arg(1)/arg(2)`->`arg(0)/arg(1)`; tally already correct (`std.os.args()` used directly).
- Native `blood run` PASS 11/11 cases (hello 2, calc 4, tally 5 incl. invalid-int exit 2). Artifacts refreshed: `artifacts/w1-python-hello/`, `artifacts/w2-python-calc/`, `artifacts/w2-python-tally/` (blood-run stage PASS, not BLOCKED, when clang on PATH; pipeline still reports BLOCKED honestly when clang absent).
- Linux asset: `bootstrap_blood.py --platform linux-x86_64 --download` checksum OK `sha256=48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6`; bootstrap exit 2 only at exec step (`WinError 193 %1 is not a valid Win32 application`, ELF on Windows) — CI Linux job will exec it. macos-arm64 + linux-arm64 also downloaded locally, checksum OK (`d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028`, `5dfb7513c951b806aa32caf6c2bfedefd07e509571634624f5f27062ad219870`; bootstrap exit 2 only at exec step, WinError 193 on Windows). All 4 pinned assets now checksum-verified locally.
- `.gitignore` written at repo root (rust-anything/, caches, .tools/, out/, .env*). Git init/push/remote remains owner-gated (needs remote + LICENSE owner, see ADR D6).

## What is real

- Pinned Blood v0.0.26 metadata with SHA256 for windows-x86_64, linux-x86_64, linux-arm64, macos-arm64; SHA256 verified before extract; no fake install on mismatch/missing.
- Gate scripts: `bootstrap_blood.py`, `validate_cases.py`, `validate_report.py`; `blood_toolchain_probe.py` shares PIN.
- 20 tests across structure, e2e pipeline, bootstrap, cases schema, report schema, function recorder.
- `skills/blood-anything/languages/python.md` real W1 commands/syntax; `SKILL.md` working commands section; `scripts/README.md` updated.
- CI workflow `.github/workflows/ci.yml` wired: Linux job installs pytest, runs structure+tests, bootstraps pinned Blood, validates cases, runs e2e, installs clang + reruns e2e for native-run evidence.

## BLOCKED / not done (honest)

| Item | Evidence | Why | Smallest next action |
|---|---|---|---|
| CI run | no git repo; workflow unexecuted | Workspace not a git repo | Init git, push, observe Linux job (pinned bootstrap + native clang run) |
| Linux/macOS asset local verify | all 4 assets checksum verified locally via bootstrap download (windows `99ce7544...3f3cbb`, linux-x86_64 `48d85595...2e1e6`, linux-arm64 `5dfb7513...219870`, macos-arm64 `d057a989...bf028`; non-windows exec on Windows fails WinError 193 as expected) | Windows cannot exec non-Windows binaries; exec unverified for linux/macos locally | CI Linux job downloads+execs linux-x86_64; other platforms when available |
| `ruff format --check scripts tests` | exit 101, ruff panic `Annotation range beyond end of buffer` | ruff 0.16.10 bug on Windows; crashes before checking | Recheck after ruff upgrade; not a code failure |
| Markdown lint | runnable via `npx --yes markdownlint-cli2@0.25.0` (pinned) with `.markdownlint.jsonc` (MD013/MD060 off); 133 issues remain, exit 1, not yet a blocking gate | corpus not clean | Clean remaining 133 by rule (MD022/MD032/MD055/MD034/MD056/MD058), record ADR for MD013/MD060 disable, then block |
| LICENSE owner (D6) | resolved | User confirmed holder `xcloud-xd` (2026-12-29) | LICENSE-MIT/NOTICE updated; legal-name change only if requested |

## Status

- W2 local gates: PASS (structure, 20 tests, ruff check, gitleaks scripts, bootstrap/cases/report validators, YAML parse).
- CI: wired, **unrun** (blocked on git repo).
- Native `blood run`: PASS locally — see Native PASS section below. CI Linux job still unrun (no git), so Linux native evidence pending push.
- No gate loosened. No fake PASS.
