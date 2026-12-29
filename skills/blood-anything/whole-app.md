# Whole app to a pure Blood app

Goal: standalone Blood app that does what original does, original kept only as reference. App stays runnable at every step: Blood **front door** owns entry point early and hands not-yet-ported work to original; units move one at a time through [SKILL.md](SKILL.md) pipeline; **lift** removes fallback at end. User makes decisions; you find facts.

This is the blood-anything (clone/adaptation of rust-anything for Blood) whole-app playbook. Same shape/discipline as rust-anything, adapted to Blood toolchain and Blood semantics.

Everything for the port lives in `<repo>/blood/`: `MAP.md`, `DECISIONS.md`, `GLOSSARY.md`, `HANDOFF.md`, `RULES.md`, `research/`, `app-cases/`, unit crates/modules, and `app/`.

## The map

Whole-app port outlasts one session. `blood/MAP.md` carries: goal, ADR index (`DECISIONS.md`), every planned unit with state (`open` | `claimed by <session> <time>` | `done`), open questions, out-of-scope. Write after grilling; keep current; points to files, never copies.

Session claims one unit before editing, ports it, marks `done` with gate+replay evidence. Claim names cases to close and paths it will change (`blood/<unit>/`, `blood/app/src/units/<unit>.blood` or playbook path). Read other claims first; no overlapping paths. Claim informs, never locks: renew at checkpoints; >2h stale may be taken over (note in map).

`blood-anything map --write` (when implemented) generates measured state (`blood/PORT_MAP.md`) from crates/artifacts; `MAP.md` remains plan/claims. A gate "passed in log" is not checked on this machine - rerun gate before relying.

## 1. Grill the user

Interview until every decision port depends on is settled. Map as design tree; ask in rounds (whole frontier whose prerequisites settled). Number questions, give recommended answer, word so "yes" accepts recommendation:

```text

Q<n> - <title>: <question + choices>
Recommended: <answer>
```

Wait for answers, recompute frontier, ask next round. Facts are yours to find (analyze/profile/code/subagents), not user's.

Seed branches (grow from answers): shape/entry points; scope + keep units; equivalence bar (byte-equal vs normalized, exit codes/errors/logs/float tolerance); compatibility (config/env/files/wire/CLI/HTTP); dependencies + Blood mapping (fit good/partial/none/unknown); targets (platforms, Blood version pin, packaging, perf/size goals); checkpoints; cutover (switch-at-once vs side-by-side).

Done when frontier empty and user confirms shared understanding. Write each decision to `blood/DECISIONS.md` as numbered ADR (never renumber): Context/Decision/Consequences/Status. Supersede with new ADR when changed. Start `blood/GLOSSARY.md` (original term -> meaning -> Blood name) and extend as units land.

## 2. Research, in background

For each dependency/framework/risk, subagent researches primary sources only (Blood docs/repo, source lib docs/code, crate/pkg docs, specs). Writes `blood/research/<topic>.md` with citations + semantic traps. Keep working; only dependent units wait. Read topic file before porting unit it covers.

## 3. Record the whole app

Capture outside behavior so every build held to it:

- **CLI:** args/stdin/env in; stdout/stderr/exit/files out.
- **HTTP server:** requests in; status/headers/body out.
- **Library:** public API via `blood-anything record` per unit (no process replay; unit cases are proof).

Inputs: tests/examples/real workloads, error paths, semantic traps (non-ASCII/emoji, negative div/mod, overflow, float edges, ordering, regex lookaround). Run original twice per case.

Noise (original disagrees with itself) is classified: `values` (timestamps/ids -> wildcard), `order` (same lines different order), `lines` (different line count). Never accept silently. Ask user about order/line-stability contract; narrow by stable input where possible. Normalize noise in case, never in port.

```sh

blood-anything app record <repo> -- <command that runs original>
blood-anything app replay <repo>   # original must pass 100%
```

CLI cases live in `blood/app-cases/`. HTTP: `--http` (+ ready/port/arg/error-body options). Effects/db dumps as needed; sandbox where safe. Flags saved in `blood/app-cases/blood-anything.json` (or equivalent). Use made-up values; warn on PII/secrets.

Then list obligations/gaps: `blood-anything obligations <repo> --evidence`. Every obligation without case gets candidate input; record again. Enumerated/none-found families are not proof of completeness - user attests. Scope/overrides in `blood/obligations-source.toml` when detection needs help.

## 4. Build the front door

Create `blood/app` owning entry point now. Not-yet-ported paths fall back to original:

- **CLI:** run original with same args/stdin/env; pass output/exit through.
- **HTTP:** proxy unported routes to original server.
- **Library:** Blood module/crate with public API; original package reaches ported units through shadow drop-ins.

`blood-anything app front-door <repo>` scaffolds and replays; replay must be 100% before moving units. Track fallback rate (share of cases/exports still answered by original) - it only goes down. Scaffolded code is yours; tool never overwrites.

## 5. Port every unit

Follow plan waves (deps first). Claim unit in MAP. Run `blood-anything rules <repo>` first; follow rules. Each unit goes through SKILL.md steps 1-5 with chosen end state (usually `scaffold` until lift), then wire into front door:

1. `blood-anything app wire <repo> <unit> --command <name>` (CLI) or `--route 'GET /path'` (HTTP) or library wiring. Glue reads args/request, calls port, returns original-shaped output/status/body.
2. Wire replays: 100%, fallback rate down.
3. Keep kill switch: `BLOOD_ANYTHING_UNIT_<NAME>=original` routes unit back to original until lift.

On replay red: fix one case at a time (`--case <name>`), one hypothesis per change, rerun case then full replay. Distinct-difference grouping guides order. Fresh-agent review before wiring.

Parallelize only disjoint-path units in same wave; one owner per unit. Coordinator wires one at a time and replays after each. Separate fix lane from case-finding lane (`fuzz --keep`, shadow journals).

Translate faithfully first (structure/types/errors). Make idiomatic after replay passes, then replay again. Preserve original error/edge behavior.

Stop at checkpoints from DECISIONS.md. Report: units done, gate results, replay results, fallback rate, blockers (`obligations --check`), next unit. Update `MAP.md` and write `blood/HANDOFF.md` (state, broken/in-progress, links to MAP/ADRs/replay, next skill).

## 6. Lift to a pure Blood app

When fallback rate zero, every unit passes gate, and `blood-anything obligations <repo> --check` lists nothing:

```sh

blood-anything app lift <repo>
```

Lift refuses while blockers exist (fallback cases/exports, stub glue, failing gates, open obligations/bindings/attestations as defined). On dry/copy run it: deletes fallback/kill switches; turns unit scaffolds into plain Blood libs/modules; applies checklist (assets, targets, CI replay/tests, packaging notes); runs fmt/check/test/clippy-equivalent gates via Blood toolchain; replays pure binary. Failure leaves repo unchanged and names copy.

Only user can waive obligation, attest family, or bind case-to-obligation. Never do these silently. Never delete/hand-edit decision artifacts except binding format defined by user decision.

## 7. Prove, then cut over

Replay pure Blood app after any change:

```sh

blood-anything app replay <repo> --build <path-to-blood-binary>
```

CLI handoff/rollback check before live file-writing command: `blood-anything app handoff <repo> --build <binary>`. Drift check in CI: `blood-anything app drift <repo>`.

For server, optional shadow traffic check before cutover (`app shadow`) with sampled/eligible requests; keep mismatches as cases only after review.

Report: replay/gate results per unit, perf vs original, known behavior differences, unknowns. User decides cutover. Leave original as reference until user says otherwise.

## Rules

1. Never declare finished/switch-over/final while obligations check lists blocker/fails. Report blocker count + waived/attested/bound decisions.
2. Never waive/attest/bind on your own initiative. Present item (id, what, candidate case/reason); user decides item-by-item. No wildcard waiver.
3. Never delete/hand-edit obligation decision artifacts (`obligations-decisions.toml`, `obligations-fallbacks.jsonl`, binding/ADR records) except user-approved binding entries.
4. Never change recorded case to make port match without user approval; record reason in DECISIONS.md. Narrowing noise/wildcards follows user answer from recording stage, not port convenience.
5. Never loosen gate to green. No silent threshold/known-diff/skip edits.
6. Evidence only: command + exit status + artifact/log path. Label tested/measured/unknown.
