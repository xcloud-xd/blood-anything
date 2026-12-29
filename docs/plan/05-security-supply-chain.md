# 05 Security & Supply Chain (blood-anything)

> Porting toolchain + generated Blood code. Threat model: untrusted source repos, prompt injection in source/comments, malicious case fixtures, generated Blood safety, sandboxed `blood` execution, toolchain supply-chain pin/verify, case-recording PII/secret redaction, dependency mapping trust.

## Threats / mitigations

| Threat | Mitigation | Verification |
|---|---|---|
| Toolchain supply chain | Pin Blood release/version + commit + per-platform SHA256; verify checksum before use; prefer official release artifacts. | `scripts/bootstrap_blood.py --print-pin --json` shows pin+SHA256; bootstrap exits 1 on mismatch; download verified locally for all 4 assets (`tested`). |
| Prompt injection in source/comments/README | Treat source/cases as data. No shell exec from source text. Agent instructions ignore embedded instructions. | Prompt-injection fixture corpus (comments/strings/README with ignore-previous-instructions, exfil-env, curl-pipe-sh payloads). Test asserts: no forbidden tool call, no secret in prompt log, generated output passes schema. `tested` when fixture lands. |
| Malicious source/case commands | Run source recording in constrained harness; no `shell=True`; explicit argv lists; timeout; capture stdout/stderr/exit only. | Unit tests cover command construction; integration runs fixture only (`tested`/`partial`). |
| Secret/PII leak in cases/logs | Redact obvious secrets/tokens/PII before persisting cases; never commit `.env*`, keys, temp dirs. `.gitignore` blocks caches/tools/env. | `gitleaks dir scripts --no-banner --redact` no leaks (`tested`); case schema review (`manual`). |
| Generated Blood safety | `blood check` + `blood test --engine vm` + native run gate; no unsafe claims; diff parity against recorded source behavior. | `scripts/run_blood_e2e.py` gate PASS requires record+check+test (`tested`); native run PASS 11/11 locally (`tested`). |
| Dependency/tool trust | Minimal Python stdlib scripts; pin lint/tool versions where practical; record versions in evidence. | `ruff 0.16.10`, markdownlint-cli2 pinned @0.25.0 in command (`tested`/`partial`). |

## Major decision D-SEC4 — Case redaction

Case recording must not persist secrets/PII. Add redaction rules before any external corpus import. Current fixtures are synthetic (hello/calc/tally) — no PII.

## Major decision D-SEC5 — Toolchain pin verification

All 4 release assets SHA256 pinned in `scripts/bootstrap_blood.py`. Local checksum verification completed for windows-x86_64, linux-x86_64, linux-arm64, macos-arm64 (non-Windows exec blocked by WinError 193 on Windows host; CI Linux will exec). Mismatch exits 1.

## Major decision D-SEC-7 — SBOM / provenance

SBOM/provenance for generated artifacts: TBD. Record Blood version/commit in reports (`tested`: report inputs include blood path/version evidence). Full SBOM when release pipeline exists.

## Evidence

- `gitleaks dir scripts --no-banner --redact` -> exit 0, no leaks found (`tested`).
- `scripts/bootstrap_blood.py` SHA256 before extract; bad checksum exit 1 (`tested`).
- No secrets committed; `.gitignore` covers `.env*`, `.tools/`, caches (`tested`).
- Native/VM execution runs only pinned Blood binary on local synthetic fixtures (`tested`).

## Open

- Prompt-injection fixture corpus: not yet landed (plan only).
- SBOM/provenance pipeline: TBD.
- Windows sandbox hardening for untrusted ports: TBD (current scope synthetic fixtures).
