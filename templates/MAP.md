# Port Map (template)

> blood-anything (clone/adaptation of rust-anything for Blood) - map source behavior to Blood port.

- **Project:** `<name>`
- **Source:** `<language/runtime>` @ `<version/commit>`
- **Target:** Blood (`blood` toolchain @ `<pinned version/commit+checksum>`)
- **Status:** draft | in-progress | verified

## Scope

- In scope:
  - `<slice>`
- Out of scope:
  - `<slice>`

## Module / File Map

| Source | Blood target | Notes |
|--------|--------------|-------|
| `src/...` | `ports/<name>/...` | |

## Behavior / API Obligations

| Obligation | Source evidence (case/test) | Blood proof (`blood check/test`/run) | Status |
|------------|-----------------------------|--------------------------------------|--------|
| `<behavior>` | `cases/...` / `tests/...` | `<command + log path>` | todo |

## Risks / Unknowns

- <risk / unknown>

## Evidence

- Commands run:
  - `<command>` (exit `<code>`) -> `<log/artifact path>`
- Notes:
  - (none)
