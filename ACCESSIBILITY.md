# Accessibility

blood-anything is primarily a CLI/script workflow. Accessibility means readable, scriptable output.

## What we aim for

- **Plain text output.** Scripts print clear PASS/FAIL/BLOCKED status and exit codes.
- **Machine-readable output.** E2E/report validators emit JSON artifacts (`e2e-report.json`, JSONL cases).
- **No color-only status.** Status is expressed in text.
- **Docs as text.** Markdown docs are plain text; commands and evidence are copy/pastable.

## Reporting

Open a GitHub issue with the command, output, and environment if output is hard to read or automate.
