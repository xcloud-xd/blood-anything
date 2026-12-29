# blood-anything — Master Plan

**Date:** 2026-12-28
**Status:** Proposed plan, execution-ready after charter acceptance
**Charter:** [`docs/decisions/ADR-0001-project-charter.md`](../decisions/ADR-0001-project-charter.md) (proposed)
**Upstream reference (clone source):** [`rust-anything`](https://github.com/erkamyaman/rust-anything) — blood-anything clones/adapts its structure + workflow for Blood.

## Executive Summary

**Blood** is an existing programming language by OpenCode/anomalyco (<https://github.com/anomalyco/blood>, <https://blood-lang.org>, 19k stars, MIT, C implementation, **pre-alpha**, no backward-compat guarantee before 1.0). Blood compiles native + WASM, has compile-time ownership checking (no GC, no lifetime params), structured concurrency (`race`/`parallel`/time limits, scope waits), services (`needs`/`provide`) for DI/testing, built-in `blood test` (property-based + shrink + `--replay`), model checking (`pkg/verify`), `@derive` (JSON/CLI/HTTP), LSP/formatter/package manager/benchmark/profile in-toolchain, and std/pkg for ui, sql, http/grpc, serde formats, compress, regex/diff/fuzzy/syntax, image/audio/color/math. Platforms: macOS 15+ (Apple Silicon), Linux x86-64/arm64, Windows 10/11 experimental.

**blood-anything is a clone/adaptation of rust-anything for the Blood language.** Same repo structure/layout as rust-anything, adapted so the workflow makes existing code run in Blood (evidence-gated porting). It is **not** a new language, not a Blood compiler fork, not a runtime/stdlib project. MVP artifact is **skill-first** (matching rust-anything's skill shape): `skills/blood-anything/SKILL.md` + source-language playbooks + scripts/helpers that drive the real anomalyco/blood toolchain and produce replayable, evidence-backed Blood ports. Unit of progress: one small verified end-to-end port slice with recorded cases, deterministic diff/gate, and command evidence.

## North Star

- Make porting real systems/workloads into Blood repeatable, evidence-backed, and safe.
- Mirror rust-anything's proven discipline (`profile -> plan -> bridge -> record -> diff -> bench -> shadow -> gate`) with Blood-specific semantics.
- Prefer correctness + developer trust over demo speed.
- Ship small vertical slices that compound: source unit -> Blood port -> record/tests -> diff -> gate -> next unit.
- Treat Blood pre-alpha instability as controlled risk (pin version/commit, record toolchain, kill-switch/skip with evidence).

## Non-Goals (M0-M5)

| Non-goal | Rationale | Revisit trigger |
|---|---|---|
| Building/forking the Blood language, compiler, runtime, stdlib | Blood exists (anomalyco/blood); we build the porting system around it | upstream gap blocks MVP and no workaround |
| Big-bang whole-repo rewrites | unsafe, unreviewable | never default; only per approved slice |
| Guaranteeing semantic identity for undefined/unsafe source behavior | must map to Blood-defined behavior explicitly | source spec + tests define behavior |
| Supporting every source language in M0/M1 | depth beats breadth | after M1 vertical slice green |
| Hosted SaaS/registry/platform | skill-first repo is enough | M4+ adoption proves need |
| Backward-compat promise for blood-anything playbooks pre-1.0 | fast learning phase | 1.0 adoption milestone |
| Hiding Blood ownership/concurrency constraints | Blood model is the point; shims must be explicit | never |

## Structure Mirror (rust-anything -> blood-anything)

**Rule:** mirror rust-anything repo structure 1:1. Same paths/names where practical; content adapted for Blood (`blood check/test/run/new`, ownership/services/concurrency, pinned Blood toolchain). Phase tag = when populated/implemented (MVP may stub non-critical surfaces, but target layout remains 1:1).

| rust-anything (source) | blood-anything (mirror) | Purpose / adaptation | Phase |
|---|---|---|---|
| `skills/rust-anything/SKILL.md` | `skills/blood-anything/SKILL.md` | Main skill: profile/plan/bridge/record/port/diff/bench/shadow/gate for Blood | M0 skeleton, M1 usable |
| `skills/rust-anything/whole-app.md` | `skills/blood-anything/whole-app.md` | Whole-app migration flow, adapted to Blood workspaces/toolchain | M1 stub, M2+ |
| `skills/rust-anything/new-app.md` | `skills/blood-anything/new-app.md` | New-app flow, Blood conventions | M2+ |
| `skills/rust-anything/languages/*.md` | `skills/blood-anything/languages/*.md` | Source-language playbooks (python/go/ts/java/ruby/php/csharp/kotlin/powershell/swift/c etc. as added) | M1 python first; M2+ expand |
| `scripts/` (helpers, release/npm checks, etc.) | `scripts/` | Blood-adapted helpers (record/diff/gate/bench wrappers, toolchain pin/check) | M0-M2 |
| `tests/` | `tests/` | RED-first tests for scripts/skill/CLI behavior | M0+ |
| `docs/` (+ STATUS/DECISIONS patterns) | `docs/` (`plan/`, `decisions/`, status/real-world as added) | Plans, ADRs, evidence, case studies | M0+ |
| `examples/` | `examples/` | Small verified port examples/demos | M1+ |
| `fixtures/` / case recordings | `fixtures/` + `cases/` (+ `ports/` work artifacts) | Golden inputs/outputs, baselines, diff artifacts | M0 stub, M1 real |
| `src/` + `crates/` | `src/` + `crates/` | CLI/wrapper layout mirror (Rust in rust-anything; blood-anything keeps same structure; thin wrapper only if D1 selects hybrid) | M2+ / per D1 |
| `Cargo.toml`, `Cargo.lock` | `Cargo.toml` (+ lock when CLI exists) | Build manifest mirror for wrapper/CLI surface | M2+ / per D1 |
| `npm/` | `npm/` | Distribution packaging mirror | M3+ / per D1 |
| `plugin/`, `.claude-plugin/`, `.mcp.json` | `plugin/`, `.claude-plugin/`, `.mcp.json` | Agent/plugin/MCP packaging surface | M2+ |
| `.github/` workflows | `.github/workflows/` | 3-OS CI, gates, release checks | M0 |
| `action.yml` | `action.yml` | GitHub Action surface mirror | M3+ |
| `demo/`, `evals/`, `website/` | `demo/`, `evals/`, `website/` | Demos/evals/site mirror | M3-M4 |
| `README.md` | `README.md` | Mission, install/use, evidence rules, Blood target disclaimer | M0 stub, M1 real |
| `LICENSE-MIT` / license | `LICENSE` (MIT, aligned with Blood) | License | M0 |
| `CHANGELOG.md` | `CHANGELOG.md` | Release notes | M1+ |
| `CONTRIBUTING.md` | `CONTRIBUTING.md` | Contribution/playbook workflow | M2+ |
| `CONTRIBUTORS.md` | `CONTRIBUTORS.md` | Contributors | M4+ |
| `SECURITY.md` | `SECURITY.md` | Security policy/reporting | M2 |
| `CODE_OF_CONDUCT.md` | `CODE_OF_CONDUCT.md` | Community conduct | M2 |
| `ACCESSIBILITY.md` | `ACCESSIBILITY.md` | Accessibility notes | M4+ |
| `DECISIONS.md` (+ ADRs) | `docs/decisions/` (+ index as needed) | Decisions/ADRs (same discipline) | M0 |
| `AGENTS.md` / `CLAUDE.md` | `AGENTS.md` / `CLAUDE.md` | Agent instructions; keep aligned | M0 |
| `.gitignore`, `.gitattributes`, `.editorconfig` etc. | same | Repo hygiene | M0 |

**Not mirrored as implementation target:** Blood compiler/runtime/stdlib source. We pin/use Blood toolchain; we do not vendor or redesign it.

## Success Metrics

| Milestone | Success metric (all must hold) | Evidence level |
|---|---|---|
| M0 | rust-anything skeleton/layout mirrored for blood-anything (key dirs/files/placeholders) + charter/ADRs + skill skeleton + CI green on 3 OS; quality-gates commands run/logged; fixture harness stub RED recorded; Blood pin strategy documented | tested |
| M1 | One small Python CLI/module ported end-to-end to Blood; recorded cases pass in `blood test`; diff/gate pass; `blood check` clean; replay command documented; demo runs on pinned Blood toolchain | tested / measured |
| M2 | Pipeline hardened (profile/plan/record/port/diff/bench/gate) + 2nd source-lang playbook; failure taxonomy + kill-switch rules exercised | tested |
| M3 | CI matrix + benchmarks/profiles captured; regression corpus grows; 3+ real port slices green | measured |
| M4 | Playbook ecosystem (3+ source langs), contribution guide, docs/site examples, adoption pilot | tested |
| M5 | 24h regression/fuzz-style corpus run clean (no unresolved CRITICAL/HIGH); security audit clean; pinned Blood upgrade playbook; v1.0 skill/process freeze | measured |

"Green" = command exit 0 with log/artifact path recorded. No "proven" claims — only tested / measured / unknown.

## Kill Criteria (pre-agreed)

1. **No vertical slice after M1 gate (W3):** cannot port one small Python CLI/module to Blood with passing record/gate -> descope MVP or redesign artifact form.
2. **Blood toolchain instability blocks reproducibility:** pinned Blood version cannot run same slice green on 2 consecutive CI runs and no workaround -> pin older commit/vendor, or pause external adoption lane (explicit ADR).
3. **Ownership/concurrency mapping unsound for target class:** >3 critical semantic mismatches with no safe Blood pattern documented -> restrict source-class scope; do not fake equivalence.
4. **Gate trust broken:** diff/gate passes but manual audit finds semantic mismatch -> freeze new ports, fix oracle/harness before continuing.
5. **Process bloat:** lane produces scope not tied to a gate/metric for 2 waves -> cut lane/scope (never pad).

Kill/descope decisions require explicit user approval quoted in wave HANDOFF.

## Phased Roadmap (M0-M5)

| Milestone | Waves | Definition of done | Primary lanes | Gate |
|---|---|---|---|---|
| M0 Bootstrap | W0 | mirror rust-anything skeleton/structure for blood-anything; AGENTS/plan/ADRs; skill skeleton; source-lang playbook template; fixture harness stub RED; CI 3-OS green; quality gates logged; Blood toolchain pin strategy documented | DOCS, TOOLING, CI/INFRA, TEST | R0 |
| M1 Vertical Slice (Python->Blood) | W1-W3 | pick tiny Python CLI/module; profile+plan; record golden cases; port to Blood; `blood check/test` pass; diff/gate green; replay documented; skill/command surface usable end-to-end | SPEC/PROCESS, PORT, TEST, TOOLING, DOCS | R1 |
| M2 Core Pipeline Hardening | W4-W5 | harden profile/plan/bridge/record/diff/bench/shadow/gate scripts; add 2nd source-lang playbook; failure taxonomy + obligations/coverage ledger; kill-switch fallbacks | PORT, TOOLING, TEST, CI/INFRA | R2 |
| M3 Tooling/CI/Bench | W6-W7 | CI matrix (OS + pinned Blood), benchmark/profile capture, regression corpus, 3+ port slices, shadow-run mode where applicable | CI/INFRA, TEST, PORT, DOCS | R3 |
| M4 Ecosystem/Playbooks | W8 | 3+ source-lang playbooks, contribution workflow, docs/examples/site, adoption pilot port, upstream issue/feedback loop for Blood pre-alpha limits | DOCS, PORT, TOOLING, SEC | R4 |
| M5 Hardening/Adoption | W9-W10 | regression/fuzz-style corpus 24h clean; security audit; Blood upgrade playbook; v1.0 skill/process freeze; release checklist | SEC, TEST, CI/INFRA, DOCS | R5 |

## Milestone -> Swarm Lanes -> Verification Gates

| Lane | Owns | Disjoint scope |
|---|---|---|
| SPEC/PROCESS | ADRs, process rules, gate definitions, glossary, claims format | `docs/decisions/`, `docs/plan/`, `GLOSSARY.md` |
| PORT | source analysis, Blood port slices, mapping notes, language playbooks | `ports/`, `playbooks/`, `skills/blood-anything/languages/` |
| TOOLING | skill/command surface, scripts/helpers, CLI wrappers | `skills/`, `scripts/`, `tools/`, `src/`, `crates/` (when used) |
| TEST | fixtures, golden cases, record/diff/gate harness, regression corpus | `tests/`, `fixtures/`, `cases/` |
| CI/INFRA | workflows, pinned toolchains, cache, release checks | `.github/`, `ci/`, `action.yml` |
| DOCS | README, examples, adoption docs, playbook docs | `README.md`, `docs/` (non-ADR), `examples/` |
| SEC | threat model, supply-chain pinning, secret/dependency scan | `docs/security/`, security CI jobs |

| Gate | Blocking checks (before integration) |
|---|---|
| R0 | 3-OS CI green (tested); ADR-0001 accepted/proposed-reviewed; rust-anything structure mirror skeleton present; harness stub RED evidence; quality-gate commands executed/logged; Blood version pin documented |
| R1 | Python->Blood slice green: recorded cases pass, `blood check` clean, `blood test` pass, diff/gate pass; replay command works; 3 independent reviews (correctness/security/process); zero unresolved CRITICAL/HIGH |
| R2 | pipeline scripts deterministic; failure taxonomy documented; 2nd playbook passes smoke slice; obligations/coverage ledger updated |
| R3 | CI matrix green; benchmark/profile artifacts stored; >=3 slices green; no gate-loosening without approval |
| R4 | >=3 playbooks + adoption pilot green; docs build/check green; security checklist for package/toolchain surfaces |
| R5 | 24h regression run clean; audit/security scan clean; Blood upgrade playbook tested; v1.0 freeze ADR |

## Rust-Anything Borrowed Process vs Blood-Specific Differences

| Borrowed from rust-anything (process/structure) | Blood-specific difference |
|---|---|
| Same repo shape/skill layout (`skills/<name>/SKILL.md`, `whole-app.md`, `new-app.md`, `languages/`) | Name/content target Blood: `skills/blood-anything/*`, Blood commands/semantics |
| `profile -> plan -> bridge -> record -> diff -> bench -> shadow -> gate` pipeline | bridge/port targets Blood source + Blood toolchain, not Rust crates |
| Grill-me design rounds before risky build | Must grill Blood ownership/service/concurrency mapping up front |
| DECISIONS/ADRs, MAP/HANDOFF, claims | Claims must include Blood toolchain version + platform |
| Worktrees/waves, disjoint lanes, reconciliation gate | Same; also isolate Blood version pin changes |
| Kill-switch fallbacks, obligations/coverage ledger | Fallbacks include "unsupported-by-Blood-pre-alpha" with evidence |
| Never loosen gate verdicts without explicit user approval | Same, verbatim rule |
| Evidence levels: tested/measured/unknown | Same; "compiled" != "equivalent" |
| Record/diff/gate discipline | Use `blood test`/golden fixtures; prefer `blood check` for fast loop; `blood test --replay` for shrink cases |
| Small verified units | Unit = port slice with explicit source behavior contract |

Blood-specific constraints to design for:

- **Ownership checked at compile time, no GC/lifetime params:** porting must make moves/borrows explicit; avoid hidden shared mutation assumptions from source.
- **Structured concurrency:** map threads/async races to `race`/`parallel`/scopes; scope waits for all work.
- **Services `needs`/`provide`:** use for DI/mocks instead of monkeypatch/global state.
- **`blood test` is first-class:** property tests + shrinking + replay are primary gate tools.
- **Pre-alpha instability:** pin version, record `blood --version`/commit, keep upgrade playbook, expect breakage.

## Process Law (Decided)

- **TDD law:** every task names failing test/RED evidence first. No behavior change without failing case.
- **Worktrees:** one worktree per lane `wt/<lane>-<wave>`; branch `lane/<lane>/w<wave>-<slug>`.
- **Waves:** parallel build -> independent review -> independent test -> reconcile -> integrate -> gate. No integration before reconciliation.
- **Fixing/finding separation:** reviewers do not fix; implementers do not self-approve.
- **Claims:** MAP table + HANDOFF per wave. Every claim carries evidence level (tested/measured/unknown) and command/artifact path.
- **Never-loosen rule:** gate verdicts never loosened without explicit user approval quoted in report.
- **ADRs:** `docs/decisions/ADR-NNN`, supersede never renumber.
- **CI from day one:** GitHub Actions, 3 OS where feasible, pinned toolchains.

## First 10 Tasks to Execute

| # | Task | Lane | Depends | RED / acceptance | Gate |
|---|---|---|---|---|---|
| 1 | Mirror rust-anything skeleton/structure for blood-anything (`skills/blood-anything/`, `scripts/`, `tests/`, `docs/`, `fixtures/`, `cases/`, `ports/`, `.github/`, root docs/placeholders) + README stub | CI/INFRA | - | acceptance: mirrored dirs/files exist; README states clone-of-rust-anything-for-Blood mission; no fake implementation | R0 |
| 2 | Write ADR-0001 project charter + glossary stub | SPEC/PROCESS | 1 | acceptance: ADR has Status/Context/Decision/Consequences + D1-D6; glossary defines blood-anything/port slice/gate/record | R0 |
| 3 | Pin Blood toolchain strategy (version/commit, install command, `blood --version` capture) | TOOLING | 1 | RED: CI job fails without pin; acceptance: pin file + version capture script/log | R0 |
| 4 | Add quality-gates.md with concrete commands (fmt/lint/test/skill-lint/security scan) | CI/INFRA | 1 | RED: missing command doc check fails; acceptance: every gate has exact command + expected exit code | R0 |
| 5 | Create CI workflow (3 OS) running R0 gates on empty/fixture-only suite | CI/INFRA | 3,4 | RED: workflow absent; acceptance: green run URL/log with OS matrix | R0 |
| 6 | Build fixture harness stub (record input/expected output, diff report) with one intentionally failing sample | TEST | 1 | RED: sample fails as recorded; acceptance: harness emits diff artifact and nonzero exit on mismatch | R0 |
| 7 | Author `skills/blood-anything/SKILL.md` skeleton mirroring rust-anything flow (profile/plan/record/port/diff/gate, evidence rules) | TOOLING | 2 | RED: skill-lint/checklist fails on missing required sections; acceptance: required sections present | R1 |
| 8 | Write Python source-lang playbook template + MVP target selection (tiny Python CLI/module, deterministic I/O) | PORT | 2 | RED: no target selected; acceptance: target doc names module, inputs/outputs, constraints, why small | R1 |
| 9 | Record golden cases for MVP Python target (normal/edge/error) before porting | TEST | 6,8 | RED: cases missing/failing to run against source baseline; acceptance: baseline run log + case files committed | R1 |
| 10 | Port MVP slice to Blood + run `blood check`/`blood test`/diff gate; capture evidence | PORT | 3,7,9 | RED: first `blood test` or diff fails; acceptance: green `blood check` + `blood test` + diff/gate report with pinned Blood version | R1 |

## Decided / Proposed / Open

### Decided

- blood-anything is a clone/adaptation of rust-anything for Blood language; same structure/layout target, adapted to Blood.
- Blood exists (anomalyco/blood). This project does not build/fork Blood language/compiler/runtime.
- Skill-first MVP artifact (SKILL.md + playbooks + scripts/helpers), mirroring rust-anything skill shape.
- MVP source class: small Python CLI/module, end-to-end vertical slice.
- TDD law, evidence levels, worktrees, ADRs, CI from day one.
- Never loosen gate verdicts without explicit user approval quoted in report.

### Proposed (execute unless contradicted by evidence)

- Python as first source-lang playbook (deterministic CLI/module easy to record/gate).
- Pin Blood to a specific release/commit in CI; upgrade via dedicated ADR.
- Use Blood services `needs`/`provide` for DI/mocks in ports where source uses globals/side effects.
- Use `blood test` property tests for invariants after example-based golden cases pass.
- Store port slices under `ports/<source-lang>/<case>/` with `record/`, `blood/`, `diff/` artifacts.

### Open (resolve by ADR)

- D1 Artifact form (skill-first vs CLI binary vs hybrid).
- D2 MVP source language (Python recommended).
- D3 Blood version pinning policy given pre-alpha.
- D4 Equivalence oracle strategy.
- D5 Handling Blood ownership checker gaps.
- D6 Source-lang playbook format.

## Risks / Unknowns

| Risk | Impact | Mitigation |
|---|---|---|
| Blood pre-alpha breaks APIs/tooling | blocked/unstable ports | pin version/commit; CI captures version; upgrade ADR + replay |
| Ownership model mismatch from source semantics | wrong/forced ports | grill mapping; document ownership decisions; prefer explicit data flow |
| No-GC/no-lifetime-param model surprises | perf/ergonomic friction | profile/measure; keep slices small; record patterns |
| Structured concurrency mapping wrong | deadlock/race semantic drift | map to `race`/parallel/scope; add concurrency golden cases |
| Weak equivalence oracle | false green gate | deterministic fixtures, golden diff, property tests, shadow where possible |
| Windows experimental support | CI flake | mark platform status in claims; Linux/macOS required for MVP gate |
| Skill-only ergonomics too thin | adoption friction | evaluate D1 hybrid after M1 evidence |

## Evidence / Claim Format (required)

Every HANDOFF/MAP claim includes:

- `claim`: statement
- `status`: tested | measured | unknown
- `command`: exact command
- `exit`: code
- `artifact`: path/URL/log
- `blood_version`: pinned version/commit
- `notes`: limits/risks
