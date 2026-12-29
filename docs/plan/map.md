# MAP - blood-anything (honest)

> **Source of truth:** `blood-anything` is a **clone/adaptation of [`rust-anything`](https://github.com/erkamyaman/rust-anything) for the Blood language**. **Same structure/layout/skill shape (mirrored from rust-anything, adapted to Blood)**. Blood already exists (<https://github.com/anomalyco/blood>) - do NOT build Blood language/compiler/runtime/stdlib. This repo builds the porting workflow/tooling around real `blood` toolchain.

## Current reality (verified)

- W0 skeleton present (mirrored). W1 Python->Blood vertical-slice MVP pipeline **real and passing on check+vm-test+native-run+source-record** (native `blood run` PASS locally with clang 23.1.7, 11/11 cases). W2 hardening added: pinned bootstrap with full per-platform SHA256, case+report schema gates, tightened python playbook/SKILL, CI workflow wired (unrun).
- Real artifacts added: `cases/python-hello/{cases.jsonl,blood/{package.blood,main.blood}}`, `cases/python-calc/`, `cases/python-tally/`, `fixtures/python/{hello_cli,calc_cli,tally_cli}`, `scripts/{run_blood_e2e.py,blood_toolchain_probe.py,bootstrap_blood.py,validate_cases.py,validate_report.py,record_function.py}`, `tests/{test_e2e_pipeline.py,test_blood_bootstrap.py,test_validate_cases.py,test_validate_report.py,test_record_function.py}`, `pytest.ini`, `NOTICE`, `docs/plan/gate-reports/{R0-W1.md,W2-hardening.md}`, `docs/plan/gate-reports/artifacts/{w1-python-hello,w2-python-calc,w2-python-tally}/*`.
- Blood toolchain verified locally (temp download, not system-installed): `blood 0.0.26 (#2be6ca2d, store vintage #33f2e756)`; bootstrap SHA256 verify real exit 0.
- **Blocked (honest):** CI workflow unrun (no push/remote configured before this session action). Linux-x86_64 asset checksum verified locally (SHA256 `48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6` matches PIN; exec on Windows fails WinError 193 ELF, CI Linux will exec). Native `blood run` PASS locally (clang 23.1.7). LICENSE-MIT holder set to `xcloud-xd` (user confirmation 2026-12-29).

## Evidence (real commands)

- `python scripts/check_structure.py` (cwd `C:\Users\Xcloud\Desktop\blood-anything`) -> exit 0, `PASS structure: 14 required paths present`.
- `python -m pytest -q tests` (cwd `C:\Users\Xcloud\Desktop\blood-anything`) -> exit 0, `20 passed` (W2: structure + e2e + bootstrap + cases + report schema + hardened gate checks + function recorder + tally/port).
- RED: `python -m pytest -q tests/test_e2e_pipeline.py` before impl -> exit 1, `2 failed` (stub exit 2 `BLOCKED/NOT IMPLEMENTED`, stages TODO).
- GREEN: same command after impl -> exit 0, `2 passed in 3.40s`.
- `python scripts/run_blood_e2e.py --source fixtures/python/hello_cli --case cases/python-hello --blood "C:\Users\Xcloud\AppData\Local\Temp\blood-anything\blood-0.0.26\bin\blood.exe" --out docs/plan/gate-reports/artifacts/w1-python-hello` -> exit 0. PASS: source record + blood check + blood test (vm) verified. Native blood run PASS (clang 23.1.7 via winget LLVM, MSVC+Kits present).
- `& "C:\Users\Xcloud\AppData\Local\Temp\blood-anything\blood-0.0.26\bin\blood.exe" --version` -> exit 0, `blood 0.0.26 (#2be6ca2d, store vintage #33f2e756)`.
- Clang probe (earlier blocked): `where.exe clang`/`gcc` not found -> resolved: winget `LLVM.LLVM 23.1.7` installed (`C:\Program Files\LLVM\bin\clang.exe`, target `x86_64-pc-windows-msvc`); native run PASS.
- W2 RED: `python -m pytest -q tests/test_blood_bootstrap.py tests/test_validate_cases.py` before impl -> exit 1, `6 failed` (scripts missing).
- W2 GREEN: same command -> exit 0, `6 passed`.
- W2 verify: `python scripts/bootstrap_blood.py --platform windows-x86_64 --asset "...\blood.zip" --dest "...\verified"` -> exit 0 (`checksum OK`, `blood 0.0.26`); `validate_cases.py --case cases/python-hello` -> exit 0 `PASS cases: 2`; `validate_report.py --report ...w1-python-hello\e2e-report.json` -> exit 0 `PASS report`; `yaml.safe_load(.github/workflows/ci.yml)` -> `yaml ok`.
- W2 lint/secrets: `ruff check scripts tests` -> exit 0 `All checks passed!`; `gitleaks dir scripts --no-banner --redact` -> exit 0 `no leaks found`; `ruff format --check scripts tests` -> exit 101 ruff panic (tool bug, noted in W2-hardening report).
- W2 second slice (floor-div trap): `fixtures/python/calc_cli/calc.py` + `cases/python-calc/cases.jsonl` (4 cases) + `cases/python-calc/blood/{package.blood,main.blood}`. `validate_cases.py --case cases/python-calc` -> exit 0 `PASS cases: 4`; `blood check` exit 0; `blood test --engine vm` exit 0 (`picked=4 passed=4`); `run_blood_e2e.py ... --out docs/plan/gate-reports/artifacts/w2-python-calc` exit 0 (record + check + vm test + native run PASS, 4/4 after arg0 fix); `validate_report.py` on calc report exit 0. Probed Blood `/ %` truncate (`-7/2==-3`, `-7%2==-1` in temp calcprobe); port adjusts to Python floor (`-4 1`). `pytest -q tests` now `20 passed` after gate hardening: `blood test` PASS now requires `executed>0`, `failed=0`, `passed==executed`; `blood-run` compares stderr too; `validate_report.py` enforces record-source case counts and blood-test counts on gate pass. Artifacts for both slices refreshed.

## Status

| unit-id | lane | state | owner | checkpoint | evidence |
|---|---|---|---|---|---|
| P0.plan-align | DOCS+ORCH | done | swarm/docs | plans updated | plan files aligned to clone+same-structure mandate. |
| S0.1 skills skeleton | SKILL | done | subagent | files exist | `skills/blood-anything/{SKILL.md,whole-app.md,new-app.md,languages/python.md}`. |
| S0.2 scripts skeleton | SCRIPTS | done (superseded by W1) | subagent+main | real script | `scripts/check_structure.py`, `scripts/run_blood_e2e.py` now real pipeline. |
| S0.3 tests/fixtures/cases/templates/ports skeleton | VERIFY/CASES | done | subagent+main | pytest green | structure + e2e tests; fixture + python-hello case. |
| S0.4 root docs + .github skeleton | DOCS/CI | done (partial) | subagent+main | files exist | README/CONTRIBUTING/CHANGELOG/SECURITY/LICENSE-MIT/NOTICE/action.yml/.github/workflows/ci.yml; no CI run. |
| S0.5 ADR update | SPEC | done | main | ADR updated | D1/D2/D3/D5 accepted (D3/D5 local verify, CI unrun), D4 proposed (wired, unrun), D6 accepted (owner `xcloud-xd`, user-confirmed 2026-12-29). |
| S0.6 gate report R0 | ORCH | done | main | report written | `docs/plan/gate-reports/R0-W1.md`. |
| W1.1 RED e2e tests | VERIFY | done | main | RED seen | `tests/test_e2e_pipeline.py` failed before impl (exit 1, 2 failed). |
| W1.2 real pipeline | SCRIPTS | done | main | GREEN | `scripts/run_blood_e2e.py` real; pytest exit 0 (3 passed). |
| W1.3 python-hello case+port | CASES | done | main | check+vm-test pass | `cases/python-hello/*`; `blood check` exit 0; `blood test --engine vm` exit 0 (2 passed). |
| W1.4 e2e artifact run | ORCH | done | main | report+logs | e2e exit 0; artifacts in `docs/plan/gate-reports/artifacts/w1-python-hello/`. |
| W1.5 native run evidence | VERIFY | done | - | clang 23.1.7 | Native `blood run` PASS locally 11/11 cases (hello2 calc4 tally5); earlier BLOCKED clang-missing evidence superseded after winget LLVM install. |
| W1.6 bootstrap pin script | TOOLING | done | main | SHA256 verified | `scripts/bootstrap_blood.py`; real verify exit 0 (`blood.zip` sha256 OK -> v0.0.26); tests RED 6 failed -> GREEN 6 passed. |
| W1.7 python playbook/SKILL tighten | DOCS | done | main | docs updated | `skills/blood-anything/languages/python.md` real W1 commands/syntax; SKILL working commands section. |
| W1.8 case+report schema gates | VERIFY | done | main | tests green | `scripts/validate_cases.py`, `scripts/validate_report.py`; tests 20 passed. Note: report validator written with tests together (no separate RED run); cases/bootstrap RED captured; later gate hardening RED (3 failed) -> GREEN. |
| W1.9 CI workflow wiring | CI | done (unrun) | main | yaml ok | `.github/workflows/ci.yml` pinned bootstrap + tests + cases/report/e2e + clang native run; **unrun** (no git repo). |
| P0.3 D3 toolchain pin/bootstrap in repo | TOOLING | done (local verify) | main | script + pins | all 4 asset SHA256 in PIN; Windows + linux-x86_64 assets checksum-verified locally (linux exec WinError193 on Windows, CI will exec). |
| P0.4 D4/D5 CI/gates finalized | CI/TOOLING | partial/blocked | - | local gates pass | ruff check + gitleaks PASS; D5 accepted local; CI run blocked (no git); markdown lint runnable via npx (exit 1, 133 issues remain, not blocking); ruff format panic noted. |
| P0.2b D6 license owner | DOCS/LEGAL | done (user-confirmed) | main | NOTICE+LICENSE updated | LICENSE-MIT/NOTICE set to `xcloud-xd` (user confirmation 2026-12-29). |

## Next tasks (real)

| unit-id | lane | state | task | evidence required |
|---|---|---|---|---|
| W2.1 | CASES | done (local) | Collect native-run evidence on machine with Clang 16+ / CI Linux | `blood run` PASS locally: clang 23.1.7 (winget LLVM), 11/11 cases PASS; artifacts refreshed. CI Linux re-verify still pending git. |
| W2.2 | CI | pending (wired, unrun) | Run CI (init git + push) to prove pinned bootstrap/e2e on Linux | CI run URL/log |
| W2.3 | SCRIPTS | done | Support multi-case/multi-port conventions (ports/ + case blood/) without fake generality | `run_blood_e2e.py --port <dir>` (default `<case>/blood`); test `test_e2e_explicit_port_dir_override` GREEN; supports `ports/<lang>/<case>/blood/` |
| W2.4 | SCRIPTS | done | Function-level Python recording harness (import/call unit) | `scripts/record_function.py` + `tests/test_record_function.py` (RED 2 failed -> GREEN 2 passed; full suite 20 passed); records return/exception JSONL + captured stdout/stderr |
| W2.5 | VERIFY | done | Add second python fixture exercising error/None/collections traps | calc floor-div (`cases/python-calc`, 4 cases) + tally error-path/collection-order (`fixtures/python/tally_cli`, `cases/python-tally`, 5 cases incl invalid int exit2/stderr + Map insertion order); e2e exit 0 both; artifacts `w2-python-calc/`, `w2-python-tally/`; 20 tests pass. |

## Notes

- Repo is not a git repo; no commits/worktrees used. `.gitignore` written (reference clone/caches/.tools excluded) so future init is safe; git init/push/remote owner-gated.
- No gate loosened. Native run PASS locally (clang 23.1.7); pipeline still reports BLOCKED honestly when clang absent.
- `pytest.ini` scopes tests to `tests/` to avoid collecting rust-anything reference clone.
