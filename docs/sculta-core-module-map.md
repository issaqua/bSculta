# sculta-core — module-level architecture analysis

Stamp: `domain-architect@estate/standards` · 2026-12-30 · source analysed: sculta @ `36d0cfe` (wrong-nebula/sculta, main).
Companion to `docs/architecture-analysis.md` (system view, behaviour inventory BH-xx), `docs/gap-register.md` (G-xx), `docs/port-plan.md` (WP-xx).

Crate: `crates/sculta-core` (~109k LOC Rust, MIT, edition 2021, rust-version 1.82).
Headless, transactional, agent-native 3D polyhedral modeling kernel: Sculta-Pipe scripts → watertight solids.
All geometry is hand-rolled in f64; zero external geometry/rendering crates. Only deps: `serde`, `serde_json`, `thiserror`, `smallvec` (+ optional `cc` build-dep for vendored C JPEG encoder). See `crates/sculta-core/Cargo.toml`.

All paths below are relative to `crates/sculta-core/src/`.

---

## 1. Module map (every file)

### Core data & kernel
| File | Responsibility |
|---|---|
| `lib.rs` (92) | Crate facade: module declarations + curated `pub use` re-exports of the public API. |
| `mesh.rs` (6072) | The central `PolyMesh` type: f64 verts, polygon `Face`s with lineage/tags/UVs/colors/material/analytic-surface refs, materials, textures, render meta, self-intersection & manifold **certificates** (u128 geometry fingerprints), triangulation, normals, transforms, adjacency, winding repair. |
| `mesh/weld_tests.rs` (660) | Test module for vertex-welding behaviour inside `mesh.rs`. |
| `math.rs` (251) | Minimal f64 `Vec3` + `Aabb` + transform math, deterministic, zero deps. |
| `analytic.rs` (1132) | `AnalyticSurface` metadata (Plane/Cylinder/Cone/Sphere/Torus) + `SurfaceRef`; surface intersection/solving helpers used by STEP B-Rep and primitives. |
| `units.rs` (119) | `Unit` enum (µm/mm/cm/m/in/ft), parsing, `meters_per_unit`, 3MF unit names. Per-scene model length unit honoured by 3MF/STEP/GLB exporters. |
| `fasthash.rs` | Non-cryptographic hash containers (`FastMap`/`FastSet`/`le_words`) for kernel-made keys (vertex indices, pairs, grid cells) — avoids hardened std hasher cost. |
| `simd.rs` (1820) | `F32x4`/`Mask32x4` 128-bit SIMD abstraction: aarch64 NEON, wasm32 simd128, x86_64 SSE2, aligned scalar fallback. |

### Geometry production
| File | Responsibility |
|---|---|
| `primitives.rs` (4259) | Watertight, semantically tagged primitive/procedural generators (box, cylinder, cone, sphere, icosphere, torus, revolve, tube, arc tube, pipe, loft, sheet, thread, sweep, 3D text, gears incl. helical/internal/bevel/worm, NURBS surface, ellipsoid, capsule, heightfield). Z-up right-handed, exact outward winding; chord-tolerance segment sizing. |
| `ops.rs` (7085) | Watertight modeling operations on `&PolyMesh` → new `PolyMesh` via semantic selectors: extrude, inset (individual), bevel, Catmull-Clark subsurf (+creases/seams), shell, mirror, linear/radial arrays, decimate, vertex colors, imprint curves, grid-on-faces, scatter points, convex hull, offset, conform profile. |
| `boolean.rs` (15350) | The CSG engine: `boolean_op` family (union/difference/intersect, batch, UV/corner-map variants, certified), Zhou et al. 2016-style pipeline — unit-cube normalization, flat AABB BVHs, hit/far partition, ray-parity/GWN classification, CDT/plane splitting, winding-number region classification, sort-based welding, T-junction elimination, seam snapping, deterministic 2-attempt perturbation retry ("tool nudges"). Also overlap/self-intersection checks, sealed-cavity counting, bad-edge diagnosis. |
| `boolean/boxes.rs` (362) | Axis-aligned box fast path: 27-cell space partition + direct face classification so welding cannot erase thin overlaps. |
| `bvh4.rs` (3828) | Cache-aligned 4-wide SoA f32 AABB BVH (`Bvh4`/`BvhNode4`, 128 B nodes = 2 cache lines), IEEE outward rounding, SIMD 4-child tests; AABB/ray/closest/pair traversals used by boolean, spatial, render. |
| `cdt.rs` (1209) | Private small constrained Delaunay triangulation (triangle + interior points + segments) for exact boolean split steps. |
| `sdf_blend.rs` (835) | Localized SDF smooth booleans ("fillet any boolean"): `smooth_boolean` with `SmoothBoolOp` add/cut/intersect. |
| `remesh.rs` (952) | Surface-Nets voxel remesher (`remesh_voxel`) + plane bisect (`bisect_mesh`). |
| `repair.rs` (653) | Topology-preserving mesh healing `repair_mesh` (`RepairOptions`/`RepairReport`) — keeps sharp CAD edges, unlike voxel remesh. |
| `curves.rs` (1764) | Bezier/B-Spline/NURBS/Catmull-Rom/PCHIP curve evaluators; extrude-2D-with-holes (mutual-visibility bridge + ear clipping); advanced sweeps; tapered tubes; superellipse/lens 2D profiles. |
| `sketch2d.rs` (1139) | 2D parametric sketch primitives (rect/circle/ellipse/slot/regpoly), fillet/chamfer/offset, exact planar-arrangement 2D booleans (`boolean_2d`), region clipping, 2D→3D extrusion. |
| `ttf.rs` (497) | Zero-dep TrueType outline parser (head/maxp/cmap 4&12/loca/glyf) + 3D text extruder `make_text_3d_ttf`. |
| `deform.rs` (2410) | Modifiers: normal-offset `solidify_mesh` (miter clamping), bend/twist/taper/shear/curve/lattice deformers, wave heights, value noise/fBm. |
| `bevel_pro.rs` (2566) | Bevels with chosen size measure/profile on edges or vertices, clamping to touching, UV corner charts, vertex caps (`bevel_edge_pairs_clamped/profiled`, `bevel_vertices`). |
| `bridge.rs` | `bridge_loops`: joins two closed vertex loops with a quad band. |
| `edge_split.rs` | `split_edge_fans`: cuts a closed surface open along chosen edges by duplicating vertices. |
| `quad_ring.rs` (327) | `cut_quad_ring`: directed quad-ring loop cuts with face ancestry + per-corner attribute interpolation. |
| `box_grid.rs` | `box_frame` (solid edge frames) and `sharp_box_grid` (sharp box quad grids). |
| `boundary.rs` | Read-only boundary/relative-winding analysis for indexed polygon loops (`winding_plan`). |
| `influence.rs` | Non-mutating soft-selection proximity weights (`Distance`) for proportional editing. |
| `print_facets.rs` (390) | `refine_curved_facets`: finer facets for curved faces in 3MF export at a mm-per-unit target. |

### Scene, transactions, selectors, caching
| File | Responsibility |
|---|---|
| `scene.rs` (5164) | `Scene`: transactional multi-part container with O(1) copy-on-write `Arc` snapshots, per-part validation/certificates, instances (TRS), groups/pivots, cameras/lights, scalars/assets/notes/warnings/sections, op cache, render/export/blueprint orchestration, compact ~100-token `Observation` channel. Undo/checkpoint/rollback history. |
| `scene/preview.rs` (523) | Caches object-space shading normals, triangulation and edges between whole-scene preview requests. |
| `selector.rs` (536) | `FaceSelector`/`EdgeSelector`: persistent semantic & geometric selectors solving the topological naming problem (no fragile integer indices). |
| `op_cache.rs` (661) | Content-derived-key memoization of pipe ops, part validation, and pairwise contact checks; `OpKeyBuilder`/`OpKey`, op-id translation for cached results. |
| `invariants.rs` (2253) | `MeshInvariants` compute (sort-based, zero-HashMap, Union-Find components), validity/compactness rules, agent-facing `summary_line` (`WT=ok NM=… B=…`), plus lint layer (`LintOptions`/`LintProfile`/`LintFinding`/`LintReport`, `lint_part_invariants`). |
| `features.rs` (1708) | Deterministic "compile at ingest, query compact facts": `extract_features` → `MeshFeatures` (bbox/size/center, symmetry, wall thickness, planar regions, cylindrical features) + ~60–180-token `summary`. |
| `instancing.rs` (1281) | O(V) scene deduplication, glTF TRS recovery (quat/mat3), quantized int4 bandit for scene pack-strategy decisions (`ScenePackStrategy`, `GlbSceneOptions`). |

### Import / export / convert
| File | Responsibility |
|---|---|
| `import.rs` (3379) | Zero-dep importers: OBJ, STL, GLB/GLTF (parts + groups), plus process-wide import limits (`max_import_bytes`, `max_import_faces` default 200k; env `SCULTA_MAX_IMPORT_BYTES`, `SCULTA_MAX_FACES`). `union_glb_parts`. |
| `export.rs` (6547) | Pure-Rust exporters across ~20 formats (GLB/GLTF, OBJ, binary/ASCII STL, 3MF, PLY, OFF, USDA/USDZ, DAE, AMF, X3D, WRL, VOX, DXF, STEP, blueprint PDF) + scene writers + Blender CLI bridge (.blend/.fbx) + path validation. Unit policy per format. |
| `export_opts.rs` | `ExportSettings` (pivot, smooth angle) and `GlbOptions` (Y-up, unit, settings) layered over glTF writers. |
| `convert.rs` (1359) | Universal converter: `Format` enum (21 variants), `ConvertOptions`/`ConvertReport`/`ConvertError`/`Encoding`/`PartMode`/`UpAxis`, `convert_bytes`/`convert_file`, scene load/export. |
| `formats/mod.rs` (2209) | Format codecs: 3MF import (OPC ZIP), PLY import/export, OFF import/export, OBJ multi-part splitter, GLB→GLTF conversion. Re-exports submodules. |
| `formats/cad2d.rs` (1466) | ASCII STL writer, 3D DXF (3DFACE) writer, DXF/SVG extruded-profile importers, 2D section DXF/SVG writers. |
| `formats/fbx.rs` (914) | Autodesk FBX binary v7.1–7.7 & ASCII mesh importer (quads/n-gons preserved). |
| `formats/usd.rs` (755) | OpenUSD ASCII (.usda) and Apple USDZ (.usdz) importer & exporter. |
| `formats/vox.rs` (475) | MagicaVoxel .vox v150 importer (RIFF) + voxelizer exporter (watertight exposed faces). |
| `formats/wrl.rs` (621) | VRML 2.0/97 (.wrl) importer & exporter. |
| `formats/xml_formats.rs` (1515) | Collada (.dae), AMF (XML & ZIP), X3D importers & exporters. |
| `codecs.rs` (923) | Zero-dep binary codecs: base64 encode/decode, CRC-32, raw DEFLATE/zlib inflate, minimal ZIP reader (with zip-bomb caps) and aligned stored-ZIP writer. |
| `step_brep.rs` (4145) | `pub(crate)` analytic B-Rep STEP AP214 (ISO 10303-21) emission: PolyMesh faces validated against `AnalyticSurface` witnesses, clustered into B-Rep face regions. |

### Render & observation
| File | Responsibility |
|---|---|
| `render.rs` (9446) | Headless software 3D preview renderer: 2×2 studio contact sheet (Front/Right/Top/Iso), Z-buffered Cook-Torrance GGX PBR, softbox environment, ACES tonemapping, contact shadows, feature-edge overlays, pure-Rust PNG encoder; `RenderMode` (Shaded/Section/Wire/Scale), `PreviewOptions`, `PreviewFormat` (PNG, optional JPEG); blueprint SVG + PDF writers with bore/ISO-fit callouts (`BlueprintOptions`, `FitCalloutSpec`). |
| `render/camera.rs` (246) | `Camera`: projection, clipping, depth encoding. |
| `render/projection.rs` (102) | Caches model→camera coordinates before scene-wide pixel fit. |
| `render/blend.rs` (124) | Depth keys keeping GLB-split polygon pieces together in translucent painter's order. |
| `render/checksum.rs` (280) | PNG checksums; native acceleration conditional on target. |
| `render/jpeg.rs` (72) | Native RGB24 JPEG encoding via vendored `vendor/fastlibjpeg` C (NEON/AVX2/AVX-512; `jpeg` feature + `cc` build script). |
| `spatial.rs` (2156) | Agent-facing spatial queries: exact `clearance`/`clearance_analytic` (min distance, intersection, contacts), `section_z` (area/perimeter/loops/bounds), `align_mesh`, `place_on_mesh`, `swing_clearance`, `slide_clearance`, `is_assembly_connected`, `ContactAccel`; report structs with agent-readable `summary()` strings. |
| `uv.rs` (4155) | LSCM UV unwrapping + rotating-calipers orientation + MaxRects BSSF atlas packing; `UvStats`, box projection, island splitting oracle; parallel chart solving via `std::thread::scope`. |
| `uv_policy.rs` (771) | Tiny int4-quantized MLP contextual bandit (16→24→16→12, 480 B weights, 12 arms) choosing unwrap parameters; `predict_policy_arm(_cached)`, split model. |
| `fs_roots.rs` | Opt-in path sandbox for MCP servers: `--root`/`SCULTA_MCP_ROOT`, symlink-aware `canonical_path`, `check_inside_roots`. |

Total: **59 `.rs` files** (54 top-level + `boolean/`, `mesh/`, `render/`×5, `scene/`, `formats/`×7 submodules).

---

## 2. Key public types & interfaces (by module)

- **`mesh.rs`** — `PolyMesh` (verts, faces, materials, surfaces, certificates `si_cert`/`manifold_cert`, intents); `Face` (verts `SmallVec<[usize;4]>`, `lineage`, `tags`, `op_id`, `mat_id`, `uvs`, `colors`, `surface`); `Tag`, `LineageId`, `Material`, `Texture`, `Pivot`, `SmoothSpan`, `MeshRenderMeta`, `TangentMode`, `DecalAnchor`, `PlanarTriangleJoin`, `EdgeAdjacency`, `SurfaceReport`, `DirectedFaceIndex`, `GeomHasher` (pub(crate)). Fns: `add_vert/add_face(_with_tag)`, `aabb`, `face_normal/area/centroid`, `build_adjacency`, `dihedral_angle`, `triangulate_face(_corners)`, `translate/scale/rotate_deg`, `flip_winding`, `signed_volume`, `ensure_outward_winding`, `compute_corner_normals(_flat)`, `geometry_fingerprint`, `certificates`, `add_certificates`, `self_intersection_certified`, `manifold_certified`, `planar_triangle_joins`, `infer_radial_axis`, `assign_material(_selector)`.
- **`boolean.rs`** — `BoolOp` (Union/Difference/Intersect); `boolean_op`, `boolean_op_with_uvs`, `boolean_op_with_corner_map`, `boolean_op_certified`, `boolean_op_owned_certified`, `boolean_batch*`; `union_components`; `with_tool_nudge_report`, `tool_nudge_warning`; checks: `check_overlapping_components`, `check_self_intersections(_with_witness)`, `has_overlapping_components`, `has_inverted_outer_shell`, `count_sealed_cavities`, `diagnose_boolean_pair`, `diagnose_bad_edges`; `OverlapCheck` (Clear/Overlap/Unverified), `SELF_INTERSECTION_BUDGET`, `ToolNudge`.
- **`ops.rs`** — `extrude_faces`, `inset_faces`, `inset_individual_faces`, `bevel_edges(_with_warning/_with_shape)`, `subsurf_catmull_clark(_creased/_with_seam_creases)`, `shell_solid`, `mirror_mesh`, `array_linear(_bounded)`, `array_radial_ex(_bounded)`, `array_radial_with_radius`, `decimate_mesh`, `op_vcolor` (`VColorParams`), `imprint_curves_on_faces`, `grid_on_faces` (`FaceGridOptions`), `scatter_points`, `convex_hull_points`, `offset_mesh`, `conform_profile_onto_mesh`, `count_sharp_dihedral_edges`.
- **`primitives.rs`** — `make_box`, `make_cylinder(_with_max_segs)`, `segs_for_chord_tol`, `make_cone`, `make_sphere`, `make_icosphere`, `make_torus`, `make_revolve`, `make_tube`, `make_arc_tube`, `make_extrude_2d`, `make_pipe`, `make_loft(_ext/_interp)`, `make_sheet(_open)`, `make_thread`, `make_sweep(_with_up)`, `make_text_3d`, `make_gear(_helical/_internal)`, `make_bevel_gear`, `make_worm`, `make_facets`, `make_nurbs_surface`, `make_ellipsoid`, `make_capsule`, `make_heightfield_from_grid`, `parse_esri_ascii_grid`.
- **`scene.rs`** — `Scene`, `SceneError` (UnknownPart/UnknownCheckpoint/NoCheckpoints/NothingToUndo/EmptyScene/OpFailed/**InvariantViolation{part,reason}**), `SceneSnapshot`, `SceneTransaction`, `SceneHistory` (private), `CachedPart`/`PartChecks` (pub(crate)), `SceneInstance`, `Observation` (ok, boolean_approximate, elapsed_ms, parts invariants, diff, warnings, sections, chord_features, text), `PartObserveSnap`, `SectionObservation`, `ChordFeatureReport`, `SceneCamera`, `SceneLight`/`SceneLightKind`, `OpResult`/`OpMark` (doc-hidden). Fns: `with_transaction(_observe)`, `begin/commit/abort_transaction`, `push_undo`, `checkpoint`, `rollback(_latest)`, `undo`, `set_part(_certified/_stamped/_with_checks)`, `add_box/cyl/cone/sphere/torus/revolve/arc_tube/tube/extrude_2d`, `boolean_parts`, `extrude/inset/bevel/subsurf/shell/transform/align_bottom_z/place_on/mirror/array_linear/array_radial`, `mesh_view`, `merged_scene_mesh`, `export`, `export_scene_bytes/path`, `observe(_snapshot/_with_*)`, `observe_part`, `lint`, `render_preview*`, `export_blueprint_pdf/svg*`, `import_glb_scene`, `load_asset_mesh(_with_opts/_with_warnings)`, `insert_asset`, `set/get_scalar`, `clearance(_analytic)`, `section_z`, `features(_owned)`, `enable_op_cache`, `op_key`, `cached_op`, `op_mark`, `store_op`, `add_instances`, `require_unperturbed_session`, `accept_boolean_nudges(_with_operands)`, `push_note/warning/section`, `sync_status`.
- **`invariants.rs`** — `MeshInvariants` (verts/edges/faces/tris/euler/genus/watertight/consistent_winding/non_manifold_edges/non_manifold_verts/boundary_edges/degenerate_faces/nan_verts/components/signed_volume/volume/surface_area/bbox/size/tags); `compute`, `compute_known`, `check_manifold_closure`, `is_valid_solid`, `has_negligible_volume`, `compactness`, `summary_line`; lint: `LintSeverity`, `LintProfile`, `LintOptions`, `LintFinding`, `LintReport` (`critique_text`, `full_text`), `lint_part_invariants`, `MIN_COMPACTNESS`, `DisplayVolume`.
- **`export.rs`** — `export_indexed_triangles(_mapped)`, `write_indexed_triangles_bytes`, `write_glb_bytes(_with_unit)`, `write_scene_glb_bytes*`, `write_obj/stl/3mf/step/gltf/ply/off` (+`_bytes`/`_with_unit` variants), `write_usda/usdz/dae/amf/x3d/wrl/vox_bytes(_with_unit)`, `export_mesh_bytes(_with_unit)`, `export_mesh(_with_unit)`, `validate_export_path`, `unsupported_export_extension`, `write_blend_from_glb_bytes`, `write_blend_with_unit`, `write_fbx_from_glb_bytes`, `read_blend_to_glb_bytes`, `push_usize_str`/`push_fixed2_str` (fmt helpers reused by invariants).
- **`render.rs`** — `RenderMode` (Shaded/Section/Wire/Scale), `PreviewOptions` (transparent, hide_labels, mode, unit_label, aa, crease_angle_deg), `PreviewFormat` (Png, Jpeg), `render_quad_png(_bytes)`, `render_view_png(_bytes)(_with_options)`, `render_camera_png_bytes`, `render_blueprint_svg_string*`/`write_blueprint_svg*`, `render_blueprint_pdf_bytes_with_options`/`write_blueprint_pdf_with_options`, `BlueprintOptions`, `FitCalloutSpec`, `preview_size`, internal `Framebuffer`/`encode_png`.
- **`import.rs`** — `read_obj_bytes(_with_opts)`, `read_stl_bytes`, `read_glb_bytes(_with_opts)`, `read_glb_parts(_with_groups/_file)`, `read_gltf_*`, `import_mesh_bytes(_with_opts)`, `import_mesh(_with_opts)`, `union_glb_parts`, `max_import_bytes`, `max_import_faces`, `set_import_limits`, `apply_env_import_limits`, `GroupFrames`.
- **`convert.rs`** — `Format` (Glb…Blend), `ConvertOptions`, `ConvertReport` (formats, units, up-axis, parts, verts/faces/tris, watertight, NM/B counts), `ConvertError`, `Encoding`, `PartMode`, `UpAxis`, `convert_bytes`, `convert_file`, `load_scene_from_bytes/file`, `export_loaded_to_bytes/file`.
- **`spatial.rs`** — `clearance`, `clearance_analytic`, `section_z`, `classify_contact`, `align_mesh`, `place_on_mesh`, `swing_clearance`, `slide_clearance`, `is_assembly_connected`; `ClearanceReport`, `AnalyticClearanceReport`, `SectionReport`, `ContactKind`, `PartContact`, `SweepClearanceReport`, `ContactAccel`, `ClearanceSource`.
- **`bvh4.rs`** — `Bvh4`, `BvhNode4`, `build`, `query_aabb`, `for_each_aabb_overlap`, `for_each_self_overlap(_leaf_pair)`, `traverse_pos_ray(_inv32)`, `traverse_axis_ray`, `traverse_closest(_pair)`, `traverse_ray_ordered`, `f64_to_f32_down/up` (IEEE outward rounding).
- **`uv.rs`** — `unwrap_lscm(_with_policy)`, `UvStats` (charts, utilization, mean/max stretch, inverted tris, texel CV), `box_uv_project(_rect/_ex)`, `indexed_islands`, `collect_split_oracle_groups`, `SplitOracleCandidate/Group`.
- **`uv_policy.rs`** — `UvPolicy`, `UV_POLICY_ARMS` (12), `extract_uv_features(_cached)`, `score_policy_arms`, `predict_policy_arm(_cached)`, `SPLIT_MODEL_ENABLED`.
- **`features.rs`** — `MeshFeatures`, `PlanarRegion`, `CylindricalFeature`, `WallThicknessReport`, `extract_features`, `summary()`.
- **`analytic.rs`** — `AnalyticSurface` (Plane/Cylinder/Cone/Sphere/Torus), `SurfaceRef`, `MIN_ANALYTIC_CURVED_SEGS`, `ortho_ref_dir`, `solve_3x3`, `snap_3_surfaces`, `project_2_surfaces`, `intersection_tangent`.
- **`deform.rs`** — `subdivide_for_deform`, `solidify_mesh`, `deform_shear/simple/curve/curve_subdivs/lattice`, `taper_positions`, `WaveMotion`, `wave_heights`, `noise3`, `fbm3`.
- **`curves.rs`** — `eval_bezier_3d`, `eval_nurbs_3d`, `eval_catmull_rom_3d`, `eval_pchip_scales`, `make_extrude_2d_with_holes`, `SweepCap`, `make_sweep_advanced(_with_up/_ex)`, `make_tube_tapered`, `make_superellipse_2d`, `make_lens_2d`.
- **`sketch2d.rs`** — `Pt2`, `BoolOp2d`, `JoinStyle2d`, `rect/circle/ellipse/slot/regpoly_2d`, `fillet_2d`, `chamfer_2d`, `offset_2d`, `boolean_2d`, `clip_grid_on_region_2d`, `extrude_region_2d`, `signed_area_2d`, `clean_loop_2d`, `point_in_loop_2d/region_2d`.
- **`selector.rs`** — `FaceSelector`, `EdgeSelector` (`parse_simple`, `select`).
- **`op_cache.rs`** — `OpKeyBuilder` (word/text/debug/mesh/reject), `OpKey`, `StoredOp` (op-id translation), `part_key`/`PartFindings` (pub(crate)).
- **`instancing.rs`** — `Trs`, `mat3_to_quat`, `quat_to_mat3`, `SceneExportNode`, `DedupInstance/Stats/DeduplicatedScene`, `deduplicate_scene_nodes`, `ScenePackStrategy`, `GlbSceneOptions`, `ClusterPackFeatures`, `choose_scene_pack_strategy`.
- **`repair.rs`** — `repair_mesh`, `RepairOptions`, `RepairReport`.
- **`sdf_blend.rs`** — `smooth_boolean`, `SmoothBoolOp`.
- **`remesh.rs`** — `remesh_voxel`, `bisect_mesh`.
- **`units.rs`** — `Unit` (+`parse`, `meters_per_unit`, `symbol`, `threemf_name`).
- **`fs_roots.rs`** — `ROOT_ENV`, `canonical_path`, `normalize_lexically`, `parse_roots_from`, `parse_mcp_root_args`, `check_inside_roots`.
- **`codecs.rs`** — `base64_encode` (pub); `base64_decode`, `crc32`, `inflate_raw`, `inflate_zlib`, `read_zip_entries`, `write_zip_aligned_stored` (pub(crate)).
- **`simd.rs`** — `F32x4`, `Mask32x4` (pub(crate)).
- **`math.rs`** — `Vec3`, `Aabb` (+ops).
- **`bevel_pro.rs`** — `BevelMeasure`, `BevelAmounts`, `VertexBevelPatch/Result`, `StripSample`, `JunctionSample`, `BevelUvCorner`, `StripLayerMask`, `VertexCapCharts`, `bevel_edge_pairs_clamped/profiled`, `bevel_vertices`.
- **`export_opts.rs`** — `ExportSettings`, `GlbOptions`.
- **`boundary.rs`** — `WindingComponent`, `WindingPlan`, `winding_plan`.
- **`box_grid.rs`** — `BoxFrame`, `SharpBoxGrid`, `box_frame`, `sharp_box_grid`.
- **`bridge.rs`** — `BridgeResult`, `bridge_loops`.
- **`edge_split.rs`** — `EdgeFanSplit`, `split_edge_fans`.
- **`quad_ring.rs`** — `QuadRingCut`, `cut_quad_ring`.
- **`influence.rs`** — `Distance` (proximity weights).
- **`print_facets.rs`** — `refine_curved_facets`.
- **`ttf.rs`** — `make_text_3d_ttf`.
- **`formats/*`** — see module map; notable: `read_3mf_parts`, `read_ply_bytes`, `write_ply(_ascii)_bytes`, `read_off_bytes`, `write_off_bytes`, `read_obj_parts`, `glb_to_gltf_bytes`, `read_fbx_bytes/parts`, `read/write_usda/usdz`, `read/write_vox`, `read/write_wrl`, `read/write_dae/amf/x3d`, `read_dxf/svg_extruded`, `write_stl_ascii_bytes`, `write_dxf_mesh/section_bytes`, `write_svg_section_bytes`.
- **`step_brep.rs`** — pub(crate): `append_analytic_step_solid`, `append_single_analytic_step_solid`, `surface_validation_tol`, `in_surface_band`, `tri_normal_aligned` (used by `export.rs::write_step*`).

---

## 3. Invariants: watertight/manifold checking, WT/NM/B, rollback

### What is checked (`invariants.rs`)
`MeshInvariants::compute` (`invariants.rs:160`) is a sort-based, zero-HashMap pass (Union-Find for components). If the mesh carries a **manifold certificate** (`PolyMesh::manifold_certified`), the edge-grouping and vertex-fan passes are skipped (`compute_known`, `invariants.rs:165`). Fields computed: V/E/F/tris, Euler characteristic, genus, `watertight`, `consistent_winding`, `non_manifold_edges`, `non_manifold_verts`, `boundary_edges`, `degenerate_faces`, `nan_verts`, `components`, signed/absolute volume, surface area, bbox/size, tag histogram.

`is_valid_solid` (`invariants.rs:1498`) = watertight ∧ consistent winding ∧ NM==0 ∧ NMV==0 ∧ NaN==0 ∧ not negligible volume. "Negligible" uses dimensionless compactness `signed_volume / surface_area^1.5 > MIN_COMPACTNESS` (`invariants.rs:1481-1496`) — scale-invariant sheet/empty detection.

### What "WT=ok NM=0 B=0" means
`MeshInvariants::summary_line` (`invariants.rs:1507-1577`) emits the agent-facing line:
`- <name>: V=<verts> F=<faces> WT=ok NM=<non_manifold_edges> B=<boundary_edges> g=<genus> vol=<volume> bbox=[min]..[max] size=[dims]` (+ `tags:` histogram).
- **WT=ok** ⇔ `watertight && consistent_winding` (every edge used exactly twice in opposite directions, closed fan around every vertex, consistent orientation). **WT=BAD** lines additionally print `NMV=` (non-manifold verts), `CW=BAD` (inconsistent winding), `NaN=` (NaN verts).
- **NM=0**: zero non-manifold edges (edges shared by >2 faces).
- **B=0**: zero boundary edges (edges used once = holes/open boundary).
So `WT=ok NM=0 B=0` = closed, consistently-oriented 2-manifold solid. The same numbers appear in `SceneError::InvariantViolation` reasons (`scene.rs:2526`) and observation diff lines; unchanged parts collapse to `unchanged(N): … (all WT=ok)` (`scene.rs:4136`).

### Certificates (`mesh.rs`)
`PolyMesh` carries two non-serialized u128 fingerprints: `si_cert` (proven self-intersection-free) and `manifold_cert` (proven closed consistent 2-manifold), both voided automatically by any vertex/face edit because `geometry_fingerprint()` (`mesh.rs:1599`, 8-lane `GeomHasher`, deterministic/platform-independent) changes. Booleans and validated scene parts stamp certificates (`add_certificates`, `mesh.rs:1689`), letting later invariant passes and strict-solid validation skip expensive re-proofs.

### Strict validation + auto-rollback (`scene.rs`)
- `Scene::set_part*` → `validate_part` (`scene.rs:2793`) runs **before** `insert_part`: a mesh failing validation never replaces the existing part. It auto-flips winding when `boundary_edges==0 && signed_volume<0` and re-proves.
- In strict-manifold mode, `validate_strict_solid` (`scene.rs:2486`) rejects: empty result; `!watertight || !consistent_winding || NM>0 || NMV>0 || NaN>0` (with `diagnose_bad_edges` appended); negligible volume; inverted outer shell in multi-shell parts; overlapping components (`check_overlapping_components`); self-intersections (`check_self_intersections_with_witness` with a witness point, under `SELF_INTERSECTION_BUDGET` — budget exhaustion is an `Unverified` violation, not a silent pass).
- Error `SceneError::InvariantViolation { part, reason }` is documented "(auto-rolled back)" (`scene.rs:51`). Rollback mechanics: parts live in `BTreeMap<String, Arc<CachedPart>>`; `SceneSnapshot` is a shallow copy-only struct (Arc-shared meshes/invariants), so snapshots are O(1)-ish. `SceneTransaction { pre_snapshot, pre_revision, pre_notes, pre_warnings, pre_sections, history }`; `begin_transaction` captures, `commit_transaction` pushes one undo frame per eval (stack capped at 64), `abort_transaction` → `restore_snapshot(pre_snapshot)` + revision/history/notes restore (`scene.rs:2343-2393`). `with_transaction`/`with_transaction_observe` wrap any op closure and abort on `Err` (`scene.rs:2305-2341`); sculta-lang's `eval_script` uses `with_transaction_observe` (`crates/sculta-lang/src/lib.rs:163`) so any invariant violation mid-script rolls the whole evaluation back and exits with documented code 3.
- Script-facing history: `push_undo`, `checkpoint(name)` (named snapshots, FIFO-evicted at 64, `saved_seq` ordering), `rollback(name)`/`rollback_latest()` (push undo frame first, then restore), `undo()` (pop undo stack). `require_unperturbed_session` + `accept_boolean_nudges` gate boolean perturbation ("tool nudge") state.

### Lint layer
`LintOptions`/`LintProfile`/`LintFinding`/`LintReport` + `lint_part_invariants` (`invariants.rs:1583-1812+`) produce agent critiques (`critique_text`, `full_text`) over parts, reading `intents` ("seated"/"reveal"/"display"/"sheet") and `placement_count` declared on meshes.

---

## 4. Data flow: script → mesh → scene → export/render

1. **Script layer (outside crate):** sculta-lang evaluates Sculta-Pipe ops against `Scene` inside `scene.with_transaction_observe` (`crates/sculta-lang/src/lib.rs:163`).
2. **Selection:** ops address geometry via `selector.rs` `FaceSelector`/`EdgeSelector` (semantic tags + geometric predicates), never raw indices.
3. **Production:** `primitives.rs` generators emit watertight tagged `PolyMesh` (Z-up, outward winding, optional `AnalyticSurface` refs); `ops.rs` transforms meshes functionally (new mesh per op, lineage/op-id stamped via `scene.next_op()`).
4. **Booleans:** `scene.boolean_parts` → `boolean.rs::boolean_op_certified` (BVH-localized arrangement + welding + certified result, perturbation retry with `ToolNudge` events); `sdf_blend.rs` for smooth variants; `boolean/boxes.rs` fast path for AABB pairs.
5. **Scene admission:** `scene.set_part*` validates (`MeshInvariants` + strict-solid checks), stamps certificates, caches `PartChecks` (OnceLock overlap/self-ix/features/cavities), consults/stores `op_cache.rs` results; failure → `InvariantViolation` → transaction abort → full rollback.
6. **Observation:** `scene.observe*` builds `Observation` — compact text (~100 tokens): per-part `summary_line`s (WT/NM/B/g/vol/bbox), `+`/`-` diff lines vs previous snapshot, `unchanged(...)` collapsing, warnings, sections, chord-feature reports, `boolean_approximate` flag; JSON-serializable (`parts` invariants map included).
7. **Export:** `scene.export`/`export_scene_bytes`/`convert.rs` dispatch by extension to `export.rs` writers (unit policy: 3MF/STEP declare unit; GLB/GLTF scale to metres + Y-up; OBJ/STL/PLY/OFF unitless) or `formats/*` codecs; STEP goes through `step_brep.rs` analytic lifting; `.blend`/`.fbx` shell out to Blender CLI (`export.rs:5533-5912`). `print_facets.rs` refines curved facets for 3MF.
8. **Render:** `scene.render_preview*` → `render.rs` software renderer (contact sheet / single view / modes) → PNG (or JPEG feature) bytes; blueprint SVG/PDF via `render_blueprint_svg_string*`/`render_blueprint_pdf_bytes_with_options` with `FitCalloutSpec` ISO fits. `scene/preview.rs` caches shading data across previews; `instancing.rs` dedups scene graphs for export.
9. **Inspection:** `spatial.rs` clearance/section/contact queries and `features.rs` fact extraction feed observation/agent channels; `uv.rs`+`uv_policy.rs` populate `Face::uvs` for TEXCOORD_0 export.

---

## 5. External dependencies, SIMD, parallelism

**Runtime deps (`Cargo.toml`):**
- `serde` (derive) + `serde_json` — serialization of `PolyMesh`/`Face`/`MeshInvariants`/`Observation` and glTF JSON chunk assembly.
- `thiserror` (v2) — `SceneError` enum derive.
- `smallvec` (serde) — `Face::verts` inline `[usize;4]`, boolean stack-inline plane-split polygons `SmallVec<[Vec3;8]>`.
- **Nothing else** — no geometry, mesh, image, compression, or math crates. ZIP/DEFLATE/base64/CRC32/PNG/TTF/FBX/USD/STEP all hand-rolled (`codecs.rs`, `render.rs`, `ttf.rs`, `formats/*`, `step_brep.rs`).

**Build deps:** `cc` (optional, `jpeg` feature) compiles `vendor/fastlibjpeg` C (NEON asm on aarch64; AVX2/AVX-512 multi-arch objects on x86_64 with runtime CPU detection; `build.rs`).

**SIMD:** `simd.rs` `F32x4`/`Mask32x4` (NEON / wasm32 simd128 / SSE2 / aligned scalar fallback) used by `bvh4.rs` (4-child AABB tests, 128 B nodes) and `render.rs` (rasterization). No `std::simd`/`is_x86_feature_detected`-based external crates.

**Parallelism:** no rayon — raw `std::thread`:
- `uv.rs:3381,3498` — `thread::scope` for parallel LSCM chart solves.
- `boolean.rs:2849,14639` — spawned worker for BVH build/split; scoped parallelism in batch/checks.
- `render.rs:4960` — spawn for renderer worker.
- `scene.rs:4535,4549` — `available_parallelism` + scoped parallel part processing (features/invariants).
- `export.rs:5631,5761` — Blender CLI subprocess polling with 25 ms sleeps (not parallelism, but the only subprocess use).
Determinism is prioritized: sort-based welding, zero-HashMap invariants, `fasthash.rs` for internal keys only, platform-independent `GeomHasher`.

---

## 6. Behaviour inventory (observable outputs)

**Files/bytes written:**
- Mesh exports by extension (`export.rs::export_mesh_bytes_with_unit`): `glb`, `gltf`, `obj`, `stl` (binary), `3mf`, `ply`, `off`, `usda`, `usdz`, `dae`, `amf`, `x3d`, `wrl`, `vox`, `dxf`, `step`/`stp`, `pdf` (blueprint). Scene-level variants for glb/gltf/obj/3mf/step/usda/usdz/dae/amf/wrl.
- Blender bridge outputs: `.blend`, `.fbx` (requires Blender on `BLENDER_BIN`/PATH; macOS fallback path).
- Renders: 2×2 contact-sheet PNG, per-view PNG, `RenderMode` Section/Wire/Scale variants, optional 2× AA, transparent RGBA or opaque RGB, optional JPEG (`jpeg` feature); blueprint SVG (string/file) and blueprint PDF.
- 2D outputs: DXF/SVG section writers (`formats/cad2d.rs`).

**Diagnostics / text outputs:**
- `Observation.text` — ~100-token agent observation: per-part `- name: V= F= WT=ok NM=0 B=0 g= vol= bbox= size=` lines, `+`/`-`/`unchanged(...)` diffs, warnings, section/chord reports, `boolean_approximate`, `elapsed_ms`; JSON form via serde.
- `MeshInvariants::summary_line` / `LintReport::critique_text`/`full_text` / `lint_part_invariants`.
- `MeshFeatures::summary` (~60–180-token fact sheet), `spatial.rs` report `summary()` strings (clearance/section/contact/sweep), `RepairReport`, `ConvertReport` (formats, units, up-axis, part/mesh stats, watertight/NM/B).
- Errors: `SceneError` variants (with checkpoint lists, existing-part hints), `SceneError::InvariantViolation` reason strings including `WT=/CW=/NM=/NMV=/B=/NaN=` diagnostics and bad-edge diagnosis; sculta-lang maps these to exit code 3.
- Warnings channel: `scene.push_warning`/`take_warnings`, notes, chord-cap-exceeded records, subsurf seam warnings.

**Environment/config surface:** `SCULTA_MAX_IMPORT_BYTES`, `SCULTA_MAX_FACES` (`import.rs`), `SCULTA_MCP_ROOT` + `--root` (`fs_roots.rs`), `BLENDER_BIN` (`export.rs`), per-part face budget (`max_faces_per_part`).

---

## 7. Risks for a rewrite

1. **Certificate fingerprint semantics** (`mesh.rs` `si_cert`/`manifold_cert` + `geometry_fingerprint`/`GeomHasher`): certificates are auto-voided by *any* edit; a rewrite that stamps without voiding (or changes hashing) silently unsoundly skips self-intersection/manifold proofs. Tests `tests/adversarial_soundness.rs`, `fuzz_invariants.rs` exist to catch this — preserve them.
2. **Perturbation/nudge state machine** (`boolean.rs` ToolNudge, `scene.require_unperturbed_session`, `accept_boolean_nudges`, `Observation.boolean_approximate`): approximate booleans must stay visible to agents; dropping this hides unsoundness.
3. **Budget-exhaustion semantics**: `OverlapCheck::Unverified` is a hard error in strict mode (`scene.rs:2572`), not a pass; a rewrite that treats "couldn't check" as "OK" changes soundness.
4. **Unit-cube normalization + tolerances** (`boolean.rs` header, `PLANE_EPS`, `segs_for_chord_tol`, `chord_tol`, `surface_validation_tol`): scale-invariant tolerance behaviour is load-bearing for robustness across part sizes.
5. **Transaction/undo/checkpoint invariants**: 64-entry caps, FIFO eviction by `saved_seq`, revision counter discipline, "one eval = one undo frame even after scripted rollbacks" (`scene.rs:2354-2383`), and validate-before-insert ordering are subtle; naive rewrites lose atomicity or double-count revisions.
6. **op_cache key derivation** (`op_cache.rs`): content-only keys incl. op-id rank translation (`StoredOp`) and `reject()` fallback; wrong keys ⇒ wrong results (cache says "never wrong, only useless" — that contract is easy to break).
7. **Determinism**: sort-based welding, zero-HashMap hot paths, platform-independent hashing; switching to HashMap iteration order or non-deterministic hashes changes byte-level outputs (GLB/STEP/observation text) and test baselines.
8. **Per-format unit/axis policy** (`export.rs` doc + `export_mesh_bytes_with_unit`): glb/gltf scale to metres + Y-up; 3mf/step declare unit; obj/stl/ply/off unitless; internal Z-up. Getting this wrong corrupts downstream CAD.
9. **Strict vs non-strict manifold modes** and winding auto-flip (`validate_part`): mode-dependent behaviour must be preserved for scripted workflows.
10. **Hand-rolled codecs surface area**: ZIP/DEFLATE/base64/CRC32 with zip-bomb caps (`codecs.rs`), pure-Rust PNG, vendored C JPEG (NEON/AVX2/AVX-512 + `cc`), TTF parser, FBX/USD/STEP/WRL/X3D/DAE/AMF/VOX/OFF/PLY. Replacing with crates changes supply-chain posture, wasm compatibility (`simd128`, Blender bridge is `cfg(not(wasm32))`), and output byte-compat.
11. **Scale**: 109k LOC in one crate; `boolean.rs` alone is 15.3k lines with deep invariants (welding, T-junction elimination, seam snapping, folded-flap pruning). Incremental extraction is safer than a big-bang rewrite; the extensive `tests/` suite (fuzz + adversarial + fixtures) is the regression net.
12. **Agent-facing string formats** (observation, summary lines, feature sheets): these are consumed by LLM agents/CLIs; cosmetic drift is a behaviour change even if geometry is identical.
