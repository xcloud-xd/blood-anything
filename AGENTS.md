# AGENTS.md

## Project

- **Name:** `blood-anything`
- **Status:** greenfield (no implementation yet). This file is the source of truth until code and docs exist.
- **Mission:** Build **blood-anything** — a **clone/adaptation of [`rust-anything`](https://github.com/erkamyaman/rust-anything) for the Blood language**. Same structure/layout/skill shape as rust-anything, adapted so it makes **existing code run in Blood** (evidence-gated porting).
- **Hard boundary:** **Blood already exists** (OpenCode/anomalyco: `https://github.com/anomalyco/blood`, `https://blood-lang.org`, MIT, C, pre-alpha). This repo does **NOT** design/build the Blood language, compiler, runtime, or stdlib. It builds the porting workflow/tooling around the real `blood` toolchain.

## North Star

- Port real source projects into idiomatic, verified Blood with replayable evidence.
- Reuse `rust-anything` discipline: `profile -> plan -> bridge -> record -> port -> diff -> bench -> shadow -> gate`.
- Optimize for correctness, developer trust, and compounding delivery over demo speed.
- Ship small verified slices that compound. **MVP (M1):** port one small Python CLI/module to Blood end-to-end with recorded cases + `blood check/test` + diff/gate pass.

## Target: Blood (existing, pinned)

- Pre-alpha; no backward-compat promise before 1.0. Pin version/commit+checksum (D3, see ADR-0001 / plan 00).
- Native + WASM. CLI: `blood new|test|run|check|update`.
- Ownership checked at compile time (no GC, no lifetime params). Structured concurrency (`race`/`parallel`/time limits). Services `needs`/`provide` for DI/testing. Result/`??` style error handling. Property tests (`--replay`), model checking (`pkg/verify`), `@derive`, rich std/pkg, built-in LSP/fmt/pkg/bench/profile.
- Known risks to plan around: ownership checker gaps; crypto/TLS unaudited (not production); Windows experimental.

## What blood-anything Is

- **Artifact (D1, recommended):** skill-first — `SKILL.md` + source-lang playbooks + scripts/helpers/templates/cases/rules. Thin CLI wrapper only after M1 proves workflow.
- **"Anything":** any source language/project that can be characterized and ported slice-by-slice. Breadth comes from playbooks; depth first.
- **Not:** a Blood compiler, a fake auto-port demo, or a gate-loosening machine.

## Non-Negotiables

- **TDD first.** Red -> green -> refactor. No production behavior without a failing test/spec first.
- **Evidence, not claims.** Every "done" = exact command + exit status + artifact/log path. Label tested/measured/unknown; name unknowns.
- **Never loosen a gate to green.** Any skip/widen/relax needs explicit user decision recorded in report/ADR.
- **No fake scope.** Deep != bloated.
- **Security by default.** No secrets in logs/code. Threat-model: untrusted source repos, prompt injection in source/comments, generated Blood safety, sandboxed `blood` execution, Blood toolchain supply-chain pin/verify, case-recording PII/secret redaction, dependency mapping trust.
- **Reproducible.** Pin Blood toolchain; record versions in CI/logs.
- **Decisions written down.** ADRs in `docs/decisions/` (context/decision/consequences). No silent assumptions.

## Repo Shape (create only when first real file lands)

```text

docs/plan/                 # master plan (00-09) + quality-gates.md
docs/decisions/            # ADRs
skills/blood-anything/     # SKILL.md + references
playbooks/                 # source-lang playbooks (python/, ts/, ...)
scripts/                   # profile/record/diff/gate helpers
templates/                 # MAP/HANDOFF/obligations/case templates
tests/                     # script/skill tests (RED first)
fixtures/                  # tiny source fixtures
cases/                     # cases.jsonl + baselines
ports/                     # generated Blood ports/workspaces
.github/workflows/
```

No empty scaffolding.

## Working Rules

- Read before writing. Confirm local patterns.
- One lane = one owner = disjoint write scope. No two writers on same files.
- Worktree per lane: `wt/<lane>-w<wave>` / branch `lane/<lane>/w<wave>-<slug>`.
- Small, reversible, evidence-backed commits.
- Narrowest checks first; broader gates before merge.
- Never claim tests passed unless run. Never claim "works" without command/output.

## ECC / Swarm Operating Model

Default swarm, not solo. Use `/orchestrate` wave-by-wave (see `docs/plan/08-swarm-execution-map.md`).

- **Specialists:** planner/architect (pipeline+mapping+ADRs), tdd-guide (RED first), code-reviewer+security-reviewer (before merge), build-error-resolver/e2e-runner (gate failures), docs/doc-updater, source-lang specialists for playbooks, script-language specialist.
- **Lanes (disjoint):** SPEC, SKILL, SCRIPTS, CASES, VERIFY, DOCS+ORCH (per 08-swarm-execution-map).
- **Protocol:** scout -> plan -> parallel build -> independent review -> independent test -> reconcile -> integrate. No integration before reconciliation.
- **Lane DoD:** code + tests + docs/ADR update (if decision) + command evidence + reviewer pass + no unresolved security finding.

## Plan / Execution Map (follow these)

- `docs/plan/00-master-plan.md` — mission, M0-M5, R0-R5, kill criteria, **First 10 Tasks**.
- `docs/plan/08-swarm-execution-map.md` — waves W0-W5, task rows, gates, handoffs.
- `docs/plan/quality-gates.md` — concrete gate commands (mark TBDs explicitly).
- `docs/decisions/ADR-0001-project-charter.md` — D1-D6 pending decisions.

**Milestones:** M0 bootstrap -> M1 Python->Blood vertical slice (R1 gate) -> M2 hardened pipeline + 2nd playbook -> M3 CI/bench/3+ slices -> M4 playbook ecosystem -> M5 hardening/adoption.
**Gates:** R0 skeleton+CI+pin, R1 MVP slice green, R2 deterministic pipeline, R3 matrix+bench, R4 3+ playbooks, R5 24h regression/audit/freeze.

## Quality Gates (minimum)

- format/lint
- unit/script tests
- characterization fixture diff
- e2e vertical-slice: `source -> record -> port -> blood check/test -> diff/gate`
- security scan (secrets/deps/SAST)
- build/release artifact check

Run commands from `docs/plan/quality-gates.md`; record exact output/log paths.

## Session Notes

- Desktop/global AGENTS rules apply (TDD, security, caveman/ponytail, ECC). Project rules win on project specifics.
- If unclear: write open question in plan/ADR — do not silently assume.
- Never claim Blood is built here; Blood is the target. This repo builds the porting system.
