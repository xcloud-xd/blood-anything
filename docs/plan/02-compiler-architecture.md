# blood-anything Architecture & Pipeline (02) — Lane B: PIPELINE

- **Owner:** Lane B (PIPELINE). **Status:** planning draft, 2026-12-28 (repurposed).
- **Mission (flipped, authoritative):** build `blood-anything`, a rust-anything-alike porting/migration toolchain that makes existing code run as idiomatic Blood. It uses the external Blood toolchain (`blood check/test/run/...`); it does **not** implement the Blood compiler/runtime.
- **Inspiration (process only):** rust-anything workflow discipline (profile -> plan -> bridge -> record -> diff -> bench -> shadow -> gate), ADRs, MAP/HANDOFF/claims, worktrees/waves, kill switches, obligations ledger, no-loosen gates, evidence levels (tested/measured/unknown).
- **Companion:** `./01-language-design.md` defines Blood target surface/mapping constraints.
- **Rule:** no fake scope. Every task names the test/spec written first.

## 1. What blood-anything is / is not

| Is | Is not |
|---|---|
| Skill-first porting kit: `SKILL.md`, references/playbooks, scripts/helpers, rules, templates. | A new Blood compiler, stdlib, or language fork. |
| Deterministic pipeline for source->Blood ports with evidence. | "AI rewrote it, trust me." |
| Case-driven: fixtures, traces, golden outputs, Blood tests. | Big-bang whole-repo rewrite without oracles. |
| Uses pinned `blood` toolchain as oracle/compiler. | Bypasses `blood check/test` with custom semantics. |

## 2. Pipeline (adapted for Blood)

```text

source repo
  -> PROFILE   (inventory modules, tests, deps, effects, risks)
  -> PLAN      (pick vertical slice, map to Blood units, define oracles)
  -> BRIDGE    (scaffold Blood pkg/module/service layout; pin toolchain)
  -> RECORD    (capture source behavior: golden outputs/traces/property cases)
  -> PORT      (TDD: emit failing Blood tests/spec, then minimal Blood impl)
  -> DIFF      (run source oracle vs Blood; normalize outputs)
  -> BENCH     (optional: compare key paths; blood bench/profile)
  -> SHADOW    (optional: dual-run on fixtures/corpus)
  -> GATE      (check/test/fmt/review/security/evidence complete)
```

| Stage | Input | Output | Hard gate | TDD/spec first |
|---|---|---|---|---|
| PROFILE | source tree | `profile.json`, risk map | no secrets; scope bounded | write profile schema test / fixture snapshot |
| PLAN | profile | `plan.md`, case list, ownership map | every case has oracle | write case schema test |
| BRIDGE | plan | Blood pkg skeleton, `toolchain.pin` | `blood check` passes on empty/hello skeleton | write skeleton smoke test |
| RECORD | source cases | `cases.jsonl`, expected outputs | deterministic capture; nondet becomes fixture | write oracle capture test before capture script |
| PORT | failing Blood tests | Blood code + passing tests | `blood test` green for case | RED Blood test first, then impl |
| DIFF | source+Blood runs | diff report | normalized equality or approved diff | write diff-normalizer tests |
| BENCH | perf cases | bench report | no regression > agreed threshold or "unknown" | write bench harness smoke test |
| SHADOW | fixture corpus | mismatch log | zero unexplained mismatches | write shadow-runner test with toy mismatch |
| GATE | all artifacts | `MAP.md`, `HANDOFF.md`, verdict | no-loosen; evidence attached | write gate-checklist validator test |

## 3. Artifact / repo layout

```text

blood-anything/
  SKILL.md                     # main skill (when implementation starts)
  AGENTS.md
  docs/
    plan/                      # this plan set
    decisions/                 # ADR-NNN.md
  references/
    blood-name-map.md          # pinned stdlib/syntax name map
    python-subset.md           # MVP source subset (etc per lang)
    mapping-rules.md
  scripts/
    blood_pin_check.*          # verifies toolchain pin
    record_oracle.*            # runs source cases -> cases.jsonl
    run_blood_cases.*          # runs blood test/run cases
    diff_report.*              # normalizes + compares
    gate_check.*               # validates required artifacts/evidence
  playbooks/
    python.md                  # source-lang playbook
    go.md
    js.md
  templates/
    MAP.md
    HANDOFF.md
    case.jsonl.schema
  cases/                       # per-port case inputs/expected
  work/                        # generated Blood projects (gitignored or worktrees)
```

Do not create empty scaffolding. First real file lands before dir exists (except docs already present).

## 4. Blood toolchain integration

| Need | Command | Use | Evidence |
|---|---|---|---|
| Version pin | `blood --version` (or equivalent) | record before any run | version line in log |
| Type/ownership check | `blood check` | fast gate after each port step; incremental | exit code + stderr log |
| Run program | `blood run <entry>` | smoke/e2e oracle runs | stdout/stderr/exit log |
| Tests | `blood test` | primary correctness gate; supports skip-unchanged | test report + exit code |
| Replay property failure | `blood test --replay <artifact>` | deterministic repro | replay artifact path |
| Format | built-in formatter (confirm command) | pre-gate normalization | fmt diff empty |
| Update toolchain | `blood update` | only in toolchain-bump lane | before/after version log |

Integration rules:

- Wrapper scripts capture command, cwd, env allowlist, exit code, duration, stdout/stderr paths.
- Never parse human output as sole truth when structured exit/artifact exists.
- `blood test` skip-unchanged is fine for speed, but gate requires clean full run for release/MVP evidence (PROPOSED).
- Incremental `blood check` not trusted across toolchain bump; clean check after pin change.

## 5. Case / oracle format

`cases.jsonl` (one case per line):

```json

{"id":"py-cli-001","source":{"lang":"python","entry":"app.py","args":["--name","Ada"]},"stdin":"","env":{"LC_ALL":"C"},"expect":{"exit":0,"stdout":"hi, Ada\n","stderr":"","normalize":["eol"]},"tags":["mvp","cli"]}
```

Rules:

- Deterministic env allowlist; no host secrets.
- Normalization explicit (`eol`, `trim_trailing_space`, `json_canonical`, `float_eps`); no silent normalization.
- For property/invariant cases: store generator seed, shrink/replay artifact path.
- Oracle source priority: existing tests > captured golden trace > spec-derived case (marked).

TDD: case schema validator test written before first case accepted.

## 6. Diff / bench / shadow / gate design

### Diff

- Compare normalized source vs Blood outputs per case.
- Report: `pass|fail|unknown`, first mismatch, diff artifact path.
- Unknown when nondeterminism/unavailable platform/toolchain missing.

### Bench (optional, honest)

- Use Blood built-in bench/profile when case is perf-relevant.
- Baseline = source implementation on same machine/profile; report measured ratio.
- No claim without command + numbers + machine profile.

### Shadow

- Dual-run corpus: same input to source and Blood.
- Mismatches become RED fixtures before fix.
- Required only for migration slices marked "shadow-required".

### Gate (no-loosen)

Checklist (all required for "done"):

- toolchain pin recorded
- `blood fmt` clean (or no-op)
- `blood check` exit 0
- `blood test` exit 0 (full run at gate)
- diff report zero unexplained mismatches
- security review: no secrets, no unsafe escape, inputs validated
- MAP/HANDOFF updated with evidence levels

No-loosen rule: thresholds/gates never weakened without explicit user approval quoted in HANDOFF.

## 7. Rules / obligations / evidence

- **Rules file:** `references/rules.md` (when created) records corrections; porters read before changes.
- **Obligations ledger:** each semantic mapping obligation maps to >=1 case.
- **Evidence levels:** `tested` (command+exit+artifact), `measured` (numbers), `unknown` (blocked/missing). Never "proven".
- **MAP/HANDOFF:** per wave/slice; includes commands run, exit codes, artifacts, risks, next step.
- **Kill switches:** no vertical slice after agreed spike -> descope; Blood checker gap blocks safe mapping -> blocker+upstream repro; nondeterministic oracle -> fixture-first redesign.

## 8. Task rows (implementation-shaped, TDD first)

| ID | Lane | Task | Depends | Output | Acceptance | Verification (future) | Risk |
|---|---|---|---|---|---|---|---|
| P-01 | PIPE | Define case schema + validator | TS-01 | `templates/case.jsonl.schema`, validator test | invalid case fails; valid passes | schema test (tested) | overfit schema |
| P-02 | PIPE | Toolchain pin checker | TS-01 | `scripts/blood_pin_check.*` + tests | mismatch exits nonzero | script test (tested) | version parsing drift |
| P-03 | PIPE | Source oracle recorder (Python MVP) | P-01,TS-03 | `scripts/record_oracle.*` + fixtures | captures deterministic stdout/exit | fixture replay test (tested) | nondeterminism |
| P-04 | PIPE | Blood case runner wrapper | P-01,P-02 | `scripts/run_blood_cases.*` + tests | runs `blood test/run`, logs evidence | smoke on hello case (tested) | CLI output changes |
| P-05 | PIPE | Diff normalizer/report | P-01 | `scripts/diff_report.*` + tests | normalizations explicit; mismatch shown | unit tests (tested) | hidden normalization |
| P-06 | PIPE | Gate checklist validator | P-04,P-05 | `scripts/gate_check.*` + tests | missing artifact fails gate | validator tests (tested) | false green |
| P-07 | PORT | MVP Python CLI vertical slice | P-03..P-06,TS-04 | Blood port + cases + MAP/HANDOFF | source/Blood diffs pass; gates green | full gate log (tested) | subset too big |
| P-08 | PIPE | Shadow runner (optional) | P-05 | shadow script + toy mismatch test | detects injected mismatch | fixture test (tested) | flaky corpus |
| P-09 | PIPE | Bench/profile report wrapper | P-04 | bench report template/script | measured numbers or unknown | dry-run log (measured/unknown) | noisy bench |
| P-10 | DOCS | SKILL.md + playbooks | P-07 | `SKILL.md`, `playbooks/python.md` | skill runs MVP slice end-to-end by instructions | manual dry-run checklist | doc drift |

First step per task is RED: write/record failing test or fixture before implementation.
