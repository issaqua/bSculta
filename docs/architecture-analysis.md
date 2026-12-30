# bSculta architecture analysis — Sculta (source) → blood (target)

Stamp: `domain-architect@estate/standards` · 2026-12-30
Sources analysed: **sculta @ `36d0cfe`** (wrong-nebula/sculta, main, 2026-12-29) · **blood @ `c816a99`** (anomalyco/blood, dev, 2026-12-30)
Companions: `docs/sculta-core-module-map.md` (per-file core detail), `docs/gap-register.md` (G-xx dispositions), `docs/port-plan.md` (WP-xx work packages).

## 0. Stakeholder concern and non-goals

The principal wants a real-world test of the blood language: a top-to-bottom rewrite of Sculta
("bSculta") with exhaustive A|B testing, run inside a Docker toolchain. This document is the
authoritative analysis the port follows. Every design line below cites a sculta source file or a
blood doc; every behaviour is inventoried with a stable `BH-xx` id so the acceptance suite
(task t_11ce9bbc) can trace checks to inventory items.

Non-goals for this analysis: no code written; no performance-parity claims; no byte-parity
promise for binary formats beyond what the fixture diffs rule (documented-diff is an accepted
outcome where recorded in the gap register); wasm/JS/Python binding parity is ruled out of scope
for this test (G-14/G-15).

## 1. What Sculta is

A ~165k-LOC pure-Rust workspace (MIT, edition 2021, rust-version 1.82): a headless,
transactional, agent-native 3D polyhedral modelling kernel. Sculta-Pipe/Sculta-DSL scripts
produce watertight, semantically tagged solids; every result is checked (invariants +
certificates) and invalid results auto-roll-back. Surfaces: Unix CLI, stdio MCP server, HTTP
microservice, WASM C-ABI (+ Node/browser JS API, Python API), and four satellite CLIs
(print DFM, mechanical CAD, sheet metal, FEM). Runtime deps are only `serde`, `serde_json`,
`thiserror`, `smallvec` (+ optional `cc` for a vendored C JPEG encoder); geometry, codecs,
rendering and fonts are all hand-rolled. That zero-dep posture is what makes a blood port
algorithmically 1:1 possible (G-10).

## 2. Workspace map — every module accounted for

### 2.1 Crates (workspace `Cargo.toml`, version 0.6.0)

| Crate | src LOC | files | Responsibility | bSculta scope |
|---|---|---|---|---|
| `sculta-core` | 109,415 | 59 | The kernel: mesh, booleans, primitives, ops, scene/transactions, invariants/certificates, import/export/convert, render, observation, spatial, UV. Per-file detail: `docs/sculta-core-module-map.md`. | Phase 1 (WP-01…05, 07…09) |
| `sculta-lang` | 11,825 | 6 | Sculta-Pipe + Sculta-DSL parsers/evaluators, spec surfaces, error repair, limits. | Phase 1 (WP-06) |
| `sculta-cli` | 2,704 | 4 | `sculta` CLI: 10 commands, exit codes 0/1/2/3, JSON mode, convert, ledger, doctor. | Phase 1 (WP-09) |
| `sculta-mcp` | 2,550 | 1 | stdio JSON-RPC 2.0 MCP: 4 tools, 8 resources, 3 prompts, roots sandbox, JSONL log. | Phase 1 (WP-10) |
| `sculta-server` | 873 | 1 | Zero-dep multithreaded HTTP/1.1: /health, /spec, /v1/eval, /v1/process. | Phase 1 (WP-11) |
| `sculta-wasm` | 1,133 | 1 | WASM C-ABI bridge (sessions, result buffer, spec, eval). | **Out of scope** (G-07/G-14) |
| `sculta-print` | 15,759 | 12 | 3D-printing DFM audit, printer/material profiles, bore-fit calibration, orientation, heatmap, slicer-ready 3MF/STEP export, CLI + opt-in MCP. | **Deferred phase 2** (ruling §12) |
| `sculta-cad` | 10,953 | 13 | STEP AP203/214/242 import+inspection, NURBS surfacing, CNC DFM, ISO 286 fits, fastener tables, joints, parametric sliders, sketch solver, CLI + MCP. | **Deferred phase 2** (ruling §12) |
| `sculta-sheet` | 1,025 | 2 | Sheet-metal bend allowance/K-factor, unfold→flat (R12 DXF), fold→STEP, CLI + MCP. | Phase 1 (WP-12, small) |
| `sculta-fem` | 937 | 2 | Static FEM on mesh (grid cells), materials, boundary planes, CLI + MCP. | Phase 1 (WP-12, small) |

Test LOC (regression net to mirror): core 17,887 (36 test files incl. `adversarial_soundness.rs`,
`fuzz_invariants.rs`, `fuzz_converter.rs`, `repeatable_results.rs`, `issue_regressions.rs`,
`fixtures/`), lang 12,115, cli 2,141, print 2,919, cad 4,230, sheet 92, fem 219, mcp 151.

### 2.2 Non-crate surfaces

| Path | What | Disposition |
|---|---|---|
| `grammar/sculta_pipe.gbnf` (54 lines) | GBNF constrained-decoding grammar; served by `sculta spec --gbnf` and `SPEC_PIPE_GBNF`. | Copied as a data asset into bSculta (`assets/`); byte-parity expected (BH-LANG-11). |
| `bin/sculta.mjs` (564) | Node CLI over the bundled WASM engine. | Out of scope (G-14). |
| `bin/sculta-mcp.mjs` (890) | Node MCP server over WASM, full native parity. | Out of scope (G-14). |
| `bin/blend-bridge.mjs` (69) | Node→Blender CLI bridge for `.blend` export. | Out of scope (G-13). |
| `lib/` (edge.mjs, index.mjs, index.d.ts, wasm.d.ts, workerd.mjs) | Universal JS/WASM API (Node/Bun/Deno/Workers/edge/browser). | Out of scope (G-14). |
| `python/` (sculta_api, pyproject 0.6.0, tests) | Typed zero-dep Python API. | Out of scope (G-15). |
| `tests/` (105 `*.tear.ts` + `boolean_nudge_policy.mjs`) | Repo-level TypeScript behaviour tests (CLI options/outputs, comments, checkpoints, lint, booleans…). | Not ported; informs the bSculta acceptance suite design (BH ids). |
| `docs/`, `notebooks/`, `research/`, `sandbox/`, `examples/`, `bench/`, `contribute/`, `assets/`, `scripts/`, `packaging/`, `flake.nix`, `mise.toml`, `Dockerfile`, `package.json` | Dev/support/packaging material. | Not ported; bSculta build/run lives in its container definition (task t_033f4ff0). |

## 3. Module map per crate (responsibility + public interfaces + invariants)

### 3.1 sculta-core

See `docs/sculta-core-module-map.md` for the full 59-file map, per-module public interfaces,
certificate/transaction invariants and rewrite risks. Groups: core data & kernel (mesh, math,
analytic, units, fasthash, simd); geometry production (primitives, ops, boolean + boxes fast
path, bvh4, cdt, sdf_blend, remesh, repair, curves, sketch2d, ttf, deform, bevel_pro, bridge,
edge_split, quad_ring, box_grid, boundary, influence, print_facets); scene/transactions/
selectors/caching (scene + preview, selector, op_cache, invariants, features, instancing);
import/export/convert (import, export, export_opts, convert, formats/* ×7, codecs, step_brep);
render & observation (render + camera/projection/blend/checksum/jpeg, spatial, uv, uv_policy,
fs_roots).

### 3.2 sculta-lang (6 files)

| File | Responsibility | Public interface |
|---|---|---|
| `lib.rs` (663) | Facade: dialect selection, transactional eval wrapper, repair annotation on failure, spec constants. | `Dialect` (Pipe/Compact, `parse_name` accepts pipe/sculta-pipe/a/default, compact/dsl/sculta-dsl/b); `LangError` (InvariantViolation{context,part,reason} / Message); `eval_script`, `eval_script_typed`, `eval_script_with_unit(_typed)`; `is_invariant_violation_err`; `SPEC_PIPE`, `SPEC_COMPACT`, `SPEC_PIPE_GBNF`; `op_usage_hint(name)`; `spec_topic(topic)` (patterns, deform, curves, uv/normals, remesh, scene, stdlib/lib/library/hardware/macros/idioms, limits). |
| `pipeline.rs` (9,459) | Sculta-Pipe parser + evaluator: `Val` enum (Num, Num3 inline 3-tuple, Bool, Str, BareAxis, List, Mesh(Arc) — read-only share, Lambda), statement runner (`run_stmts`, `scene.max_statements`), ~168 op-name dispatch arms, comprehension/range/macro machinery, limit enforcement. | `eval_pipe`, `eval_pipe_typed`, `eval_pipe_inner` (pub(crate)). |
| `compact.rs` (609) | Sculta-DSL line-oriented positional evaluator (`new f box 4 2 .4`, `sub f cyl .5 1 @ …`); numeric literals may be ratios/products (`2.0/3`, `0.5*2`); non-finite rejected per line. | `eval_compact`, `eval_compact_inner` (pub(crate)). |
| `pipe_expr.rs` (155) | Expression helpers: Python-semantics floor div/rem, `range()` expansion (whole ints ±1e9, step≠0, count limit), comprehension iterables/unpacking, list join limit, actionable errors for imperative `if`/`for`/`//`-comment misuse. | pub(crate). |
| `bare_expr.rs` (45) | Discarded-mesh-expression errors with fix suggestions; consumed-helper marking (boolean operands always; refined operands when result AABB overlaps source). | pub(crate). |
| `repair.rs` (894) | Error-path repair: synonym table (OpenSCAD/CadQuery/build123d/bpy names → Sculta Rename/Hint), verifies a patched line re-evaluates on a scene copy with `allow_fs_import=false`, appends `; fix: <line>` only when verified; 400 ms budget (`REPAIR_TIME_BUDGET`); runs only after canonical eval failed. | pub(crate) `annotate`, `synonym`. |

Invariants: whole-script single transaction (`with_transaction_observe`); any error rolls the
scene back to pre-eval state; nudges accepted via `accept_boolean_nudges` after eval; notes/
warnings cleared pre-eval; observation built against the pre-snapshot; repair never changes the
grammar and never runs on success.

### 3.3 sculta-cli (4 files)

| File | Responsibility |
|---|---|
| `main.rs` (1,322) | Commands `eval`, `lint`, `render`, `draw`, `inspect`, `convert`, `ledger`, `spec`, `doctor`, `version`, `help`; hand-rolled flag parser (`option_value` refuses `--`/`-alpha` as values); exit codes **0 success / 1 script·I/O·export error / 2 usage / 3 strict invariant violation**; `--json` mode (Observation or LintReport JSON, errors as `{"ok":false,"error":…}` on stdout); `--scene` semantics with implicit-single-export `NOTE:` (stderr + JSON warnings); consumed-helper `NOTE:`; turntable (1..=3600) and `--camera` JSON frame; size clamp warn outside 128..2048; broken-pipe-tolerant `write_stdout_line`; startup `apply_env_import_limits`. |
| `convert_cmd.rs` (430) | `sculta convert`: `--from/--to/--dialect/--from-unit/--to-unit/--from-up/--to-up/--merge/--repair/--ascii/--binary/--extrude/--section/--voxel-res/--pivot/--smooth/--size/--view/--json/--out` over `convert::{load_scene_from_file, export_loaded_to_file}`; ConvertReport output. |
| `ledger.rs` (887) | Agent-session JSONL token ledger: `estimate_text_tokens`, `estimate_image_tokens` (350/image default), error classification, skill-file entries, transcript summaries, `LedgerReport` text/JSON. |
| `camera.rs` (65) | `render(mesh, path, format)` single JSON-camera frame; `render_turntable(...)` N frames into a dir. |

### 3.4 sculta-mcp (1 file, 2,550)

stdio JSON-RPC 2.0 server. Tools: `eval` (strict auto-rollback, auto-lint, `out[]` fused
build+render+export, `inline=false` skips base64 PNG embeds, `scene`/`part`/`view`/`size`),
`inspect` (invariants, `part=` features, `lint=true` craftsmanship + assembly contacts, `topic=`
specs; non-mutating), `tx` (`checkpoint|rollback|undo|reset` on CoW state), `export`
(`paths[]` batching, `scene`, `view`). Resources: 8 (`sculta://spec` + 7 topic URIs, text/plain).
Prompts: 3 (`print-ready-part`, `visual-review`, `assembly-check` — scripted agent workflows).
JSON-RPC errors: -32700 parse, -32600 invalid request, -32601 method not found, -32602 invalid
params. Sandbox: `--root`/`SCULTA_MCP_ROOT` → `fs_roots::check_inside_roots` on every output/
import path; startup verifies cwd inside roots. Logging: `--log`/`SCULTA_MCP_LOG` JSONL session
journal. Statement limit 1,024 (vs 4,096 CLI); MCP frame cap 16 MiB. PNG dimension probe for
inline images; staleness/`sync:` tracking after edits.

### 3.5 sculta-server (1 file, 873)

Zero-dependency multithreaded HTTP/1.1 microservice (~1.3 MB binary target). Endpoints:
`GET /health` → `{status,version,workers}`; `GET /spec[?dialect=&topic=&gbnf=1]`; `POST /v1/eval`
(Sculta-Pipe + optional base64 `assets`, `unit` default m); `POST /v1/process` (direct asset
processor: import → scale/center_z0/decimate → export, optional `unit`). Caps: 16 MB body,
16 KB header line, 15 s read deadline; `catch_unwind` per request; mpsc worker pool.

### 3.6 sculta-wasm (1 file, 1,133) — out of scope (G-14)

C-ABI `#[no_mangle]` surface: `sculta_alloc/free`, `sculta_result_ptr/len/is_err`,
`sculta_spec(dialect, gbnf)`, `sculta_session_new/free` over `BTreeMap<u32, Scene>`, eval with
unit, `sculta_boolean_nudge_policy_version() == 2`. Consumed by `bin/*.mjs` and `lib/`.

### 3.7–3.10 Satellites

- **sculta-print** (12 files): `bvh` (TriBvh/closest-point), `calibration` (bore-fit profiles),
  `dfm` (audit_mesh/audit_scene, DfmReport/CompactDfmReport, PrintStats), `export_3mf`
  (slicer-ready), `gate`, `heatmap`, `orient`, `profiles` (printers/materials), `units`
  (UnitMode/UnitScale bridging), `mcp`, CLI (`--printer/--material/--unit/--scale/--layer-height/
  --nozzle/--json/--heatmap/--placement/--spec/--calibration/--skip-wall-thickness/--detail/
  --include-faces`).
- **sculta-cad** (13 files): `cnc_dfm` (3-axis accessibility, machines/materials), `fits`
  (ISO 286, fastener tables), `joints`, `nurbs`, `params` (slider schemas, diff/eval),
  `sketch_solver`, `spatial` (surface probing), `step_import` (AP203/214/242), `trimmed_solid`,
  `workplane`, `mcp`, CLI (`inspect-step`, `import-step`, `convert`, `cnc-check`, `fit`,
  `hardware`, `params`, `probe`).
- **sculta-sheet**: `SheetMaterial` list, `compute_bend` (K-factor), `unfold`→`FlatPattern`
  (`to_r12_dxf`), `fold`→`FoldedSheet` (`to_step_bytes`); CLI `bend|materials|unfold|fold|mcp`.
- **sculta-fem**: `FemMaterial` list, `solve_static_fem` (grid cells default 32, min 2,
  displacement ratio 0.01), `BoundaryPlane` parse; CLI `materials|check|mcp`.

## 4. Data flow (all surfaces)

1. **Entry**: CLI (`sculta eval/lint/render/draw`), MCP (`eval` tool), server (`/v1/eval`,
   `/v1/process`), wasm (`sculta_eval`), satellites (mesh files in).
2. **Language**: sculta-lang parses + evaluates inside `scene.with_transaction_observe`;
   selection via semantic `FaceSelector`/`EdgeSelector` (never raw indices); scalars/macros/
   comprehensions resolve to `Val`s; `Mesh(Arc<PolyMesh>)` shares meshes read-only into booleans.
3. **Production**: primitives emit watertight tagged Z-up meshes; ops transform functionally
   (new mesh per op, lineage/op-id stamped); booleans go through `boolean_op_certified`
   (BVH-localised arrangement, welding, T-junction elimination, perturbation retry with visible
   `ToolNudge`/`boolean_approximate`); `sdf_blend` for smooth variants; `boxes.rs` fast path.
4. **Admission**: `scene.set_part*` validates before insert (MeshInvariants + strict-solid
   checks + overlap/self-intersection under budget); stamps certificates; caches checks and
   op-cache results; failure → `InvariantViolation` → transaction abort → full rollback.
5. **Observation**: compact ~100-token text (per-part `summary_line`s, `+`/`-`/`unchanged(N)`
   diffs vs pre-snapshot, warnings, sections, chord features) + JSON form.
6. **Output**: export/convert dispatch by extension (per-format unit/axis policy, §BH-IO-03);
   STEP lifts analytic surfaces (step_brep); render → PNG/blueprint SVG·PDF; `.blend`/`.fbx`
   shell out to Blender (out of scope, G-13).
7. **Inspection**: spatial clearance/section/contact + features fact sheets feed observation,
   lint and MCP `inspect`.

## 5. Invariants the port must preserve

Full detail in `docs/sculta-core-module-map.md` §3/§7; the load-bearing ones:

1. **Certificates**: `si_cert`/`manifold_cert` are u128 fingerprints auto-voided by *any*
   geometry edit (`geometry_fingerprint`, platform-independent 8-lane hasher); stamping without
   voiding silently unsoundly skips proofs. (BH-GEOM-03)
2. **Strict validation + auto-rollback**: validate-before-insert; winding auto-flip when
   `B==0 ∧ signed_volume<0`; rejects non-watertight, NM>0, NMV>0, NaN>0, negligible volume
   (dimensionless compactness), inverted outer shell, overlapping components, self-intersections;
   **budget exhaustion is `Unverified` = hard error, never a silent pass**. (BH-GEOM-04, BH-TX-02)
3. **Nudge visibility**: approximate booleans stay visible (`boolean_approximate`, warnings);
   `require_unperturbed_session` gates subsequent ops. (BH-GEOM-02, BH-TX-03)
4. **Transaction discipline**: 64-entry undo/checkpoint caps with FIFO eviction by `saved_seq`;
   one eval = one undo frame; snapshots are shallow Arc-shared copies. (BH-TX-01)
5. **op_cache**: content-derived keys + op-id rank translation; wrong keys ⇒ wrong results.
6. **Determinism**: sort-based welding, zero-HashMap hot paths, platform-independent hashing;
   byte-level outputs (GLB/STEP/observation text) depend on it. (blood's insertion-ordered `Map`
   is favourable — see §9.)
7. **Per-format unit/axis policy**: internal Z-up; glb/gltf → metres + Y-up; 3mf/step declare
   unit; obj/stl/ply/off unitless. (BH-IO-03)
8. **Agent-facing string formats**: observation text, `summary_line`, lint critique, feature
   summaries are consumed by agents; cosmetic drift is a behaviour change. (BH-DIAG)
9. **Exit codes and limits**: 0/1/2/3 contract; the limits table (BH-LANG-07) with actionable
   error text is part of the observable contract.
10. **Repair guarantees**: `; fix:` only when verified on a copy with fs imports disabled,
    400 ms budget, never on success. (BH-LANG-10)

## 6. Behaviour inventory (BH-xx — acceptance-traceable)

IDs are stable; the QA suite (t_11ce9bbc) enumerates machine-checkable checks from these.

### CLI surface

| ID | Behaviour |
|---|---|
| BH-CLI-01 | `sculta version` / `--version` / `-V` prints `sculta <version>`, exit 0. |
| BH-CLI-02 | `--help`/`-h`/`help [sub]` prints usage incl. exit-code legend; unknown subcommand → `ERR: unknown subcommand '<x>'. …` on stderr, exit 2. |
| BH-CLI-03 | `spec` prints SPEC_PIPE; `-d compact` → SPEC_COMPACT; `--topic T`/`-t T`/positional topic → topic text; `--gbnf` → grammar; unknown topic/flag/dialect → exit 2. |
| BH-CLI-04 | `eval` reads script from file arg, `-`, or stdin; prints `Observation.text`; `--json` prints Observation JSON (with `lint` key when `--critique`). |
| BH-CLI-05 | Exit codes: 0 success; 1 script/IO/export error (`ERR: …` stderr, or `{"ok":false,"error":…}` stdout under `--json`); 2 usage; 3 strict-mode invariant violation. |
| BH-CLI-06 | `--out/-o` accepts comma-separated lists; mesh/render/draw dispatch by extension; with >1 mesh path all formats pre-validated before any file is written. |
| BH-CLI-07 | Without `--scene`, multi-part scripts export/render only the last-modified part and emit `NOTE: scene has N objects, but exported/rendered only the last part ('<last>') …` on stderr (also pushed to JSON `warnings`). |
| BH-CLI-08 | `--scene` with consumed helper parts emits `NOTE: --scene includes N consumed helper part(s) [ … ]; prefix helpers with '_' …`. |
| BH-CLI-09 | `--strict` (default) rejects non-manifold results and nudged booleans (exit 3 path); `--no-strict` accepts them. |
| BH-CLI-10 | `lint` = eval + critique: `LintReport.full_text()` on stdout; JSON includes report + `warnings` + `boolean_approximate`. |
| BH-CLI-11 | `--critique` runs lint with `--profile general|mechanical|print|visual`, `--contact-tolerance LEN`, `--raw-box`, `--report-disjoint`; clean builds print no `lint[...]` lines. |
| BH-CLI-12 | `render` requires `--out/--render` image or `--turntable N` (1..=3600); `--view quad|front|back|right|left|top|iso` (default quad); `--mode shaded|section|wire|scale`; `--aa` 2×; `--size PX` default 512, WARN outside 128..2048; `--camera FILE` JSON frame (conflicts with view presets → exit 2). |
| BH-CLI-13 | `draw` requires `.svg|.pdf|.dxf` output; `--callouts` opt-in bore/bolt-circle callouts; `--fit SPEC` (e.g. `H7`, `20=H7`, repeatable, implies callouts). |
| BH-CLI-14 | `--unit/-u m|cm|mm|um|in|ft` sets scene unit (script `units()` overrides); `--chord-tol` must be positive finite; `--pivot origin|center|base`; `--smooth DEG` clamped ≤180. |
| BH-CLI-15 | `--no-fs` disables filesystem imports; `--allow-import-dir/--fs-root DIR` sandbox; `--max-faces`/`--max-import-bytes` override import limits. |
| BH-CLI-16 | `inspect <file>` (16 extensions) prints `OK [<ms>ms]` + invariants `summary_line` per part + `MeshFeatures::summary`; `--json` adds `invariants`/`features`/`parts`; `--unit` rescales from the file's unit; `--yup/--no-yup`. |
| BH-CLI-17 | `convert` runs the universal converter with its full flag set and prints ConvertReport (formats, units, up-axis, per-part verts/faces/tris, watertight, NM/B). |
| BH-CLI-18 | `ledger` analyses agent JSONL: token buckets (schema/skill/transcript/vision/other), error classification, `--json`. |
| BH-CLI-19 | `doctor [--json]` probes node/npm versions, wasm presence/size, `SCULTA_MCP_ROOT` status; exit 1 when a check fails. |
| BH-CLI-20 | Broken-pipe tolerance: stdout closed early (e.g. `| head`) exits quietly, no `ERR:` line. |
| BH-CLI-21 | Env import limits applied at startup (`SCULTA_MAX_IMPORT_BYTES`, `SCULTA_MAX_FACES`). |

### Language surface

| ID | Behaviour |
|---|---|
| BH-LANG-01 | Sculta-Pipe: `name = expr | op(...)` statements, multi-line `|` continuation, `#` comments, `//` floor division; expressions, comprehensions, conditionals, macros as first-class values. |
| BH-LANG-02 | Primitives with `at=`/`z0=`/`rot=`: box, cyl(segs,axis), cone, sphere(segs,rings), icosphere(subdiv), ellipsoid, capsule, torus(segs,rings), pipe, revolve, extrude2d(holes,plane), loft(t), sheet(t,closed), gear(z,module,h,bore), arc_tube, tube, thread, text3d. |
| BH-LANG-03 | Core ops: add/cut/intersect (with `at=[…]` batching, tools×placements ≤512), mirror, array(≤256)/radial(≤256, overlap ≤64), shell, subsurf(levels≤4, crease, seam), bevel(selector words vertical|top_rim|bottom_rim|outer_rim|sharp|seam|between(a,b)|all, w, segs 1..8 clamp+warn), extrude/inset(top|bottom|sides|all), move/rot/scale/align(min|center|max)/on/align_z0, mat(name,color,metallic,roughness,alpha,emissive,transmission,double_sided), color, smooth(angle,weighted)/flat, group(path[,parts]), inst(proto,at,rot,scale,group,name), units, clearance, section, features. |
| BH-LANG-04 | Topic ops: solidify, deform(bend|twist|taper|shear|curve|lattice|noise), map_surface(project|wrap|radial), smooth_add/cut/intersect (sadd/scut/sintersect), bezier, nurbs/bspline, sweep(scale_end,scales,cap,twist,up), rect2d/circle2d/ellipse2d/slot2d/regpoly2d, fillet2d(scalar|per-corner)/chamfer2d/offset2d(miter|round), union2d/cut2d/intersect2d, unwrap(angle,margin), tangents(mikk|radial), vcolor(ramp,ao,…), decimate(ratio,faces), remesh(voxel_size), repair(weld_tol,fill_holes,fix_winding), bisect(normal,offset,clear_inner), load/load_scene/load_solid(yup,union), intent(seated|reveal|display|sheet), noise(x,y,z,seed), scatter(part,count,seed,faces), decal_anchor, pivot(origin|base|center|(x,y,z)), assert(grounded|connected|clearance|swing_clear|slide_clear|section_loops|section_area|volume|size_x/y/z), swing_clear, slide_clear, grounded, connected, del("name"), def name(params)=expr macros. |
| BH-LANG-05 | Expression semantics: arithmetic `+ - * / // %`, comparisons, `and/or/not`, `sqrt sin cos tan asin acos atan atan2 abs pi`, `rand(i,seed)`, str+num join (`"+"`), list concat `+`, mesh-list union, `[..]+[..]`, comprehensions `[e for i in range(n) for j in xs if c]` with tuple unpack, `a if c else b`, inline lambdas for `uv(fn=…)`/`vcolor(fn=…)`, Python-semantics floored div/rem (`1.0 // 0.1 == 9`). |
| BH-LANG-06 | Scalar variables persist across statements and eval calls; `_`-prefixed names stay local (not scene parts, not exported); `del("name")` removes parts/instances. |
| BH-LANG-07 | Limits with actionable errors: 4,096 stmts/eval (1,024 in server); 200,000 faces/part (subsurf capped at 4); 512 items per list/range/at/boolean-batch; 8,192 comprehension steps/eval; array/radial 256 (64 overlapping); macro depth 16, 2,048 calls/eval; parser 128 levels; 16 MiB string joins; segment ranges (bevel 1..8, revolve/pipe 3..128, loft 8..128, torus 3..96, rings 3..48, sphere rings 3..48); imports 32 MB / 200k faces / 4,096 instances / 16,384 node visits. |
| BH-LANG-08 | Error texts: unknown keyword argument + "did you mean '<x>'"; missing option value; non-finite numbers rejected; range bounds/step messages; "no imperative 'if' block" and "no 'for' statement" with comprehension fix; "'//' is floor division, not a comment"; discarded bare-mesh expression with `prefix the statement with '<part> = '` fix. |
| BH-LANG-09 | Sculta-DSL (compact): one statement per line — `new ID prim`, `add/sub/int ID (ID|prim) [@ placements]`, `bev/shl/ext/ins/subdiv/mov/rot/scl/z0/mir`, `del/ckpt/rb/undo/units`; EBNF exactly as SPEC_COMPACT; numeric literals accept ratios/products; per-line non-finite rejection. |
| BH-LANG-10 | Repair: failed Pipe eval appends `; fix: <corrected line>` only when the patched script re-evaluates past the failing line on a scene copy with fs imports disabled; synonym table maps OpenSCAD/CadQuery/build123d/bpy names (cube→box, ball→sphere, donut→torus, …); 400 ms budget; success paths unaffected. |
| BH-LANG-11 | Spec surfaces are stable assets: SPEC_PIPE (~485 tokens), SPEC_COMPACT, 8 topics (+aliases), `op_usage_hint` strings appended inline to topic-op errors (`(usage: …)`), GBNF grammar byte-identical to `grammar/sculta_pipe.gbnf`. |
| BH-LANG-12 | Transactional eval: one transaction per script; error → full rollback (scene byte-identical to pre-eval); notes/warnings cleared; observation diffed against pre-snapshot; `boolean_approximate` surfaced. |
| BH-LANG-13 | `units("mm")` sets scene unit inside the transaction; failed scripts restore the previous unit; default metres omit `unit=` in observation text; non-default shows `unit=<sym>`; unit reaches 3MF (`unit="millimeter"`) and STEP (`.MILLI.`) exports. |

### Geometry & invariants

| ID | Behaviour |
|---|---|
| BH-GEOM-01 | All primitives are watertight, Z-up, right-handed, outward-wound, semantically tagged, with optional analytic-surface refs; chord-tolerance segment sizing. |
| BH-GEOM-02 | Booleans (union/difference/intersect, batch, UV/corner-map, certified) are deterministic; perturbation retries ("tool nudges") are visible via `boolean_approximate` + warnings, never silent. |
| BH-GEOM-03 | Certificates (`si_cert`, `manifold_cert`, u128) void on any vertex/face edit; stamped by certified booleans and validated scene parts; later passes skip re-proofs only when valid. |
| BH-GEOM-04 | Strict admission: watertight ∧ consistent winding ∧ NM=0 ∧ NMV=0 ∧ NaN=0 ∧ non-negligible volume ∧ no inverted outer shell ∧ no overlapping components ∧ no self-intersections (budget exhaustion = violation); winding auto-flip when B=0 ∧ vol<0. |
| BH-GEOM-05 | `summary_line` format: `- <name>: V=… F=… WT=ok NM=… B=… g=… vol=… bbox=[min]..[max] size=[dims]` + `tags:` histogram; WT=BAD lines add `NMV=`, `CW=BAD`, `NaN=`. |
| BH-GEOM-06 | Observation: `ok`, `elapsed_ms`, per-part invariants, `+`/`-` diff lines, `unchanged(N)` collapse on >2-part edits, warnings, sections, chord-feature reports, `boolean_approximate`, `text`; JSON-serialisable. |

### Transactions

| ID | Behaviour |
|---|---|
| BH-TX-01 | `checkpoint(name)`/`rollback(name)`/`rollback_latest()`/`undo()`/`reset`; 64-entry caps with FIFO eviction by `saved_seq`; revision counter discipline; one eval = one undo frame even after scripted rollbacks. |
| BH-TX-02 | `InvariantViolation` auto-rolls back the whole transaction; strict CLI/MCP exit code 3; error text names part + reason + `(auto-rolled back)`. |
| BH-TX-03 | Nudged-boolean sessions gate further ops (`require_unperturbed_session`); `accept_boolean_nudges` clears the gate explicitly. |

### Import / export / convert

| ID | Behaviour |
|---|---|
| BH-IO-01 | Importers (zero-dep): OBJ, STL, GLB/GLTF (parts + groups + union), plus script `load` with limits (32 MB, 200k faces, 4,096 instances, 16,384 node visits); env/flag overrides. |
| BH-IO-02 | Export extensions: glb, gltf, obj, stl (binary), 3mf, ply, off, usda, usdz, dae, amf, x3d, wrl, vox, dxf, step/stp, pdf (blueprint); scene-level variants for glb/gltf/obj/3mf/step/usda/usdz/dae/amf/wrl; `validate_export_path` rejects unsupported extensions before writing. |
| BH-IO-03 | Unit/axis policy: internal Z-up; glb/gltf scale to metres + Y-up; 3mf/step declare the scene unit; obj/stl/ply/off unitless; 3MF refines curved-face facets (print_facets). |
| BH-IO-04 | STEP AP214 (ISO 10303-21) analytic B-Rep: faces validated against analytic-surface witnesses, clustered into B-Rep regions, multi-solid scene export. |
| BH-IO-05 | `convert`: 21-variant Format enum, ConvertReport (formats, units, up-axis, parts, verts/faces/tris, watertight, NM/B), `--merge/--repair/--ascii/--binary/--extrude/--section/--voxel-res` paths. |
| BH-IO-06 | Codecs: base64, CRC-32, raw DEFLATE/zlib inflate, minimal ZIP reader (zip-bomb caps) + aligned stored-ZIP writer (3MF/AMF/usdz/vox containers). |

### Render & blueprint

| ID | Behaviour |
|---|---|
| BH-REN-01 | Studio previews: 2×2 contact sheet (Front/Right/Top/Iso) or single view; Z-buffered Cook-Torrance GGX PBR, softbox environment, ACES tonemapping, contact shadows, feature-edge overlays; pure-Rust PNG encoder. |
| BH-REN-02 | `RenderMode` shaded/section/wire/scale; 2× AA; transparent RGBA or opaque RGB; size default 512 (clamped 128..2048 with WARN); unit label overlay; scene-vs-single-part mesh views. |
| BH-REN-03 | JPEG output is an optional feature (vendored C encoder) — **out of scope for this test** (G-12); PNG is the parity format. |
| BH-REN-04 | Blueprint: 3-view orthographic SVG with optional bore/ISO-fit callouts (`--callouts`, `--fit`), PDF variant, DXF section writer. |
| BH-REN-05 | `--camera FILE` renders one JSON camera frame (eye/target/up/width/height, ortho_height or fov_y_degrees); `--turntable N` renders N frames into a directory. |

### MCP surface

| ID | Behaviour |
|---|---|
| BH-MCP-01 | stdio JSON-RPC 2.0: `initialize`, `tools/list`, `tools/call`, `resources/list`, `resources/read`, `prompts/list`, `prompts/get`; error codes -32700/-32600/-32601/-32602. |
| BH-MCP-02 | `eval` tool: strict auto-rollback, zero-token-when-clean auto-lint, `out[]` fused build+render+export in one turn, `inline=false` skips base64 image embeds, `scene`/`part`/`view`/`size`. |
| BH-MCP-03 | `inspect` tool: non-mutating invariants, `part=` feature drill-in (bbox/symmetry/wall thickness), `lint=true` craftsmanship + pairwise contact graph, `topic=` progressive specs. |
| BH-MCP-04 | `tx` tool: `checkpoint|rollback|undo|reset` on O(1) CoW state; `reset` also clears scalar variables. |
| BH-MCP-05 | `export` tool: `paths[]` batching, `scene=true`, `view`; staleness/`sync:` tracking after edits; output paths checked against roots; 16 MiB frame cap; 1,024-statement limit. |
| BH-MCP-06 | Sandbox + journaling: `--root`/`SCULTA_MCP_ROOT` canonical-path checks on every import/export path, cwd-inside-roots startup check, `--log`/`SCULTA_MCP_LOG` JSONL session journal; 8 resources + 3 prompts served verbatim. |

### Server surface

| ID | Behaviour |
|---|---|
| BH-SRV-01 | HTTP/1.1: `GET /health` → `{status:"ok",version,workers}`; `GET /spec[?dialect=&topic=&gbnf=1]`; `POST /v1/eval` (script + optional base64 assets + unit); `POST /v1/process` (import → scale/center_z0/decimate → export). |
| BH-SRV-02 | Caps and isolation: 16 MB body, 16 KB header line, 15 s read deadline, per-request panic isolation, thread pool. |

### WASM / JS / Python (accounted; out of scope — G-14/G-15)

| ID | Behaviour |
|---|---|
| BH-WASM-01 | C-ABI: alloc/free, result ptr/len/is_err, spec, session new/free, eval-with-unit, nudge-policy version 2. |
| BH-JS-01 | `bin/sculta.mjs` CLI and `bin/sculta-mcp.mjs` server over the WASM engine with full native parity; `bin/blend-bridge.mjs` for `.blend`. |
| BH-PY-01 | `python/sculta_api` typed zero-dep wrapper (>=3.10). |

### Satellites (accounted; sheet/fem in phase 1, print/cad deferred — §12)

| ID | Behaviour |
|---|---|
| BH-SAT-01 | sculta-print CLI: DFM audit (wall thickness, overhangs, min features), printer/material profiles, bore-fit calibration, orientation search, diagnostic heatmap, gate, unit bridging, slicer-ready 3MF/STEP export, `--json`, opt-in MCP. |
| BH-SAT-02 | sculta-cad CLI: `inspect-step`, `import-step`, `convert`, `cnc-check` (3-axis accessibility), `fit` (ISO 286), `hardware` (metric fasteners), `params` (slider schemas), `probe` (surface); opt-in MCP. |
| BH-SAT-03 | sculta-sheet CLI: `bend`, `materials`, `unfold` (flat pattern + R12 DXF), `fold` (STEP); opt-in MCP. |
| BH-SAT-04 | sculta-fem CLI: `materials`, `check` (static solve on mesh); opt-in MCP. |

### Diagnostics

| ID | Behaviour |
|---|---|
| BH-DIAG-01 | Lint: `LintProfile` general/mechanical/print/visual, `LintFinding`/`LintReport` with `critique_text`/`full_text`, intent-aware (seated/reveal/display/sheet → Info, `clean: true`), contact graph with NEAR_GAP window (profile-dependent default, `--contact-tolerance` override), `--report-disjoint` distances, `--raw-box`. |
| BH-DIAG-02 | Features: `extract_features` → bbox/size/center, symmetry, wall thickness (min/p01), planar regions, cylindrical bores/bosses with axes; ~60–180-token `summary`; cached per part. |
| BH-DIAG-03 | Spatial: exact clearance (min distance/intersection/contacts), `section_z` (area/perimeter/loops/bounds), align/place_on, swing/slide clearance, assembly connectivity; agent-readable `summary()` strings. |
| BH-DIAG-04 | Warnings channel: `push_warning`/`take_warnings`, notes, chord-cap records, subsurf seam warnings, loft clamp warnings — surfaced as `WARN:` lines / JSON `warnings`. |

## 7. External dependencies & environment surface

Rust runtime deps: `serde` (+derive), `serde_json`, `thiserror` v2, `smallvec`; build dep `cc`
(optional `jpeg` feature → vendored `vendor/fastlibjpeg` C). Nothing else — every codec, font
parser, renderer and geometry routine is hand-rolled (see core module map §5).

Environment: `SCULTA_MAX_IMPORT_BYTES`, `SCULTA_MAX_FACES` (import limits), `SCULTA_MCP_ROOT`
(+ `--root`) sandbox, `BLENDER_BIN` (Blender bridge path). Parallelism: raw `std::thread`
(scoped) in uv/boolean/render/scene; `available_parallelism` for part processing. SIMD:
hand-rolled `F32x4`/`Mask32x4` (NEON/wasm simd128/SSE2/scalar) in bvh4 + render.

## 8. Test surface (regression net to mirror)

- `crates/sculta-core/tests/` — 36 files: `adversarial_soundness.rs`, `fuzz_invariants.rs`,
  `fuzz_converter.rs`, `fuzz_features.rs`, `box_boolean_fuzz.rs`, `repeatable_results.rs`,
  `issue_regressions.rs`, `regression_fixes.rs`, `kernel_tests.rs`, `step_analytic_brep.rs`,
  `units_export.rs`, `universal_converter.rs`, `lint_codes_doc.rs`, `mcp_ergonomics.rs`,
  nudge-policy/seam/decimate/clearance/feature tests, `fixtures/`.
- `crates/sculta-lang/tests` (12.1k LOC), `sculta-cli` (2.1k), `sculta-print` (2.9k),
  `sculta-cad` (4.2k), plus root `tests/*.tear.ts` (105 files) covering CLI options/outputs,
  comments, checkpoints, lint codes, boolean approximate/nudge policy, blend errors, batch
  guidance/outputs, accepted names, bare axes, bisect boundaries, cavity lint, bevel triangles.
- The bSculta acceptance suite (t_11ce9bbc) derives checks from §6 BH ids; parity fixtures come
  from real Sculta runs (recorded expected outputs) wherever output is textual or byte-stable.

## 9. Blood assessment (re-verified at `c816a99`)

Toolchain (`blood new/check/lint/test/run/build/bench/profile/map`, pinned compiler versions,
prebuilt std-store, `blood rewrite --to`), type system (ownership without lifetimes/`mut`
keywords, minimal traits, exhaustive enum `match`, `Result/Option/?` + `fails` effect rows,
runtime `requires/ensures`), concurrency (`std.tasks` PoolTasks/fork/scope/`par_map`/
`par_for_chunks_mut` disjoint mut slices, atomics/Mutex/Shared/Channel, deterministic VM engine
with virtual time), stdlib (680 `std/` files: f32/f64 math with ulp bounds, `pkg/math`
Vec/Mat/Quat/Transform/Aabb/Ray allocation-free, `Rational`/`BigInt`/`u128..u512`, ordered
`Map`/`Set`/BTree, `Bytes`/`Reader`, JSON, PNG/JPEG/GIF/BMP image, deflate/gzip/zstd + zip/tar
packages, hash/crypto, time, property-based testing + model checking (`pkg/verify`) +
`@budget(max_heap_allocs: 0)`), FFI (`extern service`, `@export`, `allow_ffi` trust model,
`abi.C.c_decl`, wasm cdylib), maturity (pre-alpha v0.0.26/27-migration, admitted ownership-checker
gaps, unaudited crypto, Windows experimental). Full evidence table: previous assessment carried
into §10 mapping decisions; every gap below re-checked against `c816a99` docs.

**Favourable findings for this port** (verified at `c816a99`):
- `pkg/mcp` + `pkg/mcp/stdio`: pure-Blood, zero-unsafe MCP server core (sans-I/O, typed events,
  protocol versions 2025-06-18/2025-11-25/2026-07-28) — sculta-mcp ports onto a real library,
  not a hand-rolled JSON-RPC loop.
- `pkg/http` (server+client, chunked), `pkg/regex` (pure, no caps), `pkg/jsonrpc` — server and
  MCP surfaces are covered by first-party packages.
- `std/sys`: `EnvMap` (env), process spawn/exec, SIGPIPE-guarded stdio writes (`Host`) — the
  CLI's broken-pipe behaviour (BH-CLI-20) is expressible natively.
- `u128`/`u256`/`u512` exist — certificate fingerprints (BH-GEOM-03) port directly.
- Insertion-ordered `Map`/`Set` — determinism (invariant 5) is stronger than Sculta's fasthash
  ordering, provided iteration order is respected in golden outputs.
- `par_for_chunks_mut` (disjoint mut slices) maps onto parallel boolean/invariant sweeps that
  Sculta does with `thread::scope`; deterministic VM task engine supports reproducible tests.
- `pkg/rational` (BigInt spill) + `std/bigint` available if exact geometric predicates are ever
  needed (Sculta itself is f64-only, so not required for parity).

**Verdict** (carried from the assessment, unchanged after re-verification): a full Rust CAD
kernel port is *conditionally feasible as a test vehicle* — the substrate exists, but missing
abstractions (no operator overloading, no dyn/associated types, second-class closures, no tail
calls) force a rewrite *style*, and the platform is pre-alpha with an admitted ownership-checker
gap. The port plan (docs/port-plan.md) is sequenced so the highest-risk expressibility gaps are
hit early (WP-01…03), and the gap register (docs/gap-register.md) gives every gap a named
disposition. This test's purpose is to exercise blood against a real workload; the rulings below
are accepted risks, not blockers.

## 10. Module mapping — sculta → blood target layout

Target repo layout (bSculta); every sculta module has exactly one home. Blood files under
`src/`, tests under `tests/`, data assets under `assets/`.

```
bSculta/
  workspace.blood          # project manifest; pins the blood compiler (WP-00)
  package.blood            # package metadata, caps/ffi declarations (none expected)
  Makefile                 # `make test` / `make run` entrypoints inside the container
  assets/
    sculta_pipe.gbnf       # byte-copy of grammar/sculta_pipe.gbnf (BH-LANG-11)
  src/
    main.blood             # bSculta CLI entry → cli/main (WP-09)
    core/
      mesh.blood           # mesh.rs            PolyMesh/Face/tags/certs/adjacency/winding
      math.blood           # math.rs            Vec3/Aabb over pkg/math DVec3/DAabb (G-01 helpers)
      units.blood          # units.rs           Unit enum, parse, meters_per_unit, 3MF names
      analytic.blood       # analytic.rs        AnalyticSurface/SurfaceRef/solvers (enum, G-02)
      simd.blood           # simd.rs            F32x4/Mask32x4 over std.simd.f32x4 (G-08)
      # fasthash.rs        → dropped: std.Map (insertion-ordered) is sufficient + deterministic
    geom/
      primitives.blood     # primitives.rs      all generators (Z-up, tagged, chord-tol)
      ops.blood            # ops.rs             extrude/inset/bevel/subsurf/shell/mirror/array/…
      boolean.blood        # boolean.rs         CSG engine (loops, not recursion — G-04)
      boolean_boxes.blood  # boolean/boxes.rs   27-cell box fast path
      bvh4.blood           # bvh4.rs            SoA f32 BVH, index-based (G-04/G-06), SIMD (G-08)
      cdt.blood            # cdt.rs             constrained Delaunay for boolean splitting
      sdf_blend.blood      # sdf_blend.rs       smooth booleans
      remesh.blood         # remesh.rs          Surface Nets voxel remesh + bisect
      repair.blood         # repair.rs          topology-preserving healing
      curves.blood         # curves.rs          Bezier/B-Spline/NURBS/Catmull-Rom/PCHIP/sweeps
      sketch2d.blood       # sketch2d.rs        2D primitives/booleans/extrusion
      ttf.blood            # ttf.rs             TrueType parser + 3D text
      deform.blood         # deform.rs          solidify/bend/twist/taper/shear/curve/lattice/noise
      bevel_pro.blood      # bevel_pro.rs       measured/profiled bevels, vertex caps, UV charts
      topology.blood       # bridge+edge_split+quad_ring+box_grid+boundary+influence (6 small files)
      print_facets.blood   # print_facets.rs    3MF curved-facet refinement
    scene/
      scene.blood          # scene.rs + scene/preview.rs  Scene, transactions, history, observation
      selector.blood       # selector.rs        FaceSelector/EdgeSelector (enum predicates, G-02)
      op_cache.blood       # op_cache.rs        content-keyed memoisation
      invariants.blood     # invariants.rs      MeshInvariants, validity, summary_line, lint layer
      features.blood       # features.rs        fact extraction + summary
      instancing.blood     # instancing.rs      dedup, TRS recovery, pack strategy
      spatial.blood        # spatial.rs         clearance/section/contact queries (WP-07)
      uv.blood             # uv.rs + uv_policy.rs  LSCM unwrap + atlas pack + bandit (WP-07)
      # lib.rs (core facade) → re-export surface folded into the package root
    io/
      import.blood         # import.rs          OBJ/STL/GLB/GLTF + limits
      export.blood         # export.rs          all writers + scene writers + path validation
      export_opts.blood    # export_opts.rs     ExportSettings/GlbOptions
      convert.blood        # convert.rs         Format/ConvertOptions/ConvertReport
      codecs.blood         # codecs.rs          base64/CRC32/deflate/inflate/zip (+caps)
      step_brep.blood      # step_brep.rs       analytic STEP AP214 emission
      formats/             # formats/ ×7        3mf/ply/off/obj-splitter/glb2gltf/cad2d/fbx/usd/vox/wrl/xml
    render/
      render.blood         # render.rs          software PBR renderer + PNG encoder
      render_camera.blood  # render/camera.rs + projection.rs + blend.rs + checksum.rs
      blueprint.blood      # SVG + PDF blueprint writers, callouts, ISO fits
      # render/jpeg.rs     → OUT OF SCOPE (G-12): PNG-only parity
    lang/
      pipeline.blood       # pipeline.rs        Val, parser, dispatch, limits (loop-based, G-03/G-04)
      compact.blood        # compact.rs         Sculta-DSL evaluator
      expr.blood           # pipe_expr.rs + bare_expr.rs
      repair.blood         # repair.rs          synonym table + verified `; fix:` annotation
      spec.blood           # SPEC_PIPE/SPEC_COMPACT/topics/usage hints (assets: gbnf)
    cli/
      main.blood           # cli/main.rs        commands, flags, exit codes, JSON mode, NOTEs
      convert_cmd.blood    # cli/convert_cmd.rs
      ledger.blood         # cli/ledger.rs      token ledger
      doctor.blood         # cli doctor probe   (node/npm/wasm/root checks)
      camera.blood         # cli/camera.rs      frame + turntable helpers
      inspect_cmd.blood    # cli inspect        multi-format import + invariants + features
    mcp/
      server.blood         # mcp/main.rs        over pkg/mcp + pkg/mcp/stdio (favourable)
      tools.blood          # eval/inspect/tx/export handlers
      guidance.blood       # 8 resources + 3 prompts served verbatim
    server/
      http.blood           # server/main.rs     over pkg/http (or std.sys), caps + panic isolation
    sat/
      sheet.blood          # sculta-sheet       bend/unfold/fold + CLI
      fem.blood            # sculta-fem         solve_static_fem + CLI
      # print/ cad/        → DEFERRED phase 2 (§12 ruling); mapping recorded there
  tests/                   # QA acceptance suite + parity fixtures (t_11ce9bbc)
```

Crate-level mapping summary: sculta-core → `src/core`, `src/geom`, `src/scene`, `src/io`,
`src/render`; sculta-lang → `src/lang`; sculta-cli → `src/cli` (+ `src/main.blood`);
sculta-mcp → `src/mcp`; sculta-server → `src/server`; sculta-sheet/fem → `src/sat`;
sculta-wasm, bin/, lib/, python/ → not ported (G-07/G-13/G-14/G-15 rulings); sculta-print/cad →
phase 2 (§12). Non-crate: grammar → `assets/`; root tests → inform `tests/` design; docs/packaging/
nix/docker → replaced by the bSculta container (t_033f4ff0).

## 11. Risks for the rewrite

Core risks (carried from the core module map §7, all still apply): certificate voiding
semantics; nudge state machine visibility; budget-exhaustion = error; unit-cube normalisation +
tolerances; transaction/undo caps and revision discipline; op-cache key derivation; determinism
of byte-level outputs; per-format unit/axis policy; strict vs non-strict modes; hand-rolled
codec surface; agent-facing string formats.

Blood-specific risks (from §9 + gap register): operator-overloading churn is pervasive and
error-prone in numeric kernels (G-01); closure restructure changes algorithm shape (G-03);
recursion-heavy code (BVH, subdivision, expression eval) must become loop/arena (G-04);
ownership-checker gaps mean memory-safety bugs may compile (G-05) — mitigate with `--asan/--tsan`,
property tests and the parity suite; compiler churn mid-port (G-11) — pin and snapshot.

## 12. Scope rulings (named, reversible)

1. **Phase 1 (this test)**: core, lang, cli, mcp, server, sheet, fem + PNG render + blueprint +
   all io formats except the Blender bridge. Rationale: this is the engine-and-language parity
   surface the A|B test measures.
2. **sculta-print + sculta-cad deferred to phase 2** (~27k LOC of additive domain libraries:
   DFM/CNC/fits/NURBS/STEP-import). They do not exercise new language expressibility beyond
   phase 1; deferring keeps the test vehicle tractable. Revisit trigger: A|B test requires DFM/
   CAD parity, or phase 1 completes green.
3. **JPEG output out of scope** (G-12): optional feature in sculta, vendored C encoder; PNG is
   the parity format.
4. **Blender bridge out of scope** (G-13): external-tool dependency; container has no Blender;
   sculta itself degrades gracefully. Pure-algorithm FBX *import* stays in scope.
5. **WASM/JS/Python bindings out of scope** (G-07/G-14/G-15): binding surfaces over the engine;
   blood wasm is single-threaded and JS/Python ecosystem parity is orthogonal to the language
   test. The engine's C-ABI is expressible via `@export` if a later task wants it.
6. **Byte-parity policy**: textual outputs (observation, summary lines, spec, errors, reports)
   and deterministic binaries (GLB/STEP/3MF given identical inputs) are parity targets; where a
   blood-side difference is ruled (e.g. Map ordering inside a codec), the difference is recorded
   in the gap register and the parity harness compares documented-diff, not bytes.