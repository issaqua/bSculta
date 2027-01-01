# bSculta gap register — blood expressibility gaps vs Sculta behaviour

Stamp: `domain-architect@estate/standards` · 2026-12-30
Sources: sculta @ `36d0cfe`, blood @ `c816a99` (every gap re-verified against the blood docs at
that commit). Dispositions: **workaround** (named, with the WP that implements it),
**out of scope for this test** (explicit ruling + revisit trigger), **risk accepted** (mitigation
named). Companion to `docs/architecture-analysis.md` (§9–§12) and `docs/port-plan.md`.

| ID | Gap | Disposition | WP |
|---|---|---|---|
| G-01 | No arithmetic operator overloading | workaround | WP-01 |
| G-02 | No `dyn`, trait objects, associated types, generic trait methods | workaround | WP-01/02/06 |
| G-03 | Second-class closures (capturing closures cannot be stored) | workaround | WP-06 |
| G-04 | No guaranteed tail calls | workaround | WP-03/04/06 |
| G-05 | Ownership checker admits some unsafe programs | risk accepted | all (mitigation: asan/tsan + parity suite) |
| G-06 | Arena slices cannot escape `provide { std.mem.Arena }` blocks | workaround | WP-02 |
| G-07 | WASM is single-threaded (`Tasks.width() == 1`) | out of scope for this test | — |
| G-08 | SIMD not generic over lane count (per-shape namespaces) | workaround | WP-03/08(render) |
| G-09 | No `String`/`Substring`; `str` slicing traps mid-char | workaround | WP-05/07 |
| G-10 | No CAD/geometry-kernel or exact-predicate ecosystem in std/pkg | workaround (hand-port) | WP-03…07 |
| G-11 | Pre-alpha churn; no backward compatibility before 1.0 | risk accepted (pin + snapshot) | WP-00 |
| G-12 | Vendored C JPEG encoder (fastlibjpeg, NEON/AVX2/AVX-512, `cc`) | out of scope for this test | — |
| G-13 | Blender CLI bridge (`.blend`/`.fbx` export via subprocess) | out of scope for this test | — |
| G-14 | WASM C-ABI + Node/browser JS bindings (`sculta-wasm`, `bin/*.mjs`, `lib/`) | out of scope for this test | — |
| G-15 | Python API (`python/sculta_api`) | out of scope for this test | — |

> **Residual operational status (2027-01-02):** this register covers blood *expressibility*
> gaps only. Row-level acceptance reds, open port defects (NEW-1/2/3), unmerged patches
> (t_9e14cfde strict-validation), and loud deviations (D2/D18/D21/D30/D31 + dormant
> strict_manifold chain) are ledgered with ids in `docs/port-plan.md` §Residual gaps, with
> row-level evidence in `docs/certification/bscult-parity-cert-2027-01-02.md` §5–§6.

---

## G-01 — No arithmetic operator overloading

- **Evidence**: `docs/guide/traps.md` ("No … arithmetic overloads or `as`: write `x.to_u8()`");
  `pkg/math/README.md` is itself method-based (`scale(s)`, `mul(rhs)`).
- **Hits**: every `a + b`, `v * s`, `-v` in sculta's numeric kernels (mesh, boolean, bvh4,
  render, deform, uv) — pervasive mechanical churn; infix readability loss in review.
- **Disposition — workaround**: `pkg/math` method calls (`DVec3.add/scale/dot/cross`) plus thin
  local helpers in `src/core/math.blood` (`fn v3(a: DVec3, b: DVec3) -> DVec3` etc.) to keep
  call sites readable. No new stdlib surface. Verified: `pkg/math` proves allocation-free
  method-based geometry with `@budget(max_heap_allocs: 0)` tests.
- **WP**: WP-01 (math/units), applied throughout WP-02…08.

## G-02 — No `dyn`, trait objects, associated types, generic trait methods

- **Evidence**: `docs/guide/traps.md` §"Not here yet" ("Use an `enum`, `<T: Trait>`, or a
  `service` with a `layer` per case"); `docs/guide/effects.md`.
- **Hits**: sculta expresses surface families as `AnalyticSurface` enum already (favourable),
  but selector predicates, curve evaluators, format writers and visitor-style passes would
  otherwise lean on `dyn Trait`/generics-with-associated-types.
- **Disposition — workaround**: enums for closed families (surface types, selector predicates,
  format ids — mirroring sculta's own enums); `service`+`layer` only where an open interface is
  genuinely needed (none expected in phase 1). This is an architectural rework, not a
  transliteration; the mapping in analysis §10 already assigns each family to an enum home.
- **WP**: WP-01 (analytic), WP-02 (selector/invariants), WP-06 (lang value/expr enums).

## G-03 — Second-class closures

- **Evidence**: `docs/guide/ownership.md` rule 13 (`second_class_closure`/`unsupported closure`
  on struct fields); `std/iter.blood` header ("until first-class closures land, use
  `std.iter.filter_map_fold`, comprehensions, or `for` loops").
- **Hits**: sculta's `.map().filter().fold()` adapter chains (mesh traversal, intersection
  loops, uv chart solving) and stored callbacks; sculta-lang's `Val::Lambda` (inline
  `(p,n) -> expr` for `uv(fn=…)`/`vcolor(fn=…)`).
- **Disposition — workaround**: (a) adapter chains → `for` loops / `Vec.map`/`filter`/`fold` /
  `for_each` per the documented idiom; (b) language lambdas are **data, not capturing closures**
  — `LambdaDef` ports as a struct (params + expression tree evaluated against an environment
  map), which blood can store freely; (c) callback-driven algorithms restructured to explicit
  dispatch. No blocking dependency on first-class closures.
- **WP**: WP-06 (lang), applied in WP-03/04/07.

## G-04 — No guaranteed tail calls

- **Evidence**: `docs/guide/traps.md` ("No guaranteed tail calls; use `loop` + `continue(...)`");
  finite worker stacks (PoolTasks 8 MiB, `docs/guide/concurrency.md`).
- **Hits**: recursive BVH build/traversal, Catmull-Clark subdivision, recursive mesh walking,
  expression-tree eval, stack-based boolean pipelines in sculta.
- **Disposition — workaround**: explicit `loop`+`continue`, arena+index structures (BVH nodes
  as `Vec<BvhNode4>` with u32 child indices — which is also what `bvh4.rs` already does), and
  worklists instead of recursion for subdivision/walking. Deep-recursion crash risk is designed
  out, not tolerated.
- **WP**: WP-03 (bvh/boolean), WP-04 (ops/primitives), WP-06 (expr eval).

## G-05 — Ownership checker admits some unsafe programs

- **Evidence**: `.github/SECURITY.md` L28 ("the ownership checker is early pre-alpha and still
  accepts some unsafe programs"); `README.md` L21.
- **Hits**: a 100k+-LOC kernel leans harder on the checker than a toy; soundness gaps are a
  correctness risk for geometry code, not just style.
- **Disposition — risk accepted** for this test (the test *is* the exercise). Mitigations, all
  in-plan: run the suite with `--asan`/`--tsan` (`docs/guide/testing.md`), property-based tests
  with pinned seeds + `--replay`, `--fuzz` on the kernel WPs, and the A|B parity suite as an
  independent oracle (sculta outputs are the expected values). Not a blocker; a named risk the
  SWOT/lessons document must record.
- **WP**: all; harness wiring in WP-00.

## G-06 — Arena confinement

- **Evidence**: `docs/guide/ownership.md` rule 10 (`region_escape_return`); `docs/guide/traps.md`.
- **Hits**: arena/generational-index memory models; arena slices cannot escape `provide` blocks.
- **Disposition — workaround**: index-based handles (u32 indices into arenas/Vecs) for mesh and
  scene storage — the documented idiom; matches sculta's own index-based mesh representation
  (`verts: Vec<Vec3>`, faces as index lists), so this is the natural translation, not a strain.
- **WP**: WP-02 (scene/mesh storage).

## G-07 — WASM single-threaded

- **Evidence**: `docs/guide/concurrency.md` L3-8 (`width() == 1` on wasm32, PoolTasks inline);
  `docs/guide/ffi.md` §WebAssembly (WASI Stdio-only).
- **Hits**: sculta-wasm + browser-side parallel kernels.
- **Disposition — out of scope for this test**: the A|B test runs natively in the container
  (t_033f4ff0); wasm parity is orthogonal to the language-expressibility question and blocked
  further by G-14. Revisit trigger: a dedicated wasm-parity task after phase 1, or blood wasm
  threading landing upstream.

## G-08 — SIMD not generic over lane count

- **Evidence**: `std/simd.blood` header ("Each shape has its own companion namespace … until a
  function can be generic over a lane count"); lane-wise `+ - * /`, compares → `simd<bool,N>`,
  `bitmask/any/all/select`, `swizzle`, `fma`, `load_tail`; no gather/scatter beyond select.
- **Hits**: sculta's hand-rolled `F32x4`/`Mask32x4` in `bvh4.rs` (4-child AABB tests) and
  `render.rs` (rasterisation); NEON/AVX2/AVX-512 multi-arch control.
- **Disposition — workaround**: use `std.simd.f32x4` companion namespace directly in the two
  kernels that need it; scalar fallback paths kept for correctness tests. Intrinsics-level
  control (arbitrary lane counts, `_mm256` specifics) is thinner than sculta's — accepted; the
  parity contract is output, not instruction selection.
- **WP**: WP-03 (bvh4), WP-08 (render).

## G-09 — `str` slicing traps; no `String`/`Substring`

- **Evidence**: `docs/guide/traps.md` (`utf8_boundary`); `docs/guide/bytes.md` (Bytes + explicit
  UTF-8 validation, `std.text.from_utf8_slice`).
- **Hits**: STEP/DXF/XML/TTF/FBX text parsing and every Rust `&str` lifetime/slice pattern
  (sculta's hand-rolled parsers slice text constantly).
- **Disposition — workaround**: parse over `Bytes`/`Reader` with explicit validation at
  boundaries; owned `str` for tokens; documented idiom, mechanical churn only.
- **WP**: WP-05 (io/formats), WP-04 (ttf), WP-07 (diagnostics text).

## G-10 — No CAD/geometry-kernel or exact-predicate ecosystem

- **Evidence**: `pkg/` listing at `c816a99` (93 packages: math, rational, uint, blas, gpu,
  shader, … — none closes booleans/exact predicates/STEP); `.github/SECURITY.md`.
- **Hits**: a Rust port would normally reach for crates; blood offers none.
- **Disposition — workaround (favourable in disguise)**: sculta is already zero-dep — every
  algorithm is hand-rolled, so the port is algorithmically 1:1 with nothing to substitute.
  `pkg/rational` (BigInt spill) + `std/bigint` + `pkg/uint` exist if exact predicates are ever
  wanted (not required: sculta is f64-only with tolerances). The FFI escape hatch (linking OCCT
  etc.) is explicitly *not* used — that would defeat the language test.
- **WP**: WP-03…07 (hand-ported algorithms).

## G-11 — Pre-alpha churn, no backward compatibility before 1.0

- **Evidence**: `README.md` L19-21; 8 release notes + `releases/migrations/to-0.0.24/26/27.blood`
  + `blood rewrite --to`; `AGENTS.md` zero-back-compat policy. Snapshot moved 59 commits /
  109 files (+21k/−10k in std+pkg) between the first assessment and `c816a99` — churn is real
  and observable within days.
- **Hits**: a multi-week port can be broken mid-flight by a compiler/stdlib change.
- **Disposition — risk accepted** with mitigations: project pins a compiler version (auto-
  download; `workspace.blood`), analysis snapshots `c816a99`, `blood rewrite --to` for mechanical
  migration, and the parity suite re-run on any compiler bump. Recorded as a lessons-learned
  input for the SWOT document.
- **WP**: WP-00 (pin), all (suite re-run gate).

## G-12 — Vendored C JPEG encoder

- **Evidence**: sculta `render/jpeg.rs` + `vendor/fastlibjpeg` (NEON asm; AVX2/AVX-512 objects
  with runtime CPU detection; `cc` build script; optional `jpeg` feature).
- **Hits**: `PreviewFormat::Jpeg` output (`.jpg` renders) — an *optional* sculta feature, not
  the default path.
- **Disposition — out of scope for this test**: PNG is the parity render format (BH-REN-03);
  blood can link C via `extern service`/`allow_ffi` if ever needed, but vendoring a
  multi-arch-asm C encoder into a language test adds supply-chain surface without testing
  blood's own expressibility. Revisit trigger: parity requirement on JPEG output, or a blood
  image-encoding gap in `pkg/image` (which does ship JPEG encode/decode — verify at WP-08
  before ruling permanently).

## G-13 — Blender CLI bridge

- **Evidence**: sculta `export.rs` `.blend`/`.fbx` writers shell out to Blender
  (`BLENDER_BIN`/PATH); `bin/blend-bridge.mjs`.
- **Hits**: `.blend`/`.fbx` *export* paths.
- **Disposition — out of scope for this test**: external-tool dependency; the bSculta container
  has no Blender; sculta itself degrades gracefully without it, so A|B parity is unaffected.
  Blood *can* spawn processes (`std/sys/process.blood` `exec_replace`, `Thread.spawn`), so this
  is a scope ruling, not an expressibility gap. Pure-algorithm **FBX import** stays in scope
  (WP-05). Revisit trigger: container adds Blender, or a parity task demands `.blend`.

## G-14 — WASM C-ABI + JS bindings

- **Evidence**: `crates/sculta-wasm/src/lib.rs` (`#[no_mangle]` surface, session map),
  `bin/sculta.mjs` (564), `bin/sculta-mcp.mjs` (890), `lib/` (5 files, edge/browser API).
- **Hits**: the entire JS/wasm distribution surface.
- **Disposition — out of scope for this test**: bindings over the engine; blocked further by
  G-07 (single-threaded wasm) and orthogonal to language expressibility. Blood's `@export`/
  cdylib path exists if a later task wants the C-ABI. Revisit trigger: dedicated wasm/JS parity
  task after phase 1.

## G-15 — Python API

- **Evidence**: `python/sculta_api` + `pyproject.toml` (0.6.0, >=3.10) + tests.
- **Disposition — out of scope for this test**: same rationale as G-14 (binding surface over
  the engine). Revisit trigger: dedicated python-parity task.

---

## Favourable findings (not gaps; recorded so workers don't re-derive)

- `pkg/mcp` + `pkg/mcp/stdio`: pure-Blood sans-I/O MCP server core, typed events, protocol
  versions 2025-06-18/2025-11-25/2026-07-28 → sculta-mcp (BH-MCP-01…06) ports onto a library.
- `pkg/http` (server/client/chunked), `pkg/jsonrpc`, `pkg/regex` (pure, no caps) → BH-SRV, MCP.
- `std/sys`: `EnvMap`, process spawn/exec, SIGPIPE-guarded stdio (`Host`) → BH-CLI-19/20/21.
- `u128`/`u256`/`u512` → BH-GEOM-03 certificates port directly.
- Insertion-ordered `Map`/`Set` → determinism invariant 5 is *stronger* than sculta's fasthash
  ordering; golden outputs must respect iteration order (parity-harness note).
- `par_for_chunks_mut` disjoint mut slices → parallel boolean/invariant sweeps replace
  `thread::scope`; deterministic VM task engine (`--engine vm`, virtual time) for reproducible
  concurrency tests.
- `std/json` + `@derive(std.Json)` → Observation/LintReport/ConvertReport serialization.
- Property tests + `pkg/verify` model checking + `@budget(max_heap_allocs: 0)` → verification
  story stronger than sculta's for allocation-free numeric code.