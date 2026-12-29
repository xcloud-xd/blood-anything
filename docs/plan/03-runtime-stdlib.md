# 03 - Source-to-Blood Mapping & Stdlib/Runtime Interop

Repurposed 2026-12-28 (mission flip): blood-anything makes anything written in Blood. Blood is the existing language (`anomalyco/blood`, <https://blood-lang.org>, C impl, pre-alpha, MIT). This doc is no longer a runtime/stdlib build plan; it is the porter-facing mapping + interop plan.

Owner: Lane C (Port Mapping / Interop). Status: draft.
Cross-refs: `./00-master-plan.md`, `./04-toolchain.md` (skill/command surface), `./05-security-supply-chain.md` (dep/crypto vetting), `./06-testing-benchmarks.md` (diff/bench gates), `./09-risks-open-questions.md`.

## 0. Purpose

Give blood-anything a deterministic mapping from common source-language patterns to idiomatic Blood, plus stdlib/package selection rules for porters. Output of this doc is used by playbooks (`04-toolchain.md`) and by per-port MAP/HANDOFF decisions.

Non-goals: redesign Blood; re-document full Blood spec; promise semantics Blood cannot prove (ownership checker has gaps, crypto/TLS unaudited, pre-alpha).

## 1. Blood Facts (porter must know)

| Fact | Porter consequence |
|---|---|
| Ownership compile-time, no GC, no lifetimes | GC/RC assumptions must become explicit ownership or shared-handle design; no hidden drop order magic. |
| `Result` + `?` / `??` | Exceptions map to `Result`; `??` for default/fallback where source used null/except-default. |
| Structured concurrency (`race`, `parallel`, time limit) | Async/threads/goroutines map to structured scopes; no detached fire-and-forget by default. |
| `services` / `provide` DI | Global singletons, implicit context, DI containers map to explicit service needs/provides. |
| `blood test` (skips unchanged), `blood check` (incremental) | TDD loop uses Blood toolchain directly; diff/gate scripts wrap these. |
| Property testing + shrink + `--replay` | Ported invariants become property tests where source had fuzz/property tests or hidden invariants. |
| Model checking `pkg/verify` | Concurrency/state-machine ports get verify models for critical protocols. |
| Rich std/pkg | Prefer std/pkg over FFI for ui/sql/sqlite/pg/redis/kv/http/grpc/jsonrpc/otel/toml/yaml/csv/cbor/msgpack/compress/regex/diff/fuzzy/syntax/image/audio/color/math. |
| Native + WASM targets | Port choice records target; WASM-incompatible deps (OS threads, native sockets) need adaptation. |
| Pre-alpha, ownership checker gaps | Gate requires tests + review notes for ownership-sensitive code; no "safe because compiler said so" claim. |

## 2. Core Construct Mapping (Python / TS / JS / Go)

| Source construct | Python | TS/JS | Go | Blood mapping | Notes / risk |
|---|---|---|---|---|---|
| Function | `def f(x):` | `function f(x)` / arrow | `func f(x T) R` | `fn f(x: T) -> R` | Make types explicit; infer only where Blood allows locally. |
| Variable | dynamic binding | `let/const` | `var/:=` | `let` (immutable default) / mutable binding per Blood syntax | Record mutability; avoid aliasing mutable state. |
| Null/undefined | `None` | `null/undefined` | zero/nil | `Option<T>` / explicit sentinel | Collapse JS null+undefined to one `Option` case; document. |
| Error | exception | exception/rejection | `error` return | `Result<T,E>` + `?` | No throw across port boundary; map exception types to error enum/struct. |
| Default on failure | `try/except: default` | `??`/`catch` | `if err != nil { default }` | `expr ?? default` or match Result | Preserve observable default. |
| Collections list | `list` | `Array` | slice | `Vec<T>` / slice view | Ownership: borrowing view vs owned Vec decided per call site. |
| Map/dict | `dict` | object/Map | `map[K]V` | std map type (pkg/std) | Key type must satisfy hash/eq needs; JS object key coercion must be made explicit. |
| String | immutable str | string | string | `String` / string slice | Encoding UTF-8 assumed; document binary/text boundary. |
| Module/import | `import` | `import` | package import | Blood module/import | No cycles; explicit exports. Keep module graph acyclic. |
| Interface/trait | duck/protocol | interface | interface | trait/interface equivalent + explicit impl | TS structural typing becomes nominal/explicit impls. |
| Class/OOP | class | class/prototype | struct+methods | struct + methods + traits; composition over inheritance | Inheritance flattening required (see 5). |
| Concurrency | `asyncio`/threads | Promise/async | goroutine+channel | structured concurrency: `parallel`/`race`/time limit + channels | No orphan tasks. |
| Resource cleanup | `with`/`finally` | `finally`/using | `defer` | scope-based drop/explicit cleanup | Map defer order; ensure drop is deterministic. |
| Pattern match | `match` (3.10) | switch/if | switch/type switch | `match` | Exhaustiveness preferred; add wildcard only with evidence. |
| Generics | typing generics | generics | generics | Blood generics/monomorphized as supported | Avoid over-generic port; specialize first. |

## 3. Type Mapping

| Source type | Blood target | Decision rule |
|---|---|---|
| Python `int` (big) | `i64`/`i128`/big-int pkg | Use fixed width if source range proven; else big-int pkg and note perf. |
| Python `float` | `f64` | Default unless source requires f32. |
| JS `number` | `f64` for JS-semantic ports; integer type for domain-proven ints | Record semantic choice in MAP (JS number is not int). |
| Go `int` arch-sized | explicit width (`i64` default) | Do not copy arch ambiguity unless required. |
| `bytes`/`Buffer` | `Vec<u8>` / byte slice | Binary vs text explicit. |
| Timestamp | std time type | No naive string timestamps in core logic. |
| JSON dynamic object | typed struct/enum; `map` only at boundary | Dynamic internal maps are port smell; isolate at IO edge. |
| Union (`A\|B`) | enum/sum type | Make variants explicit; exhaustive match. |

Rule (Decided): dynamic typing is allowed only at trust boundaries (JSON, CLI args, network). Internal ported code uses concrete types.

## 4. Control Flow / Error / Null Mapping

### 4.1 Exceptions -> Result

| Source pattern | Blood pattern |
|---|---|
| `raise E` / `throw e` | `return Err(E{...})` |
| `try { } catch (e) { }` | `match` on `Result` / propagate with `?` |
| `try { } finally { cleanup }` | scope cleanup; explicit guard/drop object |
| uncaught exception | top-level `main` maps Err to exit code + stderr |

TDD: for each ported function with exception path, add test that triggers error path (RED first), then implement Result mapping.

### 4.2 Null/Undefined -> Option

| Source pattern | Blood pattern |
|---|---|
| `x is None` / `x == null` | `match x { Some(v)=>..., None=>... }` |
| `x?.y` | option chaining / match helper |
| `x ?? y` | `x ?? y` / `unwrap_or` equivalent |
| "missing key" exception | `Option` or `Result` depending on source contract |

Decided: preserve source observable behavior (missing vs null vs empty) as distinct cases where callers depend on it.

## 5. OOP / State / GC Assumptions -> Ownership

| Source assumption | Blood adaptation |
|---|---|
| GC keeps object alive | Owner owns value; shared refs become explicit shared/ARC-like design only when needed. |
| Mutable shared object graph | Break into owned tree or explicit service/state handle; document aliasing. |
| Inheritance | Flatten: struct + trait impls + composition. Keep behavior tests per method. |
| Mixins/monkey patch | Explicit functions/traits; no runtime patching. |
| Global mutable singleton | `services`/`provide` with explicit lifecycle; tests inject fake service. |
| RAII/defer | scope drop; cleanup path tested. |

Risk (Open): Blood ownership checker has gaps. For ports with non-trivial aliasing, add review checklist row in MAP and extra tests around drop/use-after-move scenarios.

## 6. Concurrency / Async Mapping

| Source | Blood mapping |
|---|---|
| Python `async def`/`await` | structured async/concurrent scope; avoid detached tasks |
| JS Promise chain | `Result`-returning async/structured task; map rejection to Err |
| JS `Promise.race/all` | `race` / `parallel` |
| Go goroutine | spawned task inside structured scope; owner joins/cancels by scope end |
| Go channel | Blood channel; define close/ownership semantics in MAP |
| Thread + mutex | prefer message passing; mutex only when measured need and safe wrapper exists |
| Timeout/cancellation | time limit/cancel token pattern; test timeout path |

Decided: no unstructured background work in MVP ports. Every task has owner/scope.

## 7. Stdlib / Package Selection Guide

| Need | Prefer | Avoid | Evidence/gate |
|---|---|---|---|
| JSON/serde | Blood json/msgpack/cbor pkgs | custom parser | golden round-trip tests |
| HTTP client/server | Blood http/grpc/jsonrpc | raw socket unless needed | contract tests against fixture |
| DB | sqlite/pg/sql/redis/kv pkgs | ad-hoc file DB | migration/query tests |
| CLI args | std/cli pkg | manual argv parsing for non-trivial CLI | help/parse/error tests |
| Logging/trace | otel/log pkg | print-debug only | structured log snapshot where stable |
| Regex/text | regex/diff/fuzzy/syntax | hand-rolled regex engine | corpus tests incl edge cases |
| File/FS | std fs/path | shelling out | tempdir tests, path normalization |
| Crypto/TLS | only vetted/required path; mark unaudited | rolling own crypto | security review row mandatory (Open) |

Rule: choose smallest std/pkg surface that satisfies port behavior. New dependency => MAP row + security note.

## 8. Platform Target Considerations

| Target | Use when | Constraints |
|---|---|---|
| Native | CLI/tools, servers, file/OS access, perf benches | default for MVP port. |
| WASM | sandboxed/plugin/browser/portable module | no unsupported OS features; check std/pkg compatibility. |

Port MAP must record: `target=native|wasm|both`, blocked APIs, fallback.

## 9. Porting Workflow Hooks (used by 04 scripts)

For each mapped unit:

1. MAP row: source symbol -> Blood symbol -> construct mapping -> risk -> test.
2. Record baseline behavior (source).
3. Write failing Blood test (RED).
4. Implement smallest Blood slice (GREEN).
5. Refactor (keep green).
6. Diff outputs/behavior.
7. Gate: tests/check/fmt/bench/security notes.

## 10. Open Decisions (options + recommendation)

| ID | Decision | Options | Recommendation | Status |
|---|---|---|---|---|
| O3.1 | Dynamic numeric semantics (JS/Python) | A) preserve source with big-int/float everywhere B) narrow to fixed ints where proven C) hybrid boundary-coerce | C: coerce at boundary, fixed types inside, explicit MAP note | Open |
| O3.2 | Inheritance-heavy OOP ports | A) flatten to traits/structs B) emulate vtable manually C) redesign API | A first; C only when behavior simpler | Open |
| O3.3 | Async runtime mismatch | A) structured concurrency only B) allow limited detached tasks behind wrapper | A; detached tasks need ADR | Open |
| O3.4 | GC object graphs with cycles | A) redesign ownership tree B) shared handles + cycle audit C) keep FFI to source | A/B by case; C temporary only with kill-switch | Open |
| O3.5 | Crypto/TLS usage in ports | A) use Blood pkg as-is with warning B) FFI to audited lib C) exclude feature | B for security-critical paths until Blood crypto audited; else A with explicit risk | Open |
| O3.6 | WASM parity | A) native-only MVP B) dual-target from start | A for first vertical slice, add WASM gate after MVP | Proposed |

## 11. TDD Law (implementation tasks)

Every implementation task derived from this doc names failing test first. Evidence order: RED (failing test/compile) -> GREEN (smallest pass) -> REFACTOR. No behavior claim without command + result.
