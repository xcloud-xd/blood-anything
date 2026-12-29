# 08 - Swarm Execution Map (blood-anything)

- **Status:** planning (ORCHESTRATION). **Execution not started: repo currently has plans/docs + `rust-anything/` reference clone only; no blood-anything artifacts yet.**
- **Mission (explicit):** build **blood-anything** = a **clone/adaptation of [`rust-anything`](https://github.com/erkamyaman/rust-anything) for the Blood language**. **Same structure/layout/skill shape as rust-anything, adapted to Blood.** Not building the Blood language/compiler.
- **Blood boundary:** Blood already exists (anomalyco/blood, pre-alpha, `blood check/build/run/test/fmt`, MIT). blood-anything ports anything to Blood via evidence-gated pipeline `profile -> plan -> bridge -> record -> port -> diff -> bench -> shadow -> gate`.
- **Siblings:** `00-master-plan.md`, `06-testing-benchmarks.md`, `07-docs-community-release.md`, `quality-gates.md`, `docs/decisions/ADR-0001-project-charter.md`.
- **Model:** swarm, not solo. Scout -> plan -> parallel build (disjoint scopes) -> independent review -> independent test -> reconcile -> integrate. No integration before reconciliation.
- **Law:** TDD first (failing test named/captured before impl). Evidence = command + exit status + log/artifact path. No "proven"; use `tested` / `measured` / `unknown`. Never loosen gate without explicit user approval quoted in report.

## 0. Structure mirror (rust-anything -> blood-anything)

W0 first deliverable is a **real skeleton mirroring rust-anything structure exactly (names/shape), adapted for Blood**. Mirror, then fill.

| rust-anything (source shape) | blood-anything (target, same shape) | Blood adaptation |
|---|---|---|
| `skills/rust-anything/SKILL.md` | `skills/blood-anything/SKILL.md` | Rust->Blood pipeline/commands/risks; keep structure/sections |
| `skills/rust-anything/whole-app.md`, `new-app.md` | `skills/blood-anything/whole-app.md`, `new-app.md` | same flow, Blood toolchain |
| `skills/rust-anything/languages/*.md` | `skills/blood-anything/languages/*.md` (start python/typescript/go/...) | source-lang playbooks targeting Blood |
| `scripts/*.py` (record/gate/analyze/selftest/worth-it/...) | `scripts/*.py` (same roles/names where sensible) | Blood compile/test/run; Blood case format; no Rust toolchain assumptions |
| `tests/*.rs` (+ selftest) | `tests/` (script/skill tests; language chosen by D2) + fixtures | verify Blood porting workflow, not compiler |
| `demo/fixtures/*`, `cases`/recorded artifacts | `fixtures/`, `cases/`, `ports/` | source fixtures + recorded Blood ports |
| `src/` + `crates/*` CLI (`cargo`/clap) | `src/` + thin CLI wrapper skeleton (D1/D2) | wraps same commands; optional after M1 proves scripts |
| `.github/workflows/*.yml` | `.github/workflows/*.yml` | run blood-anything gates; pin Blood toolchain |
| `.githooks/` | `.githooks/` | same guardrails |
| `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `docs/*` | same | mission = port-to-Blood clone of rust-anything |
| `Cargo.toml`/Rust packaging | packaging for chosen impl (D2) | only if/when CLI wrapper exists; do not force Cargo if script-first |

No fake files: create a file only when it has real content or a failing-test-backed stub.

## 1. Lanes / Agents / Scopes

| Lane | Routed agent | Write scope (disjoint) | Worktree | Branch |
|---|---|---|---|---|
| SPEC | architect/planner | `docs/decisions/**`, `docs/plan/**` (gate-only), `docs/spec/**` | `wt/spec-wN` | `lane/spec/wN-<slug>` |
| SKILL | docs + prompt engineer | `skills/blood-anything/**`, `SKILL.md` shim if needed | `wt/skill-wN` | `lane/skill/wN-<slug>` |
| SCRIPTS | tooling engineer | `scripts/**`, `src/**` (helpers/CLI skeleton) | `wt/scripts-wN` | `lane/scripts/wN-<slug>` |
| CASES | tdd-guide + fixture engineer | `cases/**`, `fixtures/**`, `ports/**` | `wt/cases-wN` | `lane/cases/wN-<slug>` |
| VERIFY | qa + ci engineer | `tests/**`, `.github/workflows/**`, `.githooks/**`, lint/config files | `wt/verify-wN` | `lane/verify/wN-<slug>` |
| DOCS | docs writer | `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `docs/guides/**` | `wt/docs-wN` | `lane/docs/wN-<slug>` |

ORCH owns MAP/claims, spawns agents, merges only after reconciliation. Shared read-only inputs: AGENTS.md, quality-gates.md, rust-anything reference, Blood docs (external).

## 2. MAP / Handoff / Evidence

**MAP (`docs/plan/map.md`, ORCH-only updates):**

| unit-id | lane | state | owner | claim-time UTC | checkpoint (<=2h) | evidence |
|---|---|---|---|---|---|---|

States: `open|claimed|done|blocked`. Claim valid only when deps `done`. Lapsed claim (>2h no checkpoint) => reopen; re-verify.

**HANDOFF.md (each lane worktree, wave end/stop):**

```md

# HANDOFF - <lane> - <wave>
- State:
- Next unit:
- Evidence (RED/GREEN commands + exit + logs):
- Files changed:
- Risks/blocks:
- Skill/context for next agent:
- Open questions (owner):
```

**Done evidence per task:** RED log (failing test/check) -> GREEN log (pass) -> command + exit status + artifact path. Non-code task: review/command evidence explicitly labeled `non-code`.

## 3. Wave Overview (reality-aligned)

| Wave | Milestone | Gate | Focus / first deliverable |
|---|---|---|---|
| W0 | M0 Bootstrap | R0 | **create real rust-anything-mirrored skeleton** (dirs/files/stubs) + gates + failing tests + MAP; no artifact claims before this |
| W1 | M1 Pipeline skeleton | R1 | profile/plan/record/diff scripts + SKILL contract tests; Python->Blood playbook draft |
| W2 | M1 Vertical slice | R2 | **one Python CLI/module ported to Blood end-to-end**, case recorded, diff/gate pass |
| W3 | M2 Hardening/release | R3 | CI, docs, packaging, release v0.1.0 checklist |
| W4 | M3 Playbook expansion | R4 | second source-language playbook + case |
| W5+ | M4+ Scale | R5 | more playbooks, shadow/bench automation, external contributor dry-run |

## 4. Task Graph

Column key: Verification (future) = command to run when implemented; evidence recorded in MAP.

### W0 - Bootstrap / rust-anything structure mirror (serial where forced)

| ID | Lane | Task | Depends on | Output | Acceptance (TDD first) | Verification (future) | Risk |
|---|---|---|---|---|---|---|---|
| T0.0 | SPEC | Confirm D1-D6 decisions (artifact=skill-first mirror, impl lang, Blood pin, case format, gate, license) | - | ADR-0001 updated | decisions recorded or explicitly open with owner | review (`non-code`) | silent assumption - block on D1/D2/D3 |
| T0.1 | VERIFY | Create test harness + failing tests for required rust-anything-mirrored structure + gate/skill contract | T0.0 | `tests/test_structure_mirror.py`, `tests/test_skill_contract.py`, `tests/test_gate_runner.py` (failing) | RED: fails because skeleton/scripts missing; asserts required dirs/files/sections/exit codes | `python -m pytest -q` (expect RED then GREEN) | overfit paths - assert minimal required set |
| T0.2 | SKILL | Create `skills/blood-anything/` skeleton mirroring rust-anything (`SKILL.md`, `whole-app.md`, `new-app.md`, `languages/python.md` stub) | T0.1 | skill dir/files | RED seen; GREEN: contract tests pass; states clone-of-rust-anything-for-Blood + no-Blood-build boundary | `python -m pytest -q tests/test_skill_contract.py` | stale Rust wording - adapt to Blood |
| T0.3 | SCRIPTS | Create `scripts/` + gate runner + case schema (mirror script roles; Blood-adapted) | T0.1 | `scripts/gate.*`, `scripts/record.*` stubs, `cases/schema.*` | RED seen; GREEN: gate-runner tests pass; emits report | `python -m pytest -q tests/test_gate_runner.py` | Windows path issues - pathlib/PS-safe |
| T0.4 | CASES | Create `fixtures/` + `cases/` + `ports/` layout with one tiny Python fixture placeholder | T0.1 | fixture/case dirs + README notes | structure exists; fixture runnable by Python; no fake Blood output | `python fixtures/python/hello.py` (log) | empty scaffolding - keep minimal real content |
| T0.5 | DOCS | Create README/CONTRIBUTING/CHANGELOG stating clone-of-rust-anything-for-Blood, same structure, how to run gates | T0.2 | `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md` | non-code review: commands match quality-gates; Blood external/pre-alpha | link/command review (`non-code`) | stale commands - copy from quality-gates |
| T0.6 | VERIFY | Add CI workflow + githook/config stubs mirroring rust-anything guardrails (adapted) | T0.3,T0.5 | `.github/workflows/ci.yml`, `.githooks/*` or equiv | workflow runs tests/lint; green on push | CI run URL/log | tool missing on runner - mark/guard TBD |
| T0.7 | ORCH | R0 reconciliation + MAP created; skeleton mirror verified | T0.1-T0.6 | `docs/plan/map.md`, `docs/plan/gate-reports/R0.md` | all W0 evidence linked; mirror checklist passed; no unresolved blocking finding | review checklist + gate logs | missing evidence - block merge |

**W0 parallel batches:** {T0.0} -> {T0.1} -> {T0.2, T0.3, T0.4} (disjoint) -> {T0.5, T0.6} -> {T0.7}.

### W1 - Pipeline Skeleton (TDD)

| ID | Lane | Task | Depends on | Output | Acceptance (TDD first) | Verification (future) | Risk |
|---|---|---|---|---|---|---|---|
| T1.1 | VERIFY | Failing tests for pipeline stages: profile/plan/bridge/record metadata | T0.7 | `tests/test_pipeline.py` | RED: missing script/module functions | `python -m pytest -q tests/test_pipeline.py` | overfit to impl - assert outputs/records |
| T1.2 | SCRIPTS | Implement minimal `profile` + `plan` (source scan -> JSON plan) | T1.1 | `scripts/profile.*`, `scripts/plan.*` | RED seen; GREEN: deterministic output | `python -m pytest -q tests/test_pipeline.py -k profile_or_plan` | parsing complexity - limit to Python subset |
| T1.3 | SCRIPTS | Implement `record` + `diff` report writer (case record + expected/actual diff) | T1.1 | `scripts/record.*`, `scripts/diff.*` | RED seen; GREEN: writes record/report | `python -m pytest -q tests/test_pipeline.py -k record_or_diff` | path handling Windows - normalize |
| T1.4 | SKILL | Expand Python->Blood playbook with mapping table + verification recipe | T0.2 | `skills/blood-anything/languages/python.md` (or playbooks/python.md) | includes scope/mappings/hazards/commands; unverified marked | review + link check | inaccurate Blood syntax - mark proposed/verify later |
| T1.5 | CASES | Add Python fixture source (small CLI/module) + expected behavior | T0.4 | `cases/python-cli-smoke/source/*`, `expected/*`, `case.yaml` | fixture runs with Python; expected output captured | `python ...` (log) | fixture too big - keep <100 LOC |
| T1.6 | ORCH | R1 reconciliation | T1.2-T1.5 | `gate-reports/R1.md` | tests green; playbook/case/docs consistent | `python -m pytest -q` + review | hidden coupling - integration check |

**W1 parallel batches:** {T1.1} -> {T1.2, T1.3, T1.4, T1.5} (disjoint) -> {T1.6}.

### W2 - Vertical Slice (Python -> Blood)  **MILESTONE**

| ID | Lane | Task | Depends on | Output | Acceptance (TDD first) | Verification (future) | Risk |
|---|---|---|---|---|---|---|---|
| T2.1 | VERIFY | Failing e2e test for Python CLI/module port case (expects Blood files + gate report) | T1.6 | `tests/test_vertical_slice_python.py` | RED: no generated Blood/gate report yet | `python -m pytest -q tests/test_vertical_slice_python.py` | Blood toolchain unavailable - detect/skip with reason or fixture mode |
| T2.2 | SKILL | Finalize Python playbook for selected case (argv/stdout/pure logic) | T1.4,T1.5 | Python->Blood playbook | maps used constructs; lists unsupported constructs; commands verified | review + `blood check` dry-run log | Blood syntax mismatch - verify with real toolchain |
| T2.3 | SCRIPTS | Implement `bridge` helper: emit Blood skeleton + TODO markers from plan | T2.1 | `scripts/bridge.*`, templates | RED seen; GREEN: generates Blood project/files for fixture | `python -m pytest -q -k bridge` | bad codegen - keep minimal/manual-safe |
| T2.4 | CASES | **Port Python CLI/module to Blood (vertical slice)**; record case | T2.2,T2.3 | `cases/python-cli-smoke/blood/**`, `record.md` | source behavior recorded; Blood port checks/tests/runs; diff/gate pass recorded | `blood check ...`; `blood test ...` or `blood run ...` (logs) | Blood pre-alpha/platform limits - record block reason + fallback |
| T2.5 | VERIFY | Run diff/gate: compare source vs Blood outputs; produce gate report | T2.4 | `cases/python-cli-smoke/gate-report.*`, updated test | RED seen; GREEN: e2e passes; report shows pass/fail with evidence | `python -m pytest -q tests/test_vertical_slice_python.py` | false green - compare normalized exit+stdout+stderr |
| T2.6 | ORCH | R2 reconciliation (vertical-slice signoff) | T2.5 | `gate-reports/R2.md` | vertical slice meets milestone: Python CLI/module ported to Blood, case recorded, diff/gate pass | all logs linked in MAP | "pass" without Blood run evidence - require command log |

**W2 parallel batches:** {T2.1} -> {T2.2, T2.3} -> {T2.4} -> {T2.5} -> {T2.6}.

### W3 - Hardening / Release

| ID | Lane | Task | Depends on | Output | Acceptance (TDD first) | Verification (future) | Risk |
|---|---|---|---|---|---|---|---|
| T3.1 | VERIFY | Add regression tests for gate/report format + no-loosen rule checks | T2.6 | `tests/test_gate_policy.py` | RED then GREEN; fails if gate thresholds loosened without marker | `python -m pytest -q` | brittle policy test - check explicit config |
| T3.2 | SCRIPTS | Add `shadow`/`bench` stub commands (record-only, safe) | T2.6 | `scripts/shadow.*`, `scripts/bench.*` | tests first for output schema; no fake perf claims | `python -m pytest -q -k shadow_or_bench` | fake numbers - mark measured/unknown |
| T3.3 | DOCS | README/SKILL quickstart with verified commands + case study link | T2.6 | README, SKILL, CONTRIBUTING, CHANGELOG | commands verified or marked untested; case study linked | link check + command replay | doc drift |
| T3.4 | VERIFY | CI matrix + artifact upload for case logs | T3.1 | workflow updates | CI green; logs/artifacts retained | CI run | Windows Blood missing - conditional gate |
| T3.5 | ORCH | R3 release reconciliation / v0.1.0 readiness | T3.1-T3.4 | `gate-reports/R3.md`, release checklist | all gates green; changelog ready; tag instructions | gate report | premature release - block on missing evidence |

**W3 parallel batches:** {T3.1, T3.2, T3.3} -> {T3.4} -> {T3.5}.

### W4+ - Expansion (DRAFT, locked at R3)

| ID | Lane | Task | Depends on | Output | Acceptance (TDD first) | Verification (future) | Risk |
|---|---|---|---|---|---|---|---|
| T4.1 | CASES | Second Python case (module with tests) | R3 | `cases/python-module/*` | RED test first; gate pass | pytest + blood commands | scope creep |
| T4.2 | SKILL | Next source-lang playbook stub + case candidate (same structure) | R3 | `skills/blood-anything/languages/<lang>.md` | marked Proposed/Open; no fake support | lint/contract tests | unsupported claims |
| T4.3 | SCRIPTS | Automate shadow run compare (source vs Blood stdout/exit) | R3 | script + tests | deterministic compare; logs diff | pytest | nondeterminism |
| T4.4 | ORCH | R4 reconciliation | T4.1-T4.3 | gate report | evidence complete | report | - |
| T5.x | ALL | Scale playbooks/cases; external dry-run; R5 | R4 | playbooks/cases/report | fresh-user can run one case | dry-run log | Blood pre-alpha churn |

## 5. Parallel Batches / Serialization Points

- **W0:** T0.0 -> T0.1 -> (T0.2 || T0.3 || T0.4) -> (T0.5 || T0.6) -> T0.7. Serial: decisions + test contract.
- **W1:** T1.1 -> (T1.2 || T1.3 || T1.4 || T1.5) -> T1.6.
- **W2:** T2.1 -> (T2.2 || T2.3) -> T2.4 -> T2.5 -> T2.6. Serial: real port needs playbook+bridge; gate needs case.
- **W3:** (T3.1 || T3.2 || T3.3) -> T3.4 -> T3.5.
- **Rule:** if scopes collide, later claim re-serializes; ORCH records in MAP.

## 6. Reconciliation Gates (R0-R5)

| Gate | When | Required evidence | Pass criteria | Blocks |
|---|---|---|---|---|
| R0 | after W0 | pytest logs, CI config review, mirrored skeleton present | structure mirror exists; harness runs; first RED/GREEN cycle recorded; no missing gate command | W1 |
| R1 | after W1 | pipeline unit tests, playbook review, fixture run log | profile/plan/record/diff tests green; Python fixture runs | W2 |
| R2 | after W2 | vertical-slice case record, blood check/test/run logs, diff/gate report | **Python CLI/module ported to Blood, case recorded, diff/gate pass** (or explicit blocked reason with evidence) | W3 |
| R3 | after W3 | CI run, README/SKILL/CHANGELOG review, gate policy tests | release checklist complete; no loosened gates; v0.1.0 taggable | W4/release |
| R4 | after W4 | second playbook/case evidence, shadow compare logs | >=2 cases reproducible; no regressions | scale-out |
| R5 | M4+ | external dry-run, perf/bench records, stability review | fresh agent/user can run case from docs; known limits documented | public expansion |

Reconciliation mechanics (every gate): 3 independent reviewers (correctness / security-safety / rules-docs) + independent test rerun + docs consistency check. Findings become fixes/tests before integration.

## 7. Done-Evidence Template

```text

<ID> RED    - <command> - exit <n> - <log path> - tested
<ID> GREEN  - <command> - exit 0   - <log path> - tested
<ID> REVIEW - <reviewer/notes> - <report path> - non-code/tested
```

Minimum for W2 vertical slice: Python source run log, generated Blood files, `blood check`/`blood test`/`blood run` log (or platform-blocked evidence), diff report, gate report.

## 8. Risks / Kill Switches

| Risk | Trigger | Response |
|---|---|---|
| Blood pre-alpha breaks syntax/tooling | `blood check` fails on known-good case after upgrade | pin Blood version in case metadata; mark blocked, no fake pass |
| Windows Blood unsupported | cannot run blood on Windows | run Blood gates on WSL/Linux CI; mark local Windows as `unknown` with evidence |
| Over-broad port scope | case grows past small CLI/module | kill/descope to deterministic subset; record unsupported |
| Fake green | diff ignores stderr/exit code | gate compares exit+stdout+stderr normalized; failing test required |
| Gate loosened silently | threshold/skip added | T3.1 policy test + R-gate review; requires user approval quote |
| Structure drift from rust-anything | new layout diverges without reason | justify in ADR; default = mirror rust-anything shape |
