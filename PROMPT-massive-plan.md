# PROMPT: Blood-Anything Massive Master Plan (ECC Swarm)

Paste this into a new session in `C:\Users\Xcloud\Desktop\blood-anything`.

---

You are the planning lead for **blood-anything** (greenfield). Read `AGENTS.md` first. Then produce a **massive, execution-ready master plan** for building **Blood** - a new programming language - and the **blood-anything** toolchain/platform around it. No implementation code in this session; planning only.

## Mission

Design the full program to build Blood from zero to real-world usable: language spec, compiler, runtime, stdlib, package manager, formatter, LSP, CLI, tests, CI, security, docs, benchmarks, release, and adoption. Treat this as a massive multi-month project. Optimize for correctness, developer trust, and compounding delivery.

## How to work (mandatory)

- Use **ECC fully**. Adapt ECC patterns to this project; do not plan a solo linear build.
- Start with a **scout wave** (parallel read-only): inspect `AGENTS.md`, the `rust-anything` skill (`C:\Users\Xcloud\.config\opencode\skills\rust-anything\SKILL.md` + its `whole-app.md`) for workflow inspiration only, and any local constraints. Do not copy rust-anything; extract useful process ideas.
- Run a **swarm planning session** with parallel specialist lanes. Use subagents aggressively (planner, architect, security-reviewer, go/rust/typescript language experts as needed, tdd-guide for test strategy, doc-updater for doc plan). Each lane owns a disjoint planning artifact/section.
- Produce a **dependency graph + wave plan**. Every task has: owner lane, inputs, outputs, acceptance criteria, verification command/evidence expected later, risk, rollback.
- Use **worktree-per-lane** as the execution model in the plan (specify branch/worktree naming). Plan for parallelism by default; serialize only on true dependencies.
- Include a **reconciliation + integration gate** after every wave (review, security, test-strategy, docs-consistency).
- TDD is law: every implementation task in the plan must name the tests/spec that will be written first.
- No vague tasks. No "research more" without a concrete question, owner, and decision deadline.

## Required outputs (write these files)

Create `docs/plan/` and write:

1. `docs/plan/00-master-plan.md` - executive summary, north star, non-goals, success metrics, kill criteria, phased roadmap.
2. `docs/plan/01-language-design.md` - syntax/semantics vision, type system, memory model, concurrency model, error handling, modules/packages, FFI/interop, safety guarantees, open decisions (with options + recommendation).
3. `docs/plan/02-compiler-architecture.md` - front/mid/back end, lexer/parser, AST/IR, typecheck, borrow/ownership or equivalent model (if any), codegen targets, optimization, diagnostics, incremental builds.
4. `docs/plan/03-runtime-stdlib.md` - runtime, memory/allocator, concurrency runtime, stdlib scope by tier, platform targets.
5. `docs/plan/04-toolchain.md` - `blood` CLI, formatter, LSP, package manager/registry, test runner, build system, debugger/profiler hooks.
6. `docs/plan/05-security-supply-chain.md` - threat model (parser, macros/codegen, packages, FFI, build scripts), sandboxing, signing, SBOM, secrets policy, fuzzing, audit gates.
7. `docs/plan/06-testing-benchmarks.md` - conformance suite, golden tests, fuzz/property tests, e2e, perf benchmarks, regression gates, CI matrix.
8. `docs/plan/07-docs-community-release.md` - spec/docs site, tutorials, migration guides, RFC process, versioning, release channels, governance.
9. `docs/plan/08-swarm-execution-map.md` - **the core ECC swarm plan**: lanes, agent types, worktree names, wave-by-wave task graph, dependencies, parallel batches, handoffs, reconciliation gates, and "done" evidence per task.
10. `docs/plan/09-risks-open-questions.md` - ranked risks, unknowns, spikes, decision owners, time-boxes.
11. `docs/plan/quality-gates.md` - concrete commands/checks to run once stack is chosen; mark TBDs explicitly.

Also write:

- `docs/decisions/ADR-0001-project-charter.md` (initial charter + key pending decisions).

## Required content rules

- Be specific about tradeoffs. For every major decision give >=2 options, recommendation, and why.
- Separate **decided / proposed / open** clearly.
- Include a realistic milestone ladder (M0 bootstrap -> M1 language core -> M2 compiler+runtime -> M3 stdlib+toolchain -> M4 ecosystem -> M5 production hardening). Adjust names if better, but keep the ladder.
- Include at least one "vertical slice" milestone that delivers a tiny but real end-to-end Blood program compiled/run/tested.
- Map every milestone to swarm lanes and verification gates.
- Assume the project will use git worktrees, CI, ADRs, and strict TDD from day one.
- Call out what to borrow as process inspiration from rust-anything (profile/plan/unit/gate discipline) vs what must be different for a new language.

## Format

- Markdown, skimmable, tables where useful.
- Every task row: `ID | Lane | Task | Depends on | Output | Acceptance | Verification (future) | Risk`.
- End `00-master-plan.md` with a "First 10 tasks to execute" list that can be started immediately.

## Stop condition

Stop when all required files exist, are internally consistent, and the swarm execution map is concrete enough that multiple agents could start Wave 1 in parallel without guessing.
