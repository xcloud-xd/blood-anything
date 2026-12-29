# ADR-0001: blood-anything Project Charter

**Status:** accepted
**Date:** 2026-12-29
**Deciders:** project owner + swarm lanes (SPEC/PROCESS lead)
**Supersedes:** none
**Superseded by:** none

## Context

`rust-anything` (<https://github.com/erkamyaman/rust-anything>) proved a porting process for moving real code into Rust with evidence: `profile -> plan -> bridge -> record -> port -> diff -> bench -> shadow -> gate`, plus worktrees/waves, ADRs, MAP/HANDOFF claims, kill switches, and strict gate discipline.

User mission (exact intent): **clone/adaptation of `rust-anything` for the Blood language** ("blood-anything"), with the **same structure/layout/skill shape as rust-anything**, adapted so it makes existing code run in Blood.

Hard boundary:

- **Blood already exists** (OpenCode/anomalyco: <https://github.com/anomalyco/blood>, <https://blood-lang.org>, MIT, C implementation, pre-alpha, no backward-compat promise before 1.0). This repo does **NOT** design/build the Blood language, compiler, runtime, or stdlib.
- **blood-anything** builds the porting workflow/tooling around the real `blood` toolchain.

Blood facts relevant to this charter (target, not built here):

- Pre-alpha; syntax/semantics may change. Native + WASM. CLI: `blood new|test|run|check|update`.
- Ownership checked at compile time (no GC, no lifetime params). Structured concurrency (`race`/`parallel`/time limits). Services `needs`/`provide`. Result/`??` errors.
- Property tests (`--replay`), model checking (`pkg/verify`), `@derive`, rich std/pkg, built-in LSP/fmt/pkg/bench/profile.
- Known risks: ownership checker gaps; crypto/TLS unaudited (not production); Windows experimental.

## Decision

Create **blood-anything** as a **clone/adaptation of rust-anything for Blood**: same process discipline, same repo structure/layout, adapted targets/gates/mappings for Blood.

### Core decisions

- **Mission:** port/make existing source code run in Blood, with evidence-backed gates.
- **Not doing:** building Blood language/compiler; forking anomalyco/blood as main deliverable.
- **MVP shape (M1):** one Python CLI/module ported end-to-end to Blood (record cases -> port -> `blood check`/`blood test` -> diff/gate pass) plus blood-anything skill/command surface.
- **Process borrowed:** rust-anything pipeline and discipline (profile/plan/bridge/record/diff/bench/shadow/gate, ADRs, MAP/HANDOFF, worktrees/waves, kill switches, obligations/coverage ledger, never loosen gate without explicit user approval, evidence levels tested/measured/unknown).
- **Process adapted for Blood:** use Blood toolchain/gates (`blood check/test/run`, `--replay`), map source semantics to Blood ownership/services/structured concurrency, pin Blood version because pre-alpha.
- **Law:** TDD-first, evidence-not-claims, no fake scope, CI/worktrees/ADRs from day one.

### Key Decisions (D1-D6)

| ID | Decision | Status | Decision / Recommendation | Owner / Next step |
|---|---|---|---|---|
| D1 | Artifact form + repo structure | **Accepted** | **Skill-first, but repo STRUCTURE mirrors rust-anything exactly** (same dirs/layout/skill shape) adapted for Blood (`skills/blood-anything/`, playbooks, scripts, templates, cases, ports, docs/plan, docs/decisions, tests, fixtures, .github/workflows). Thin CLI wrapper after M1. | SPEC/PROCESS + TOOLING. Next: scaffold dirs only when first real file lands (no empty scaffolding). |
| D2 | First source playbook | **Accepted** | **Python** (small CLI/module). Deterministic I/O, easy golden-case recording; avoids Rust-to-Blood syntax-mirroring trap. | PORT lane. Next: create `playbooks/python/` on first real slice (M1). |
| D3 | Blood version pinning policy | **Accepted (local verify; CI unrun)** | Pin exact Blood release tag+commit+asset SHA256. Pinned: `v0.0.26` (2026-12-28), commit `5e39bf1df33b6f948a10ad29dc8060682bf0233d`; all 4 asset SHA256 from release `SHA256SUMS.txt` embedded in `scripts/bootstrap_blood.py` PIN (windows `99ce754484151e748bb0a02d67c5e2889c25ba56f1b1a805a28bc4d96d3f3cbb`, linux-x86_64 `48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6`, linux-arm64 `5dfb7513c951b806aa32caf6c2bfedefd07e509571634624f5f27062ad219870`, macos-arm64 `d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028`). Local `bootstrap_blood.py --platform windows-x86_64 --asset blood.zip` exit 0 (`checksum OK`, `blood 0.0.26 (#2be6ca2d, store vintage #33f2e756)`); `blood_toolchain_probe.py` exit 0. **Not done:** CI run (owner-gated, no git). All 4 pinned assets downloaded locally, checksum verified (windows, linux-x86_64, linux-arm64, macos-arm64); non-windows exec WinError 193 on Windows, CI will exec. | Owner: TOOLING. Next: CI run on Linux to verify pinned bootstrap + native run. |
| D4 | CI OS matrix | **Proposed (workflow wired, unrun)** | Linux primary for native `blood run` (workflow installs clang and reruns e2e for native evidence). Windows supported for `blood check` + `blood test --engine vm`; native run BLOCKED without clang (evidence: local exit 1, `could not start clang.exe`). macOS TBD. | Owner: CI/TOOLING. Next: run `.github/workflows/ci.yml` after git init/push. |
| D5 | Gate commands / quality gates | **Accepted (local evidence; CI unrun)** | Verified local: `python scripts/check_structure.py` exit 0; `python -m pytest -q tests` exit 0 (20 passed); `ruff check scripts tests` exit 0 (`All checks passed!`); `gitleaks dir scripts --no-banner --redact` exit 0 (`no leaks found`); `validate_cases.py --case cases/python-hello` exit 0 (2 valid); `validate_report.py --report .../w1-python-hello/e2e-report.json` exit 0; real e2e exit 0 (hello/calc/tally) with `blood check` + `blood test --engine vm` PASS and native `blood run` PASS 11/11 locally (clang 23.1.7); CI YAML parsed OK. **Known tool issues resolved/remaining:** `ruff format --check scripts tests` was ruff 0.16.10 BOM panic (exit 101) on `tests/test_structure.py`; BOM stripped and `ruff format` applied (exit 0 now). Markdownlint pinned `markdownlint-cli2@0.25.0` exit 0 after cleanup; only MD013/MD060 disabled per D-MD1. Remaining: CI unrun (no git remote, owner-gated). | Owner: TEST+CI. Next: CI run evidence after remote/push.  |
| D-MD1 | Markdown lint rule scope | **Accepted (2026-12-29)** | Disable only MD013 (line-length) and MD060 (table-column-style) in `.markdownlint.jsonc` for legacy plan/template prose; keep other rules active. Pinned gate: `npx --yes markdownlint-cli2@0.25.0 "**/*.md" "#rust-anything/**" "#docs/plan/gate-reports/artifacts/**" "#**/.pytest_cache/**"` now exit 0 after cleanup. Any further rule disable requires ADR update. | Owner: DOCS. |
| D6 | Licensing / attribution | **Accepted (user-confirmed)** | MIT-compatible. `NOTICE` + `LICENSE-MIT` holder set to `xcloud-xd` (user confirmation 2026-12-29). rust-anything + Blood attribution preserved in NOTICE. | Owner: DOCS/LEGAL. Next: none for holder; only legal-name change if user requests. |

## Consequences

### Positive

- Clear scope: reuse rust-anything's proven structure/process; adapt to existing Blood ecosystem.
- Fast learning loop: skill-first + same layout reduces design drift.
- Trustworthy outputs: record/diff/gate + evidence levels make port claims auditable.
- Blood-aligned design: ownership/services/structured concurrency/property tests become port strengths.

### Negative / Costs

- Pre-alpha Blood instability creates churn (pinning/upgrades required).
- Ownership/concurrency mapping may force redesigns of source idioms.
- "Same structure" means discipline overhead from day one (docs/cases/gates).
- Small MVP may not represent hard ports (FFI, async runtime, large stateful systems).

### Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Blood pre-alpha breaking change | gates fail nondeterministically | D3 pin exact commit+checksum; upgrade only via ADR + replay |
| Semantic mismatch hidden by weak tests | false confidence | Golden fixtures + property tests (`blood test`/`--replay`) + shadow where feasible |
| Ownership mismatch | port blocked or unsafe | Explicit ownership/services/concurrency mapping; record unknowns; no silent skips |
| Source-language sprawl | shallow support | D2 Python first; add playbooks only after gate green |
| Process drift/no evidence | untrustworthy "done" | MAP/HANDOFF required; never loosen gates without explicit user approval |
| Attribution/license ambiguity | release/legal friction | D6 confirm MIT + preserve rust-anything/Blood attribution before public release |

## Follow-up

- ADR-0002: confirm D3 Blood pin (commit+checksum) and upgrade policy (owner: TOOLING, due M0/R0).
- ADR-0003: equivalence oracle and fixture format (owner: TEST, due M1 start).
- ADR-0004: Blood ownership/concurrency mapping cookbook for Python ports (owner: PORT, due M1).
- Create `docs/plan/quality-gates.md` and CI workflow (R0) with D4/D5 decisions.
- Create `SKILL.md` skeleton + Python playbook template (R0/R1).

## Acceptance for this ADR

- Status is `accepted`.
- Clone/adaptation of rust-anything for Blood is explicit.
- Boundary explicit: Blood exists; blood-anything does not build Blood.
- D1/D2/D6 recorded; D3-D5 marked TBD with owners + next step.
- Consequences include risks/mitigations tied to pre-alpha Blood and attribution.
