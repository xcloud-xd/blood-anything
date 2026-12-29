# Cases (characterization)

Characterization cases for **blood-anything** (clone/adaptation of `rust-anything` for the Blood language).

## Purpose

Record observable source behavior as replayable evidence. Ported Blood output must match recorded cases (or document intentional, reviewed diffs).

## Format (`cases.jsonl`)

One JSON object per line. Placeholder schema (evolve via ADR when needed):

    {"id":"hello_cli.default","fixture":"fixtures/python/hello_cli","source_cmd":["python","hello.py"],"stdin":"","env":{},"expect":{"exit_code":0,"stdout":"Hello, world!\n","stderr":""},"notes":"baseline"}
    {"id":"hello_cli.arg","fixture":"fixtures/python/hello_cli","source_cmd":["python","hello.py","Alice"],"stdin":"","env":{},"expect":{"exit_code":0,"stdout":"Hello, Alice!\n","stderr":""},"notes":"positional arg"}

## Fields

- `id`: stable case name.
- `fixture`: source fixture path.
- `source_cmd`: command run for source runtime.
- `blood_cmd`: command run for Blood port (added when port exists).
- `stdin` / `env`: inputs (redact secrets/PII).
- `expect`: observed `exit_code`, `stdout`, `stderr` (or structured checks).
- `notes`: intent / known deltas.

## Rules

- Evidence, not claims: store actual observed output.
- No secrets/PII in cases.
- Update cases only when behavior change is intentional and recorded.
