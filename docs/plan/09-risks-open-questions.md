# 09 - Risks / Open Questions

**Project:** `blood-anything` — clone/adaptation of [`rust-anything`](https://github.com/user/rust-anything) for the **Blood** language, with the **same structure/layout/skill shape exactly** (adapted for Blood toolchain + semantics).
**Status:** Active (restored). Update when evidence changes; log accepted decisions as ADRs.
**Rule:** no silent assumptions. Risks carry mitigation + owner lane. "Green" = exit 0 + artifact/log path.

## Risks

| ID | Risk | Impact | Mitigation / control | Owner | Gate |
|---|---|---|---|---|---|
| R1 | **Structure-mirror drift (rust-anything parity).** Upstream rust-anything changes structure/skill/scripts; blood-anything copies diverge or stale-clone drifts. | Inconsistent UX/claims; missing fixes; "same structure" promise broken. | Treat rust-anything as pinned reference (record commit/URL in MAP/HANDOFF). Diff structure on each wave (`SKILL.md`, playbooks, scripts, CLI surface, case layout). Port changes deliberately via ADR/note; never ad-hoc rename. | DOCS+ORCH / TOOLING | R0-R5 |
| R2 | **Blood toolchain pre-alpha instability.** Syntax/semantics/CLI may change; no backward-compat before 1.0. | Nondeterministic gates; port rewrites; blocked slices. | Pin exact Blood version/commit + checksum (D3). Capture `blood --version` in every evidence log. Upgrade only via dedicated ADR + replay of golden cases. | TOOLING / CI/INFRA | R0+ |
| R3 | **Blood ownership checker gaps / mapping mismatch.** Compile-time ownership (no GC, no lifetime params) differs from source assumptions; checker may have gaps (pre-alpha). | Wrong/forced ports; false confidence; blocked idioms. | Grill mapping before port. Document ownership decisions per slice. Use explicit redesign (services `needs/provide`, structured concurrency) not silent shim. Add characterization cases around moved/borrowed values. | PORT / SPEC/PROCESS | R1+ |
| R4 | **Blood crypto/TLS unaudited (pre-alpha).** Upstream warns crypto/TLS not production-ready. | Security exposure if ports touch crypto/TLS. | MVP excludes crypto/TLS-dependent ports. Flag any crypto/TLS surface as `unknown`/blocked; require explicit security review + ADR before use. Never claim production crypto readiness. | SEC / PORT | R1-R5 |
| R5 | **Windows experimental (Blood) / cross-OS flake.** Blood lists Windows 10/11 experimental; macOS/Linux primary. | CI flakes; local repro mismatch. | MVP gate requires Linux/macOS green; Windows best-effort with status labeled in claims. Pin runner images + toolchain. Record OS in evidence. | CI/INFRA | R0+ |
| R6 | **Gate-loosening pressure.** Pre-alpha friction tempts widening diffs, skipping cases, or relaxing verdicts. | False green; trust collapse. | Hard rule: never loosen gate without explicit user approval quoted in report/ADR. Kill-switch/skip must carry evidence + scope note. Reviewers independent from implementers. | SPEC/PROCESS / TEST | R0-R5 |
| R7 | **Fake evidence / MAP drift.** Claims without commands, stale logs, or "works" prose. | Untrustworthy progress; bad integration decisions. | Every claim uses tested/measured/unknown + exact command + exit + artifact path + Blood version. HANDOFF/MAP per wave. Reconcile before integration. | DOCS+ORCH / TEST | R0-R5 |
| R8 | **Scope bloat vs M1 vertical slice.** "Same structure as rust-anything" tempts building all components before one end-to-end port works. | No MVP; diff noise; fake depth. | M1 = one small Python CLI/module ported end-to-end (record -> port -> `blood check/test` -> diff/gate green). Structure mirrored incrementally but only gated slices count. No padding. | SPEC/PROCESS / ORCH | M1/R1 |
| R9 | **Real `blood` binary unavailable / install drift.** CI/dev may lack Blood toolchain or fetch wrong artifact. | Blocked runs; unverifiable claims. | Pin install source + checksum. Verify version in gate script. Cache only keyed by pinned version. Fail closed with clear "toolchain missing" status (not skip-as-pass). | TOOLING / CI/INFRA | R0+ |
| R10 | **License/attribution when mirroring rust-anything structure (MIT).** Copying structure/skill/script shape can miss attribution or license obligations. | Legal/repo hygiene risk; upstream trust damage. | Keep `LICENSE`/attribution note for rust-anything-derived structure (MIT). Record source repo+commit in docs/ADR. Do not copy proprietary content; mark adapted files. | DOCS+ORCH / SEC | R0 |
| R11 | **Supply-chain pinning / untrusted inputs.** Unpinned Blood/tool deps, remote-script installs, untrusted source repos/comments (prompt injection), or unsafe case data. | Compromised toolchain; leaked secrets; bad ports. | Pin versions/checksums; no download-pipe-to-shell in CI. Scan deps/secrets/SAST. Treat source repos/cases as untrusted data. Redact PII/secrets from recorded cases. Sandbox port execution. | SEC / CI/INFRA | R0+ |
| R12 | **Weak equivalence oracle / false green.** Golden cases miss edge behavior; "compiled" treated as "equivalent". | Semantic regressions shipped as passes. | Stage oracle: golden fixtures (M1) -> property tests / shrinking (`blood test --replay`) -> shadow-run where feasible. Label `known-mismatch` explicitly; never silently downgrade. | TEST / PORT | R1-R3 |

## Open Questions

| ID | Question | Options / notes | Recommended default | Decision owner | Due |
|---|---|---|---|---|---|
| Q1 | **Exact artifact form (skill-first, but full rust-anything-like structure)?** | A) Skill-first only (`SKILL.md` + refs + scripts) mirroring rust-anything layout. B) Skill + thin CLI wrapper. C) CLI-first. | **A now, B after M1** (keep rust-anything structure exactly; wrapper only when scripts stable). | SPEC/PROCESS + TOOLING | M0 |
| Q2 | **Which rust-anything components to port first (same structure, phased fill)?** | Candidates: `SKILL.md`, whole-app flow, new-app flow, language/playbook set, scripts (record/diff/gate), CLI/wrapper, templates/cases. | **Port in order:** `SKILL.md` skeleton + Python playbook + record/diff/gate scripts + case template + one whole-slice vertical path. New-app/extra languages after R1. | ORCH / PORT / TOOLING | M0-M1 |
| Q3 | **Blood version pin?** | A) Release tag. B) Exact commit + checksum. C) Latest main. | **B** (pre-alpha). Record in pin file + CI + evidence logs. | TOOLING / CI/INFRA | M0 |
| Q4 | **CI runner / OS matrix?** | Linux/macOS/Windows all required vs Linux+macOS required, Windows experimental. Also runner provider/images. | **Linux + macOS required for MVP gate; Windows job runs but non-blocking until Blood Windows support proven.** Pin images; capture `blood --version` per OS. | CI/INFRA | M0 |
| Q5 | **How to track rust-anything parity over time?** | Manual periodic diff, scripted structure check, or vendored reference snapshot. | Vendored reference commit noted in docs + scripted structure checklist in gate report (no auto-sync). | DOCS+ORCH | M1 |
| Q6 | **First port target (M1 Python slice)?** | Tiny deterministic CLI/module with clear I/O. | Smallest Python CLI/module with no network/crypto/non-determinism; fixture + golden cases committed. | PORT / TEST | M0 |
| Q7 | **Equivalence oracle minimum for R1?** | Golden I/O only vs golden + property tests. | Golden I/O required for R1; add Blood property/shrink cases where cheap. | TEST | M1 |
| Q8 | **Attribution/license text location for mirrored rust-anything structure?** | README note, NOTICE, LICENSE header policy, ADR only. | README + NOTICE/attribution section + ADR reference (MIT, source commit). | DOCS+ORCH | M0 |

## Decision Log (use ADRs)

- Pending: D1-D6 in `ADR-0001-project-charter.md` (artifact form, MVP source language, Blood pin policy, oracle strategy, ownership-gap handling, playbook format).
- When resolved: create/Update ADR, then update this file's risk/mitigation status and affected plan rows.

## Exit Criteria for This Doc

- No `TBD`/placeholder rows for known R1-R12 risks.
- Every open question has owner + due milestone.
- R6 table-cell pipe issue not reintroduced (no raw unescaped pipe in table cells).
