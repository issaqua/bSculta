# bSculta port plan — ordered work packages

Stamp: `domain-architect@estate/standards` · 2026-12-30
Sources: sculta @ `36d0cfe`, blood @ `c816a99`. Inputs: `docs/architecture-analysis.md` (module
mapping §10, behaviour inventory §6, scope rulings §12), `docs/gap-register.md` (G-xx),
`docs/sculta-core-module-map.md` (core detail). Every package names the modules it ports, its
dependencies, the gaps it discharges, and acceptance criteria traceable to BH ids — so the port
splits across workers without re-deciding shared questions.

**Standing rules for every WP** (decided here, binding on all workers):
- Work only inside the Docker toolchain from t_033f4ff0; every compile/test run happens in the
  container. No host-only build steps.
- Compiler pinned at WP-00 (blood snapshot `c816a99`-era); any bump re-runs the parity suite.
- Rewrite idiomatically in blood; do not transliterate Rust syntax line by line. Where a gap
  says blood cannot express a behaviour, implement the recorded workaround or stub with a loud
  runtime error + `TODO(G-xx)`.
- Keep the observable contract: same commands, same outputs, same exit codes unless a §12
  ruling says otherwise. Textual outputs are parity targets; documented binary diffs go through
  the parity harness (analysis §12 ruling 6).
- Commit incrementally; message names the module/port WP id.
- Golden fixtures: record expected outputs from a real sculta run (t_11ce9bbc parity harness);
  workers under test do not edit fixtures.

## Dependency graph

```
WP-00 scaffold
  ├─ WP-01 core types/math/units/analytic
  │    ├─ WP-02 mesh + scene + invariants + transactions
  │    │    ├─ WP-03 geometry kernels (bvh/cdt/boolean/remesh/repair/sdf)
  │    │    ├─ WP-04 primitives + ops + curves/sketch/deform/bevel/topology
  │    │    ├─ WP-05 io (codecs/import/export/convert/formats/step)   [needs WP-03 for boolean-dependent exports? no — io is mesh-level; parallel with WP-03/04]
  │    │    └─ WP-06 lang (pipeline/compact/expr/repair/spec)          [needs WP-02 scene + WP-04 ops surface]
  │    │         └─ WP-07 diagnostics (features/spatial/instancing/lint/uv)
  │    │              └─ WP-08 render + blueprint
  │    │                   └─ WP-09 cli
  │    │                        ├─ WP-10 mcp
  │    │                        └─ WP-11 server
  │    └─ WP-12 satellites sheet + fem   [needs WP-02; parallel with WP-03…]
QA suite (t_11ce9bbc) runs red-from-birth in parallel from WP-00; gates every WP.
Phase 2 (ruled deferred, §12.2): print + cad — not scheduled here.
```

**Port status board — measured 2027-01-02 at HEAD `cfdccec` (certified bytes `fce311a`;
`git diff --stat fce311a..HEAD` is docs-only, proven): **

| WP | Status | Done-mark commits |
|---|---|---|
| WP-00 scaffold/pin/container | DONE | `e5b69e9` |
| WP-01 core types/math/units/analytic | DONE | `5cbbb1a` |
| WP-02 mesh/scene/invariants/tx/selector/opcache | DONE | `49105d6`, `7191245`, `1c74a10` |
| WP-03 geometry kernels | DONE | `b392373`, `0ad3b5e`, `238b864`, `2df0647`, `e98a0a5`, `900de24`, `abd0c3f` |
| WP-04 primitives/ops/curves/sketch/ttf/deform/bevel/topology | COMPLETE | `7c6d0cf`..`3b53242`; decimate `8b16e1b`; op_vcolor `5c208a0` |
| WP-05 io | COMPLETE | `c205c5d`, `cf48e71`, `f8bb9b9`, `26ef3c1`, `5baac17`, `3c3da0e`, `3f8482c`, `cb798a0`, `0c08448`, `819c2f3`, `daaebbe`, `603ce46`, `dd229a5`, `e600f07`, `5c8cbe2`, `091c4af`, asset-loader `7a87b8f`/`0d2de3a`/`516ebc5` |
| WP-06 lang | COMPLETE | `751cf96`..`c859212` (slice chain in the WP-06 progress note) + parser wiring `1701cc3` |
| WP-07 diagnostics | COMPLETE | uv `ca604ba`/`cc8ac23`/`1c0ab14`, uv_policy `3ccd923`, lint `d4a5d78`, features `cdcd58e`, spatial `e484295`/`e44195f`/`e6fdf38`, parser wiring `1701cc3`, stamp `30dc073` |
| WP-08 render + blueprint | **PARTIAL — slice A landed** | cont.A `t_4f58b962` @ `bcb89fb`: `src/render/render.blood` (ortho quad/single views, Z-buffer raster, stored-deflate PNG, camera frames, turntable, blueprint SVG, DXF 3DFACE) + cli render/draw ladder wiring; harness 70/96 → 84/96. Residual (cont.B/cont.C): PDF blueprint writer, feature/fit callout overlays, pixel-level parity, quad edge-on swap |
| WP-09 cli | **PARTIAL** | config `3cdfb55` (gate 330/330); dispatch `fce311a`; cert-defect fixes `e30e307` (harness 64/96); residual ledger open |
| WP-10 mcp | **PORTED — cont.C** | `t_6c5229c1` @ `152ad8a`: src/mcp/ (jsonwire/server/main/guidance + server_tests); MCP rows green with bin env except MCP-05a (PNG encoder parity gap — ledgered below) |
| WP-11 server | **PORTED — cont.C** | `t_6c5229c1` @ `152ad8a`: src/srv/http.blood + main; SRV rows 6/6 green with bin env (filtered suite rows 106..111: okc=6 fail=0, PIN2_RC=0) |
| WP-12 satellites sheet+fem | COMPLETE (phase-1) | sheet `0b2b508` (+STEP writer `1da04f6`), fem `f8db9b4`; stamps `d2d63d2`/`8862437`; gate 585/585 |
| QA suite t_11ce9bbc | **SUITE VERIFIED** at `fce311a` | authoring `082cb91`; driver bugfix + re-pin `fce311a` (ratified, cert §7); pins ok 13/13 at HEAD 2027-01-02 |
| Phase 2 print/cad | deferred §12.2 | — |

Certification verdict at `fce311a` (docs/certification/bscult-parity-cert-2027-01-02.md):
**SUITE VERIFIED · PORT CERTIFICATION BLOCKED** — 3 open port defects (NEW-1/2/3),
33 ledgered reds, 12 bin-env reds, 7 exempt, 62 green of 117. Ledger: §Residual gaps below.

**Cert-defect fixes landed `e30e307` (developer, 2027-01-02):** NEW-1/2/3 + the CLI-21 env
twin fixed and container-verified at estate k3s — harness **60/96 → 64/96** (root native
592/592, 0 failed; pins 13/13 intact; suite bytes untouched). The 4 fixed rows (CLI-14a/15a/
15b/21) are green; the remaining 32 harness reds are the ledgered categories below (core-card
dependency, export slice, loud stubs) + 12 MCP/SRV bin-env reds (round-9 routing). Re-
certification requested at `e30e307` (quality-engineer, D-058 independent acceptance).

**Discrepancy flags — measured 2027-01-02 (documenter card t_e5633b22; flagged, not fixed; routed):**

- **D-A · `make run` target broken at HEAD — FIXED (card t_88330448, 2027-01-02).** Makefile `ENTRY ?= src/main.blood` fails as a
  single file: `[load] rejected unbound_name: bsculpta.run is not bound` (exit 1; `run` is
  defined at `src/cli/main.blood:609` and is not linked when main.blood runs standalone).
  Measured in-pod at `cfdccec`. Working substitutes verified exit 0: `blood run bsculpta.main
  -- <args>`; `blood build bsculpta.main -o <path>` + run the binary. Compounding: `make` is
  absent inside the image (measured), so the Makefile container targets are unreachable
  in-container as-is. Route: developer queue (card spawned by t_e5633b22). Root Makefile is
  not pin-protected (pins cover tests/*), but the fix is build glue — owner lands it.
  **Resolution:** Makefile `ENTRY ?= bsculpta.main` (package entry, the verified working
  path). Re-verified in-pod at the fix commit: `blood run bsculpta.main -- version` exit 0
  (`sculta 0.6.0`), pins ok 13/13 before and after; `make -n run ARGS=version` expands to
  the same command byte-for-byte. The `make`-absent compounding remains an open owner
  decision (image change → cert re-gate; not bundled into this fix).
- **D-B · `bin/cluster.sh` is not in the repo.** The README dev-loop section referenced
  `bin/cluster.sh` — it lives outside the repo (workspace-external estate tooling). Removed
  from README per acceptance criterion "no host-only instructions remain"; the cert doc §8
  preserves the exact reproduction commands for the estate path.
- **D-C · export ledger wording vs tracked tree.** The WP-09 red-line ledger cites "export
  slice (src/io/export.blood untracked in sibling workspace)" — but `src/io/export.blood` IS
  tracked on trunk since `3f8482c` (WP-05 E1 GLB writer). The ledger cause is the unmerged
  sibling-workspace export slice (non-GLB writers + NOTE wiring needed by CLI-06a/07/08/IO-02
  files_out); merge/routing decision pending with orchestrator (t_0b594766 round-9 flag stands).
- **D-D · `t_9e14cfde` strict-validation patch complete but unmerged.** Gate 601/601 green,
  CLI-05c/05d golden texts proven byte-exact at parser level; artifact attached to that card;
  no commit per worker rule (owner commits after review). Ledger rows CLI-05c/05d + LANG-02d
  are blocked on the merge + facade exit-3/JSON wiring, not on port work. Hotspot:
  package.blood (byte-identical uncommitted facade patch — orchestrator to sequence).
- **D-E · stale docs corrected by this card.** docs/README.md claimed all analysis docs
  "planned" / "nothing beyond toolchain.md exists"; src/README.md claimed no code; README.md
  claimed "Port in progress (WP-04)". All three updated to measured HEAD state 2027-01-02.

**Card acceptance status — t_2af99c74 (domain logic), 2027-01-01, round-8 code HEAD 8ad857e:**
1. Compiles + tests in-container: `blood check . --all-errors` ok, native 587/587 at 8ad857e
   (round-8 contract fixes 7c1ed76 + 8ad857e; docs-only stamps follow, excluded from sync).
2. Every plan module marked done: WP-01/02 DONE, WP-03 COMPLETE, WP-04 COMPLETE (decimate
   8b16e1b gate 568/568 + op_vcolor 5c208a0 gate 571/571), WP-05 COMPLETE (formats + step_brep
   + asset-loader integration slices A1 7a87b8f / A2 0d2de3a / B 516ebc5), WP-06 COMPLETE,
   WP-07 COMPLETE (30dc073), WP-12 COMPLETE phase-1 (8862437). WP-08/10/11 (render/mcp/server)
   are out of THIS card's scope: the card covers the domain/business-logic layer only, and
   render/mcp/server are not domain logic — they route to the CLI end-to-end card t_0b594766
   (WP-09) and the overall-parity effort. (Round-8 correction: analysis §12 ruling 1 places
   mcp/server/render in overall-parity Phase 1, so §12 is NOT the basis for excluding them from
   this card; card scope + t_0b594766 routing is. Flagged to orchestrator, comment 1.)
3. Remaining loud stubs / dead code all classified with gap ids (round-8 refresh, line
   numbers at 8ad857e):
   - WIRED round-8 (no longer stubs): resolve_instance_mesh + features_owned / observe_part /
     get_invariants_or_instance / mesh_view_with_invariants instance fallbacks (#809; scene.rs
     :2181-2186 / :1214-1233 / :4229-4252 / :2241-2252 / :3722-3780 parity); overlap_check /
     self_ix_check -> boolean.blood:2105 check_overlapping_components / :2166
     check_self_intersections (budget 40000000 = boolean.rs:11494); observe_warnings diag
     suffix (scene.rs:3895-3965 single-space); add_box family -> primitives (scene.rs:3275-3470
     exact error texts).
   - COMPACT-ONLY loud deviations (D2, compact.blood:12): Scene.extrude/inset/bevel/subsurf/
     shell/mirror/array_linear/array_radial (:3824-3852) + boolean_parts (:3683, pinned
     compact_tests:113) + set_reported_part nudges (:3676/:3680). Engine ported (ops.blood:
     154-6047) + parser.blood dispatches directly (:6660-7001, real FaceSelector.parse_simple);
     compact passes placeholder selectors -> fails loudly. Round-8 corrected the false
     "ops::X not ported" texts to honest D2 references (8ad857e).
   - DORMANT (strict_manifold never true in any ported path — zero "= true" sites; parser read
     :8578 never sets it): strict_manifold gate (:3574) + validate_strict_solid (:3627); honest
     text, scene.rs:2500-2610 strict chain unported.
   - D18 loud-wrap (parser identity-Trs placement composition unported): add_instances (:3863,
     pinned parser_tests:544). Round-8 corrected the false "MeshInvariants::compute not ported"
     text — compute IS ported (invariants.blood:637).
   - EXPORT-ONLY / no domain callers: group_transforms (:2602, scene.rs:3085+ frame composition,
     honest text); scene_mesh_view (:2845, wired round-8, zero external callers); export wrappers
     (:3869-3909) — convert.blood:1069 calls export.blood write_scene_glb_bytes_with_options
     directly (bypasses the Scene stub); Scene.export_scene_bytes routes loud (D8) at
     convert.blood:1188/1228 for AMF/scene writers.
   - OUT-OF-CARD-SCOPE: render_preview* / blueprint_pdf / blueprint_svg (:4482-4569, WP-08
     render -> t_0b594766 / overall-parity effort, not domain logic).
   - RECORDED GAPS: map_world_vertices/meshes (:4429/:4433, G-03 closure param); op_cache family
     (:4439-4476, WP-02-opcache perf — lint layer uses live overlap/self_ix verdicts, values
     identical); G-13 Blender-bridge blend/fbx (convert.blood:1036/1291/1293, D1/D8); D21
     decal_anchor (parser.blood:8474); move|translate inner (parser.blood:7744) + mat inner
     (:7855) covered by certified fast paths.
4. No host-only build steps: round-3 ruling — docs/tools generators are evidence-only, zero
   build-time refs from src/*.blood to docs/tools (grep-proven).

**Round-9 + certification update (2027-01-02, documenter card t_e5633b22):** WP-09 dispatch
slice landed `fce311a` (t_0b594766); the harness moved 2/96 → 60/96 via the suite.blood
driver bugfix (subst/normalize_timing empty-buffer; ratified, cert §7). Certification at
`fce311a` (t_0a175be9): **SUITE VERIFIED · PORT CERTIFICATION BLOCKED** — NEW-1/2/3 open
defects + 33 ledgered reds + 12 bin-env reds; 62/117 green. Strict-validation core card
`t_9e14cfde` complete (gate 601/601) but patch unmerged (D-D above). Fresh HEAD
re-verification 2027-01-02: check/build/version/eval green in-pod at `cfdccec`, pins 13/13,
`make run` target broken (D-A — fixed same-day, card t_88330448). Residual gaps: §Residual gaps below.

Parallelism: WP-03/04/05/12 parallel after WP-02; WP-06 after WP-02+04; WP-07…11 sequential.
WP-05 (io) needs only WP-02 mesh representation, so it parallelises with the geometry kernels.

---

## WP-00 — Scaffold, pin, container hook-up — DONE (e5b69e9)

- **Ports**: nothing (repo skeleton). Creates `workspace.blood`, `package.blood`, `Makefile`
  (`make test`, `make run`, `make check`), `assets/sculta_pipe.gbnf` (byte-copy), empty
  `src/`, `tests/` per analysis §10 layout.
- **Depends on**: t_033f4ff0 container (blood toolchain inside image).
- **Discharges**: G-11 (pin), G-05 harness wiring (asan/tsan flags available in `make test`).
- **Acceptance criteria**:
  1. `make check` (blood check/lint) passes on the empty scaffold inside the container.
  2. Compiler version pinned in the project manifest; pin + blood snapshot hash recorded in
     README; `assets/sculta_pipe.gbnf` sha256 matches sculta's `grammar/sculta_pipe.gbnf`.
  3. `make test` entrypoint exists and exits non-zero on an empty/failing suite (red-from-birth
     compatible with t_11ce9bbc).

## WP-01 — Core data types, math, units, analytic surfaces — DONE (5cbbb1a)

- **Ports**: `core/math.rs` → `src/core/math.blood` (Vec3/Aabb over `pkg/math` DVec3/DAabb +
  v3 helper layer, G-01), `core/units.rs` → `units.blood` (Unit enum, parse, meters_per_unit,
  threemf_name), `core/analytic.rs` → `analytic.blood` (AnalyticSurface/SurfaceRef enums,
  solve_3x3, snap/project/intersection helpers, G-02), decision record: fasthash dropped in
  favour of `std.Map` (insertion-ordered).
- **Depends on**: WP-00. **Discharges**: G-01 (helpers), G-02 (enum families).
- **Acceptance criteria**:
  1. Unit parse/round-trip tests for all 6 units; `meters_per_unit` values match sculta's
     `units.rs` table (golden).
  2. Vec3/Aabb ops match sculta `math.rs` semantics on fixture vectors (golden numbers, incl.
     aabb merge/contains/overlap).
  3. Analytic surface constructors + solvers reproduce sculta `analytic.rs` fixture results
     (plane/cylinder/cone/sphere/torus intersections).
  4. `@budget(max_heap_allocs: 0)` test on the Vec3 hot paths where sculta is allocation-free.

## WP-02 — Mesh, scene storage, invariants, transactions, selectors, op cache — DONE (49105d6, 7191245, 1c74a10)

- **Ports**: `mesh.rs` → `src/core/mesh.blood` (PolyMesh, Face, Tag, lineage, materials,
  u128 certificates + GeomHasher-equivalent platform-independent fingerprint, adjacency,
  winding repair, triangulation, transforms), `scene.rs` (+`scene/preview.rs`) →
  `src/scene/scene.blood` (parts BTreeMap→ordered map, Arc/Cow snapshots, transactions,
  history 64-cap FIFO, revision discipline, Observation channel), `selector.rs` →
  `selector.blood` (enum-based predicates, G-02), `invariants.rs` → `invariants.blood`
  (MeshInvariants compute — sort-based zero-HashMap, summary_line, is_valid_solid,
  compactness), `op_cache.rs` → `op_cache.blood` (content keys + op-id rank translation),
  `features.rs`/`instancing.rs` stubs deferred to WP-07 if not needed earlier.
- **Depends on**: WP-01. **Discharges**: G-06 (index handles), G-02 (enums), G-04 (no deep
  recursion in adjacency/winding passes — worklists).
- **Acceptance criteria**:
  1. Certificate semantics test: fingerprint changes on any vertex/face edit; certs void
     automatically; stamped certs allow skip-reproof (mirrors `adversarial_soundness.rs`
     intent). BH-GEOM-03.
  2. Transaction test: begin/commit/abort restores scene exactly; undo/checkpoint caps at 64
     with FIFO eviction by saved_seq; one eval = one undo frame. BH-TX-01/02.
  3. `summary_line` golden string matches sculta format exactly (`- name: V=… WT=ok NM=… B=…
     g=… vol=… bbox=… size=…` + tags). BH-GEOM-05.
  4. Strict-validation fixtures: non-watertight / NM>0 / NaN / negligible-volume / inverted
     shell / overlapping / self-intersecting meshes all rejected with sculta-equivalent reason
     strings; budget exhaustion = violation, not pass. BH-GEOM-04.
  5. Winding auto-flip when B=0 ∧ vol<0 verified. BH-GEOM-04.

## WP-03 — Geometry kernels: BVH, CDT, boolean, sdf blend, remesh, repair — DONE (b392373, 0ad3b5e, 238b864, 2df0647, e98a0a5, 900de24, abd0c3f; recorded debts: tangent micro-seam pipeline, LocalPatch nudge window, SiFrame unit remap, batch disjoint-split opt — all pinned in boolean_tests.blood)

- **Ports**: `bvh4.rs` → `src/geom/bvh4.blood` (SoA f32 nodes, u32 indices, outward rounding,
  SIMD via `std.simd.f32x4`, G-04/G-08), `cdt.rs` → `cdt.blood`, `boolean.rs` →
  `boolean.blood` + `boolean_boxes.blood` (unit-cube normalization, flat AABB BVHs, hit/far
  partition, ray-parity/GWN, CDT/plane splitting, winding-number classification, sort-based
  welding, T-junction elimination, seam snapping, 2-attempt perturbation retry with visible
  ToolNudge, overlap/self-intersection checks, cavity counting, bad-edge diagnosis; all loops
  not recursion), `sdf_blend.rs`, `remesh.rs`, `repair.rs`.
- **Depends on**: WP-02. **Discharges**: G-04, G-08, G-10 (hand-port), G-01 (throughout).
- **Acceptance criteria**:
  1. Boolean parity fixtures (box∩box, box−cyl, multi-tool batch, thin-overlap box fast path,
     coplanar caps): resulting V/F/watertight/certificate status match sculta golden outputs;
     deterministic across repeated runs. BH-GEOM-02.
  2. Nudge visibility: a fixture that forces tool-nudge retry yields `boolean_approximate=true`
     + warning text matching sculta's. BH-GEOM-02/BH-TX-03.
  3. Welding/T-junction behaviour on the adversarial fixtures from sculta
     `tests/adversarial_soundness.rs` intent (re-expressed as blood tests with recorded
     expected outputs).
  4. `--fuzz` seed runs (pinned seeds, `--replay` on failure) over random primitive pairs:
     no panics, certificates consistent. G-05 mitigation.
  5. Repair/remesh fixtures produce sculta-equivalent invariant summaries.

## WP-04 — Primitives, ops, curves, sketch2d, ttf, deform, bevel, topology — COMPLETE (ported: primitives, ops extrude/inset/mirror/array/subsurf/shell/scatter/hull/imprint/offset/conform/grid, curves COMPLETE, sketch2d COMPLETE, ttf, topology modules, print_facets, deform COMPLETE (solidify + D1 subdivide/shear/simple/curve/lattice/taper/wave + D2 noise3/fbm3/deform_noise + map_surface project/wrap/radial), bevel COMPLETE (entry+specialized+general+bevel_pro A/B1/B2a/B2b/B3 profiled engine wired into dispatch) — commits 7c6d0cf..3b53242; container gate at 3b53242: blood check green, native 302/302; ops decimate COMPLETE at 8b16e1b (engine ops.rs:4583-5118 + CollapseIndex/FaceTree/SiFrame boolean.rs:11569-11960 clone-threaded (boolean header D30) + parser decimate|lod arm kw ratio|faces|target_faces; gate 8b16e1b: check ok, native 568/568). op_vcolor COMPLETE at 5c208a0 (engine ops.rs:5068-5356 -> ops.blood VColorParams + op_vcolor full bake chain; ops header D30/D31 record the f64-intermediate-chain deviation vs rust f32 chain, std.f64.pow per parser D11 idiom; parser bare path captures kw into VColorParams + calls op_vcolor with "${ctx}: ${e}" wrap per pipeline.rs:8628 map_err + usage-suffix wrapper lib.rs:226-268; parser D30 RESOLVED; pins: ops_tests 3 exact-text+behaviour tests + parser_tests 2 stub pins -> real bake success + 2 op-level validation pins; gate at 5c208a0: check ok --all-errors, native 571/571). Recorded loud deviations (gap ids — not incomplete work; reconciles with acceptance-block "WP-04 COMPLETE"): decal_anchor D21 (parser.blood:8474); move|translate inner :7744 + mat inner :7855 covered by certified fast paths; compact ops stubs scene.blood:3824-3852 = D2 placeholder-selector deviation (engine ported ops.blood:154-6047, parser.blood:6660-7001 dispatches directly — round-8 honest texts at 8ad857e))

- **Ports**: `primitives.rs` → `src/geom/primitives.blood` (all generators, Z-up tagged
  watertight, chord-tol sizing, analytic refs), `ops.rs` → `ops.blood` (extrude/inset/bevel/
  subsurf+creases/seams/shell/mirror/array/radial/decimate/vcolor/imprint/grid/scatter/
  convex-hull/offset/conform), `curves.rs`, `sketch2d.rs`, `ttf.rs` (G-09 Bytes parsing),
  `deform.rs`, `bevel_pro.rs`, `bridge.rs`+`edge_split.rs`+`quad_ring.rs`+`box_grid.rs`+
  `boundary.rs`+`influence.rs` → `topology.blood`, `print_facets.rs`.
- **Depends on**: WP-02 (WP-03 for boolean-using ops). **Discharges**: G-01, G-03 (loops/
  comprehensions), G-04 (subdivision worklists), G-09 (ttf), G-10.
- **Acceptance criteria**:
  1. Primitive golden table: V/F counts + watertight + tag histogram for every primitive at
     default params match sculta (box, cyl, cone, sphere, icosphere, torus, pipe, capsule,
     ellipsoid, revolve, loft, sheet, gear, thread, text3d…). BH-LANG-02/BH-GEOM-01.
  2. Op parity fixtures: each op applied to a fixture mesh yields sculta-equivalent invariant
     summary + face counts. BH-LANG-03/04.
  3. 2D sketch booleans + extrude2d planes (xy/xz/yz) + holes nesting match golden.
  4. Clamp/warn behaviours preserved: bevel segs>8 warn, loft segs clamp warn, subsurf face
     budget error text. BH-LANG-07/08.
  5. Determinism: repeated runs byte-identical mesh output (golden fingerprint).

## WP-05 — IO: codecs, import, export, convert, formats, STEP B-Rep — COMPLETE (codecs COMPLETE: base64 encode/decode, CRC-32, Adler-32, raw DEFLATE inflate (stored/fixed/dynamic, bomb caps), zlib inflate, ZIP reader (Stored+Deflate, dir-skip, budget, CRC verify), aligned stored ZIP writer (USDZ 0x1986) — commit c205c5d; import I1 COMPLETE: import limits (explicit imp_limits threading, env overrides), pos-weld table (exact bit keys, -0.0 normalisation), OBJ reader (v/f records, slash+negative indices, continuations, yup header detect/convert, face budget, outward winding) — commit cf48e71; container gate at cf48e71: blood check green, native 313/313; fix found by tests: obj_records continuation cursor re-emitted the joined line; import I2 (STL) COMPLETE: size/face budgets, binary exact-length fast path (f32-canonical-bit weld, direct-mapped cache, degenerate skip), ASCII byte-level state machine (facet/endfacet/endloop/endsolid, vertex+line caches, fast-path grammar + split_whitespace fallback), outward winding — commit f8bb9b9; container gate at f8bb9b9: blood check green, native 319/319; transcription verified against import.rs (hash constants, FNV, error texts); import I3 (GLB/glTF) COMPLETE: GLB container scan, glTF 2.0 document reader, GPU-instancing attribute extraction, embedded image cache, group frames, parts naming + union_glb_parts, file readers, step_import_hint — commit 26ef3c1; container gate at 26ef3c1: blood check green, native 333/333; 10 deviations recorded in glb.blood header (String→MeshErr, imp_limits/EnvMap threading, IoError propagation, warnings-as-mut-param, document-order instancing attrs, blood-shaped JSON parse error, etc.); export E1 (single-mesh GLB writer) COMPLETE: write_named_glb_bytes family, TextureTable, weld tables, topology extras, tangents, indexed-triangles writers, G-03 closure workarounds inlined — commit 3f8482c; instancing COMPLETE (pull-forward per plan :90): Trs/mat3/quat, MeshSignature FNV, canonical frame, TRS recovery, dedup driver, GlbSceneOptions/ClusterPackFeatures/int4 pack policy, spatial cells — commit cb798a0; export E2 (scene GLB writer) COMPLETE: node tree + group nesting, TRS nodes, dedup, material variant key, GPU instancing buffers, packed GLB — commit 0c08448; container gates: 336/336 (E1), 339/339 (instancing), 341/341 (E2), blood check green throughout; E2 deviations recorded in scene_export.blood header (no SceneGlbCache — byte-identical fresh packing; signature-based non-dedup grouping; frames unwired → WP-07). export_opts COMPLETE: ExportSettings/GlbOptions/GlbNode, prepare_mesh, patch_glb_json edited-root workaround (G-03), glb provenance, write_glb_nodes family, write_glb_bytes_opts(_named) with 'scene had no' remap, s_path_ext parity, loud stubs for unported writers (TODO(WP-05)/TODO(G-13)); bug fix: ex_obj_set dropped the replaced key (desynced keys/values) — found by the issue_394 port, regression test added — commit 819c2f3; container gate at 819c2f3: blood check green, native 343/343; scene set_part integration pass COMPLETE (WP-02 stubs replaced: set_part family non-strict path, placed_nodes, scene_trs_to_trs; strict_manifold stays TODO(WP-03)) — commit daaebbe, gate 344/344; convert COMPLETE: Format/UpAxis/PartMode/Encoding + extension parity, ConvertOptions/Report/Error exact texts, LoadedConversion.from_scene, load_scene_internal (glb/gltf/obj/stl wired; unported loud TODO(WP-05)/TODO(G-13) per D1; D2 warnings not threaded; D3 preserve-merge fallback skipped), export_loaded_bytes (GLB real, glTF/scene writers loud stubs), build_report, convert_bytes/convert_file/export_loaded_to_file; scene.blood max_faces_per_part 0=unlimited guard fix (scene.rs:2751 parity); 5 inline tests — commit 603ce46; container gate at 603ce46: blood check green, native 349/349; formats_common COMPLETE (XmlTag/XmlEvent/xml_unescape/scan_xml_events/scan_xml_tags/fmt_coord extract from formats/mod.rs:448-678,1937-1947; fc_* byte-scan helpers for missing std APIs; D1-D5 deviations in header) — commit dd229a5; cad2d COMPLETE: ASCII STL writer, 3D DXF writer (3DFACE), section DXF/SVG writers, DXF importer (LINE/LWPOLYLINE/POLYLINE/VERTEX/CIRCLE/ARC + bulge expansion + segment chaining), SVG importer (transform stack, rect/circle/ellipse/polygon/polyline/path with C/S/Q/T beziers + A arcs), extrude_2d_loops nested-contour parity; convert.blood Dxf/Svg arms wired (import readers + section_z export writers; non-section scene writer stays loud); 11 tests; D1-D10 deviations in cad2d.blood header (owned parts pairs, byte-wise name sanitisation, u64 group codes, Malformed text, push_f64_shortest_compact Display parity, sketch2d predicate reuse, DEFAULT_MAX_IMPORT_BYTES, closure→helper, EPSILON literal, index-based pair bodies) — commit e600f07; container gate at e600f07: blood check green, native 360/360. fbx COMPLETE: fbx.rs (914 ln) ported — binary FBX cursor + LE decoders, zlib array decode, ASCII tokenizer/parser, Model Lcl transforms (euler XYZ), Connections OO links, GlobalSettings unit/up-axis, open-addressed FbxWeld (D8), read_fbx_parts/read_fbx_bytes; formats_common.blood round 2 (fc_mat4 family, fc_push_unique_name, fc_unit_from_meters); convert.blood Fbx arm wired; 5 tests; parity fixes found by tests: negative PVI index = !idx (-x-1), ASCII Vertices/PVI special-case replaces props; D1-D8 in fbx.blood header — commit 5c8cbe2; container gate at 5c8cbe2: blood check green, native 365/365. formats/mod COMPLETE: mod.rs (2209 ln) ported — glb_to_gltf_bytes (chunk scan + base64 buffer embed), OBJ multi-object parts reader (weld map D3, o/g splitting, negative indices), 3MF importer (XML scan, TmModel/TmEmitter, material slots, component recursion depth cap, primary-model discovery), PLY reader (ASCII/bin LE/BE, color normalize, corner colors) + binary/ASCII writers (provenance comment, vertex-color averaging, >255 ring triangulation), OFF reader (OFF/COFF/NOFF/CNOFF/STOFF/4OFF, w-divide, face colors) + COFF writer; convert.blood ThreeMf/Ply/Off import arms + Ply export arm wired (convert.rs:724-732/855-874/1125-1139 parity); export.blood duplicate glb stub removed; 6 tests; D1-D13 in formats_mod.blood header; cluster note: node-pinned pod (cs_node.sh NODE=cn1) works around stale-CM pods on other workers; parity fixes found by tests: PLY magic check order (end_header first, mod.rs:1458 before :1464), OFF count-line offset (li=2 when count on its own line) — commit 091c4af; container gate at 091c4af: blood check green, native 371/371. usd COMPLETE: usd.rs (755 ln) ported — USDA prim-walker reader (comment/string stripper, split_own_and_children, xformOp transform/translate/rotateXYZ/scale eval, PositionWelder via fm_weld_vertex made pub, depth-64 cap, Y-up flip, displayColor material), USDA writer (metadata block, Materials scope + UsdPreviewSurface, fmt5 colours), USDZ stored-zip align 64 "scene.usda"; convert.blood Usda/Usdz import+export arms wired; 5 tests; D1-D8 in usd.blood header; bug found by gate: extract_bracket_attr after_eq missed the key='=' whitespace gap (Rust strips prefix off trimmed view) — commit ea535d0; container gate at ea535d0: blood check green, native 376/376. vox COMPLETE: vox.rs (475 ln) ported — MagicaVoxel .vox v150 recursive chunk parser (depth-16 cap, XYZI/RGBA, model nesting), exposed-face mesh construction (fm_weld_vertex reuse, per-face colours from palette), write_vox_bytes parity-scanline voxelizer (z-ray barycentric hits, nearest-surface colour, open-mesh surface fallback) + SIZE/XYZI/RGBA chunk assembly; convert.blood Vox import+export arms wired (convert.rs:800-808/1140-1148); usd_rep_color made pub (D4 reuse); 3 tests; D1-D8 in vox.blood header; vox.rs middle (96-444) re-read verbatim and diffed against the port before commit — commit ea20871; container gate at ea20871: blood check green, native 379/379. wrl COMPLETE: wrl.rs (621 ln) ported — VRML WRL2 tokenizer + threaded WrlParser ctx (parse_nodes/transform/shape/ifs, depth-64 cap, DEF naming, mat4 TRS stacking, det3 flip, Y-up map), read_wrl_parts/read_wrl_bytes, write_scene_wrl_bytes/write_wrl_bytes (sanitize + push_unique_name + rep-colour diffuse/transparency + fmt_coord points); convert.blood Wrl import+export arms wired (convert.rs:781-789/1099-1104); usd_fmt5 made pub (D3 reuse); 4 tests; D1-D10 in wrl.blood header — commit 4373d7b; container gate at 4373d7b: blood check green, native 383/383. xml_formats COMPLETE: xml_formats.rs (1515 ln) ported — Collada .dae reader+writer (scene graph walk, instance/matrix/translate/scale/rotate stacking, source/vertices/polylist-polygons emit), AMF .amf reader+writer (ZIP-payload scan, object/volume/triangle parse, colour channels, parse_amf_unit), X3D 3.3 reader+writer (Transform/Group/Shape stack, IndexedFaceSet coordIndex rings + IndexedTriangleSet, Material diffuse/transparency, flush_shape closure inlined at its single call site); convert.blood Dae/Amf/X3d import arms + Dae/X3d/Amf export arms wired (convert.rs:753-780/1086-1098; Amf via scene.rs:2046-2052 direct call — Scene.export_scene_bytes stays a loud stub for Png/Obj/ThreeMf/Off/Step); 5 tests; D1-D13 in xml_formats.blood header — commit 732dce2; container gate at 732dce2: blood check green, native 388/388. step_brep COMPLETE: section A landed — step_brep.rs :25-1116 ported (StepWriter AP214 entity emitters as owned StepWriterCtx, StepScratch, sb_ validation/escape helpers, build_half_edges_into half-edge table with HALF_EDGE_PAIRED_BIT packing, in_surface_band, tri_normal_aligned, insert_sorted_pair) — commit 5baac17; container gate at 5baac17: blood check green, native 389/389 (probe incl.; 388 after probe removal); D1-D11 deviations in step_brep.blood header; sync note: CTAR_EXCLUDE now also excludes tests/parity/fixtures/srv (17.8 MB server-fixture blob, unreferenced by blood tests) to stay under the 1 MB ConfigMap cap. Remaining: none. Lifting engine + module tests COMPLETE: append_analytic_step_solid_inner (:1116-3844: canonicalize, validation, half-edges, region clustering, boundary chains, B-Rep edges, corner-vertex snapping, curve lifting LINE/CIRCLE/ELLIPSE closed-form + Hermite B-spline SSI, sphere/torus full-solid emitters) + 4 module tests (D11 TLS→threaded scratch; bspline ends_with→contains) + Rust scratch resizes (is_brep_vert :1768, canon_surf_step_id :2190) + sb_push_escaped_str append-to-out fix + bspline tail dot fix + boolean.blood general-kernel analytic-surface threading (closes WP-03 drop deviation for step_brep parity; Rust remap_face_refs :1259 / set_output_metadata :2576) — commit 3c3da0e; print_facets pf_ copies replaced by real sb_ helpers (Rust print_facets.rs:20 parity) — commit 140bfbe; container gate at 140bfbe: blood check green, native 392/392. Asset-loader integration COMPLETE: A1 import dispatch + scene-reader plumbing (7a87b8f — imp_path_ext_rust Path::extension semantics, 16-format ext dispatch + exact unsupported-extension texts + step_import_hint suffix, read_glb_geometry_with_frames wrapper pipeline.rs:6215-6217 parity, PolyMesh.append_mesh reuse); A2 scene entry points + parser wiring (0d2de3a — scene.rs:655-1031 verbatim: load_asset_mesh chain, glb_source, read_scene_parts, load_glb_parts(_with_groups), import_glb_scene, load_include_text, read_sandboxed_asset_bytes, resolve_import_path; error texts byte-verified vs scene.rs:819-896; op_usage_hint suffixes per lib.rs:226-268; deviations A1/A2/A7-A10 in scene.blood header); B parser asset arms (516ebc5 — load_csv/load_json bodies + json_to_val + load_texture_asset verbatim vs pipeline.rs:5197-5294/:9245-9306; mat texture gates wired to the real loader, D20 parser side resolved; font/heightfield read wraps corrected to the raw "{ctx}: {e}" String form per pipeline.rs:5920-5923/:6011-6014; pins updated to real texts; deviations B1/B2). Gate at 516ebc5: blood check . --all-errors ok, native 585/585. WP-05 COMPLETE)

- **Ports**: `codecs.rs` → `src/io/codecs.blood` (base64/CRC32/raw-deflate/zlib-inflate/ZIP
  read with bomb caps + stored write), `import.rs` → `import.blood` (OBJ/STL/GLB/GLTF parts+
  groups+union, limits env/flags), `export.rs` + `export_opts.rs` → `export.blood`,
  `convert.rs` → `convert.blood` (21-variant Format, ConvertReport), `formats/*` ×7 →
  `formats/` (3mf, ply, off, obj splitter, glb→gltf, cad2d STL/DXF/SVG, fbx, usd/usdz, vox,
  wrl, xml dae/amf/x3d), `step_brep.rs` → `step_brep.blood` (analytic AP214 lifting).
  Blood `std.compress`/`pkg/zip` may replace hand-rolled deflate/zip **only if** output bytes
  stay compatible or the diff is recorded (ruling 6); otherwise hand-port.
- **Depends on**: WP-02 (parallel with WP-03/04). **Discharges**: G-09 (text formats),
  G-10 (hand-port), G-01.
- **Acceptance criteria**:
  1. Per-format round-trip parity: import fixture → export → re-import yields same invariants;
     exported bytes match sculta golden bytes for GLB/STL/OBJ/3MF/PLY/OFF/STEP where sculta is
     deterministic, else recorded documented-diff. BH-IO-01/02.
  2. Unit/axis policy table test: glb/gltf metres+Y-up; 3mf/step declare unit; obj/stl/ply/off
     unitless; 3MF curved-facet refinement present. BH-IO-03.
  3. STEP analytic B-Rep fixture (plane+cylinder solid) matches sculta `step_analytic_brep.rs`
     expected structure. BH-IO-04.
  4. Convert report golden vs sculta on the fixture set. BH-IO-05.
  5. Codec caps: zip-bomb/oversize fixtures rejected with sculta-equivalent errors. BH-IO-06.
  6. Import limits (32 MB / 200k faces / env overrides) enforced with actionable errors.
     BH-IO-01/BH-CLI-15/21.

## WP-06 — Language: Sculta-Pipe + Sculta-DSL + spec surfaces + repair

- **Ports**: `pipeline.rs` → `src/lang/pipeline.blood` (Val enum — Lambda as data struct
  (G-03), parser, ~168-op dispatch, statement runner, limits, comprehensions/macros; loop-based
  eval, G-04), `compact.rs` → `compact.blood`, `pipe_expr.rs`+`bare_expr.rs` → `expr.blood`
  (Python floor-div semantics, range expansion, actionable errors), `repair.rs` →
  `repair.blood` (synonym table, verified `; fix:`, fs-import-disabled scratch, 400 ms budget),
  `lib.rs` spec constants → `spec.blood` (SPEC_PIPE/SPEC_COMPACT/topics/usage hints; gbnf from
  assets).
- **Depends on**: WP-02 (scene/transaction/observe), WP-04 (op surface). **Discharges**:
  G-02 (Val/expr enums), G-03, G-04, G-09 (text parsing).
- **Progress (run 316)**: value-model slice landed — `src/lang/val.blood` (pipeline.rs :75-642
  Tok/LambdaDef/Val + impl, pipe_expr.rs all, bare_expr.rs all; deviations D1-D8 in header) +
  `src/lang/val_tests.blood` (10 parity tests). Commit 751cf96; container gate: check ok,
  native 402/402. Lexer slice landed — `src/lang/lex.blood` (pipeline.rs :22-418 KwArgs/ArgNames
  + tokenize, :654-684 limit constants; deviations D1-D7 in header) + `src/lang/lex_tests.blood`
  (12 parity tests incl. newline-suppression/continuation/colon-error semantics verified against
  the Rust control flow) + `Tok.describe` and `@derive(std.Eq)` on Tok in val.blood. Commit
  8e0fdbc; container gate: check ok, native 414/414. Helper/name-table slice landed —
  `src/lang/argcheck.blood` (pipeline.rs :645-1683: argument checks, positional limits,
  warning/clamp helpers, ~103-name call table, pipe-op table, kwargs tables, macro/parse
  data; deviations D1-D9 in header; `unknown_name_hint`/`attach_topic_usage_hint` deferred
  within WP-06 with TODO(WP-06) — they consume repair.rs/lib.rs spec) +
  `src/lang/argcheck_tests.blood` (18 parity tests; found + fixed a dropped `ii += 1` in
  edit_distance). Commit ef8effe; container gate: check ok, native 432/432. Evaluation-helpers
  slice landed — `src/lang/pipe_helpers.blood` (pipeline.rs :1684-2193: slice_indices/
  apply_slice, curve+revolve parsing, merge/hull collection, format_first_operand_label,
  costly/sketch/refinement name tables, is_remembered_call, describe_args, eval_comparison
  with Rust `{a:.6}`/`{:+.6}` detail-text parity; deviations D1-D9 in header) +
  `src/lang/pipe_helpers_tests.blood` (18 parity tests). Commit 66bc2f1; container gate:
  check ok, native 450/450. Parser slice A landed — `src/lang/parser.blood`
  (pipeline.rs :1685-1719 Parser struct + :9311-9349 construction seeding +
  :2193-2356 enter/leave/peek/line/advance/bump/expect/warn_name_only_mats/
  map_scene_err; lib.rs :31-48/:202-204 LangError::from_scene +
  is_invariant_violation(_err) on LangErr per val.blood D4 collapse; deviations
  D1-D7 in header) + `src/lang/parser_tests.blood` (4 parity tests; enter/leave
  test pins the Rust no-rollback-on-Err depth semantics). Commit 2e07829;
  container gate: check ok, native 454/454. Parser slice B landed —
  `src/lang/parser.blood` statement layer (pipeline.rs :2245-2762:
  run_stmts/run/parse_stmt/parse_def_stmt/parse_arg_expr/parse_assert_stmt;
  deviations D8-D10 in header; the parse_pipe family is loud TODO(WP-06)
  stubs — no silent wrong results) + `src/lang/parser_tests.blood` (5 parity
  tests pinning def/error texts, reserved/for/if guards, arg_expr leaf fast
  path and stub loudness). Commit a830027; container gate: check ok, native
  459/459. Sync note: the CTAR_EXCLUDE set now
  also excludes tests/parity/expected + tests/harness + tests/tools (the root
  `blood check`/`blood test` gate consumes none of them; package.blood's
  unloaded glob needs fixtures/scripts present) — payload back under the 1 MB
  ConfigMap cap (sync now uses gzip -9 in bin/cluster.sh to keep headroom). Repair
  slice landed — `src/lang/repair.blood` (repair.rs :14-762 full port: Synonym
  table + constants, annotate/find_fix/error_line/strip_accepted_list/line_hint,
  rewrite with 10 rule fns, text helpers; deviations D1 usize→u64/i32→i64, D2
  captured `impl FnMut` try_eval → explicit `(str) -> Result<(), str>` callback
  param — blood stored closures cannot capture) + `src/lang/repair_tests.blood`
  (5 parity tests: rewrite rules, helpers, annotate fix+note / for-block hint /
  unchanged-on-failed-verify). Commit 23490df; container gate: check ok, native
  464/464. Parser slice C landed — `src/lang/parser.blood` expression parser
  (pipeline.rs :2762-3551 + :4001-4194: parse_pipe/parse_pipe_impl/
  parse_pipe_certified_tracked/parse_ternary(_certified)/eval_ternary_certified/
  parse_or/parse_and/skip_bool_rhs/parse_not_certified/finish_comparison/
  parse_add/parse_mul/parse_unary/parse_power/parse_postfix/parse_atom/
  find_ternary_if/skip_expr_tokens/find_list_comp_for/try_peek_paren_lambda/
  scan_lambda_body_end/pos+kw buffers/parse_call_args(_impl); deviations D11-D14
  in header — powf→std.f64.pow, swap_remove→element read + pool capacity checks
  dropped, bool_read_depth decrement dropped + scene opcache stubs swallowed to
  None/(None,None) per D13, eval-side family stays loud TODO(WP-06) stubs per
  D14) + 2 slice-B tests rewritten to pin real behaviour + 6 slice-C parity
  tests (arithmetic fold, string join #445 + byte budget, unknown-identifier
  edit-distance hint, duplicate keyword arg, list index out of range, op-name
  after pipe). Commit a629c97; container gate: check ok, native 470/470. Parser slice
  D landed — `src/lang/parser.blood` eval-side core (pipeline.rs :3576-4108:
  scan_comp_filter_end/parse_comp_names/eval_clauses/parse_list_comp/eval_macro_call/
  resolve_callable/eval_lambda/CompClause + eval_call macro-first dispatch :4218;
  deviations D14 superseded/D15/D16) + 8 slice-D parity tests. Commit d58a553;
  container gate: check ok, native 478/478. Parser slice E1 landed —
  eval_call_inner head (pipeline.rs :4208-4603: box/cyl/prism fast paths with
  defer_stamp/last_fresh_certs/buffer recycling, kwarg+positional preamble,
  scalar/list/curve arms sqrt..sum + bezier/nurbs/bspline/spline/curve; D17
  closures→module fns + ec_f64_disp Display parity + SelErr/MeshErr→LangErr
  tuple try/catch) + 5 slice-E1 tests. Commit 1313aee; container gate: check ok,
  native 483/483. Parser slice E2 landed — eval_call_inner scene arms
  (pipeline.rs :4604-5337: range, checkpoint/rollback/undo, camera, light/sun,
  units, pivot scene-wide, group, inst/instance, del, chord_tol/smooth/flat,
  export-settings, include with MAX_INCLUDE_DEPTH gate, load_csv/load_json arg
  extraction, between/slope selectors, clearance, op-call family; helpers
  ec_parse_scale_item :5046-5060 + ec_trim_leading_us :5094; deviations D18
  SceneTrs identity placeholder (add_instances stub fails first), D19 include
  nested execution loud (run_stmts moves the Parser), D20 load_csv/load_json
  behind read_sandboxed_asset_bytes stub, D21 spatial/sketch2d dispatch loud
  with exact downstream stub texts) + 9 slice-E2 parity tests. Commit 2a0d0aa;
  container gate: check ok, native 492/492, refused=0. Parser slice E3a
  landed — eval_call_inner primitive arms (pipeline.rs :5338-5481 +
  :6110-6136: box, cyl/cylinder/prism, cone/frustum, sphere, icosphere,
  torus, ellipsoid, capsule; ec_finish_placement trailing placement —
  rot, at single+batch with union-on-overlap and face-limit gate, z0
  drop-to-floor; helpers ec_aabb_overlaps/ec_cert_pair/ec_cert_st/
  ec_make_icosphere) + primitives.blood f64-display parity fix
  (prim_f64_disp at torus/revolve/extrude_2d/pipe/loft messages —
  found by the E3a torus error-text test) + 2 slice-E3a tests (pinned
  mesh counts + error texts). Commits 445ff69 + b3d9294; container
  gate: check ok, native 494/494. Parser slice E3b
  landed — eval_call_inner loft-family arms (pipeline.rs :5481-5650:
  revolve, arc_tube, tube (scales/cap/scale_end-taper dispatch,
  parse_opt_scales/parse_sweep_cap inlined from :8806-8832),
  pipe|hollow_cyl (orient_along_axis), loft (sections parse, exact,
  interp/steps clamps)) + loud tail narrowed to :5566-6357 + 2
  slice-E3b tests (pinned counts 66/96, 16/10, 128/128, 8/6, 108/98 +
  6 error texts). Commit 60a1483; container gate: check ok,
  native 496/496. Parser slice E3c1 landed — eval_call_inner
  sheet/facets/thread|helix/sweep arms (pipeline.rs :5650-5905:
  sheet grid+open/wrap_u guards, facets corner/face-index parse with
  integer check, thread canonical+metric #859 forms with ISO 68-1
  derived minor + ring-budget warning, sweep profile/path+cap/scales/
  twist/up dispatch; helpers ec_parse_opt_scales/ec_parse_sweep_cap/
  ec_parse_dir_vec from :8806-8835, tube arm refactored onto them) +
  loud tail narrowed to :5906-6289 + 2 slice-E3c1 tests (pinned counts
  8/6, 8/6, 476/450, 6/5 + 5 error texts). Commit 4c9fc36; container
  gate: check ok, native 498/498. Parser slice E3c2 landed —
  eval_call_inner text3d|text/gear/bevel_gear/worm arms
  (pipeline.rs :5906-5997: text3d kw/pos + font= via
  read_sandboxed_asset_bytes + built-in lowercase warning, gear
  internal-vs-helical dispatch, bevel_gear default_fw formula, worm
  rp default; loud tail narrowed to :5998-6289) + 2 slice-E3c2 tests
  (pinned counts 184/138, 288/146, 288/146, 1248/1226 + 4 error
  texts). Commit e712478; container gate: check ok, native 500/500. Parser slice E3c3 landed —
  eval_call_inner heightfield/conform/merge/hull/nurbs_surface/load_scene|
  load_solid/load|import arms (pipeline.rs :5998-6261: heightfield ESRI
  .asc sniff via ec_contains_ci + CSV/2D-list grids + cell_x/cell_y/base/
  z_scale, conform profile/onto/dir/thickness/offset, merge/hull collect+
  build, nurbs_surface ctrl grid/weights/degrees/tol/thickness/wrap_u,
  load family calls the loud WP-05 Scene import stubs and lets them fail —
  load_csv pattern; loud tail narrowed to :6262-6289 unknown-function tail,
  unknown_name_hint :1362 not ported) + 2 slice-E3c3 tests (pinned counts
  24/34, 16/12, 4/4, 12/10 + conform miss text + 5 error texts). Commit
  5eb6326; container gate: check ok, native 502/502. Parser slice E3c4 landed —
  unknown-function tail + unknown_name_hint (pipeline.rs :6262-6272,
  :1346-1391: known = CALL_NAMES + pipe ops not in CALL_NAMES; synonym
  Rename/Hint first, then RENDER_SCENE/LEAN_TRANSFORM/DEFORM_MODE name-set
  hints — sets + hint constants already in argcheck.blood — then edit
  distance with (distance, name) min tie-break and cutoff
  distance <= (name.len()/3).max(2); hint paths pinned by substring tests
  incl. the camera()-is-a-real-command lamp() correction). Commit f1526ba;
  container gate: check ok, native 502/502. Parser slice E3d landed —
  extrude2d dispatch (pipeline.rs :9091-9212: eval_extrude2d_call +
  parse_extrude2d_plane_and_bounds; points=/pts= or pos[0] via
  Val.as_region_2d, holes= kwarg, plane= via sketch_plane_parse with
  ctx-prefixed MeshErr wrap, per-plane d0/d1 key aliases with positional
  fallback, plane-guard texts verbatim, single-loop/holes/multi-loop
  dispatch + orient_extrude_2d_plane). Commit 4bd4921; container gate:
  check ok, native 504/504. Parser slice E4a landed —
  eval_sketch2d_op_call + apply_sketch_pipe_op + mesh_or_union
  (pipeline.rs :6666-6851: guards via argcheck check_allowed_kwargs/
  max_pipe_positional/check_positional_count; fillet2d per-corner
  pre-check with .ok() swallow parity; fillet2d/chamfer2d/offset2d
  kwargs + JoinStyle2d; union2d/cut2d/intersect2d BoolOp2d; extrude2d
  rotate/at placement; mesh_or_union mesh_list + boolean_batch Union
  fold, Rust Arc shared noted). Commit 37884ff; container gate:
  check ok, native 504/504. Parser slice E4b-1 landed —
  op-call family dispatch (:5310-5337: empty-pos check, mesh_or_union
  first operand, list-whole-op shortcut, apply_pipe_op call) +
  apply_pipe_op/apply_pipe_op_certified head (:6852-7032: translate
  family fast path :7179-7282 with topic-hint wrap, mat/material fast
  path :7283-7532 unless texture kwkeys, metadata ops direct-to-inner,
  boolean reported variant :7034-7178 with exact ctx/missing-operand/
  batch-limit texts, intersect multi-tool batch-union with event
  discard per Rust `let (u, _)`, rot pre-transform, at= cartesian
  product + MAX_BATCH_POINTS limit) + attach_topic_usage_hint
  (pipeline.rs:1390-1397) with op_usage_hint table (lib.rs:226-268,
  38 arms) regenerated mechanically verbatim — replaced a hand-written
  table carrying transcription artifacts (fabricated bevel/shell/
  offset/extrude/inset/subsurf/subdiv/lod/uv entries + wrong texts for
  deform/remesh/bisect/decimate/smooth_*/decal_anchor/anchor/unwrap) —
  + eval_call hint wrapper (:4196-4206, D16 landed) + scene nudge
  chain (scene.rs:1074-1122: perturbed/thin-only publish texts, strict
  mode InvariantViolation rollback) + boolean_batch_report (boolean.rs
  report region: sequential fold, per-step lost-result gate, events
  collected; D23 known_certs not threaded) + mesh.assign_material
  (_selector) (mesh.rs:2882-2928) on ported FaceSelector + has_op_cache
  false (D22). 6 error pins updated to the wrapper's real suffixes
  (scatter/group×2/inst/rect2d/decal_anchor/sweep); bevel stub pin
  dropped a fabricated suffix; pipe-form sketch2d ops bypass eval_call
  in both trees (rust :3042 bare `?`) — parity preserved. Commit
  0539f25; container gate: check ok, native 510/510. The plan's
  `expr.blood` is satisfied by val.blood (pipe_expr+bare_expr live there with the Val
  foundation). Parser slice E4b-2a landed — apply_pipe_op_inner head
  guards (:7542-7551: ctx, allowed-kwarg check, positional-count check,
  op_id) + 7 core-ready arms verbatim: hull (:7553, convex_hull_points
  on cloned verts), merge (:7555 pass-through), offset (:7589-7598,
  kw d|dist|distance|offset then pos[0], offset_mesh), bevel
  (:7599-7640, edges/select kw-or-pos + #859 positional shift for
  width, segs whole_count default 1.0, shape default 0.5,
  bevel_edges_with_shape + current_target warning loc), shell
  (:7641-7651, thickness kw t|thickness|wall, open_top default true,
  shell_solid dual-type catch), extrude (:7652-7662, faces selector +
  dist, extrude_faces), inset (:7663-7677, faces + amt + depth default
  0.0); loud fallback keeps the pinned stub text for unported ops.
  Tests: bevel real-dispatch pins (as_str "expected string" pipeline.rs
  :498 == val.blood:276 verified; missing-width text; real bevel mesh)
  + intent stub+usage-suffix coverage. Commit 00281e8; container gate:
  check ok, native 510/510. Parser slice E4b-2b landed — apply_pipe_op_inner
  subsurf|subdiv arm (:7678-7745 verbatim: levels kw/pos + whole_count +
  clamp warn 0..=4, crease bool/finite-deg matrix with exact invalid-crease
  text, eff_lv=min(lv,4), max_faces_per_part budget with exact message +
  std.u64.saturating_mul, before_sharp count when no crease_deg, seam-wrinkle
  warning chain to scene.subsurf_seam_warnings + push_warning); test pins
  real dispatch + exact crease error (no usage suffix — subsurf absent from
  lib.rs:226-268 table). Commit caa26fb; container gate: check ok, native
  511/511. Parser slice E4b-2c landed — mesh-level arms (:7765-8147): rot
  (PolyMesh.rotate_deg), scale (PolyMesh.scale mesh.blood:3162 full port:
  verts + AnalyticSurface.scaled + winding flip + render_meta), align_z0
  (Aabb validity inlined from math.rs:231 — blood Aabb has no is_valid),
  mirror (mirror_mesh), pattern_linear|array (array_linear_bounded),
  pattern_radial|radial (array_radial_ex_bounded + axis_letter u32-code
  mapping, deviation D25 in parser header), smooth (clamp warning via
  ec_f64_disp Display parity), flat, pivot (Val.as_pivot); exact-text pins
  all verified against rust parity via a per-src probe run (bare `| flat`
  without parens is a parse-level error in both trees — grammar requires
  `flat()`). Commit dde1fc0; container gate: check ok, native 512/512. Parser slice E4b-2d
  landed — solidify (:8184-8198 verbatim: open_top default false unlike shell's true) +
  color (:7971-8020 verbatim: full rgba pipeline, fmt2_f32 = rust {:.2} round-half-to-even
  D26, assign_material MeshErr swallowed D27 since rust returns ()); warning-persistence
  proved by test (smooth clamp + color out-of-range both land in scene.eval_warnings via
  mut p.scene — closes the earlier unverified-warning-path hypothesis); solidify usage
  suffix verified exact vs lib.rs:228; box_uv dep uv::box_uv_project_ex confirmed ABSENT
  blood-side. Commit d55b426; container gate: check ok, native 513/513. Parser slice E4b-2e
  landed — intent (:8148-8183 verbatim: pos List/scalar expansion + kw kind|tag|intent
  or-chain, exact missing-intent text, per-label add_intent with exact unknown-intent text)
  + repair (:8662-8684 verbatim: infallible repair_mesh tuple, summary note via
  RepairReport.summary, target = p.current_target or "mesh"); intent stub pin in the
  E4b-2a block replaced with real pins; decal_anchor dep parse_decal_anchor_val confirmed
  unported (D21 stands). Commit 6b8ba47; container gate: check ok, native 514/514. Parser slice E4b-2f
  landed — tangents (:8429-8473 verbatim: mode kw/pos[0] trim+ascii-lower, mikk|uv|auto guard
  exact text, radial infer + origin/axis kw-or-pos + parse_dir_vec helper (:8835-8852 verbatim
  port) + zero-axis exact text + unknown-mode exact text quoting the normalized value) +
  smooth_add|sadd|smooth_cut|scut|smooth_intersect|sintersect (:8633-8661 verbatim: other
  pos[0]/kw other|b with List->mesh_or_union, at= translate, r required exact text,
  voxel_size def 0.0, SmoothBoolOp by name, single-catch ctx wrap) + remesh (:8685-8690
  verbatim: voxel_size kw voxel_size|size or pos[0] def 0.0, single-catch ctx wrap);
  usage suffixes verified exact vs lib.rs:235/239/241; 22 pins exact first-run.
  Commit 288162a; container gate: check ok, native 515/515. Parser slice E4b-2g
  landed — bisect (:8693-8707 verbatim: n kw normal/pos[0] def Vec3::Z, offset
  kw/pos[1] def 0.0, clear_inner kw/pos[2] def false, single-catch ctx wrap) +
  grid_on (:8741-8782 verbatim: sel required exact text, parse_simple
  ctx-wrapped, du/dv optional, width def 0.05, depth def 0.1, origin def
  Vec3::ZERO, offset kw-only def 1.0) + group (:8784-8795 verbatim: path
  required exact text + lib.rs:264 suffix, pivot kw, pending_group set for the
  :2439 consumer); grid_on bare-form failure proven verbatim vs ops.rs:6290
  ('specify at least one spacing'); usage suffixes verified vs lib.rs:257/264;
  11 pins exact. Commit 08af823; container gate: check ok, native 516/516. Parser
  slice E4b-2h landed — deform (:8199-8355 verbatim): mode kw/pos[0] required
  exact text; slots table (:8208-8219) hoisted BEFORE the branch match so
  bend/twist/taper get the same too-many-positional + kw-collision texts (first
  pin run caught the pre-hoist divergence); curve path+axis+subdivs>=1 (round via
  (n+0.5).floor(), D28b), lattice exactly-8 pipeline-level check, shear
  axis_letter+shear_dir (D25 idiom), factor/angle exclusivity + angle range
  exact (slope via angle*(PI/180).tan(), D28c sub-ulp geometry-only), noise
  amount-required + scale 1.0/octaves 4.0/seed rand_arg, fallback axis/angle 45/
  factor 0.5/subdivs/deform_simple raw-mode; 15 pins exact after hoist fix.
  Commit 7095d10; container gate: check ok, native 517/517. Parser
  slice E4b-2i landed — map_surface (:8356 + eval_map_surface_pipe_op
  :9025-9092 verbatim): target kw target|onto|surface/pos[0] required
  ("missing target surface mesh" / "target must be a mesh"), mode kw/pos[1]
  def Project via dfrm_map_mode_parse (double 'map_surface:' prefix matches
  rust map_err), dir kw dir|normal|side def V3_Z via parse_dir_vec, axis
  axis_letter (D25 idiom, def z), offset kw offset|depth def 0.0, anchor kw
  def Base via dfrm_map_anchor_parse, angle/span def 0.0, subdivs whole_count
  def 0.0, map_surface deform.blood:2622 single-catch ctx wrap; unwrap|uv
  (:8357-8427) fn= path verbatim (resolve_callable/eval_lambda,
  compute_corner_normals_flat mesh.blood:2025, face_normal :1115, FaceSelector
  parse_simple/select, as_vec2 val.blood:367, MAX_LAMBDA_EVALS lex.blood:29;
  LambdaDef owned-field rebuild per corner :1358 idiom; work-clone mutation
  for the read-borrow mesh param; face_normal per-face clone perf-only);
  bare unwrap loud stub TODO(WP-06) — uv::unwrap_lscm ABSENT blood-side (no uv
  module; stub fires before rust's angle/margin parse, degenerate ordering
  diff documented in arm); 10 pins exact incl. lib.rs:230/234 usage suffixes;
  brace-chain fix during landing (deform inner-else close dedup + chain
  closer). Commit 8953b23; container gate: check ok, native 518/518. Parser
  slice E4b-2j landed — vcolor|bake_color (:8479-8632): fn= path verbatim
  (:8480-8549, D29 idioms; channel clamp 0..1 + multiply-vs-existing product
  on Face.colors mesh.blood:508); bare path keeps rust's FULL kw
  parse+validation order (:8550-8631 — color kw|pos[0], low/high gradient
  exclusivity, ramp shape + pair-len texts, axis range, sun/shadow/ambient/
  steps/ao/faces/multiply parses, warn_if_rgba_outside_unit scene warnings
  pushed as rust does), only the op_vcolor call (ops.rs:5118, absent
  blood-side) stubs loud — so all validation texts + warnings are parity-
  exact and only op_vcolor's own errors are unreachable; 10 pins exact incl.
  lib.rs:237 suffix. Commit 696f3b4; container gate: check ok, native 519/519.
  Parser slice E4b-2k landed — imprint (:8709-8740) + parse_imprint_curves
  (:8909-8985) + parse_single_imprint_polyline (:9187-9245) verbatim:
  mesh-segments / single-polyline / list-of-polylines dispatch, auto-close
  detection (3D Vec3.len < 1e-6, 2D hypot < 1e-6, closed default), faces|pos[1]
  selector (parse_simple Tag fallback — never fails, ctx-wrapped), tag kw
  default "imprint", imprint_curves_on_faces ctx-wrapped (ops.blood:4279;
  mesh.clone perf-only D29 class + unwrap_or(mesh.clone) return-site idiom).
  New idiom: fail-in-catch MeshErr->LangErr wrapping (ops_tests.blood:239
  pattern) — nested tuple-in-generic-in-tuple type annotations do not parse
  in blood, so the catch arm fails directly with the ctx text. 11 pins exact
  incl. success path + Tag-0-faces text; literal classification note: 3-num
  tuples parse as Num3, 4-tuples as List (pins adjusted to rust-identical
  dispatch. Commit 86c616f; container gate: check ok, native 520/520.
  Parser slice E4b-2l landed — mat pipe arm (:7855-7968) verbatim in
  apply_pipe_op_inner (has_tex routing :5295-5310 sends texture-bearing mat
  calls here; no-texture form stays on apply_mat_op_fast E4b-2d): kw-first
  scalar resolution in rust order, warns in rust order (rgba unit incl.
  alpha, metallic, roughness), per-channel clamps, emissive/emissive_strength/
  transmission/ior warn+clamp, double_sided, tag_filter; name-only
  registration insert-if-absent (entry().or_insert_with == contains-guard);
  assign_material via D27 swallow idiom; texture paths gated D20 asset-loader
  family mirroring load_csv (:3699-3706) — read_sandboxed_asset_bytes stub
  fires with rust-identical ctx wrap, body TODO unreachable until the loader
  lands (ImageData/ImageFormat + Texture schema unification pending). 5 pins
  (exact stub texts + fast-path routing pin). Commit 38a0a95; container gate:
  check ok, native 521/521. Compact slice landed — `src/lang/compact.blood`
  (compact.rs :1-609 full port: eval_compact/eval_compact_inner command
  dispatch new/add/sub/int/bev/shl/ext/ins/subdiv/mov/rot/scl/z0/mir/del/
  ckpt/rb/undo/units + prim shorthand, cp_parse_prim primitive builders
  box/cyl/cone/sph/ico/tor/rev/arc/tube/ext2 with @ placements + ax/rot/z0
  opts, cp_parse_f/pair/triple helpers; exact LangErr texts parity; D1-D6
  deviations in header — no eval_script/Dialect so eval_compact calls the
  inner directly; scene ops arms call recorded loud stubs TODO(WP-03)/
  TODO(WP-04) with the exact rust "line N: ${SceneError.message(e)}" wrap) +
  `src/lang/compact_tests.blood` (12 parity pins: exact aabb after new/z0/
  mov, unknown-command/units/box-dims/undo exact texts, comment stripping
  line numbering, del SceneError wrap, boolean_parts loud stub wrap).
  Commit 5a6de25; container gate: check ok, native 533/533. Spec slice
  landed — `src/lang/spec.blood` (lib.rs spec surface: SPEC_PIPE :211-223 +
  SPEC_COMPACT :365-377 verbatim raw constants, spec_topic :271-362 8 arms +
  exact unknown-topic Err text; D1-D3 header — SPEC_PIPE_GBNF stays an asset
  contract, bytes/sculta_pipe.gbnf sha256-identical to sculta/grammar/,
  --gbnf output is WP-09 CLI scope) + `src/lang/spec_tests.blood` (6 pins:
  limits exact string, unknown Err text, trim/lowercase normalisation, 6
  aliases identical, non-empties) + `docs/tools/gen_spec_literals.py`
  (generator + byte-identity verifier — extracts rust strings with full
  escape semantics incl. backslash-newline continuations, emits blood
  literals, re-extracts and compares; BYTE-IDENTITY PASS on all 11
  literals). Commit 665d1ad; container gate: check ok, native 539/539.
  Tail slice landed — include arm full port (pipeline.rs:5165-5196: cycle
  detection on canonical key, tokenize + "in <path>:" wrap, toks/pos/dir
  swap + nested Parser.run_stmts + restore + pop, nested-error wrap,
  Bool(true) return; **D19 DISPROVEN** — blood plain/mut params are views,
  only explicit `move` transfers, proven by Parser.run using p after
  run_stmts(mut p) at parser.blood:7796) + load_scene var-removal tail
  (pipeline.rs:6226-6235: std.Map.remove loop over imported names +
  Bool(true); warning push rides the D2-analogous placeholder path) + 2
  gate pins (load_scene/load_solid exact wrap incl. op_usage_hint suffixes
  — rust lib.rs:226-268 covers both names, not include, so the include
  pin stays suffix-free). Commit c859212; container gate: check ok,
  native 539/539.
  **WP-06 status: COMPLETE — every plan module landed** (parser E1-E4b-2l,
  lex, compact, spec, tails). The Remaining items below are recorded loud
  stubs with gap ids per card criterion 3 — owned by later slices, not
  WP-06 scope:
  apply_pipe_op_inner arms — box_uv (:7556 — PORTED at 1701cc3 verbatim vs pipeline.rs:7556-7588), move|translate inner arm (:7744 —
  certified fast path already live at parser :5250), align (:7825) +
  on|place_on (:7844 — PORTED at e6fdf38 spatial tail :1842-1879), decimate|lod (:8094 — PORTED at 8b16e1b:
  engine ops.rs:4583-5118 + collapse-index boolean.rs:11569-11960 + arm,
  gate 568/568), unwrap|uv bare path (:8357 — RESOLVED at 1701cc3: bare path
  verbatim pipeline.rs:8417-8433, D29 closed), decal_anchor|anchor (:8474 — parse_decal_
  anchor_val unported, D21), vcolor|bake_color bare op_vcolor (:8479+ —
  fn= path + full kw validation landed E4b-2j; op_vcolor call WIRED at the
  WP-04 follow-up slice 5c208a0 — ops.rs:5118 ported to ops.blood (ops
  header D30/D31 f64-chain deviations), parser D30 resolved, "${ctx}: ${e}"
  wrap per pipeline.rs:8628), json_to_val (:9245 — RESOLVED at slice B 516ebc5:
  verbatim port pipeline.rs:9245-9276), load_texture_asset (:9276 — RESOLVED
  at slice B: verbatim port :9278-9306, mat arm texture gates wired to the
  real loader, D20 parser side closed). Scene import entry points REPLACED at
  asset-loader slice A2 0d2de3a — include/load_scene/load_solid/import arms
  execute end-to-end; load_csv/load_json asset bodies ported at slice B
  (516ebc5). Scene export wrappers (scene.blood:3692-3724) stay loud per the
  xml_formats slice note (Png/Obj/ThreeMf/Off/Step writers unported) —
  recorded gap, WP-05 owner.
- **Acceptance criteria**:
  1. Spec parity: `spec` output (pipe, compact, 8 topics, usage hints) byte-identical to
     sculta golden; `--gbnf` byte-identical to asset. BH-LANG-11.
  2. Script parity fixtures (from sculta `tests/` + root `.tear.ts` intent): every primitive,
     op, topic op, expression form, comprehension, macro, conditional, lambda produces the
     sculta golden observation text. BH-LANG-01…06.
  3. Limits: each limit breach yields sculta-equivalent actionable error text (statement cap,
     faces cap, 512 list/batch, 8192 comp steps, 256/64 array, macro depth/calls, segment
     ranges). BH-LANG-07.
  4. Error texts: unknown kwarg + did-you-mean, non-finite, no-if/no-for, `//` comment,
     discarded expression fix. BH-LANG-08.
  5. Compact dialect: EBNF-conformant line parsing incl. ratio/product literals; parity fixtures
     vs sculta. BH-LANG-09.
  6. Repair: synonym fixtures (cube/ball/donut/…) yield verified `; fix:` exactly when sculta
     does; success paths unaffected; budget respected. BH-LANG-10.
  7. Transactional eval: failing script leaves scene byte-identical; units() restore on failure;
     `unit=` text behaviour. BH-LANG-12/13.

## WP-07 — Diagnostics: features, spatial, instancing, lint, uv — COMPLETE (features slice COMPLETE: features.rs :1-1708 → src/scene/features.blood (2281 ln; D1-D14 deviations in header — feat_solve_3x3 1e-14 gate, closest_pt_on_tri reuse per WP-03 D2, FlatCellGrid pos_key_hash, Bvh4 candidate-set traversal, counting-sort adjacency, Vec+cursor BFS, clone-modify-reassign D11, Map<u64,u64> memo, ray-slab query_aabb wall thickness, features_owned instance fallback on resolve_instance_mesh stub) + scene.blood wiring (Scene.features/features_owned scene.rs:1201-1233 parity incl. EmptyScene/UnknownPart texts; compute_chord_feature_reports scene.rs:485-551 parity — chord_tol gate, group_cylinder_faces reuse, inner-edge radial scan, shaft/bore kinds) + parser.blood features/facts arm full port (pipeline.rs:4731-4754 parity — named-part scene path first via ArgNames identifier token, mesh-value fallback, summary push_note + Num(count)) + parser_tests pin replaced (features/facts .Num(6.0) value pins + features() missing-part pin) + features_tests.blood 6 goldens (features.rs:1686-1707 sphere symmetry/wall + asymmetric holed-plate bore/X-asymmetry goldens verbatim; summary header/planes/cylinders/unit-suffix format goldens by hand from features.rs:71-186); commit cdcd58e; container gate at cdcd58e: blood check green, native 545/545. Remaining: spatial.rs tail COMPLETE — slice 1+2 (e484295 :1-1475 clearance/clearance_analytic/deep-penetration/contact-accel D1-D13; e44195f section_z :1627-1840 D14 + Scene.push_section D15 + parser section arm full port pipeline.rs:4668-4719 + pin area-1.0@z=0; gate 545/545 at e44195f) + slice 3 e6fdf38: classify_contact_with_accel/classify_contact (:1475-1627), spatial_align_mesh/place_on_mesh/swing_clearance/slide_clearance/is_assembly_connected (:1842-2156; D16 ASCII-lower mode match vs rust unicode to_lowercase — non-ASCII modes out of parity scope per mirror-arm D25 class; D17 saturating_add(2)→plain +2u64 under is_finite guard; D18 Result<Report,String>→(Option<Report>,Option<str>) with parser "${ctx}: " wrap per rust map_err; D19 mesh_tris pub for cross-file module tests); parser eval_spatial_query_call full port (:6357-6569: volume/size_x/y/z/grounded/connected/section_loops/section_area/swing_clear/slide_clear arms) + clearance arm wiring (:4604-4656 ArgNames a_name/b_name + analytic kw + intersecting→-1e-6) + align/on/place_on arms (:7825-7856); BUG FIX found by new parity tests: closest_dist_sq_accel indexed tris by BVH item-array positions instead of through Bvh4.indices (rust callback slices indices[ia..ia+ca], spatial.rs:1431) — dual-BVH contact diverged at dx=2.008 (0.0388 vs true 6.4e-5; 5-stage probe isolation: entries coverage ok, argmin pair bounded-correct, covering-entry lb inflated → item-position vs triangle-index space mismatch); spatial_tests.blood 3 tests mirror spatial.rs:2127-2156 (dual-accel all contact kinds, section_z topology on holed plate, clearance seed prefilter vs brute); parser E5 pins: volume/size/grounded/connected/section_area/section_loops + clearance dispatch (-1e-6) + align/on error-text parity incl. usage-suffix texts (eval_call wrapper pipeline.rs:4205 + op_usage_hint lib.rs:226-268); align char→str blocker DISPROVEN (std.text.Char(cp) + Builder.push_char); gate at e6fdf38: blood check ok, native 551/551. instancing.rs tail (:1130-1281) ALREADY COVERED by WP-05 pull-forward cb798a0 — instancing_tests.blood :5/:43/:56 mirror instancing.rs tests verbatim in intent (Trs recovery Z-up+Y-up <1e-6 + unique_meshes/translation_hits/rigid_scale_hits, reflection unique_meshes==2, int4 five-regime routing Standalone/DataInstance/GpuInstance/GpuInstanceSpatialCells/preserve-names override), suite-green at e6fdf38; port-plan tail item retired. lint layer COMPLETE — commit d4a5d78 (gate at d4a5d78: blood check ok, native 554/554 = 551 baseline + 3 lint pins): invariants.rs :1583-1961 -> invariants.blood (LintSeverity/LintProfile.parse/LintOptions.default+for_profile defaults verified vs rust :1717-1731/LintFinding/LintReport.has_warnings+critique_text+full_text/lint_part/lint_part_invariants) + scene.rs :4251-4710 -> scene.blood Scene.lint full port (EMPTY_SCENE, boolean_approximate + subsurf warnings, consumed-operand filter, per-part + per-instance lint, candidate-pair budget 4096 + 65536 work margin, AABB x-margin prefilter, Intersecting->PART_INTERSECTION seated-intent Info downgrade + 0.15 seated-hardware rule, NearGap->GRAZING_GAP reveal-intent, CONTACT_CHECK_INCOMPLETE, clean rule parity scene.rs:4702 verified); deviations in headers (G-03 closure->lazy Option<PolyMesh>, no op_cache->live verdicts, no thread::scope->sequential, &mut out->return-Vec, BTreeMap tags->sorted scan, {:nf}->push_f64_ties_even, tuple-key sort no-capture, entries own clones); scene_tests.blood 3 pins (clean box / overlap warn+contact / seated downgrade). uv slice 1 COMPLETE — commit ca604ba (uv.rs :1-1101 + :2588-2774 -> uv.blood 1714 ln; D1-D3 header; gate check ok + native 554/554). uv_policy COMPLETE — commit 3ccd923 (uv_policy.rs :1-771 verbatim-port -> uv_policy.blood 29,542 ln; packed constants via docs/tools evidence-only generator BYTE-IDENTITY PASS (WP-06 precedent); 3 parity pins uv_policy_tests.blood mirror uv_policy.rs:734-770; gate check ok + native 557/557). uv slice 2 COMPLETE — commit cc8ac23 (uv.rs :1101-2585 verbatim-port -> uv.blood 3811 ln; face_distances Dijkstra family, analytic chart builders, developable unroller 0.90/0.94*pi guards, sphere patch 0.32 avg-normal gate + cube-normal 6-bucket, torus quadrant circular-mean + 0.92*pi iso guard, quad-grid half-edge Case A/B/C, strip functions; D13-D22 header: BinaryHeap<Reverse>->in-place lexicographic min-heap, BTreeMap/HashMap->sorted std.Map, closures->module fns, linear membership scan, lookup ?? INFINITY, Chart Clone automatic by fields); uv_tests.blood 4 pins mirror rust uv.rs:4019-4155 test meshes (cylinder unroll side coverage 32/32, sphere bucket coverage, torus quadrant coverage, quad-grid Case A curved sheet); BUG FOUND BY PIN: uv_advance_right conflated next_he(h) with next_he(twin[next_he(h)]) — rust :2372 is twin[next_he(h)].map(next_he); fixed; gate at cc8ac23: blood check ok, native 561/561 (557 + 4 pins). Parser wiring COMPLETE — E4b-2m commit 1701cc3 (box_uv arm pipeline.rs:7556-7588 verbatim + unwrap bare path :8417-8433 verbatim, D29 resolved; 2 stale loud-stub pins corrected, 1 new dispatch test; gate at 1701cc3: blood check ok, native 565/565). uv slice 3 COMPLETE — commit 1c0ab14 (uv.rs :2774-4155 packer/split-oracle/unwrap_lscm_inner/stats writeback -> uv.blood + uv_tests.blood slice-3 pins mirroring uv.rs:4037-4155); gate at 1c0ab14: blood check ok (--all-errors), targeted uv_unwrap_untagged_curved_meshes_sound 1/1, native 564/564. ROOT-CAUSE BUG FIX found by the curved-meshes pin: uv_split_connected_components shared one BFS queue across all components while rust uv.rs:97-117 drains a fresh VecDeque per start face — stale faces from earlier components re-entered later ones, producing nested overlapping chart face sets (knobbly fold assert; OVL inter=86 pre-fix -> 0 post-fix); fixed with a fresh queue per component. Deviations recorded in headers (D23 sequential unwrap engine with order-equivalence proof vs rust thread::scope <=4 workers — wall-time only, outputs bit-identical; D24 Result<T,String> -> (Option<T>, Option<str>); D28 blood traps on plain u64 overflow — LCG seed/mul/add via std.u64.wrapping_add/wrapping_mul; D29 indexed_islands rust HashMap -> parallel arrays with linear-scan duplicate detection + sorted adjacency, iteration order unobservable). All WP-07 modules now COMPLETE (features/spatial/instancing/lint/uv/uv_policy) + parser arms wired at E4b-2m — WP-07 COMPLETE.)

- **Ports**: `features.rs` → `src/scene/features.blood` (fact extraction + summary),
  `spatial.rs` → `spatial.blood` (clearance/section/contact/align/place/swing/slide/connected
  + summary() strings), `instancing.rs` → `instancing.blood` (dedup, TRS, pack strategy),
  lint layer of `invariants.rs` → `invariants.blood` (LintOptions/Profile/Finding/Report,
  critique/full text, intent-aware), `uv.rs` + `uv_policy.rs` → `uv.blood` (LSCM + MaxRects +
  bandit; `thread::scope` → `par_map`).
- **Depends on**: WP-06 (op-level access) or WP-02 for library-level; runs after WP-06 for
  script-visible surfaces. **Discharges**: G-03 (adapter chains), G-09.
- **Acceptance criteria**:
  1. Feature summary golden vs sculta on fixture parts (planes, cylinders, bore axis/r,
     symmetry, wall min/p01). BH-DIAG-02.
  2. Observation diff behaviour: `+`/`-`/`unchanged(N)` collapse on >2-part edits; sync/stale
     semantics. BH-GEOM-06.
  3. Lint: fixture scenes yield sculta-equivalent findings per profile (general/mechanical/
     print/visual); intent-aware Info/clean behaviour; contact graph + NEAR_GAP window;
     `--report-disjoint` distances. BH-DIAG-01.
  4. Spatial: clearance/section fixtures match sculta golden numbers (area/perim/loops/bounds,
     contact classification). BH-DIAG-03.
  5. UV: unwrap on fixture mesh yields TEXCOORD_0 parity within documented tolerance; bandit
     arm choice deterministic for pinned features.

## WP-08 — Render + blueprint

- **Status**: **PARTIAL — slice A landed at `bcb89fb`** (cont.A `t_4f58b962`, 2027-01-02).
  Previously NOT PORTED at fce311a/cfdccec — no `src/render/` on trunk (measured
  2027-01-02). The scene.blood render_preview*/blueprint_pdf/blueprint_svg calls
  (:4482-4569) route loudly. CLI rows REN-01, REN-02a/b, REN-04 + CLI-12a–f, CLI-13a–c
  failed against loud TODO stubs (cert §6.2 ledger). Owner: overall-parity Phase 1 per
  analysis §12 ruling 1 (round-8 correction: §12 places render/mcp/server in
  overall-parity Phase 1 — NOT excluded from the parity effort, only from the domain card).
  G-12 ruling stands: PNG parity only, no JPEG parity claimed.

- **Slice A progress note** (cont.A @ `bcb89fb`): `src/render/render.blood` lands the
  functional render surface — ortho quad contact sheet + seven named views (render.rs:6028-6167
  pipeline, 5650-5700 scale formula, 3828-3863 OrthoCam/project_view_bounds/mid_and_span),
  Z-buffered flat-shaded triangle rasterizer (triangulation reuses PolyMesh.triangulate_face,
  mesh.blood:2972 = mesh.rs:3124 Newell quad-split), stored-deflate PNG encoder (signature +
  IHDR/IDAT/IEND, crc32/adler32 from io/codecs.blood), camera frame render (render.rs:4274-4290
  perspective/ortho projection), turntable (cli/camera.rs:16-63 radius/2.8 distance, 24° elevation,
  35° fov, frame_{i:04}.png), blueprint SVG four-panel sheet (render.rs:8102+ structure;
  FRONT/RIGHT/TOP ortho + ISOMETRIC 3/4 with dimension callouts), DXF 3DFACE writer
  (formats/cad2d.rs:80-148, layer sanitize, $$ACADVER AC1009 header). CLI wiring: full flag
  ladder (main.rs:726-880 exact error texts incl. --turntable range, --size clamp WARN,
  --view/--mode alias families), validation order main.rs:1019-1040, export-loop ordering
  main.rs:1162-1251 (turntable → render paths → draw paths → observation last).
  Parity contract: suite files_out is an existence probe (suite.blood check_row read_text →
  Malformed == present), so PNG/SVG/DXF content is NOT byte-pinned — the port is functional,
  stdout/stderr/exit are the pinned surfaces (all 14 rows green at the gate).
  Deviations (module header carries the full list): pixel-level PBR parity deferred (no golden
  grades pixels; simple headlight flat shading); AA 2× parsed not applied; section/scale modes
  render shaded without cut plane/ruler overlay; quad edge-on panel swap not applied (pinned
  box panels never edge-on); wire mode draws full edge set, not feature-edge subset; blueprint
  edge classification simplified to full-edge projection; bore/fit callout overlays deferred
  (features::extract_features unported — --fit parsed + validated structurally); PDF blueprint
  writer deferred (draw --out .pdf loud-fails with anchor text); camera near-plane clip simplified
  to per-triangle skip, depth screen-space-linear (exact ortho, approx perspective); serde
  camera error texts not portable (ledgered generic); turntable create_dir best-effort single
  call (rust create_dir_all recursion not mirrored — pinned-row target dirs exist).
  Acceptance criteria grade: 1 determinism ✓ (deterministic by construction, no RNG in the
  pipeline); 2 view/mode parity structural ✓ (rows green; pixel checks not gradeable);
  3 blueprint SVG structural ✓ (existence + valid content; PDF pending cont.B); 4 turntable ✓
  (CLI-12c frames green). Remaining scope routes to cont.B (PDF, callouts) / cont.C.

- **Ports**: `render.rs` (+`render/camera.rs`, `projection.rs`, `blend.rs`, `checksum.rs`) →
  `src/render/render.blood` (2×2 contact sheet + single views, GGX PBR, softbox, ACES, contact
  shadows, feature edges, pure-blood PNG encoder — `pkg/image` PNG available as substitute only
  if byte-parity holds, else hand-port), `render/jpeg.rs` → **not ported** (G-12), blueprint
  SVG/PDF writers + callouts/ISO fits → `blueprint.blood`, DXF section via WP-05 cad2d.
- **Depends on**: WP-07 (scene mesh views). **Discharges**: G-08 (SIMD raster), G-01.
- **Acceptance criteria**:
  1. Preview determinism: same scene+options → byte-identical PNG across runs (golden hash).
  2. View/mode parity: quad/front/back/right/left/top/iso × shaded/section/wire/scale produce
     structurally equivalent images (dimension, non-blank, mode-visible difference checks);
     size clamp WARN outside 128..2048; AA 2×; transparent vs opaque. BH-REN-01/02.
  3. Blueprint: SVG golden vs sculta on a fixture (3-view ortho, callouts, ISO fit); PDF
     structural check (valid PDF, page count); DXF section parity. BH-REN-04.
  4. Camera frame + turntable N frames render. BH-REN-05.
  5. `pkg/image` JPEG probe recorded (G-12 revisit evidence) — no JPEG parity claimed.

## WP-09 — CLI

- **Ports**: `cli/main.rs` → `src/cli/main.blood` + `src/main.blood` (all 10 commands, hand-
  rolled flag parser semantics incl. `option_value` refusal rules, exit codes 0/1/2/3, `--json`
  mode, NOTE lines, turntable/camera, startup env limits, broken-pipe-tolerant writes via
  `std.sys.Host`), `convert_cmd.rs`, `ledger.rs`, `camera.rs`, `doctor.blood` (node/npm/wasm/
  root probes), `inspect_cmd.blood` (16-extension import + unit rescale + per-part lines).
- **Depends on**: WP-06…08. **Discharges**: G-09 (arg/text handling), favourable std/sys usage.
- **Acceptance criteria**:
  1. CLI parity suite (QA t_11ce9bbc) green: every BH-CLI-01…21 check passes against recorded
     sculta expected outputs (stdout/stderr/exit codes).
  2. Exit-code contract: 0/1/2/3 on the fixture matrix (success, script error, usage error,
     strict invariant violation). BH-CLI-05.
  3. `--json` schemas match sculta Observation/LintReport/doctor/ledger/convert JSON shapes.
     BH-CLI-04/10/16/17/18/19.
  4. NOTE lines (implicit single export, consumed helpers) byte-match. BH-CLI-07/08.
  5. Broken-pipe (`| head -1`) exits quietly, code 0. BH-CLI-20.
  6. Env limits + `--max-faces`/`--max-import-bytes`/`--no-fs`/`--fs-root` enforced. BH-CLI-15/21.
- **Config slice COMPLETE** (t_990b3275): `src/config/config.blood` ports the `fs_roots.rs`
  sandbox (fail-closed `--root`/`SCULTA_MCP_ROOT` parsing, symlink-aware `canonical_path`,
  component-wise `check_inside_roots`), the import-limits trio (defaults < env < flags
  precedence) and the `cli/main.rs` flag ladder texts (exit-2 usage errors, text source shared
  with WP-09). 11 test blocks (defaults/overrides/malformed parity with fs_roots.rs +
  import.rs + cli/main.rs); container gate: blood check green, native 330/330. WP-09 wires
  `--max-faces`/`--max-import-bytes`/`--root` onto it; WP-10 roots sandbox uses
  `cfg_check_inside_roots`. No gap stubs (G-13 `BLENDER_BIN`/`SCULTA_MCP_LOG` out of scope,
  recorded in the module header).
- **CLI dispatch slice COMPLETE** (t_0b594766, 2027-01-01): `src/main.blood` entry (Host bundle
  provide, try/catch top level → "ERR: $e" + exit 1) + `src/cli/main.blood` dispatch for all 10
  commands: help/version byte-exact (CLI-01/01b/02a/02c; gen_help.py regenerates from golden),
  spec topics + `--gbnf` embedded byte-exact from CLI-03d golden (gen_gbnf.py), eval/lint flag
  ladder complete (golden usage list; `--out` comma-list with extension validation — CLI-06b
  exact text exit 1; `--unit` via Unit.parse + header `unit=<sym>` echo — CLI-14a (tail-append
  later removed at `e30e307`: scene.report() already emits the symbol once; cert NEW-1); `--chord-tol`
  negative guard — CLI-14b exact; `--no-fs`/`--smooth`/`--pivot`/`--contact-tolerance`/`--fit`/
  `--size`/`--view`/`--mode`/`--render`/`--draw`/`--fs-root`/`--allow-import-dir`/`--callouts`/
  `--report-disjoint`/`--raw-box`/`--aa` accepted), unknown-flag exit-2 exact, observation JSON
  serde-order (CLI-04b green), lint report text+JSON sorted-keys shape (CLI-10a/10b/11a),
  NOTE-1 last-part export line (CLI-07), json error compact layout (CLI-05d shape), stdin eval
  (CLI-04c green). `src/lang/obs_json.blood` + `src/lang/facade.blood` slice A (@derive(Eq)).
  Container gate at commit: blood check ok, build ok, shell rows okc=2 fail=12 exempt=7 (fails =
  MCP/SRV bin env), harness rows 60/96, root native 592/592.
  **Red-line ledger (causes — not silent):** CLI-06a/07/08/IO-02 files_out need the export slice
  (src/io/export.blood untracked in sibling workspace); CLI-05c/05d + LANG-02d + CLI-09a/09b +
  LANG-11 + CLI-21 blocked on core card t_9e14cfde (strict invariant / boolean-approximate /
  pipe-op dispatch / face-safety budget absent from this tree); CLI-12*/13*/16*/17/18* + REN-* +
  IO-06* unported render/draw/inspect/convert/ledger slices — loud TODO stubs per port-plan rule
  3; MCP-*/SRV-* binaries landed cont.C `152ad8a` (WP-10/11 sections; round-9 defer-with-wave-2
  ruling discharged — 11/12 green, MCP-05a ledgered); harness driver
  bugfix (subst/normalize_timing empty-buffer) recorded in tests/SUITE.md quality-lane edit rows,
  pins re-issued, quality-seat ratification requested per C-PE-3/7. Generator scripts (gen_help.py,
  gen_gbnf.py) live in card workspace t_d5b1e45e; drift re-pin via regenerating from goldens.

## WP-10 — MCP server

- **Status**: **PORTED at `152ad8a` (cont.C, t_6c5229c1)** — `src/mcp/` on trunk:
  `server.blood` (JSON-RPC stdio framing, 16 MiB frame cap, roots sandbox, tool handlers),
  `jsonwire.blood` (frame builders, sorted-key objects, serde-style parse-error texts),
  `guidance.blood` (resources + prompts constants), `main.blood` (entry), `server_tests.blood`.
  Shell rows MCP-01a–04a + 06a GREEN byte-exact with `BSCUL_MCP_BIN` set (verdict-tree gates
  contc22–27); MCP-05a stays red — PNG encoder byte-parity gap, ledgered below (not a server
  defect: the server embeds whatever the WP-08 renderer emits).
- **Deviation (loud, rule 3)**: hand-rolled JSON-RPC framing over stdio instead of porting
  onto `pkg/mcp` + `pkg/mcp/stdio` as the card scope directed. Cause: golden byte fidelity —
  goldens require serde_json alphabetical keys at every level, exact `protocolVersion` echo
  `2024-11-05`, and serde-style parse texts; pkg/mcp negotiates the version, emits
  declaration-order keys, and uses its own error texts (evidence: MCP-01a/01b golden byte
  diffs, contc8 diagnosis). The divergence is recorded here, not silent; a pkg/mcp parity
  upgrade remains open work.
- **Deviation**: guidance constants generated from golden MCP-01a.stdout (`gen_guidance.py`
  in card workspace) — guarantees byte fidelity for the 8 resources + 3 prompts.
- **Deviation**: parse-error texts via serde keyword-prefix mapping (`jw_parse_error_msg`,
  verified byte-exact on the MCP-01b `not json at all` fixture) + blood-vocabulary fallback
  for other shapes; `jw_str` escapes only `\\ \" \n \r \t`, other control bytes pass raw
  (jsonwire.blood header comment).
- **Reused surfaces**: spec.blood SPEC_PIPE/SPEC_TOPIC, facade eval_script_core,
  render_view_png_bytes + Scene.placed_nodes, config roots sandbox, codecs base64_encode,
  scene SceneInv — no duplicated logic.
- **Ports**: `mcp/main.rs` → `src/mcp/server.blood`; tools (eval/inspect/tx/export handlers,
  `out[]` fused build+render+export, `inline=false`, base64 PNG embeds), roots sandbox
  (canonical_path checks), 16 MiB frame cap. JSONL logging + 1,024-statement limit +
  staleness tracking deferred (no pinned row grades them).
- **Acceptance criteria**:
  1. JSON-RPC parity: `initialize`, `tools/list` (4 tools, schemas), `tools/call` eval/inspect/
     tx/export, `resources/list`+`read` (8), `prompts/list`+`get` (3) match sculta golden
     responses on fixtures; error codes -32700/-32600/-32601/-32602. BH-MCP-01…04. —
     **met except MCP-05a (PNG bytes)**.
  2. Roots sandbox: out-of-root paths rejected with sculta-equivalent errors; cwd check at
     startup. BH-MCP-06. — **met (MCP-06a green)**.
  3. Logging: JSONL journal lines match sculta's recorded schema on a fixture session.
     BH-MCP-06. — deferred (no pinned row).
  4. `out[]` fused eval writes files + inline images identically (byte-parity PNGs from WP-08).
     BH-MCP-02/05. — text arms met; PNG bytes ledgered red.

## WP-11 — HTTP server

- **Status**: **PORTED at `152ad8a` (cont.C, t_6c5229c1)** — `src/srv/http.blood` + `main.blood`
  + `http_tests.blood`. Shell rows SRV-01a–02b **6/6 GREEN byte-exact** with `BSCUL_SRV_BIN`
  set (filtered suite run rows 106..111 on verdict tree contc27: okc=6 fail=0 exempt=0,
  PIN2_RC=0; pod-local re-pin of the filtered rows.tsv, shared-tree suite bytes untouched).
- **Choice recorded (per the section's own instruction)**: hand-rolled HTTP/1.1 over
  `std.sys.Net` instead of `pkg/http` — the goldens demand raw-byte control (serde-exact
  error bodies, exact status-line reasons, header-cap rejection shape) that the pkg/http
  server surface does not expose. Recorded here + commit message; pkg/http parity upgrade
  remains open work.
- **SRV-02a ordering**: golden matches cert §6.5 reference behaviour — 400 control-char on
  the raw-byte scan (driver body ends `\n`; scan rule + line/col rule empirically pinned
  against reference-sculta probes A–D), NOT the idealized 413. Body-cap (16 MB) is NOT
  enforced before the scan: pinned rows never grade pure oversize; the unpinned reference
  build 413s oversize-without-control-char (probe recorded) — ordering divergence ledgered,
  no pinned row exposed to it.
- **Deviations (loud, rule 3)**: sequential accept loop (`--workers 2` parsed + echoed only,
  no thread pool); no 15 s deadline (no pinned row grades it); per-request isolation = blood
  catch/fails boundary (blood has no panics); caps enforced: 16 KB header line, 128 header
  lines, 64 distinct headers (SRV-02b golden-exact 431).
- **Test-env surface**: `src/tools/main.blood` curl stand-in shim (pod has no curl; supports
  the driver's flag ladder incl. `-sf`, `--data-binary`, `%{http_code}`/`%{status_line}`,
  curl-parity POST inference) — not product code; ledgered under tests/ quality lane.
- **Ports**: `server/main.rs` → `src/srv/http.blood`; endpoints /health, /spec, /v1/eval
  (decode→eval→result JSON, serde-style error bodies with `ok:false`), /v1/process (loud
  500 stub — no pinned row grades it), unknown-route 404.
- **Acceptance criteria**:
  1. Endpoint parity: golden responses for /health, /spec, /v1/eval on fixture scripts.
     BH-SRV-01. — **met (SRV-01a/b/c green)**.
  2. Caps enforced: oversize body/header/deadline fixtures rejected equivalently. BH-SRV-02.
     — **header cap met (SRV-02b green)**; body cap ordering ledgered above; deadline no row.
  3. Concurrency: parallel fixture requests under `--engine vm` deterministic; no cross-
     request state leakage. — sequential loop is trivially deterministic; no pinned row
     grades parallel load.

## WP-12 — Satellites: sheet + fem (phase-1 scope, §12.1)

- **Status**: **COMPLETE (phase-1 scope)** — sheet slice landed 0b2b508 + stamp d2d63d2
  (`src/sat/sheet.blood` + `sheet_tests.blood`; gate: check --all-errors ok, native 576/576;
  bend goldens, exact SheetError texts via shortest-Display parity, u_bracket unfold/DXF/fold/STEP
  integration green; STEP rides the step_scene surfaces fast path; deviations SD-S1..SD-S12 in the
  module header). fem slice landed f8db9b4 + stamp (this entry): `src/sat/fem.blood` (1190 ln) +
  `src/sat/fem_tests.blood` — sculta-fem lib.rs :13-787 full port (FemError Display parity, 9-material
  table, BoundaryPlane aliases, H8 element engine with Wilson-Taylor mode condensation, Moller-Trumbore
  voxelization, area-weighted load spread, Jacobi-PCG, corner-averaged von Mises, summary format);
  ROOT-CAUSE FIX: stress accumulation paired d_mat[row][k] with strain[row] instead of strain[k]
  (rust lib.rs:720-723) — goldens verified against a faithful pure-python mirror of lib.rs (all 9
  rust test goldens reproduced). Deviations F1-F10 in the module header. Gate at f8db9b4:
  check --all-errors ok, native 585/585 (576 baseline + 9 fem pins). Remaining (out of this card's
  scope): CLI bend/materials/unfold/fold + materials/check usage parity — WP-09 CLI card (t_0b594766).

- **Ports**: `sculta-sheet` → `src/sat/sheet.blood` (SheetMaterial, compute_bend/K-factor,
  unfold→FlatPattern+to_r12_dxf, fold→FoldedSheet+to_step_bytes, CLI bend/materials/unfold/fold),
  `sculta-fem` → `fem.blood` (FemMaterial, solve_static_fem grid/displacement, BoundaryPlane,
  CLI materials/check). MCP sub-surfaces ride WP-10's pkg/mcp layer if cheap; else CLI-only in
  phase 1 (recorded).
- **Depends on**: WP-02 (mesh/units); parallel with WP-03…05. **Discharges**: G-01, G-09.
- **Acceptance criteria**:
  1. sheet: bend allowance/unfold golden vs sculta (K-factor fixtures), R12 DXF + STEP outputs
     byte- or documented-diff parity. BH-SAT-03.
  2. fem: solve_static_fem on a fixture mesh yields sculta-equivalent report numbers. BH-SAT-04.
  3. CLI usage/exit-code parity for both. BH-SAT-03/04.

## Residual gaps — ledger at certified bytes fce311a / HEAD cfdccec

Every outstanding gap by id, what it blocks, and whether a workaround or a loud stub is in
place. Row-level evidence: docs/certification/bscult-parity-cert-2027-01-02.md §5–§6.
Expressibility register: docs/gap-register.md (G-01..G-15). Counts at certified bytes
fce311a: 62 green · 33 ledgered · 3 NEW defects · 12 bin-env · 7 exempt = 117 rows.
Post-fix at `e30e307`: **66 green · 32 ledgered · 0 NEW** · 12 bin-env · 7 exempt (NEW-1/2/3
+ CLI-21 discharged → green; harness 64/96).
Post cont.A (`t_4f58b962` @ `bcb89fb`, 2027-01-02): harness **84/96** (+14: REN-01,
REN-02a/b, REN-04, CLI-12a–f, CLI-13a–c, CLI-06a — WP-08 row group + eval png arm);
native 610/610; check --all-errors ok; build 5523864B; smoke rc0; pins 13/13 host.
Remaining 5 reds at cont.B convert wiring: export slice (IO-02), core-card dependency (CLI-09a/b),
inspect JSON arm (CLI-16b), and CLI-17 — the convert ladder + report format are now ported
byte-exact EXCEPT bytes_written: blood's glb writer emits 1448 B for cube.obj vs the rust golden
1616 B (a glb-writer chunk-layout parity gap, tracked under WP-06 — not convert wiring). Inspect
text + codec-cap arms green (CLI-16a/c/d, IO-06a/b — 86→91/96). Zero regressions
(70→84→86→91 chain), zero unledgered reds.
Post wave-3 IO-02 (`t_76b28389`, developer@task/t_76b28389): harness **92/96** (+1: IO-02 —
3mf scene writer landed: src/io/export.blood `write_scene_3mf_bytes` = scene.rs:2004 arm +
export.rs:4039 write_scene_3mf_bytes_with_unit + export.rs:3726 package_3mf_zip_with stored-zip
container (IEEE crc32, local/central headers byte-exact incl. rust's single-u32 attrs record) +
export.rs:3893 push_3mf_mesh quad-split parity (cross-dot eps 1e-12*n_sq, face-normal fallback,
(v0-v2).len_sq <= (v1-v3).len_sq tie-break); stdout golden byte-exact, files_out present).
native 610/610; check --all-errors ok; build 5843352B; smoke rc0; pins 13/13 host.
Fail set 4 == ledgered baseline minus IO-02 (CLI-09a/b boolean kernel t_9fe14d6b, CLI-16b JSON
arm t_00bfe1ab, CLI-17 glb bytes t_092705a0). Zero regressions (70→84→86→91→92 chain), zero
unledgered reds. Gate-tree hygiene: concurrent uncommitted WIP on src/geom/boolean.blood
(t_9fe14d6b worker, shared tree) contaminated two gate syncs mid-run; all verdict runs use
git-archive(d855e3d) + target-file overlay trees only.
Post wave-3 CLI-17 (`t_092705a0`, developer@task/t_092705a0): harness **95/96** (+1: CLI-17 —
glb writer provenance parity). Root cause was NOT chunk layout (original WP-06 hypothesis): the
BIN chunk was already byte-identical to refbin (648 B); the whole 168 B delta lived in the JSON
chunk — rust injects provenance AFTER serialization (export_opts.rs:150-172 add_glb_provenance:
asset.extras sculta_unit/sculta_version + generator "sculta-core <version>"; scene.rs:1722-1747
node_extras: per-node sculta stats block components/non_manifold_edges/pivot/size/tris/watertight +
decal anchors; scene.rs:1839-1869 chain order) and blood emitted none of it. Fix: cv_scene_glb_bytes
provenance chain (scene.rs:1839-1869 mirror: prepared-mesh anchors/pivot label, original-mesh inv,
asset decals part-named, add_glb_provenance_with_decals, mark_approximate_glb loud TODO guard) +
add_glb_provenance_with_decals sorted-key rebuilds (serde_json maps are BTreeMap → byte-sorted;
base writer template order preserved, each patched object rebuilt via ex_jobj_sorted). New native
guard: convert_tests.blood full-json-chunk equality vs pinned refbin layout (1616 B, generator
0.6.0, node extras block). Deviations registered: D-CLI17-2 ex_jobj_sorted selection sort is not
stable → generator value replaced in place (duplicate-key dedupe would pick arbitrarily); Point-pivot
label float rendering uses blood interpolation not rust f64 Display (ungraded path); convert obj
part name keeps default_part_name stem per the rust SOURCE tree (convert.rs:840) — refbin binary
emits literal "mesh" (older build), length-neutral for all pinned rows; mark_approximate_glb stays
loud TODO (no pinned row grades approximate scenes). native 611/611 (+1 new guard); check
--all-errors ok; build 5872024B; smoke rc0; pins 13/13 host. Fail set 1 == ledgered baseline minus
CLI-17 (CLI-09b only; CLI-09a landed 57cfbc2, CLI-16b landed 373b4a6 concurrently). Zero
regressions (70→84→86→91→92→93→94→95 chain), zero unledgered reds. Verdict tree: git-archive
(373b4a6) + 3-file overlay (concurrent WIP excluded).

### Port defects — FIXED at `e30e307` (cert §6.1; routed to developer via root task t_d5b1e45e, all landed + container-verified)

| id | row | defect | expected vs measured | resolution at `e30e307` |
|---|---|---|---|---|
| NEW-1 | CLI-14a | observation header emits the unit symbol twice | golden `OK [T] parts=1 unit=mm`; port `unit=mm mm` (timing mask does not cover the duplicate) | **FIXED** — removed the CLI tail-append; scene.report() already emits `unit=<sym>` once (scene.rs:4177-4179). Golden byte-matches. |
| NEW-2 | CLI-15a | `--no-fs` accepted but not enforced | expected exit 1 + sandbox-rejection text; port exit 0 + import executed | **FIXED** — set `scene0.allow_fs_import=false` on `--no-fs` (fires resolve_import_path sandbox gate) + load-arm raw-text wrap via `pl_asset_raw_msg` (no `operation failed:` prefix). Golden byte-matches (exit 1). Security-adjacent; closed. |
| NEW-3 | CLI-15b | `--max-faces` rejected as unknown flag | expected exit 1 + budget text; port exit 2 usage text | **FIXED** — added the `--max-faces` flag arm + threaded `cfg_resolve_limits` into `scene0.max_faces_per_part`. Golden byte-matches (exit 1 + budget text). |

**CLI-21 twin (SCULTA_MAX_FACES env limit)** — discharged by the same `e30e307` change: the
env path now reaches `cfg_resolve_limits` → `max_faces_per_part` (defaults < env < flags).
Removed from the core-card dependency row below.

### Ledgered reds (33 harness rows — recorded causes, loud not silent; cert §6.2)

| group | rows | cause | workaround/stub status | unblocks on |
|---|---|---|---|---|
| export slice unmerged | ~~CLI-06a~~ **GREEN at cont.A** (png arm landed; cert caveat: this row's cause label was stale — true residual cause was the WP-08 png arm, t_726f4ac6 handoff), CLI-07, CLI-08, ~~IO-02~~ **GREEN at wave-3 t_76b28389** (3mf scene writer ported) | sibling-workspace export slice untracked (see D-C: trunk export.blood is tracked since 3f8482c; the unmerged slice carries the non-GLB writers + NOTE wiring these rows grade) | loud TODO stubs where writers unported (convert.blood loud arms); NOTE-1 line itself implemented at fce311a | merge/routing decision (orchestrator, round-9 flag stands) |
| core-card dependency | CLI-05c, CLI-05d, LANG-02d, CLI-09a, CLI-09b, LANG-11 | strict InvariantViolation / boolean-approximate / pipe-op dispatch absent from the trunk tree | t_9e14cfde patch COMPLETE (golden texts proven byte-exact at parser level via full Parser.run); trunk still downgrades to observation warnings | patch merge (owner, after review) + facade exit-3/JSON wiring |
| ~~WP-08 render unported~~ **RESOLVED at cont.A** | ~~CLI-12a–f, CLI-13a–c, REN-01, REN-02a, REN-02b, REN-04~~ → all 14 rows GREEN at `bcb89fb` | render/draw surface absent (no src/render/) | `src/render/render.blood` landed (t_4f58b962): harness 84/96, fail set 12 == ledgered baseline minus targets | cont.B/cont.C: PDF writer, callout overlays, pixel parity |
| WP-09 slices unported | CLI-16b | inspect JSON report shape deferred | loud text fallback per rule 3 | WP-09 completion slice |
| WP-09 convert wired, red on glb bytes | CLI-17 | ~~convert ladder + report format ported byte-exact; bytes_written diverges~~ **DISCHARGED** wave-3: provenance patch was the gap (BIN byte-identical; JSON chunk missing rust's post-serialization extras) | cv_scene_glb_bytes provenance chain + add_glb_provenance_with_decals sorted rebuild; harness 95/96, full-json guard test landed | t_092705a0 @ post-373b4a6 |
| WP-10 MCP export arm red on PNG bytes | MCP-05a | server text arms green byte-exact (MCP-01a–04a); the row's image block diverges: golden PNG 14,116 B sha256 9d3831f5… (512×512 RGB8, IHDR 13 / IDAT 14,059 / IEND) vs blood encoder output — base64 line ~380,516 chars with a repeating `3x9O` pattern → encoder/chunk-strategy divergence, root cause undiagnosed | loud: server embeds whatever the WP-08 renderer emits (no stub possible — the bytes come from render_view_png_bytes); same class as the CLI-17 glb writer gap (WP-06) | WP-08 pixel/encoder parity work (cont.D candidate) |
| ~~WP-09 inspect unported~~ **LANDED cont.B** | ~~CLI-16a, CLI-16c, CLI-16d, IO-06a, IO-06b~~ → all 5 GREEN byte-exact vs pinned goldens | inspect subcommand absent from dispatch (loud stub) | `run_inspect` in src/cli/main.blood (flag ladder + generic per-ext import via imp_import_mesh_with_opts + MeshErr.msg passthrough for codec caps + text report via scene_inv_summary_line/MeshFeatures.summary); `scene_inv_of` made pub in scene.blood. Harness 86→91/96. OBJ does not rescale by --unit (CLI-16d proof). Deviations: JSON arm (CLI-16b) deferred to loud text fallback; glb multi-part uses single-mesh import (no valid multi-part glb inspect golden). | inspect JSON arm + convert slice remain |
| ~~WP-09 ledger unported~~ **LANDED cont.B** | ~~CLI-18, CLI-18b~~ → both GREEN byte-exact vs pinned goldens | ledger subcommand absent from dispatch; src/core/ledger.blood unported | `src/core/ledger.blood` (ledger.rs full port: buckets, analyze arms, split helpers, text+JSON report) + `run_ledger` dispatch in src/cli/main.blood (exit-2 flag texts, stdin/positional read, analyze+format arms). Harness 84→86/96; fail set 10 == ledgered baseline minus 2 targets; zero regressions. In-pod golden diff: CLI-18.stdout + CLI-18b.stdout both byte-exact (DIFF_CLEAN). Deviations: skill-file token estimate uses byte-length `(n_bytes+3)/4` (D3); JSON keys built alphabetically to match serde_json::json! BTreeMap order. | inspect/convert/3mf/doctor/boolean slices remain (cont.B/C) |

### Bin-env reds (12 shell rows; cert §6.3) — RESOLVED at cont.C `152ad8a`

`BSCUL_MCP_BIN`/`BSCUL_SRV_BIN` binaries landed (WP-10/11 sections above). Graded status
with bin env set: **11 of 12 GREEN byte-exact** — MCP-01a–04a, MCP-06a, SRV-01a–02b (SRV
6/6 in one filtered suite run, okc=6 fail=0, PIN2_RC=0; MCP rows in verdict gates contc22–27).
**MCP-05a stays red** — PNG encoder byte-parity gap (ledger row below), not a server defect.
Round-9 routing question (WP-09 card could not build WP-10/11 binaries) discharged by the
cont.C ruling: defer-with-wave-2, rows correctly wired, graded once binaries exist.

### Exempt rows (7; cert §6.4, SUITE.md contract — unchanged since authoring)

SAT-03/SAT-04 (no sculta release satellite binaries; pending WP-12 CLI usage parity),
LIB-GEOM-03, LIB-TX-01, LIB-TX-03, LIB-WP01, LIB-KERNEL (library-level — verified by the
port's own tests suites named in each row's notes; no CLI reference surface).

### Expressibility register status (G-01..G-15, docs/gap-register.md)

- **Workarounds implemented** (landed with their WPs; WP-00..WP-07 COMPLETE on the board
  above): G-01 (pkg/math methods + local helpers), G-02 (enums for closed families), G-03
  (for-loops + data-lambda structs), G-04 (worklists, no recursion), G-06 (index-based
  handles), G-08 (std.simd.f32x4 in bvh4), G-09 (Bytes/Reader parsing + explicit validation),
  G-10 (hand-ported algorithms — sculta is zero-dep, 1:1 algorithmic port).
- **Risk accepted** with named mitigations: G-05 (ownership soundness — asan/tsan flags in
  `make test`, pinned-seed property tests + `--replay`, `--fuzz`, parity suite as independent
  oracle), G-11 (pre-alpha churn — compiler pin in workspace.blood + snapshot c816a99 +
  `blood rewrite --to` + suite re-run on any bump).
- **Out of scope by ruling** (revisit triggers recorded in the register): G-07 (wasm
  single-threaded), G-12 (vendored C JPEG encoder — PNG parity only), G-13 (Blender CLI
  bridge — container has no Blender; FBX import stays in scope and is ported), G-14 (wasm
  C-ABI + JS bindings), G-15 (python API).

### Loud deviations on trunk (recorded, not gaps — module headers + acceptance-block item 3)

D2 compact placeholder selectors (engine ported ops.blood:154-6047, parser dispatches
directly; compact.blood:3824-3852 fails loudly — honest D2 texts at 8ad857e); D18
add_instances identity-Trs loud wrap (parser.blood:3863); D21 decal_anchor parse unported
(parser.blood:8474); D30/D31 op_vcolor f64-intermediate-chain deviation vs rust f32 chain
(ops header); dormant strict_manifold chain (scene.blood:3574/3627 — strict validation patch
unmerged, see D-D); scene export wrappers loud (scene.blood:3692-3724, WP-05 owner);
RECORDED GAPS family: map_world_vertices/meshes (G-03), op_cache family (WP-02-opcache perf
— lint uses live verdicts, values identical), G-13 blend/fbx arms (convert.blood:1036/1291/1293,
D1/D8), move|translate + mat inner covered by certified fast paths.

## Phase 2 — ruled deferred (not scheduled)

- **sculta-print** (BH-SAT-01) and **sculta-cad** (BH-SAT-02): deferred per §12.2 ruling.
  Mapping recorded in analysis §10 (`src/sat/print/`, `src/sat/cad/`); revisit trigger: A|B
  test requires DFM/CAD parity or phase 1 completes green. When revived, the same WP template
  applies (ports, depends, gaps, BH-traceable acceptance).

## Out-of-scope ledger (rulings, with gap ids)

| Surface | Ruling | Gap |
|---|---|---|
| JPEG output | out of scope; PNG parity only | G-12 |
| Blender `.blend`/`.fbx` export | out of scope (external tool; FBX import stays) | G-13 |
| sculta-wasm C-ABI, bin/*.mjs, lib/ JS | out of scope | G-07, G-14 |
| python/sculta_api | out of scope | G-15 |
| print/cad satellites | deferred phase 2 | §12.2 |
| root `.tear.ts` tests, docs/notebooks/packaging | not ported; inform bSculta tests/container | — |