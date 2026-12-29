---
name: blood-anything
description: Port or migrate existing code (Python, TS/JS, Go, Rust, C, and more as playbooks land) to Blood with an evidence-gated workflow cloned/adapted from rust-anything - profile, plan, bridge one unit at a time, record original behavior, port to Blood, diff, bench, shadow, gate. Also plans new Blood apps spec-first with approved cases. Use when asked to rewrite/port/migrate code to Blood, plan such a migration, or make slow code faster by moving a hot slice to Blood.
---

# Migration to Blood with blood-anything

blood-anything is a **clone/adaptation of [`rust-anything`](https://github.com/erkamyaman/rust-anything) for the Blood language**. Same structure, same workflow discipline, same evidence gates - adapted so existing code runs in **Blood**.

**Blood already exists.** This project does NOT design/build the Blood language, compiler, runtime, or stdlib. Use the real `blood` toolchain (`blood new`, `blood check`, `blood test`, `blood run`, `blood build`, and pinned-version equivalents). Pin toolchain version/commit+checksum in logs/CI.

**Artifact status (honest):** skill-first (`SKILL.md` + playbooks + scripts/templates/cases/rules). `blood-anything` CLI commands below describe the intended thin-wrapper shape; do not claim a command exists until implemented and tested. Until then, run the equivalent script/manual step and record the exact command+exit.

**Working commands today (W1 Python->Blood slice, verified):**

```sh

python scripts/bootstrap_blood.py --print-pin --json            # pinned v0.0.26 asset URLs + SHA256
python scripts/bootstrap_blood.py --platform <platform> --asset <archive> --dest <dir>   # SHA256 verify + extract + --version
python scripts/blood_toolchain_probe.py --blood <blood>         # probe installed/pinned binary
python scripts/validate_cases.py --case cases/python-hello      # cases.jsonl schema gate
python scripts/run_blood_e2e.py --source fixtures/python/hello_cli --case cases/python-hello --blood <blood> --out <dir>
python scripts/check_structure.py
```

Gate truth for W1: source record + `blood check` + `blood test --engine vm` must PASS; native `blood run` is BLOCKED without Clang 16+ (report BLOCKED, never PASS). See `docs/plan/gate-reports/R0-W1.md` and `skills/blood-anything/languages/python.md`.

Ground truth beats claims. Port one unit at a time and call it done only when `gate` passes. A whole app is done only when obligations are empty and the lifted Blood app passes replay.

**Whole app to a pure Blood app** (rewrite app in Blood, keep original as reference): read [whole-app.md](whole-app.md) first. It grills on decisions, researches deps, records the whole app, puts a Blood front door in front of the original, runs the unit pipeline, then lifts to a standalone Blood binary/lib.

**A new app in Blood** (nothing to port): read [new-app.md](new-app.md). User-approved cases are ground truth; spec-check decides done.

Language is detected; `--lang` overrides. Steps same for every language; bridge/traps differ. **Before writing a port, read the unit's language playbook** in [languages/](languages/): construct mapping + traps that make recorded cases differ. Start with [python.md](languages/python.md); add playbooks as they land (same shape as rust-anything).

<!-- intended-cli:start -->
Before reading whole source, run `blood-anything brief <crate>` for a bridged unit's exports/signatures/files/recording/last diff. Use `blood-anything explain <topic>` for docs on `inputs`, `messages`, `values`, `types <lang>`, `status <lang>`, `dev`, `blood <issue>`. For a Blood compiler/check error, try `blood-anything explain blood <code>`. Add `--domain web` for HTTP behavior.
<!-- intended-cli:end -->

## Which project, and is it worth it

When user has several projects and asks where Blood could help, look first, then measure:

```sh

blood-anything projects ~/work                                         # reads only, runs nothing
blood-anything worth-it <repo> --json -- python3 bench.py > run.json   # runs project's code (user-approved command)
blood-anything projects ~/work --results run.json
```

`projects` commands are suggestions. Show exact command+folder; run only after user agrees. `recommended` = worth trying one port; ceiling is not a promise. No run => `not-measured` (do not claim slow/good candidate).

## Only the slow part: `go`

When user wants one slow command faster, `go` runs steps 0-5 for top hot function in one call:

```sh

blood-anything go -- python3 app.py      # profile, bridge, record, write blood/<fn>/TASK.md
# port src/port.blood as TASK.md says (build, diff, gate), then same command again:
blood-anything go -- python3 app.py      # build, diff, gate, enable when all pass
```

Picks outermost exported portable function that takes args (batched where advised). Do not pass `--agent`. Switch on only when every case matches, gate passes, and bench is not slower for callers; report stage + next step. `blood-anything report <crate>` writes measured report/card.

## 0. Profile: find what is worth moving

Measure before choosing when goal is speed:

```sh

blood-anything profile <repo> -- python3 bench.py   # or node/ruby/java/go workload per playbook
```

Hot functions with callers/advice. Small per-item function called once/item is not worth porting alone: port with callers or batch. Already-compiled code (numba/Cython/JIT-hot) may gain little - say so. If migration-only, skip to step 1.

For timing inside an existing Blood port: `blood-anything profile --hotpath <crate>` (no workload command).

## 1. Plan, then stop

```sh

blood-anything analyze <repo> -o plan.md
blood-anything analyze <repo> --json
```

- Present `start_here` in runtime order. Read dependencies/state/defer reasons.
- `blood-anything next <crate> --json` gives one suggested step; inspect `argv`, stop for human review if `review_required`.
- `coverage`, `confidence`, `mutate`/variant checks follow same evidence model as rust-anything; trusted inputs only.
- Call out `keep` units, `blocked` units/reason, missing/unknown Blood-side mappings. Do not hand-roll missing mapping silently.
- Before bridging, ask end state and record it: `replace` | `bindings` | `scaffold`.
- `record` compares what function returns/throws; where supported also arg mutation/stdout per playbook. If port would be no-op for effectful export, keep original and say why.
- **Wait for user approval of plan, first unit, and end state.**

## 2. Port one unit

```sh

blood-anything bridge <repo> <unit-id> --end-state <replace|bindings|scaffold>
blood-anything record <crate>                   # original behavior on edge-case inputs -> cases.jsonl
blood-anything cases <crate>                    # kinds per param, throws share
```

- Read bridge notes; tell user what stayed in original (kept/unsupported/effectful) and why.
- Read "not reached by any recorded input"; add `--inputs` if caller can reach, else report gap.
- Use made-up values in `--inputs` (example.com). Warn on PII/keys; replace and re-record.
- `--from-tests` records real calls where runner supported. `--pin-clock` pins clock/randomness where supported; use real source for production.
- Add real-world `--inputs` for structured/domain strings. Generated inputs follow declared types; narrow domain in types when real domain smaller.
- `record --again <crate>` repeats last record flags.

**Port keeps behavior, bugs included.** Fix bug only after passing gate, with user approval, as explicit known-diff entry with reason - never to turn red green.

Write port in `src/port.blood` (or playbook path); generated glue/wrappers are regenerated. After signature change run `blood-anything refresh <crate>`.

Before code: `blood-anything rules <repo>`. Follow every rule. Add new user correction immediately: `blood-anything rules <repo> --add "<rule>"`.

Blood-specific port rules (map rust-anything discipline to Blood):

- Use Blood ownership/effects/concurrency as real semantics; no fake GC/lifetime assumptions.
- Errors: preserve original error class/message contract at boundary (or documented mapping). Never reword.
- No silent defaults. No plausible-value fallback where original errors/behaves differently.
- Prefer Blood std/pkg equivalents; flag missing fit instead of silent hand-roll.
- Keep ordered maps/order-sensitive behavior where output depends on it.
- No unsafe escape hatches unless Blood/toolchain requires and user approves; isolate + document.

## 2b. Batch a hot loop

For per-item hot functions, batch:

```sh

blood-anything bridge <repo> <unit> --batch fn:param
```

Batch takes items once, runs per-query work without per-call overhead, returns same results/order/errors as original. Keep diff passing. Compare against original including pack/unpack cost.

## 3. Check it

```sh

blood-anything build <crate>                    # uses pinned `blood` toolchain
blood-anything diff <crate>                     # must be N/N
blood-anything bench <crate>                    # original vs Blood, boundary included
```

`diff` groups mismatches; fix largest first. `--group/--show/--fn/--redact/--all` as supported. `known-failures`/`known-diffs` only with explicit user decision and recorded reason; never to hide regression. If original changed since record: run `drift`, show user, re-record or revert source.

`bench` reports port-only and boundary cost; do not ship slower caller-visible result without saying so.

## 3b. Find new cases (separate lane)

Do not mix finding and fixing. After diff passes or as separate pass:

```sh

blood-anything fuzz <crate> --time 600 --keep
```

Also `record --from-tests`, real `--inputs`, shadow journals. Keep hand-added case only when original is stable and Blood port differs.

## 4. Ship it safely

```sh

blood-anything shadow <crate>                   # drop-in, original API
```

`BLOOD_ANYTHING_MODE=shadow|new|old` (default shadow). Shadow returns original result, reports mismatches. `enable` switches in place where supported; `disable` restores byte-for-byte. Never enable on failed gate. Ask user before editing source files.

## 5. Done means gate passes

```sh

blood-anything gate <crate>
```

Whole-app/manual crate gate: `blood-anything gate <repo> --build "<command>"` (runs checks + replay + obligations when present).

Gate checks (adapted): fmt/lint/check, tests, no forbidden unsafe shortcuts, no unimplemented/todo in port path, exports present, every recorded case matches, no panic where original returns error, no stale recording, no weakened tests/recording.

**Never loosen a verdict to turn it green.** Any accept/waive/float-tolerance/ignore option requires explicit user decision, named scope, and report quote. A pass with loosened comparison is weaker - say so.

**Review before done.** Fresh agent/model reviews original vs port vs rules vs gate output; turns findings into cases/fixes, not comments.

**Report.** Pass on gate's `say`/evidence levels (`tested`/`measured`/unknown). Name unknowns and what was not shown. Never claim "proven" or "works" without command+output.

## When blood-anything needs a change

If tooling blocks a real port, fix with failing test first (TDD), keep fix separate from port, report exact evidence. Do not workaround by weakening gates.
