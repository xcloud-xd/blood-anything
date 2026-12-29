# Quality Gates (blood-anything)

- **Status:** W1 MVP + W2 hardening (local evidence). CI workflow wired but unrun (workspace not a git repo).
- **Mission:** blood-anything ports code to Blood (Blood is external, pre-alpha). Gates verify skill/scripts/docs/cases and verify generated Blood with `blood check`, `blood test --engine vm`, and native `blood run` (clang present locally; BLOCKED reported honestly when absent).
- **Rule zero (no-loosen):** No gate is weakened/removed/threshold-lowered without explicit user approval quoted verbatim in the gate report/PR. Agents never loosen silently. Temporary waiver expires at next gate; renewal needs fresh approval.

## 1. Stack (current)

| Layer | Choice | Status |
|---|---|---|
| Skill/docs | Markdown (`SKILL.md`, playbooks, plan/docs) | **Decided** |
| Scripts/helpers | Python 3 stdlib (`scripts/`) | **Used** (W1) |
| Tests | `pytest` (scoped by `pytest.ini` to `tests/`) | **Used** |
| Lint/format (Python) | `ruff` | `ruff check scripts tests` PASS (ruff 0.16.10); `ruff format` panics on this version (tool bug) |
| Secrets scan | `gitleaks` | `gitleaks dir scripts --no-banner --redact` exit 0 `no leaks found` (8.30.1) |
| Markdown lint | `markdownlint-cli2@0.25.0` via `npx --yes` (Node v24) | **Used** (runnable 2026-12-29; exit 1, 133 pre-existing violations remain) |
| Generated Blood verification | Blood toolchain `blood check` + `blood test --engine vm` + `blood run` (native, needs clang) | **Used locally** for check/vm-test/native-run; native PASS 11/11 with clang 23.1.7 |

## 2. Gate Table (current)

| Gate | Command (run from repo root) | When | Blocking | Notes |
|---|---|---|---:|---|
| Structure | `python scripts/check_structure.py` | every PR / local | yes | exit 0 = required paths present. |
| Python tests (scoped) | `python -m pytest -q tests` | every PR / local | yes | `pytest.ini` sets `testpaths = tests` to avoid collecting `rust-anything/` reference clone. 20 passed (W2). |
| Blood pin bootstrap/verify | `python scripts/bootstrap_blood.py --print-pin --json`; `python scripts/bootstrap_blood.py --platform <p> --asset <archive> --dest <dir>` | W2+ | yes | print-pin needs no network; verify = SHA256 match (exit 1 mismatch, exit 2 BLOCKED). Real run exit 0 with `blood.zip` -> sha256 OK + `blood 0.0.26`. |
| Case schema | `python scripts/validate_cases.py --case cases/python-hello` (and `--case cases/python-calc`, `--case cases/python-tally`) | W2+ / every new case | yes | validated `cases.jsonl` fields/duplicates/fixture existence; exit 0 = 2 valid / 4 valid / 5 valid. |
| Report schema/invariants | `python scripts/validate_report.py --report docs/plan/gate-reports/artifacts/w1-python-hello/e2e-report.json` | W2+ | yes | rejects fake_green, gate pass with failing stage, missing stages; exit 0 PASS. |
| Python format | `python -m ruff format --check .` | when ruff configured | TBD | not configured in repo yet. |
| Python lint | `python -m ruff check .` | when ruff configured | TBD | not configured in repo yet. |
| E2E vertical slice (python-hello) | `python scripts/run_blood_e2e.py --source fixtures/python/hello_cli --case cases/python-hello --blood <blood> --out docs/plan/gate-reports/artifacts/w1-python-hello` | W1+ / local | yes for slice | exit 0 = source record + blood check + blood test(vm) pass; native `blood run` PASS when clang present (11/11 locally), BLOCKED reported honestly when absent. |
| Blood check (generated) | `blood check` (in case blood package) | when case Blood exists | yes | real: exit 0 observed. |
| Blood test (generated, vm) | `blood test --engine vm` (in case blood package) | when case has tests | yes | real: exit 0 observed (2 passed for hello). |
| Blood run smoke (native) | `blood run main.blood -- <args...>` | when clang available | yes when available | PASS locally: clang 23.1.7 (`C:\Program Files\LLVM\bin`), 11/11 cases; BLOCKED only if clang absent. Note: Blood `Env.arg(0)` = first user arg. |
| Markdown lint | `npx --yes markdownlint-cli2@0.25.0 "**/*.md" "#rust-anything/**" "#docs/plan/gate-reports/artifacts/**" "#**/.pytest_cache/**"` | every PR / local | TBD until corpus clean | Runnable (tested 2026-12-29, exit 1). Default rules via `.markdownlint.jsonc`; only MD013 + MD060 disabled (systematic: 1059 hits/31 files unwrapped lines; 851 hits/19 files compact `\|---\|` tables, pre-config). Pre-config total 2043 issues/31 files; with config 133 issues/21 files (MD022 34, MD032 33, MD055 14, MD034 12, MD056 11, MD058 9, rest <=6). Gate not green until remaining violations fixed; do not loosen silently (rule zero). |
| Secrets scan | `gitleaks detect --no-git --source . --no-banner` (or approved equiv) | W2+ | TBD | tool not verified on this machine. |

## 3. Concrete Command Sets

### Local (verified 2026-12-29)

```powershell

python scripts/check_structure.py
python -m pytest -q tests
python scripts/validate_cases.py --case cases/python-hello
python scripts/validate_report.py --report docs/plan/gate-reports/artifacts/w1-python-hello/e2e-report.json
python scripts/blood_toolchain_probe.py --blood "C:\Users\Xcloud\AppData\Local\Temp\blood-anything\blood-0.0.26\bin\blood.exe"
python scripts/bootstrap_blood.py --platform windows-x86_64 --asset "C:\Users\Xcloud\AppData\Local\Temp\blood-anything\blood.zip" --dest "C:\Users\Xcloud\AppData\Local\Temp\blood-anything\verified"
python scripts/run_blood_e2e.py --source fixtures/python/hello_cli --case cases/python-hello --blood "C:\Users\Xcloud\AppData\Local\Temp\blood-anything\blood-0.0.26\bin\blood.exe" --out docs/plan/gate-reports/artifacts/w1-python-hello
```

Observed exits: 0 / 0 (20 passed) / 0 / 0 / 0 / 0 (checksum OK, blood 0.0.26) / 0.
Function-level recording: `python scripts/record_function.py --module <module.py> --function <name> --spec <spec.json> --out <records.jsonl>` (JSONL return/exception + captured stdout/stderr); `tests/test_record_function.py` covers return + ValueError paths. Hardening: `blood test` PASS requires exit 0 + `executed>0` + `failed=0` + `passed==executed`; `blood-run` compares exit+stdout+stderr. See `docs/plan/gate-reports/R0-W1.md` and `docs/plan/gate-reports/W2-hardening.md`.
Second slice (Python floor-div trap): `python scripts/run_blood_e2e.py --source fixtures/python/calc_cli --case cases/python-calc --blood <blood> --out docs/plan/gate-reports/artifacts/w2-python-calc` -> exit 0; report validated by `validate_report.py`.
Third slice (error-path + collection order): `fixtures/python/tally_cli` + `cases/python-tally` (5 cases); e2e exit 0, artifacts `w2-python-tally/`. `--port <dir>` overrides Blood package dir (default `<case>/blood`; supports `ports/<lang>/<case>/blood/` convention).
CI workflow `.github/workflows/ci.yml` now wires pinned Blood bootstrap + cases/report/e2e; **unrun** (no git repo). YAML parsed OK with `yaml.safe_load`.

### Blood case gate (manual, when Blood installed)

```powershell

& <blood.exe> --version
cd cases/python-hello/blood
& <blood.exe> check
& <blood.exe> test --engine vm
& <blood.exe> run main.blood -- Alice   # needs Clang 16+ for native codegen/link
```

If native run unavailable (no clang): record BLOCKED with exact command/error/exit; do not claim PASS. Locally clang 23.1.7 present, native PASS recorded.

## 4. Blood toolchain pin (D3, evidence)

- Release: `v0.0.26` (2026-12-28), repo `anomalyco/blood`, commit `5e39bf1df33b6f948a10ad29dc8060682bf0233d`.
- Checksums from release `SHA256SUMS.txt` (embedded in `scripts/bootstrap_blood.py` PIN):
  - `blood-0.0.26-windows-x86_64.zip`: `99ce754484151e748bb0a02d67c5e2889c25ba56f1b1a805a28bc4d96d3f3cbb`
  - `blood-0.0.26-linux-x86_64.tar.gz`: `48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6`
  - `blood-0.0.26-linux-arm64.tar.gz`: `5dfb7513c951b806aa32caf6c2bfedefd07e509571634624f5f27062ad219870`
  - `blood-0.0.26-macos-arm64.tar.gz`: `d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028`
- Bootstrap/verify script: `scripts/bootstrap_blood.py` (SHA256 check before extract; mismatch exit 1; missing/download-fail exit 2 BLOCKED; runs `--version`).
- Real verify (local): `--platform windows-x86_64 --asset ...\blood.zip` -> exit 0, `checksum OK: blood.zip sha256=99ce...3cbb`, `blood 0.0.26 (#2be6ca2d, store vintage #33f2e756)`.
- Local probe: `scripts/blood_toolchain_probe.py` exit 0 `status: OK`.
- **Not done:** CI run (no git repo, owner-gated). All 4 pinned assets downloaded locally, checksum verified: windows `99ce754484151e748bb0a02d67c5e2889c25ba56f1b1a805a28bc4d96d3f3cbb`, linux-x86_64 `48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6`, linux-arm64 `5dfb7513c951b806aa32caf6c2bfedefd07e509571634624f5f27062ad219870`, macos-arm64 `d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028` (non-windows exec on Windows WinError 193, CI will exec).

## 5. Evidence Format

Every gate claim in MAP/HANDOFF/report:

```text

<ID> RED     - <command> - exit <n> - <log/artifact path> - tested
<ID> GREEN   - <command> - exit 0   - <log/artifact path> - tested
<ID> BLOCKED - <command> - exit <n> - <log> - unknown/blocked (reason)
```

## 6. TBD Register

| TBD | Owner | Due | Note |
|---|---|---|---|
| Pin Blood in CI/bootstrap script (D3) | TOOLING | done (local verify) | script + SHA256 checksum verified for all 4 assets locally (windows, linux-x86_64, linux-arm64, macos-arm64); exec verified windows+native only, others CI; CI wired but unrun. |
| CI OS matrix (D4) | CI/TOOLING | W2 | workflow Linux job wired (bootstrap + clang); **unrun** (no git). Windows experimental. |
| Markdown lint tool choice | VERIFY | done (2026-12-29) | `markdownlint-cli2@0.25.0` via `npx --yes`; `.markdownlint.jsonc` disables only MD013/MD060 (systematic style, see SS2). Cleanup of remaining 133 violations still open; exit 1 until fixed. |
| Secrets scanner on Windows | VERIFY | W2 | gitleaks path/action. |
| `pyproject.toml` / ruff config | SCRIPTS | W2 | minimal. |
| Native clang install path for local Windows evidence | TOOLING | W2 | DONE local: winget LLVM.LLVM 23.1.7 installed, `blood run` PASS 11/11. Repro requires winget install on fresh machine. |
