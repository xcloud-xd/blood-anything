# 06 — Testing, Conformance & Benchmarks

Lane: TEST+RISK (A)
Status: planning (no implementation yet)
Project: `blood-anything` (greenfield toolchain). Mission (flipped): make anything written in Blood. Blood exists (anomalyco/blood, pre-alpha). This lane proves porting correctness; it does not build the Blood compiler.

Related: `00-master-plan.md` (MVP = port small Python CLI/module to Blood end-to-end), `04-toolchain.md` (`blood-anything` CLI surface), `05-security-supply-chain.md` (fuzz/security overlap), `08-swarm-execution-map.md` (wave gates, gate log), `09-risks-open-questions.md` (R1-R12).

## 0. Decisions (this doc)

| ID | Decision | Status | Owner | Notes |
|---|---|---|---|---|
| T-D1 | Characterization corpus is `cases.jsonl` captured from source program; replayed against Blood port via diff harness | Decided | TEST lane | rust-anything evidence model adapted to porting |
| T-D2 | In-Blood unit/property tests use `blood test` (product surface) | Decided | TEST+BE | no custom runner for Blood-side tests |
| T-D3 | Generator/scripts (Python) tested with `pytest` + `hypothesis` (property) + `atheris`/hypothesis fuzz targets | Proposed | TEST lane | confirm tool versions at W0 |
| T-D4 | Vertical-slice gate: one Python CLI/module ported end-to-end (profile→plan→bridge→record→diff→bench→shadow→gate) | Decided | ALL | MVP definition from master plan |
| T-D5 | Perf compare = same workload, same machine, pinned versions; report ratio (Blood/source), not "fast" | Decided | TEST lane | evidence level `measured` |
| T-D6 | CI runs on Windows (primary) + Linux; macOS best-effort | Proposed | CI/INFRA | Windows-first dev env (R9) |
| T-D7 | Source-of-truth oracle for MVP = Python reference behavior (captured), not spec prose | Decided | TEST+SPEC | porting target is behavior parity |

Open: coverage tool for Python scripts (S5/TBD), Blood toolchain pin/source trust (R12), case-capture format versioning (proposed `v1`).

## 1. Testing philosophy

| Principle | Meaning | Enforcement |
|---|---|---|
| TDD law | Every task names failing test first: RED → GREEN → refactor. No production behavior without failing test/executable spec first. | Task row requires test name + RED evidence; wave report quotes command + exit code |
| Characterization = oracle | Capture real source behavior into `cases.jsonl`; Blood port must match. No "expected" guessed by hand except minimal seed cases reviewed against source run. | Diff harness compares normalized outputs; mismatch = failing case |
| Snapshot every stage | Snapshot pipeline artifacts: profile report, plan JSON, generated Blood skeleton, captured cases, diff report, bench report. | golden files committed; update only with reviewed reason |
| Evidence levels | `tested` (command+exit+artifact), `measured` (numbers+machine+pinned versions), `unknown`. Never "proven/works". | Wave report vocabulary; gate checks it |
| Flaky = bug | Quarantine with note + root-cause attempt; never silently skip/delete. | Quarantine list in CI summary + wave report |
| "Not tested" valid | Honest gap beats fake green. | Registry/gap list in reports |
| Port boundary explicit | Tests distinguish source bug, semantic mismatch, and port bug. | Case meta records `kind: parity\|known-mismatch\|source-bug` |

## 2. Conformance/characterization corpus (porting)

### 2.1 Layout

```text

tests/
  cases/
    <target>/                 # e.g. py-cli-hello
      cases.jsonl             # captured/curated behavior cases (v1)
      meta.toml               # source ref, capture cmd, normalization, Blood toolchain ver
      golden/
        plan.json             # expected plan artifact for fixture
        report.md             # expected human report shape (normalized)
  fixtures/
    python/
      hello_cli/              # MVP source fixture (small Python CLI/module)
  blood/
    hello_cli/                # generated/ported Blood project (MVP)
  e2e/
    test_vertical_slice.py
  unit/
    test_capture.py
    test_diff.py
    test_plan.py
bench/
  baselines/                  # source runtime numbers (measured)
  results/

```

### 2.2 `cases.jsonl` schema (v1, Proposed)

One JSON object per line. Stable key order not required; keys required:

```json

{"id":"hello-001","kind":"parity","argv":["--name","Ada"],"stdin":"","env":{},"stdout":"Hello, Ada\n","stderr":"","exit":0,"norm":["lf","trim-trailing-sp"],"source":{"lang":"python","ref":"fixtures/python/hello_cli@<sha>","cmd":["python","cli.py","--name","Ada"]}}

```text

| Field | Meaning |
|---|---|
| `id` | stable `<target>-<nnn>-<slug>`; never reused |
| `kind` | `parity` (must match), `known-mismatch` (documented semantic gap), `source-bug` (source wrong; port fixes, case marked) |
| `argv/stdin/env` | deterministic input |
| `stdout/stderr/exit` | captured source result after normalization |
| `norm` | normalization rules applied |
| `source` | capture provenance (command, version, fixture ref) |

Rules:

- Capture from real source run first (`record` step). Hand-authored seed allowed only for bootstrap and marked `"captured":"manual"`; must be re-captured before gate.
- `known-mismatch` requires ADR/note in `09-risks-open-questions.md` link + user-visible report text. Never silently downgrade parity to mismatch.
- Corpus append-only; retired case kept with `"retired":true`.

### 2.3 Capture pipeline (record)

Command (planned): `blood-anything record --target fixtures/python/hello_cli --out tests/cases/py-cli-hello/cases.jsonl`

Steps:

1. Run source case with pinned runtime (`python -V` recorded).
2. Capture stdout/stderr/exit, wall time.
3. Normalize (A3).
4. Append JSONL record with provenance.
5. Emit capture log (artifact).

TDD tests (named):

- `test_record_captures_stdout_exit` (RED: recorder missing) — given hello_cli argv, JSONL line has expected stdout/exit.
- `test_record_records_provenance` — record includes python version + command.
- `test_record_normalizes_crlf` — CRLF input normalized to LF.
- `test_record_refuses_overwrite_without_flag` — append-only by default.

### 2.4 Normalization

| Variance | Rule | Test |
|---|---|---|
| Newlines | CRLF/CR → LF | `test_norm_lf` |
| Trailing space | strip per-line trailing spaces; keep final newline | `test_norm_trailing_space` |
| Temp/abs paths | replace fixture root with `<ROOT>`, normalize `\`→`/` in emitted paths | `test_norm_paths` |
| Timing | strip/ignore wall-time fields in diff unless `--bench` | `test_norm_ignores_timing` |
| Nondeterminism | ban; case must pin seed/order or be marked `nondeterministic` gap | `test_norm_rejects_nondeterministic_without_mark` |
| Unicode | UTF-8 required; invalid bytes = capture error | `test_norm_utf8` |

Normalization code is unit-tested with fixtures (comparator is production code).

## 3. Diff harness (port parity)

Command (planned): `blood-anything diff --cases tests/cases/py-cli-hello/cases.jsonl --port tests/blood/hello_cli`

Behavior:

- For each case: run Blood port (`blood run ...` or built binary) with same argv/stdin/env.
- Normalize both sides with case `norm`.
- Compare stdout/stderr/exit. Produce diff artifact.
- Exit nonzero on any `parity` mismatch; report `known-mismatch` separately.

TDD tests:

- `test_diff_passes_identical_output` (RED).
- `test_diff_fails_on_stdout_mismatch` — shows unified diff.
- `test_diff_fails_on_exit_mismatch`.
- `test_diff_reports_known_mismatch_not_fail` — exit 0 but report lists it.
- `test_diff_handles_missing_blood_toolchain` — clear error, exit 3 (tooling missing).

Report artifact: `artifacts/diff/<target>.json` + human summary.

## 4. Blood-side tests (`blood test`)

Use Blood's built-in test runner for code inside the generated/ported Blood project.

- Unit tests: pure functions/modules ported to Blood. Name mirrors source case id where practical.
- Property tests: where Blood supports property/shrink (Blood has property tests with `--replay`); use for parsers, pure transforms.
- Snapshot/golden: `blood test` snapshots for stable formatted outputs.

Planned layout:

```text

tests/blood/hello_cli/
  hello_test.blood        # blood test cases
  props/                  # property tests (when supported)

```text

TDD rule: when porting a function, write/port the failing Blood test first (or generate it from case) before implementation.

Task tests:

- `test_blood_test_runs_in_fixture_project` (RED: fixture missing) — runs `blood test` in fixture, exit 0.
- `test_blood_test_replay_flag_supported` — if property test fails, replay artifact accepted (or marked `unknown` if Blood build lacks it).

## 5. Generator/script tests (Python/tooling)

These test `blood-anything` itself (the porting toolchain), not Blood programs.

| Layer | Tool | What | TDD examples |
|---|---|---|---|
| Unit | pytest | case parser, normalizer, diff, plan generator, report renderer | `test_plan_emits_bridge_steps`, `test_normalizer_path_scrub` |
| Property | hypothesis | normalizer invariants, JSONL round-trip, path scrub idempotence | `test_prop_normalize_idempotent`, `test_prop_jsonl_roundtrip` |
| Fuzz | hypothesis fuzz / atheris (Proposed) | JSONL parser, argv/env parser, diff input | `fuzz_jsonl_parser_no_crash`, `fuzz_diff_handles_arbitrary_bytes` |
| Golden | pytest + files | plan/report artifacts for known fixture | `test_golden_plan_hello_cli`, `test_golden_report_shape` |

Commands (planned, pin in quality-gates):

```sh

python -m pytest -q tests/unit
python -m pytest -q tests/e2e
python -m pytest -q tests/unit -k prop --hypothesis-profile=ci

```

## 6. Golden tests

| Artifact | Golden | Update rule |
|---|---|---|
| `plan.json` for fixture | `tests/cases/<target>/golden/plan.json` | only when plan schema/intent changes; diff reviewed |
| Human report | `tests/cases/<target>/golden/report.md` (normalized) | same |
| Generated Blood skeleton | `tests/cases/<target>/golden/skeleton.tree` | only on generator change; reviewed |
| cases.jsonl | not "golden" by regen; it's captured evidence | re-capture only from source with provenance |

TDD tests:

- `test_golden_plan_matches_fixture` (RED).
- `test_golden_report_normalized`.
- `test_golden_update_requires_flag` — no accidental overwrite.

## 7. E2E vertical-slice gate (MVP)

MVP gate = one small Python CLI/module ported end-to-end. Candidate fixture: `fixtures/python/hello_cli` (arg parse + stdout + exit code; small, deterministic).

Pipeline (must pass):

1. `profile` — emits profile.json (source files, entrypoints, deps).
2. `plan` — emits plan.json (bridge steps, risks).
3. `bridge` — emits Blood project skeleton.
4. `record` — captures cases.jsonl from Python source.
5. `diff` — runs Blood port against cases; parity green.
6. `bench` — measures source vs Blood (reported, not gated hard at MVP unless threshold set).
7. `gate` — produces pass/fail report.

TDD/e2e tests:

- `test_e2e_profile_hello_cli` (RED) — profile.json lists entrypoint.
- `test_e2e_plan_hello_cli` — plan has >=1 bridge step.
- `test_e2e_record_hello_cli` — >=3 cases captured.
- `test_e2e_diff_hello_cli_parity` — all parity cases pass.
- `test_e2e_gate_report_green` — gate exit 0, report artifact exists.

Gate verdict rule: FAIL if any parity case fails, or required artifact missing. Known-mismatch allowed only with registered note.

## 8. Perf benchmarks (Blood vs source)

Purpose: detect gross regressions / feasibility, not win contests.

| Metric | How | Evidence |
|---|---|---|
| Wall time | run same case N=5, report median/min/max | `measured` |
| Exit/output parity | must match before timing counts | `tested` |
| Build/check time (Blood) | `blood check`/build time for port | `measured` |
| Binary/startup (if compiled) | optional | `unknown` until backend confirmed |

Rules:

- Same machine, idle-ish, power mode noted. Windows-first numbers labeled.
- Pin: Python version, Blood toolchain version/commit, OS.
- Compare ratio `blood/source` per case; aggregate median.
- No perf gate blocks MVP unless decided; regressions >20% on same machine flagged (Proposed).

TDD tests:

- `test_bench_runs_case_and_records_timings` (RED).
- `test_bench_refuses_when_parity_fails`.
- `test_bench_report_includes_versions`.

## 9. Regression gates

| Gate | Blocks PR | Blocks release/MVP | Evidence |
|---|---|---|---|
| Python unit tests pass | yes | yes | pytest exit 0 |
| Property tests pass (ci profile) | yes | yes | pytest exit 0 |
| Golden tests pass | yes | yes | pytest exit 0 |
| E2E vertical slice parity | yes (when fixture present) | yes | diff report + exit 0 |
| `blood test` for Blood fixture | yes (when Blood toolchain installed) | yes | blood test exit 0 |
| Fuzz smoke (short) | no (nightly) | no (MVP) | log |
| Perf regression >20% (same env) | no (warn) | warn | bench report |
| No unresolved CRITICAL/HIGH security finding | yes | yes | scan/review note |

Never loosen gate without user approval quoted in gate log (`08-swarm-execution-map.md`).

## 10. CI matrix (Proposed)

| Job | Windows | Linux | macOS | When |
|---|---|---|---|---|
| python-unit+property | yes (primary) | yes | best-effort | PR/main |
| golden+diff-harness | yes | yes | no | PR/main |
| e2e-vertical-slice (no Blood) — profile/plan/record only | yes | yes | no | PR/main |
| e2e-vertical-slice (with Blood toolchain) | yes | yes | no | nightly / when toolchain pinned |
| fuzz-smoke | linux | yes | no | nightly |
| bench-smoke | windows | optional | no | nightly/manual |

Notes:

- Blood pre-alpha toolchain install may be flaky (R12). CI job must mark `unknown/blocked` with reason, not fake green.
- Cache Python deps; do not cache Blood toolchain without checksum/pin.

## 11. Task rows (TDD)

| Task | RED test (name) | GREEN evidence | Owner | Wave | Depends |
|---|---|---|---|---|---|
| T6.1 cases.jsonl parser | `test_cases_jsonl_roundtrip` | pytest pass + artifact | TEST | W0 | T0 scaffold |
| T6.2 normalizer | `test_norm_lf` / `test_norm_paths` | pytest pass | TEST | W0 | T6.1 |
| T6.3 source capture (`record`) | `test_record_captures_stdout_exit` | JSONL artifact from fixture | TOOLING+TEST | W1 | T6.1-2 |
| T6.4 diff harness | `test_diff_fails_on_stdout_mismatch` | diff report artifact | TEST | W1 | T6.1-2 |
| T6.5 Python hello_cli fixture | `test_fixture_hello_cli_runs` | python run exit 0 | TEST | W0 | none |
| T6.6 plan generator | `test_plan_emits_bridge_steps` | golden plan.json | TOOLING | W1 | T6.5 |
| T6.7 bridge/skeleton generator | `test_bridge_emits_blood_project` | skeleton tree + `blood check` (if toolchain) | TOOLING | W2 | T6.6 |
| T6.8 blood test fixture | `test_blood_test_runs_in_fixture_project` | `blood test` exit 0 | BE/TOOLING | W2 | T6.7, toolchain |
| T6.9 e2e vertical slice | `test_e2e_diff_hello_cli_parity` | gate report green | ALL | W2-W3 | T6.3-8 |
| T6.10 bench harness | `test_bench_runs_case_and_records_timings` | bench report measured | TEST | W3 | T6.9 |
| T6.11 property/fuzz smoke | `test_prop_normalize_idempotent` | hypothesis/atheris log | TEST | W1+ | T6.2 |
| T6.12 CI wiring | `test_ci_config_has_required_jobs` (static check) | CI run URL green | CI/INFRA | W0-W1 | T6.1 |

## 12. Gaps / unknowns

- `unknown`: Blood toolchain Windows install path and stability (see R12).
- `unknown`: whether Blood `blood test` supports all property replay flows on current pre-alpha.
- `unknown`: nondeterministic source behaviors in real targets (MVP fixture avoids).
- Proposed: add schema version field `schema:"v1"` to cases.jsonl before W1 freeze.
