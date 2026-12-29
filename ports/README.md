# Ports

Generated Blood ports/workspaces for **blood-anything** (clone/adaptation of `rust-anything` for the Blood language).

## Layout

Each port lives in `ports/<project>/` and should include:

- source reference (path/commit) and pinned Blood toolchain version
- `MAP.md` (copied from `templates/MAP.md`)
- recorded cases/results
- commands/logs proving `blood check` / `blood test` / run and diff/gate status

## Rule

No generated port is "done" without evidence (exact command + exit status + artifact/log path).
