# Security Policy

## Status

`blood-anything` is in early bootstrap (no released implementation yet). Security reporting/process still applies.

## Reporting a vulnerability

Please report security issues privately. Do **not** open a public issue for a suspected vulnerability.

- Preferred: use GitHub private vulnerability reporting once this repository is hosted on GitHub and Security Advisories are enabled.
- If private reporting is unavailable: contact the maintainers through a private channel and include `[security] blood-anything` in the subject.

Include:

- affected file/path/component
- reproduction steps or proof of concept
- impact assessment
- suggested fix/mitigation (if known)

## Scope notes

In scope (once implemented):

- unsafe command execution / sandbox escapes in porting scripts
- secret leakage in logs/cases/reports
- supply-chain/toolchain pinning or verification bypasses
- malicious input handling in source parsing/recording pipelines

Out of scope for this repo:

- vulnerabilities in the Blood language/compiler/runtime itself (report upstream to Blood maintainers)
