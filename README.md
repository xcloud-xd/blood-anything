# blood-anything

> Clone/adaptation of [`rust-anything`](https://github.com/erkamyaman/rust-anything) for the **Blood** language.

`blood-anything` aims to keep the same project shape, workflow, and evidence-gated porting discipline as `rust-anything`, but target **Blood** instead of Rust.

## Status

**W1 MVP (local, partial evidence).** Real Python->Blood vertical-slice pipeline exists.

- Real: `scripts/run_blood_e2e.py` records source cases, runs `blood check` + `blood test --engine vm` (requires executed>0, failed=0, passed==executed), diffs/gates, writes JSON/log artifacts. W2 adds pinned bootstrap (`scripts/bootstrap_blood.py`), case/report validators, function recorder (`scripts/record_function.py`), and `python-calc` floor-div + `python-tally` error-path/order slices (`--port` supported). `python -m pytest -q tests` -> 20 passed. E2E hello/calc/tally -> exit 0; native `blood run` BLOCKED (clang missing).
- Real Blood evidence: `blood 0.0.26` check/test(vm) PASS for `cases/python-hello/blood/`.
- Blocked (honest): native `blood run` codegen needs Clang 16+ (not installed here) - reported BLOCKED, not PASS. CI/toolchain pin bootstrap pending.

See `docs/plan/gate-reports/R0-W1.md` and `docs/plan/map.md`.

## What this is (and is not)

- **Is:** a porting workflow/tooling repo around the existing Blood toolchain (`blood check/test/run/...`), modeled after `rust-anything`.
- **Is not:** the Blood language/compiler/runtime/stdlib. Blood already exists:
  - <https://github.com/anomalyco/blood>
  - <https://blood-lang.org>

## Intended workflow (mirrors rust-anything)

`profile -> plan -> bridge -> record -> port -> diff -> bench -> shadow -> gate`

The goal is to port real source projects into idiomatic, verified Blood with replayable evidence (not demo claims).

## Planned structure (mirrors rust-anything, adapted)

```text

docs/plan/                 # master plan + quality gates
docs/decisions/            # ADRs
skills/blood-anything/     # skill + references (planned)
playbooks/                 # source-lang playbooks (planned)
scripts/                   # profile/record/diff/gate helpers (planned)
templates/                 # MAP/HANDOFF/obligations/case templates (planned)
tests/                     # script/skill tests (TDD first) (planned)
fixtures/                  # tiny source fixtures (planned)
cases/                     # cases.jsonl + baselines (planned)
ports/                     # generated Blood ports/workspaces (planned)
.github/workflows/         # CI skeleton
```

Only real files/directories should be created as work lands (no empty scaffolding).

## MVP target

Port one small Python CLI/module to Blood end-to-end with recorded cases + `blood check/test` + diff/gate evidence.

## Development rules (short)

- TDD first (red -> green -> refactor).
- Evidence, not claims: every "done" includes command + exit status + artifact/log path.
- Never loosen a gate to get green.
- Pin Blood toolchain version/commit when implementation starts.

## License

MIT (see `LICENSE-MIT`).
