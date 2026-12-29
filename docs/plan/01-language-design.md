# Blood Target Surface & Porting Constraints (01) — Lane B: TARGET-SURFACE

- **Owner:** Lane B (TARGET-SURFACE). **Status:** planning draft, 2026-12-28 (repurposed).
- **Mission (flipped, authoritative):** `blood-anything` = make *anything* written in Blood's target niche by porting existing code *into* Blood (like `rust-anything` makes anything written in Rust). Blood is an **existing** language (OpenCode / anomalyco). We do **not** build Blood; we build the porting/migration toolchain targeting it.
- **Sources (evidence, not claims):** <https://github.com/anomalyco/blood> (MIT, C, pre-alpha), <https://blood-lang.org>. Facts below reflect those sources as of 2026-12-28; re-verify before implementation.
- **Companion:** `./02-compiler-architecture.md` defines the blood-anything pipeline/architecture. `00-master-plan.md` remains legacy-shaped; this doc is authoritative for target/porting constraints.
- **Rule:** `[DECIDED]` = locked by this plan/user. `[PROPOSED]` = recommended, needs ADR/validation. `[OPEN]` = unresolved; do not assume silently.

## 1. Blood facts (target reality)

| Area | Fact | Porting implication |
|---|---|---|
| Status | Pre-alpha; no backward compat before 1.0. Ownership checker has known gaps. Crypto/TLS unaudited. | Pin Blood toolchain version per case; record version in evidence; no security-critical port claims. |
| License/impl | MIT, implemented in C (anomalyco/blood). | Treat compiler/runtime as external dependency; contribute upstream only via separate lane. |
| Platforms | macOS Apple Silicon, Linux x64/arm64; Windows experimental. | MVP cases must run on macOS AS or Linux; Windows = best-effort, gated separately. |
| Targets | Native + WASM. | WASM is optional port target (decision below); native is default. |
| CLI | `blood new`, `blood test`, `blood run`, `blood check`, `blood update`. `blood test` skips unchanged tests; incremental `blood check`. | Pipeline invokes these exact commands; cache/incremental behavior is an evidence source, not a correctness oracle. |
| Memory | Ownership compile-time (no GC, no lifetime params). | Ported code must have explicit ownership/clone/move shape; no "just rely on GC". |
| Concurrency | Structured concurrency (`race`, `parallel`, time limit). | Map async/threads/goroutines to structured blocks; no detached fire-and-forget by default. |
| DI/services | `services` with `needs`/`provide`; DI/test substitution. | External effects (fs/net/clock/rand/env) become services for testability; pure logic stays direct. |
| Testing | Property-based testing + shrink + `--replay`. Model checking `pkg/verify`. `@derive`. | Port cases emit Blood tests; property tests for invariants; replay artifact stored. |
| Tooling | LSP/formatter/pkg mgr/bench/profile built in. | Use built-in fmt/check/test; no custom formatter. Bench/profile available for perf gate. |
| Syntax cues | `fn`, `let`, `mut`, `needs`, `??`, `test`, `assert`, `race`, `service`, `layer`, `match`, `struct`, `@derive`. | Generated Blood must use idiomatic constructs; no pseudo-syntax. |

## 2. Target surface porters must emit

Porter output = small, readable Blood that compiles under pinned `blood` toolchain. Prefer direct Blood idioms over source-language cosplay.

### 2.1 Core shape

```blood

// module/value shape
struct Config {
    name: String,
    retries: Int,
}

fn greet(cfg: Config) -> String {
    let mut msg = "hi, "
    msg = msg + cfg.name
    msg
}

test "greet uses name" {
    let cfg = Config { name: "Ada", retries: 1 }
    assert greet(cfg) == "hi, Ada"
}
```

### 2.2 Errors (no exceptions)

```blood

fn parse_port(s: String) -> Result<Int, String> {
    let n = s.to_int() ?? return Err("not an int")
    if n < 1 { return Err("out of range") }
    Ok(n)
}

test "parse_port rejects bad input" {
    assert parse_port("x").is_err()
}
```

Rule: source exceptions/panics map to `Result`/`Option` + explicit handling; `??`/early return for propagation where Blood supports it. [PROPOSED exact `??` desugar form — confirm against pinned Blood docs before codegen.]

### 2.3 Structured concurrency

```blood

fn fetch_both() -> Result<(String, String), String> needs Net {
    parallel {
        let a = Net.get("https://a.example")
        let b = Net.get("https://b.example")
        Ok((a?, b?))
    }
}
```

Rule: no unmanaged background tasks. Python asyncio gathers / Go goroutines+WaitGroup / JS Promise.all map to `parallel`/`race`/time-limit blocks as appropriate. [PROPOSED mapping table per source runtime.]

### 2.4 Services / DI for effects

```blood

service Clock {
    fn now_ms() -> Int
}

fn is_fresh(ts: Int) -> Bool needs Clock {
    Clock.now_ms() - ts < 1000
}

test "freshness" {
    layer MockClock { fn now_ms() -> Int { 2000 } }
    // run with layer providing MockClock
    assert is_fresh(1500) == true
}
```

Rule: effectful operations exposed as `needs` where it improves test substitution; pure functions take values directly. [PROPOSED boundary heuristic.]

## 3. Semantic mapping constraints

| Source concern | Blood constraint | Porter rule |
|---|---|---|
| GC/aliasing (Py/JS/Go/Java) | Ownership, no GC, no lifetime params. | Make ownership explicit: move by default; `clone` only at measured/needed boundaries; prefer borrowed/read-only params where Blood allows. Test for double-use/move errors with `blood check`. |
| Dynamic typing (Py/JS) | Static types. | Infer concrete types from traces/tests/signatures; emit structs/enums; unknown/dynamic pockets become explicit sum types or are rejected (decision). |
| Exceptions | `Result`/`Option`, no hidden throw. | Convert throw/catch to typed errors; preserve error message/class in variant payload when behavior-tested. |
| Null/undefined/None | Explicit option/result types. | Map to `Option`/`Result`; no sentinel nulls. |
| OOP/classes/inheritance | Structs/enums/services/traits-like behavior as supported. | Prefer composition + structs + functions; inheritance -> explicit delegation or enum variants. [OPEN: trait/interface mapping depth.] |
| Async/threads/goroutines | Structured concurrency. | Map to `parallel`/`race`/timeouts; cancellation/joins become scope exits. |
| Mutation/shared state | `mut` explicit; ownership limits aliasing. | Minimize mutable shared state; pass owned/derived values; service state only when needed. |
| Packages/modules | Blood pkg mgr/modules. | One source module -> one Blood module/file or package unit; deterministic names; no circular deps. |

## 4. Stdlib/package mapping targets

| Need | Blood target | Notes |
|---|---|---|
| CLI args/env | std/process/env equivalents (confirm names) | MVP needs args/stdout/stderr/exit. |
| File IO | std fs | Behind service for tests when non-trivial. |
| JSON | std/json or pkg | Needed for JSON-filter MVP candidate. |
| Strings/collections | built-in/String/List/Map equivalents | Use idiomatic std; avoid reimplementing. |
| Time/random | Clock/Random services | Always injectable. |
| HTTP/net | Net service/std | Only for network cases; mock via layer. |
| Test/prop/model | `test`, property tests, `pkg/verify` | Every port emits tests first (spec) then impl. |

[OPEN] Exact stdlib/module names must be confirmed against pinned Blood docs; codegen uses a name map file versioned with toolchain pin.

## 5. Known gaps / risks

| Risk | Impact | Mitigation | Evidence to collect |
|---|---|---|---|
| Pre-alpha, no compat before 1.0 | Port output breaks on Blood updates. | Pin toolchain version; `blood update` only in dedicated lane; golden tests per pin. | `blood --version` in every run log. |
| Ownership checker known gaps | Unsound/odd ownership cases may compile or miscompile. | Avoid tricky aliasing; prefer simple ownership; add `blood check` + tests; record "unknown" where checker trust is weak. | Minimal repro cases; upstream issue refs. |
| Crypto/TLS unaudited | Security-sensitive ports unsafe. | No crypto/TLS MVP claims; flag as blocked/risky. | Risk note in MAP/HANDOFF. |
| Windows experimental | CI noise / false failures. | Linux/macOS required; Windows non-blocking until proven. | Per-OS gate matrix. |
| Missing stdlib/pkg for source feature | Port blocked or bloated shim. | Small stdlib shim only when justified; else descope. | Shim size + test count. |
| Dynamic-source semantics mismatch | Wrong port. | Trace-driven cases + differential tests; reject unsupported dynamic patterns. | Case pass/fail log. |

## 6. Porting decisions (>=2 options + recommendation)

### D-B1: Model dynamic Python/JS semantics

| Option | Pros | Cons |
|---|---|---|
| A. Static inference from tests/traces only | Simple; produces idiomatic Blood. | Rejects highly dynamic code. |
| B. Dynamic `Value` union + runtime checks | Handles more code. | Bloated, slow, un-Blood-like; hides bugs. |
| C. Hybrid: infer statically; allow explicit `Value` boundary only at FFI/JSON edges | Realistic; keeps core typed. | Needs boundary rules. |

**Recommendation:** C. Static core, dynamic only at explicit data boundaries. Evidence: type coverage %, rejected constructs count.

### D-B2: Model exceptions/control flow

| Option | Pros | Cons |
|---|---|---|
| A. `Result` everywhere | Idiomatic, explicit. | Verbose for deep call chains. |
| B. Panic/abort for all source exceptions | Small diff. | Wrong semantics; breaks recoverable paths. |
| C. `Result` for recoverable, panic only for invariant bugs | Matches Blood model. | Needs classification. |

**Recommendation:** C. Classify by test-observed behavior; default recoverable->Result.

### D-B3: Services vs direct calls

| Option | Pros | Cons |
|---|---|---|
| A. Services for all external effects | Max testability. | Over-abstracted small ports. |
| B. Direct calls everywhere | Smallest code. | Hard to test/control. |
| C. Pure core direct; effect edges as services when test substitution needed | Balanced. | Heuristic needed. |

**Recommendation:** C. Default: direct pure functions; inject Clock/Net/FS/Env/Rand when case touches them.

### D-B4: WASM target

| Option | Pros | Cons |
|---|---|---|
| A. Native only MVP | Matches primary platform support; simpler. | Misses WASM niche. |
| B. WASM only | Narrow sandbox story. | Conflicts with CLI MVP. |
| C. Native default, WASM optional profile per case | Flexible. | Extra matrix. |

**Recommendation:** C. Native default; WASM when case is pure/no-unsupported syscalls and profile requests it.

### D-B5: Ownership checker gaps / escape hatch

| Option | Pros | Cons |
|---|---|---|
| A. Refuse ports that hit gaps | Safe. | Low coverage. |
| B. Auto-generate unsafe/FFI workarounds | Coverage. | Violates "no GC/lifetime params"/safety posture. |
| C. Restrict to safe idioms; emit TODO+blocker on gap; upstream repro | Honest, safe. | Some ports blocked. |

**Recommendation:** C. No unsafe escape hatches in generated code unless explicit human-approved ADR.

### D-B6: Concurrency mapping

| Option | Pros | Cons |
|---|---|---|
| A. Preserve source threading model literally | Semantic familiarity. | Blood uses structured concurrency. |
| B. Map to `parallel`/`race`/time-limit scopes | Idiomatic Blood; testable. | Needs behavior normalization. |
| C. Sequentialize unless concurrency is required by tests | Smallest. | May miss perf/behavior intent. |

**Recommendation:** B by default; C when source concurrency is incidental and tests don't require it (record decision).

### D-B7: Object/class mapping

| Option | Pros | Cons |
|---|---|---|
| A. Struct + free functions | Simple, idiomatic. | Loses method grouping. |
| B. Service objects for stateful components | Good for effects/state. | Overuse risk. |
| C. Structs for data, services for effectful/stateful components, enums for variants | Balanced. | Needs per-case selection. |

**Recommendation:** C. Data=struct/enum; behavior=fn; effectful component=service.

## 7. Decided / Proposed / Open

### Decided

- [DECIDED] Blood is existing target language; blood-anything is porting toolchain.
- [DECIDED] MVP vertical slice = port small Python CLI/module to Blood end-to-end.
- [DECIDED] Artifact = skill-first (SKILL.md + playbooks + scripts/helpers) targeting anomalyco/blood toolchain.
- [DECIDED] Native default target; Linux/macOS required evidence.
- [DECIDED] No unsafe escape hatches without explicit human-approved ADR.

### Proposed

- [PROPOSED] Static-typed core with dynamic boundary only at explicit edges (D-B1 C).
- [PROPOSED] Recoverable errors -> Result; invariants -> panic (D-B2 C).
- [PROPOSED] Effect edges as services, pure core direct (D-B3 C).
- [PROPOSED] Structured concurrency mapping (D-B6 B).
- [PROPOSED] Pin Blood toolchain version in `toolchain.pin` file.

### Open

- [OPEN] Exact Blood stdlib/module names for JSON/args/fs/net (confirm against pinned docs).
- [OPEN] Canonical Python subset for MVP (argparse? json? dict/list only?).
- [OPEN] How to represent source dynamic dict/object in Blood (enum? map? generated struct?).
- [OPEN] WASM profile triggers and syscall limits.
- [OPEN] Upstream bug-report format for ownership-checker gaps.

## 8. TDD / verification obligations

Every implementation task derived from this doc names tests/spec first.

| ID | Lane | Task | Depends | Output | Acceptance | Verification (future) | Risk |
|---|---|---|---|---|---|---|---|
| TS-01 | TARGET | Pin Blood toolchain + capture version | - | `toolchain.pin`, version log | `blood --version` recorded; commands run | command log (tested) | pre-alpha drift |
| TS-02 | TARGET | Confirm syntax/stdlib name map | TS-01 | `references/blood-name-map.md` | names verified against pinned docs; unknowns listed | doc check + sample `blood check` | doc mismatch |
| TS-03 | TARGET | Define Python MVP subset spec | TS-01 | `references/python-subset.md` + cases | subset grammar/semantics listed; unsupported list explicit | spec review | subset creep |
| TS-04 | TARGET | Ownership/error/concurrency mapping tests | TS-02 | mapping spec + fixture cases | each mapping has RED fixture then passing Blood output | `blood check/test` logs | wrong idiom |
| TS-05 | TARGET | Windows experimental gate | TS-01 | CI matrix note | Linux/macOS required; Windows non-blocking | CI run | false red |

First failing test/spec per task: TS-02 starts with a compile-check fixture for each name-mapped construct; TS-03 starts with RED case inputs; TS-04 starts with failing source->Blood fixtures before codegen exists.
