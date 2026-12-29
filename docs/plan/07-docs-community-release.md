# 07 — Docs, Community, Release (blood-anything)

- **Status:** planning (Lane DOCS/RELEASE). Overwrites prior Blood-language-doc plan.
- **Scope:** docs/site/community/release for the `blood-anything` skill/project (porting toolchain that makes anything written in Blood). NOT Blood language docs (Blood is external: anomalyco/blood, <https://blood-lang.org>).
- **Siblings:** `00-master-plan.md` (mission), `04-toolchain.md` (CLI/skill surface), `06-testing-benchmarks.md` (case/gate evidence), `08-swarm-execution-map.md` (lanes/waves), `quality-gates.md` (commands).

Principles: evidence not claims; docs ship in the same change as behavior; stale doc = bug; every example/command verified or marked `untested`.

## 0. Decisions

| Item | Status | Decision |
|---|---|---|
| Primary artifact | **Decided** | Skill-first: `SKILL.md` + source-language playbooks + scripts/helpers. README is entrypoint; SKILL.md is agent-facing contract. |
| Docs location | **Decided** | In-repo markdown (`README.md`, `docs/`, `SKILL.md`, `playbooks/`, `cases/`). No separate site until M2. |
| Site | **Proposed** | GitHub Pages (mdBook or plain markdown render) after M2 when playbooks/case studies exist. M0-M1: GitHub-rendered markdown only. |
| Versioning | **Decided** | Semver for blood-anything releases (`0.x` while Blood is pre-alpha). Changelog records skill/playbook/gate behavior changes. |
| Release channels | **Decided** | `dev` (main, CI green) + `tagged` (`v0.x.y`). No nightly until CI stable. |
| RFC process | **Proposed** | Lightweight RFC for pipeline/gate/contract changes; ADR for local decisions. Required before breaking SKILL contract after v0.1. |
| Community surface | **Proposed** | GitHub issues/discussions; good-first-issue = new source-language playbook case with failing/recorded fixture. |

## 1. Docs Inventory

| Artifact | Purpose | Owner | Milestone | Acceptance |
|---|---|---|---|---|
| `README.md` | Project mission, quickstart, Blood install prereq, pipeline overview, limits | DOCS | M0 draft, M1 verified | Commands copied from README run (or marked `untested`); links resolve; states Blood is external/pre-alpha. |
| `SKILL.md` | Agent-facing skill contract: when to use, inputs/outputs, pipeline steps, gates, safety rules | SKILL lane | M0 skeleton, M1 verified | Frontmatter/format valid for skill loader; every command referenced exists; dry-run examples verified. |
| `AGENTS.md` | Repo working rules (already present) | ORCH | M0 | Matches mission flip; no stale "build Blood compiler" instructions. |
| Playbooks (`playbooks/<lang>.md`) | Source-language porting rules (Python first): mapping table, hazards, Blood idioms, test recipe | SKILL | M1 Python, M2+ others | Each playbook has: scope, mapping table, unsupported cases, verification commands, case-study link. |
| Case studies (`cases/<name>/`) | Recorded port: source, generated Blood, commands, diff/gate result, notes | CASES | M1 first case | Case includes source input, Blood output, run log, `blood check/test` result or explicit block reason. |
| `docs/decisions/ADR-*.md` | Local decisions (stack, pipeline contract, gate policy) | SPEC/ORCH | continuous | Every locked decision before code/gate depends on it. |
| `docs/rfcs/0000-template.md` | RFC template for contract/gate changes | DOCS | M2 | Template exists; breaking SKILL contract after v0.1 references RFC. |
| `CONTRIBUTING.md` | How to add playbook/case, run gates, evidence format | DOCS | M1 | New contributor can run quality gates by copy/paste. |
| `CHANGELOG.md` | User-visible changes per release | RELEASE | M1 | No internal refactor dressed as feature; each entry maps to evidence/PR. |
| `docs/plan/quality-gates.md` | Concrete commands/checks | ORCH/CI | M0 | No TBD without owner+due; commands runnable. |

Rule: behavior change without doc update in same diff = reconciliation fail.

## 2. Docs Site / Surface

| Option | Pros | Cons | Status |
|---|---|---|---|
| GitHub-rendered markdown | zero build, matches skill-first repo | limited nav/search | **Decided M0-M1** |
| mdBook on GitHub Pages | simple, Rust-adjacent audience familiar | extra build | **Proposed M2** |
| Custom site | polish | premature | **Open / not planned** |

Decision: stay markdown-first. Add mdBook only when >=3 playbooks + >=3 case studies exist.

## 3. SKILL.md Contract (doc surface)

`SKILL.md` is the product. It must document:

- **Name/trigger:** when agent should use blood-anything (port/migrate code to Blood).
- **Prereqs:** Blood toolchain installed (`blood --version`), supported platform note (macOS ARM/Linux ok, Windows experimental per Blood docs) — verify before claim.
- **Pipeline:** profile → plan → bridge → record → diff → bench → shadow → gate.
- **Inputs:** source path/language, target Blood project path, constraints.
- **Outputs:** generated Blood files, mapping notes, case record, gate report.
- **Safety:** no claim without command evidence; no destructive overwrite without confirmation; Blood pre-alpha limits stated.
- **Playbook selection:** Python playbook first; others "proposed/open".

Acceptance (TDD): a skill-format/lint test validates frontmatter + required sections before release.

## 4. Playbooks (source-language docs)

| Playbook | Status | Milestone | Minimum content |
|---|---|---|---|
| `playbooks/python.md` | **Decided first** | M1 | CLI/module scope, type mapping, control flow, errors, IO, tests, unsupported features, Blood interop notes. |
| `playbooks/typescript.md` | Open | M3+ | TBD after Python slice proven. |
| `playbooks/rust.md` | Open | M3+ | TBD. |
| `playbooks/go.md` | Open | M3+ | TBD. |

Playbook template (required sections): Scope, Inputs, Mapping table, Hazards, Blood patterns, Verification, Case study link, Open gaps.

## 5. Case Studies / Evidence

Every case study is a reproducible record:

```text

cases/<slug>/
  source/           # original input (or immutable copy)
  blood/            # generated/ported Blood
  case.yaml         # metadata: lang, source, blood version, date
  record.md         # commands run, outputs, diffs, gate result
  expected/         # expected stdout/behavior (if used)

```

M1 vertical-slice case (required):

- **Python CLI/module → Blood** (small, deterministic: e.g., argv/stdio transform or pure module with tests).
- Evidence: `python ...` source run captured; `blood check`/`blood test`/`blood run` on Blood output captured; diff/gate report shows pass.

No case study counted as "done" without command logs/exit codes.

## 6. RFC / Decision Process

| Type | Use | Location | Required when |
|---|---|---|---|
| ADR | local project decision | `docs/decisions/ADR-NNN-*.md` | stack/gate/contract decision affecting implementation |
| RFC | pipeline/contract change proposal | `docs/rfcs/RFC-NNN-*.md` | breaking SKILL contract, gate semantics, or playbook format after v0.1 |

RFC template (Proposed, M2): Context / Problem / Proposal / Alternatives / Migration / Verification / Decision.

Lightweight rule now: use ADRs until external contributors appear; record "promote to RFC" in ADR when change is externally visible.

## 7. Versioning / Changelog / Release

**Versioning (Decided):**

- `0.0.x` — bootstrap/internal.
- `0.1.0` — first vertical slice (Python case + SKILL + gates) proven.
- `0.x.y` — new playbook/case/gate feature (minor), fixes (patch).
- Breaking SKILL contract / gate meaning => minor bump pre-1.0 + migration note; post-1.0 requires RFC + major.

**Changelog (Decided):** `CHANGELOG.md`, Keep-a-Changelog style, user-visible only.

**Release channels (Decided/Proposed):**

| Channel | Meaning | Gate | Status |
|---|---|---|---|
| dev | main branch, CI green | quality gates pass | Decided |
| tagged release | `v0.x.y` git tag + release notes | dev gates + case evidence + changelog | Decided |
| nightly | scheduled | not needed | Open (defer) |

**Release checklist (M1+):**

1. Quality gates green (log attached).
2. Vertical-slice/affected cases re-run; evidence recorded.
3. README/SKILL/playbook updated.
4. Changelog updated.
5. Tag + GitHub release notes.

## 8. Community

| Item | Status | Milestone | Notes |
|---|---|---|---|
| CONTRIBUTING.md | Proposed | M1 | gate commands, case/playbook how-to, evidence rules. |
| Code of Conduct | Open | M2 | add when external contributions expected. |
| Issue labels | Proposed | M1 | `playbook/python`, `case`, `gate`, `skill-contract`, `good-first-issue`. |
| Good first issue | Proposed | M2 | "add a Python case" with fixture template + expected gate. |
| Discussions | Open | M2 | after first public release. |

## 9. Docs Quality Gates

| Gate | Check | Status |
|---|---|---|
| Links resolve | relative links in docs/SKILL/playbooks resolve | Decided (M1, script) |
| Commands verified | README/SKILL command blocks run or marked `untested` | Decided (manual evidence at M0, automated where safe M2) |
| SKILL lint | required sections/frontmatter present | Decided (test) |
| Case evidence present | each "done" case has record.md + command exit codes | Decided |
| Stale-doc scan | changed behavior => doc diff in same lane | Decided (reconciliation rule) |
| Glossary/terms | "Blood" (language) vs "blood-anything" (tool) used correctly | Decided (review checklist) |

## 10. Open Questions

| Q | Why open | Owner | Due |
|---|---|---|---|
| Blood Windows install path for case verification | Blood Windows experimental | VERIFY | M1 |
| Exact markdown lint tool (node markdownlint-cli2 vs python mdformat) | depends on dev env | CI | W0 |
| Where SKILL.md lives for loader discovery (`./SKILL.md` vs `skills/blood-anything/SKILL.md`) | loader convention | SKILL | W0 |
| License for blood-anything repo | not yet chosen | user/ORCH | W0 (needs user decision) |
| Case study storage for large logs | avoid repo bloat | DOCS | M1 |
