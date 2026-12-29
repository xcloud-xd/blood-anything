# A new app in Blood, spec first

No original to record, so user-approved examples are ground truth. You write cases and code; `spec check` decides when app is done, and only user approves cases.

This is blood-anything's new-app playbook (clone/adaptation of rust-anything structure for Blood). Blood already exists - use real `blood` toolchain; do not design/build compiler/runtime.

## 1. Start it

```sh

blood-anything new <dir>                # Blood app skeleton with spec/ (or --name <app>)
```

Intended layout:

```text

<dir>/
  Blood.toml / project manifest      (per pinned Blood project format)
  src/main.blood                     fails every case until implemented
  spec/SPEC.md                       what it does, does not, open questions
  spec/RULES.md                      corrections (`blood-anything rules <dir> --add "..."`)
  spec/cases/                        <name>.toml + .stdout/.stderr/.stdin (+ fixtures)
  spec/approved.json                 written by `spec approve`, never by agent
```

If `blood-anything new` not implemented yet, create equivalent layout manually and record exact commands used.

## 2. Write spec with user

Ask one question at a time until SPEC.md answers: inputs (args/stdin/files/env), outputs (stdout/files/exit codes), bad-input behavior, out-of-scope. Use user's words. Open questions live under `## Open questions` as `- [ ] ...`; answered become `- [x] question: answer`. `spec check` does not call app done while any open. No guessed answers.

Keep short plan in plain words (3-7 steps), update as you go.

## 3. Write cases, then stop for approval

A case is one run. Example shape:

```toml

# spec/cases/add-two.toml
bin.name = "calc"
args = ["add", "2", "3"]
status.code = 0
fs.sandbox = true
```

Expected output beside it: `add-two.stdout`, `add-two.stderr`, optional `add-two.stdin`. Side without file not compared. Input fixtures in `add-two.in/`, expected files in `add-two.out/`.

- Start from user's examples, then edges: no args, empty input, non-ASCII (`İstanbul`, `straße`, emoji), large numbers, missing file, bad flag. One behavior per case.
- Show every case (args/input/expected output/exit) and ask user to approve in terminal:

```sh

blood-anything spec approve <dir>
blood-anything spec approve <dir> --case add-two
```

No MCP/tool shortcut for approval; agent does not run it. Unapproved case never makes app done, even if passing.

- **Wait for approval before writing app.**

## 4. Write app until `spec check` says done

```sh

blood-anything spec check <dir>              # or spec_check tool when implemented
```

Checks (intended): build via pinned `blood` toolchain, run every case against binary, fmt/lint/check, tests, unsafe/todo scan as applicable, report `Next:` step. Only verdict. Run after each change; do not claim works until says done.

- Failing approved case means code wrong. Fix code, never case.
- If approved case seems wrong, show user why; only they change + re-approve. Changed/deleted approved case fails until re-approved.
- User correction -> add rule (`blood-anything rules <dir> --add "..."`) + case + ask approval.
- Stalled (no new approved cases passing across last 3 src changes) => stop editing, show failures, ask.
- Pick deps carefully (well-known, maintained), say why. Prefer Blood std/pkg.
- Add Blood unit tests for logic you reason about; cases are proof.

## 5. Report

Tell user: what app does now, `spec check` counts, deps added, open questions answered, anything not checkable by case (timing/network/terminal UI). Wait for go-ahead before next feature; each new feature starts at step 2 with new cases.
