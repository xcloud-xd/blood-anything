# Contributing to blood-anything

Thanks for helping build `blood-anything`.

## Project boundary

- This repo builds a **Blood porting workflow/tooling** layer (clone/adaptation of `rust-anything` for Blood).
- This repo does **not** implement the Blood language/compiler/runtime/stdlib.

## Before you start

- Read `AGENTS.md` and `docs/plan/00-master-plan.md`.
- For non-trivial decisions, add/update an ADR in `docs/decisions/`.
- No fake scope, no fake green, no silent assumptions.

## Development expectations

- **TDD first:** write a failing test/spec before production behavior.
- **Small, evidence-backed changes:** keep diffs reviewable and reversible.
- **No gate loosening:** do not weaken checks to pass; record tradeoffs in an ADR/report.
- **Security by default:** no secrets in code/logs; treat source inputs as untrusted.

## Local checks (bootstrap)

CI/check commands will evolve as the skeleton lands. When tests/scripts exist, run the narrowest relevant checks first and record exact commands + results.

Planned baseline (once present):

```sh

python -m pytest -q
```

## Pull requests

- Explain the problem, the change, and evidence (commands/results).
- Link the plan task / ADR when applicable.
- Keep one logical change per PR/lane.
