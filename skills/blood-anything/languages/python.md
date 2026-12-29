# Python -> Blood ports

Language playbook for porting Python units to Blood with evidence. Mirrors the rust-anything python playbook shape; adapted to the real Blood toolchain (pre-alpha, pinned v0.0.26).

**Scope:** port Python behavior into idiomatic Blood and prove it with recorded cases. Blood already exists - use the pinned `blood` toolchain; do not invent Blood semantics.

## Verified toolchain (W1, 2026-12-29)

- Pin: release `v0.0.26`, commit `5e39bf1df33b6f948a10ad29dc8060682bf0233d`.
  - `scripts/bootstrap_blood.py --print-pin --json` prints asset URLs + SHA256 per platform.
  - `python scripts/bootstrap_blood.py --platform windows-x86_64 --asset <zip> --dest <dir>` verifies SHA256 before extracting.
- Local binary probe: `python scripts/blood_toolchain_probe.py --blood <path/to/blood>` -> `status: OK` on v0.0.26.
- Package layout: `package.blood` (`Package { name, version, entry }`) + `main.blood`.
- Check: `blood check` (in package dir) -> exit 0, `ok: check`.
- Tests: `blood test --engine vm` -> exit 0 (`ok listed=0 picked=N executed=N passed=N failed=0 ...`). Inline test syntax:
  `test "name" { assert ... }`.

- Run (native): `blood run main.blood -- <args>` needs Clang 16+ (Windows also MSVC/Windows SDK). Without clang it fails with `could not start clang.exe`; report BLOCKED, never fake PASS.
- Inline test execution needs no clang; use `--engine vm` for the declared equivalent when native run is blocked.

## Real W1/W2 vertical slices (reference)

- `python-hello`: fixture `fixtures/python/hello_cli/hello.py` (prints `Hello, <arg|world>!`), cases `cases/python-hello/cases.jsonl` (2), port `cases/python-hello/blood/`.
- `python-calc` (W2 floor-div trap): fixture `fixtures/python/calc_cli/calc.py` (`//`, `%`, default args), cases `cases/python-calc/cases.jsonl` (4 incl. negative operands), port `cases/python-calc/blood/` (`std.num.parse_i64`, `std.text.show`, floor adjust).
- `python-tally` (W2 error-path + order): fixture `fixtures/python/tally_cli/tally.py` (insertion-ordered counts, invalid int -> stderr + exit 2), cases `cases/python-tally/cases.jsonl` (5), port `cases/python-tally/blood/` (`parse_or_none` via Option try, `Map` insertion order, `std.sys.Stdio.eprintln`, main `-> u8`).
- Port location: default `cases/<case>/blood/`; `--port <dir>` supports `ports/<lang>/<case>/blood/` convention.
- Validate: `python scripts/validate_cases.py --case <case>`; real e2e: `python scripts/run_blood_e2e.py --source <fixture> --case <case> --blood <blood> --out <dir>`; report gate: `python scripts/validate_report.py --report <dir>/e2e-report.json`.
  Stages: `record-source` -> `blood-check` -> `blood-test` -> `blood-run` (BLOCKED allowed without clang) -> `diff-gate`.
  Exit 0 only when record-source + blood-check + blood-test pass; writes `e2e-report.json` + per-stage logs.

- Verified trap: Blood `/` and `%` truncate toward zero (`-7 / 2 == -3`, `-7 % 2 == -1`); Python floors (`-4`, `1`). Port adjusts when remainder and divisor signs differ.

## Bridge (current state)

- Source record is CLI-level: each `cases.jsonl` line runs `source_cmd` in `fixture` and compares `exit_code`, `stdout`, `stderr` against `expect` (stdout/stderr normalized CRLF -> LF).
- Case schema enforced by `scripts/validate_cases.py`: `id` (unique), `fixture` (dir), `source_cmd` (non-empty list of strings), `expect.{exit_code:int, stdout:str, stderr:str}`.
- Function-level Python harness: `python scripts/record_function.py --module <module.py> --function <name> --spec <spec.json> --out <records.jsonl>` imports the module, calls the function with JSON `args`/`kwargs`, captures JSONL return/exception + stdout/stderr (covered by `tests/test_record_function.py`). It records evidence only; it is not yet wired into the e2e gate.
- Type hints drive future input generation; none used yet by `record-source`.

## Constructs (verified Blood mappings)

- **Strings:** `str` (NOT `String`). Concatenation: `std.text.concat(a, b)` (NOT `std.string.concat`).
- **Entry args:** Blood args exclude the program name (unlike Python): `std.sys.Env.arg(0)` is the first user arg and `std.os.args()` excludes argv[0]. Probed natively: `blood run main.blood -- Alice Bob` -> `a0=Alice a1=Bob bundled=[Alice|Bob]`. `Env.arg(0)` returns `Option<str>`; unwrap with `match ... { .Some(n) => n, .None => "world" }`.
- **Stdout:** `std.sys.Stdio.write_out(...) ?` requires effects `std.sys.Stdio, std.sys.Env` and `fails { std.sys.IoError }`.
- **None:** map Python `Optional[T]` / `T | None` to Blood option (`Option<str>` / `.Some` / `.None`) - keep explicit `None` distinct from omitted default.
- **Errors:** preserve Python exception class + message contract at boundary. Never reword. Document mapping per unit.
- **Numbers:** Python ints are arbitrary precision; Blood integer width is finite. Record big-int/overflow cases; never silently wrap.
- **Collections:** dict preserves insertion order; keep order when output depends on it. Mark tuples/sets/bytes/non-string keys explicitly in cases.
- **Classes:** port stateful classes as explicit state + methods/effects; preserve observable state transitions.

## Traps (must test)

- **Floor div/mod sign:** Python floors (`-7//2 == -4`, `-7%2 == 1`); do not copy truncating remainder semantics.
- **round half-even:** `round(2.5)==2`, `round(0.5)==0`.
- **NaN comparisons/max-min:** Python `max(nan,1,2)` returns `nan`.
- **Unicode:** casefold/isalnum/regex classes differ from ASCII assumptions. Record non-ASCII (`İ`, `ß`, emoji, combining marks).
- **Lone surrogates / bytes edges:** explicit boundary case; do not silently corrupt.
- **Clock/random/uuid:** pin during record when supported; production uses real source injected explicitly.
- **Mutation/stdout:** if Python mutates args or prints, Blood port must surface same effect.

## Recording

- CLI cases: edit/append `cases.jsonl`, then validate with `python scripts/validate_cases.py --case <case>`.
- Use made-up values (example.com). Warn on PII/secrets; never commit real credentials.
- Add domain cases for structured strings/JSON payloads; untyped code gets int/float-distinguishing cases.
- Re-run `scripts/run_blood_e2e.py` after any case/port change and keep the fresh artifacts in the gate report dir.

## Evidence / gate

- `scripts/validate_cases.py` exit 0.
- `scripts/run_blood_e2e.py` exit 0 with fresh `e2e-report.json`: `gate.pass == true`, `gate.fake_green == false`.
- Required stages PASS: `record-source`, `blood-check`, `blood-test`; `diff-gate` PASS.
- `blood-run` is PASS or honest BLOCKED (clang missing); never claim native run proves anything when BLOCKED.
- Known-diff/failure only with explicit user decision + recorded reason.

## Status

- Playbook: **real** for W1/W2 CLI vertical slices (hello_cli, calc_cli floor-div trap, tally_cli error-path/order).
- Implemented harness support: `scripts/run_blood_e2e.py` (CLI record/diff/gate, `--port`), `scripts/record_function.py` (function-level recorder), `scripts/validate_cases.py`, `scripts/validate_report.py`, `scripts/bootstrap_blood.py`, `scripts/blood_toolchain_probe.py`.
- Known gaps: native `blood run` evidence (needs Clang 16+), function records not yet wired into e2e gate.
- Next: port a unit exercising errors/None/collections on top of this verified slice; add trap cases before claiming coverage.
