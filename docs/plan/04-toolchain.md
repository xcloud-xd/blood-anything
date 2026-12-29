# 04 - blood-anything Toolchain & Skill Surface

Repurposed 2026-12-28 (mission flip): blood-anything is a skill-first porting tool that makes source programs run as Blood. Blood toolchain is existing (`blood new/test/run/check/update/fmt/lsp/pkg/bench/profile`). This doc defines the skill/CLI-script surface, artifacts, and CI for this repo.

Owner: Lane C (Tooling/Skill). Status: draft.
Cross-refs: `./00-master-plan.md`, `./03-runtime-stdlib.md` (mapping rules), `./05-security-supply-chain.md`, `./06-testing-benchmarks.md`, `./08-swarm-execution-map.md`, `./quality-gates.md`.

## 0. Purpose

Ship a practical, evidence-first skill that ports "anything" to Blood using the real Blood toolchain. Borrow rust-anything workflow: profile -> plan -> bridge/port -> record -> diff -> bench -> shadow -> gate. No gate loosening.

Non-goals: build Blood compiler/runtime; replace Blood LSP/fmt/pkg; auto-port whole repos without human-reviewed MAP.

## 1. Surface Overview (Decided shape)

| Surface | Role | MVP |
|---|---|---|
| `SKILL.md` | entrypoint: when to use, workflow, rules, commands | yes |
| `playbooks/*.md` | source-lang-specific port rules (Python/TS/Go/JS first) | yes (Python first) |
| `scripts/*.ps1`/`.py` | deterministic helpers: record/diff/gate/collect | yes minimal set |
| `references/` | mapping cheatsheets, Blood command notes | yes |
| `artifacts/` templates | MAP/HANDOFF/claims/rules templates | yes |
| CI | lint/test skill scripts, schema checks, sample port fixture | yes |

## 2. SKILL.md Layout (Proposed)

```text

skills/blood-anything/
  SKILL.md
  playbooks/
    python.md
    typescript.md
    go.md
    javascript.md
  scripts/
    record_baseline.py      # run source cmd, capture stdout/exit/time/artifacts
    record_blood.py         # run blood cmd, capture same shape
    diff_runs.py            # normalize + compare outputs/exit codes
    gate.py                 # run required checks, emit verdict JSON/MD
    collect_env.py          # blood version, OS, tool versions
  references/
    blood-commands.md
    mapping-cheatsheet.md
  templates/
    MAP.md
    HANDOFF.md
    CLAIMS.md
    rules.md
```

SKILL.md required sections:

- Trigger / when not to use
- Inputs (source path, command, target native/wasm, acceptance)
- Workflow (profile->plan->port->record->diff->bench->gate)
- TDD law (failing Blood test first per unit)
- Evidence rules (commands, exit codes, logs)
- Kill switches / stop conditions
- Links to playbooks

## 3. Blood Toolchain Wrapping

| blood-anything step | Blood command(s) | Wrapper behavior | Evidence |
|---|---|---|---|
| Scaffold target | `blood new <name>` | only for greenfield Blood slice; never overwrite existing | tree + command log |
| RED/GREEN tests | `blood test` | run focused test first (RED), then full relevant set (GREEN); use `--replay` for property failures | test output, exit code |
| Static check | `blood check` | before run/build in CI gate; incremental | check output |
| Format | `blood fmt` | format after green; gate verifies clean diff | fmt diff/exit |
| Run | `blood run` | capture stdout/stderr/exit for diff | run log |
| Update deps | `blood update` | only when dependency change requested; lockfile diff reviewed | lockfile diff |
| Bench/profile (opt) | `blood bench` / `blood profile` | only when perf claim made | bench/profile artifact |

Wrapper rule (Decided): scripts call Blood CLI; they do not parse/modify Blood source semantically beyond simple file scaffolding.

## 4. Artifacts (MAP / HANDOFF / rules / claims)

| Artifact | Purpose | Required fields |
|---|---|---|
| `MAP.md` | source->Blood traceability | source symbol, Blood symbol, mapping pattern, owner, tests, risk, status |
| `HANDOFF.md` | wave/port summary | scope, commands run, results, evidence paths, known limits, next step |
| `CLAIMS.md` | claim ledger | claim, level (tested/measured/unknown), evidence, date |
| `rules.md` | local port rules / never-do | rule, reason, source incident |

Templates live in `templates/`. Every port unit updates MAP row before merge.

Never-loosen rule (Decided): gate thresholds/required checks cannot be weakened without explicit user approval quoted in HANDOFF.

## 5. Porting Workflow (rust-anything borrow)

| Phase | Action | Output | TDD/evidence |
|---|---|---|---|
| Profile | identify source entrypoints, deps, IO, tests | profile note | commands listed |
| Plan | pick smallest vertical slice | MAP rows (status=planned) | failing test named per row |
| Bridge | scaffold Blood project/module | compiling skeleton | `blood check`/`test` RED |
| Port | implement one unit | Blood code + tests | RED->GREEN->REFACTOR |
| Record | capture source baseline | baseline logs | exact command+exit |
| Diff | compare source vs Blood observable behavior | diff report | normalized diff artifact |
| Bench | optional perf compare | bench report | measured only |
| Shadow | run both on same inputs when feasible | shadow log | mismatches filed |
| Gate | run required checks | verdict | pass/fail + evidence |

Kill switches: stop if Blood lacks required feature with no safe workaround; stop if ownership/unsafe gap blocks correctness; stop if diff cannot be made deterministic (document as unknown).

## 6. Playbooks per Source Language

| Playbook | First targets | Key mappings (from 03) | Special checks |
|---|---|---|---|
| `python.md` | small CLI/module, stdlib-only | dynamic types->boundary types, exceptions->Result, `with`->scope cleanup, asyncio->structured concurrency | pytest/golden baseline capture; numeric/None semantics |
| `typescript.md` | Node CLI/lib | `undefined/null` collapse, Promise->Result/structured task, structural types->explicit traits/structs | JS number semantics note; npm command baseline |
| `javascript.md` | Node script | same as TS minus types | add type inventory step first |
| `go.md` | small CLI/lib | goroutines/channels->structured scopes/channels, error returns->Result, interfaces->traits | race/timeout tests; defer order |

Playbook format (Decided): Trigger, preflight, mapping table deltas, test strategy, Blood pkg picks, known traps, done checklist.

MVP (Proposed): ship Python playbook + one end-to-end fixture port; others stubbed with same template.

## 7. Packaging / Distribution of Skill

| Option | Pros | Cons | Recommendation |
|---|---|---|---|
| A) In-repo skill folder (`skills/blood-anything/`) | simple; versioned with tests | local-only install step | MVP (Decided) |
| B) Install script copies to `~/.config/opencode/skills/` | easy user install | path drift across machines | provide script |
| C) Packaged release zip/artifact | distributable | extra release process | M4+ |

Distribution MVP:

- Repo contains canonical skill folder.
- `scripts/install_skill.ps1` copies/symlinks to user skill dir (idempotent, no overwrite without `--force`).
- `README` lists required tools: Blood CLI, Python 3.x for helper scripts, PowerShell.

## 8. CI for Skill Repo

| Job | Command/evidence | Gate |
|---|---|---|
| Script unit tests | `python -m pytest scripts/tests -q` (or equivalent) | required |
| Lint/format scripts | `python -m ruff check scripts` / format check (if adopted) | required |
| Template/schema check | validate MAP/HANDOFF/CLAIMS templates parse | required |
| Skill lint | check SKILL.md frontmatter/required sections | required |
| Fixture smoke (when Blood installed) | run sample port fixture: `blood check/test/run` + diff baseline | required on lane with Blood toolchain |
| Docs/link check | verify plan cross-refs exist | required |

TDD for scripts: every new script behavior gets failing pytest first (RED) before implementation.

## 9. Task Rows (MVP)

| ID | Task | Failing test first | Output | Acceptance |
|---|---|---|---|---|
| T4.1 | Create SKILL.md skeleton + templates | template validator test fails on missing sections | `skills/blood-anything/SKILL.md`, `templates/*` | validator passes |
| T4.2 | `collect_env.py` | test expects blood version/OS fields | script + test | emits JSON with required keys |
| T4.3 | `record_baseline.py` / `record_blood.py` | test captures stdout/exit/timeout | scripts + tests | deterministic JSON log |
| T4.4 | `diff_runs.py` | test diffs matching/mismatching fixtures | script + tests | clear pass/fail + diff artifact |
| T4.5 | `gate.py` | test aggregates check results into verdict | script + tests | nonzero on failed required check |
| T4.6 | Python playbook + tiny fixture port | fixture Blood test RED first | `playbooks/python.md`, fixture | fixture passes `blood test/check/run` and diff gate |
| T4.7 | Install script + CI workflow | CI job fails before workflow exists | `scripts/install_skill.ps1`, CI config | CI green on 3 OS where feasible |

## 10. Open Decisions

| ID | Decision | Options | Recommendation | Status |
|---|---|---|---|---|
| O4.1 | Helper script language | A) Python B) PowerShell only C) both | A for logic, PS wrapper for install | Proposed |
| O4.2 | Diff normalization | A) exact byte/stdout B) configurable normalizers | B; default exact, opt-in normalizers recorded in MAP | Open |
| O4.3 | First source language | A) Python B) TS/JS C) Go | A (small CLI fixtures abundant) | Proposed |
| O4.4 | Skill invocation style | A) skill-only manual B) skill + command wrappers | A MVP, B after workflow stabilizes | Open |
| O4.5 | Where fixture ports live | A) `examples/ports/` B) separate repo | A for MVP, B for scale | Proposed |

## 11. TDD Law (implementation tasks)

All scripts/playbook fixtures: RED first (failing test or failing baseline diff) -> GREEN minimal -> REFACTOR. Handoff must include exact commands and exit codes. No "works" claim without diff/gate evidence.
