# src/

Ported bSculta modules, in port-plan order. Status at HEAD `cfdccec` (measured
2027-01-02): `core/`, `geom/`, `io/`, `lang/`, `scene/`, `sat/`, `config/` COMPLETE;
`cli/` PARTIAL (dispatch slice `fce311a`); `render/`, `mcp/`, `server/` not yet present
(WP-08/10/11 unported — see docs/port-plan.md status board).

| dir | contents | WP |
|---|---|---|
| `core/` | math, units, analytic, mesh, invariants, op_cache, selector (+ tests) | WP-01/02 |
| `geom/` | primitives, ops, curves, sketch2d, ttf, deform, bevel_pro, topology, print_facets, bvh4, cdt, boolean, boolean_boxes, remesh, repair, sdf_blend (+ tests) | WP-03/04 |
| `io/` | codecs, import, glb, export, export_opts, scene_export, convert, step_brep, step_scene, cad2d, fbx, usd, vox, wrl, xml_formats, formats_common, formats_mod (+ tests) | WP-05 |
| `lang/` | val, lex, argcheck, pipe_helpers, parser, repair, compact, spec, obs_json, facade (+ tests) | WP-06 |
| `scene/` | scene, features, spatial, instancing, uv, uv_policy (+ tests) | WP-02/07 |
| `sat/` | sheet, fem (+ tests) | WP-12 phase-1 |
| `config/` | config — fs_roots sandbox + import limits trio + flag ladder (+ tests) | WP-05/09 slice (`3cdfb55`) |
| `cli/` | main.blood dispatch — help/version/spec/eval/lint + flag ladder | WP-09 partial (`fce311a`) |

Entry point `main.blood` (package root): `pub fn main()` wraps `bsculpta.run()` with the
top-level ERR + exit-1 catch.

**Run the CLI with the package entry, not the standalone file:**
`blood build bsculpta.main -o <path>` / `blood run bsculpta.main -- <command> [flags] <script>`.
`blood run src/main.blood` fails as a single file — `bsculpta.run` is defined in
`cli/main.blood:609` and is not linked when `main.blood` runs standalone (measured
2027-01-02; port-plan discrepancy flag D-A). The Makefile `run` target carried the
same broken ENTRY until card t_88330448 fixed it (`ENTRY ?= bsculpta.main`,
re-verified in-pod exit 0).