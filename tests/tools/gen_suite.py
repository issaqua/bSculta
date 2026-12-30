#!/usr/bin/env python3
"""Authoring tool for the bSculta acceptance suite (t_11ce9bbc).

Writes, into the bSculta repo's tests/ tree:
  parity/fixtures/**      input files (scripts, meshes, jsonl, camera, srv bodies)
  parity/rows.tsv         the row spec: one row per acceptance check (single source
                          of truth shared by run_acceptance.sh and this generator)
  harness/<surface>_tests.blood   generated blood test programs (driver=blood rows)

Capture of recorded Sculta goldens is NOT done here: run_acceptance.sh --capture
shares the exact driver code path with verification runs (no demo/prod divergence).

Provenance: sculta v0.6.0 release binaries (wrong-nebula/sculta), captured 2026-12-30.
This file is authoring tooling; suite bytes are what tests/SUITE.md pins.
"""
import os, sys

REPO = sys.argv[1] if len(sys.argv) > 1 else "."
T = os.path.join(REPO, "tests")
FIX = os.path.join(T, "parity", "fixtures")
HAR = os.path.join(T, "harness")
US = "\x1f"

# ---------------------------------------------------------------- fixtures ----
FIXTURES = {}

FIXTURES["scripts/box.blood"] = "a = box(1,2,3)\n"
FIXTURES["scripts/two_parts.blood"] = "a = box(1,1,1)\nb = box(2,2,2) | move(5,0,0)\n"
FIXTURES["scripts/consumed_cut.blood"] = (
    "a = box(2,2,2)\nb = box(1,1,1) | move(0.5,0,0)\nc = a | cut(b)\n")
FIXTURES["scripts/shifted_tool.blood"] = (
    "p=box(2,2,2)|add(box(1,1,1)|rot(0,0,0.0000001),at=(1.499999,1,1.5))\n")
FIXTURES["scripts/exact_bool.blood"] = "p=box(2,2,2)|add(box(2,2,2),at=(1,0,0))\n"
FIXTURES["scripts/bowtie.blood"] = "a = revolve([(0.2,0),(1,0),(0.2,1),(1,1)])\n"
FIXTURES["scripts/overlap_array.blood"] = (
    "a = box(1, 1, 1) | array(2, step=(0.5, 0, 0), union=false)\n")
FIXTURES["scripts/syntax_err.blood"] = "a = box(1,\n"
FIXTURES["scripts/cube_openscad.blood"] = "cube(1,2,3)\n"
FIXTURES["scripts/kwarg_typo.blood"] = "a = box(1,1,1, widht=2)\n"
FIXTURES["scripts/nonfinite.blood"] = "a = box(1e400,1,1)\n"
FIXTURES["scripts/floor_div.blood"] = "a = box(1.0 // 0.3, 1, 1)\n"
FIXTURES["scripts/comprehension.blood"] = "xs = [i*2 for i in range(5)]\na = box(1,1,1)\n"
FIXTURES["scripts/macro.blood"] = "def bx(x) = box(x,x,x)\na = bx(2)\n"
FIXTURES["scripts/rand_seed.blood"] = "a = box(rand(1,42),1,1)\n"
FIXTURES["scripts/units_mm.blood"] = 'a = box(1,1,1)\nunits("mm")\n'
FIXTURES["scripts/scalar_persist.blood"] = "w = 2\na = box(w,w,w)\n"
FIXTURES["scripts/underscore_local.blood"] = "_t = box(9,9,9)\nb = box(1,1,1)\n"
FIXTURES["scripts/del_part.blood"] = 'a = box(1,1,1)\nb = box(2,2,2)\ndel("a")\n'
FIXTURES["scripts/stmt_limit.blood"] = "".join("a%d = box(1,1,1)\n" % i for i in range(4097))
FIXTURES["scripts/array_limit.blood"] = "a = box(1,1,1) | array(300, step=(2,0,0))\n"
FIXTURES["scripts/array_ok.blood"] = "a = box(1,1,1) | array(4, step=(2,0,0), union=true)\n"
FIXTURES["scripts/torus_clamp.blood"] = "a = torus(2,1,segs=2,rings=8)\n"
FIXTURES["scripts/torus_ok.blood"] = "a = torus(2,1,segs=8,rings=8)\n"
FIXTURES["scripts/cyl.blood"] = "a = cyl(1, 2, segs=16)\n"
FIXTURES["scripts/sphere.blood"] = "a = sphere(1, segs=16, rings=8)\n"
FIXTURES["scripts/gear.blood"] = "a = gear(12, 1, 0.5)\n"
FIXTURES["scripts/capsule.blood"] = "a = capsule(0.5, 2)\n"
FIXTURES["scripts/cut_simple.blood"] = "a = box(2,2,2)\nb = box(1,1,1)\nc = a | cut(b)\n"
FIXTURES["scripts/shell_op.blood"] = "a = box(2,2,2) | shell(0.2)\n"
FIXTURES["scripts/bevel_op.blood"] = "a = box(2,2,2) | bevel(\"all\", 0.2, segs=2)\n"
FIXTURES["scripts/deform_bend.blood"] = 'a = box(2,0.2,2) | deform("bend", axis=x, angle=90)\n'
FIXTURES["scripts/clearance.blood"] = (
    "a = box(1,1,1)\nb = box(1,1,1) | move(3,0,0)\nc = clearance(a, b)\n")
FIXTURES["scripts/pipe_syntax.blood"] = "# comment\na = box(\n  1,\n  2,\n  3\n)\n"
FIXTURES["scripts/compact_box.dsl"] = "new f box 4 2 .4\n"
FIXTURES["scripts/compact_ratio.dsl"] = "new f box 2.0/3 1 1\n"
FIXTURES["scripts/compact_ops.dsl"] = "new p box 2 2 2\nadd p box 1 1 1 @ 1.5 1 1\n"
FIXTURES["scripts/for_stmt.blood"] = "for i in range(3)\na = box(1,1,1)\n"
FIXTURES["scripts/if_stmt.blood"] = "if 1\na = box(1,1,1)\n"
FIXTURES["scripts/slash_comment.blood"] = "a = box(1,1,1) // note\n"
FIXTURES["scripts/load_cube.blood"] = 'a = load("../parity/fixtures/meshes/cube.obj")\n'
FIXTURES["scripts/syntax_after.blood"] = "a = box(1,1,1)\nb = box(1,\n"
FIXTURES["scripts/topic_op_hint.blood"] = "a = box(1,1,1) | bogusop(1)\n"
FIXTURES["scripts/checkpoint_rollback.blood"] = "a = box(2,2,2)\ncheckpoint(\"c1\")\na = box(1,1,1)\nrollback(\"c1\")\n"
FIXTURES["scripts/ckpt_rollback.blood"] = (
    'a = box(1,1,1)\ncheckpoint("c")\nb = box(2,2,2)\nrollback("c")\n')
FIXTURES["scripts/three_part_edit.blood"] = (
    "a = box(1,1,1)\nb = box(1,1,1) | move(3,0,0)\nc = box(1,1,1) | move(0,3,0)\nd = a | move(6,0,0)\n")

FIXTURES["meshes/cube.obj"] = (
    "v -1 -1 -1\nv 1 -1 -1\nv 1 1 -1\nv -1 1 -1\n"
    "v -1 -1 1\nv 1 -1 1\nv 1 1 1\nv -1 1 1\n"
    "f 1 2 3 4\nf 5 8 7 6\nf 1 5 6 2\nf 2 6 7 3\nf 3 7 8 4\nf 4 8 5 1\n")
FIXTURES["meshes/bad.3mf"] = "PK\x03\x04garbagegarbage"
FIXTURES["meshes/bad.glb"] = "glTF\x00\x00\x00\x00xx"

FIXTURES["camera.json"] = (
    '{"eye":[3,3,3],"target":[0,0,0],"up":[0,0,1],"width":64,"height":64,"fov_y_degrees":45}')

FIXTURES["ledger/ledger.jsonl"] = (
    '{"role":"user","message":{"content":[{"type":"text","text":"make a box"}]}}\n'
    '{"role":"assistant","message":{"content":[{"type":"text","text":"a = box(1,2,3)"}],'
    '"usage":{"input_tokens":12,"output_tokens":7}}}\n'
    '{"role":"tool","message":{"content":[{"type":"text","text":"OK parts=1"}]}}\n')

FIXTURES["mcp/lists.jsonl"] = (
    '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n'
    '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}\n'
    '{"jsonrpc":"2.0","id":3,"method":"resources/list","params":{}}\n'
    '{"jsonrpc":"2.0","id":4,"method":"prompts/list","params":{}}\n')
FIXTURES["mcp/inspect_tool.jsonl"] = (
    '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n'
    '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"inspect","arguments":{"topic":"limits"}}}\n')
FIXTURES["mcp/errors.jsonl"] = (
    '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n'
    'not json at all\n'
    '{"jsonrpc":"2.0","id":3,"method":"no/such","params":{}}\n'
    '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{}}\n')
FIXTURES["mcp/eval_tool.jsonl"] = (
    '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n'
    '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"eval","arguments":{"code":"a = box(1,2,3)\\n"}}}\n')
FIXTURES["mcp/tx_tool.jsonl"] = (
    '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n'
    '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"eval","arguments":{"code":"a = box(1,1,1)\\n"}}}\n'
    '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"tx","arguments":{"op":"checkpoint"}}}\n'
    '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"tx","arguments":{"op":"rollback"}}}\n'
    '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"tx","arguments":{"op":"undo"}}}\n'
    '{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"tx","arguments":{"op":"reset"}}}\n')
FIXTURES["mcp/export_tool.jsonl"] = (
    '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n'
    '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"eval","arguments":{"code":"a = box(1,2,3)\\n"}}}\n'
    '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"export","arguments":{"paths":["out.png"]}}}\n')
FIXTURES["mcp/sandbox_export.jsonl"] = (
    '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n'
    '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"eval","arguments":{"code":"a = box(1,2,3)\\n"}}}\n'
    '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"export","arguments":{"paths":["../escape.png"]}}}\n')

FIXTURES["srv/eval_body.json"] = '{"script":"a = box(1,2,3)\\n"}'
FIXTURES["srv/big_body.bin"] = "0" * (17 * 1024 * 1024)
FIXTURES["srv/big_header.txt"] = "A" * (17 * 1024)

# ------------------------------------------------------------------- rows -----
# (id, bh, surface, driver, bin_env, mask, cmp_stdout, exit_spec, stdin_fix,
#  env_add, argv(list), files_out(list), files_absent(list), repeat, control, notes)
R = []
def row(id, bh, surface, driver, bin_env, mask, cmp_stdout, exit_spec, notes,
        stdin_fix="-", env_add=None, argv=None, files_out=None, files_absent=None,
        repeat=0, control="green", http=None):
    R.append(dict(id=id, bh=bh, surface=surface, driver=driver, bin_env=bin_env,
                  mask=mask, cmp_stdout=cmp_stdout, exit_spec=exit_spec, notes=notes,
                  stdin_fix=stdin_fix, env_add=env_add or [], argv=argv or [],
                  files_out=files_out or [], files_absent=files_absent or [],
                  repeat=repeat, control=control, http=http or "-"))

B = "BSCULTA_BIN"
# --- CLI surface (BH-CLI-01..21) ---
row("CLI-01", "BH-CLI-01", "cli", "blood", B, "none", 0, "0", "bare invocation exit 0 (banner recorded; identity string not compared)")
row("CLI-01b", "BH-CLI-01", "cli", "blood", B, "none", 0, "0", "--version exit 0 (version string not compared)", argv=["--version"])
row("CLI-01c", "BH-CLI-01", "cli", "blood", B, "none", 0, "0", "-V exit 0 (version string not compared)", argv=["-V"])
row("CLI-02a", "BH-CLI-02", "cli", "blood", B, "none", 1, "0", "--help usage incl exit-code legend", argv=["--help"])
row("CLI-02b", "BH-CLI-02", "cli", "blood", B, "none", 1, "2", "unknown subcommand -> exit 2 + ERR stderr", argv=["bogus"])
row("CLI-02c", "BH-CLI-02", "cli", "blood", B, "none", 1, "0", "help eval subcommand usage", argv=["help", "eval"])
row("CLI-03a", "BH-CLI-03", "cli", "blood", B, "none", 1, "0", "spec prints SPEC_PIPE", argv=["spec"])
row("CLI-03b", "BH-CLI-03", "cli", "blood", B, "none", 1, "0", "spec -d compact -> SPEC_COMPACT", argv=["spec", "-d", "compact"])
row("CLI-03c", "BH-CLI-03", "cli", "blood", B, "none", 1, "0", "spec --topic limits", argv=["spec", "--topic", "limits"])
row("CLI-03d", "BH-CLI-03", "cli", "blood", B, "none", 1, "0", "spec --gbnf (byte-parity asset; see SUITE.md drift note)", argv=["spec", "--gbnf"])
row("CLI-03e", "BH-CLI-03", "cli", "blood", B, "none", 1, "2", "spec unknown topic -> exit 2", argv=["spec", "--topic", "bogus"])
row("CLI-03f", "BH-CLI-03", "cli", "blood", B, "none", 1, "2", "spec unknown dialect -> exit 2", argv=["spec", "-d", "bogus"])
row("CLI-04a", "BH-CLI-04", "cli", "blood", B, "timing", 1, "0", "eval file arg -> Observation.text", argv=["eval", "{FIX}/scripts/box.blood"])
row("CLI-04b", "BH-CLI-04", "cli", "blood", B, "timing", 1, "0", "eval --json -> Observation JSON", argv=["eval", "--json", "{FIX}/scripts/floor_div.blood"])
row("CLI-04c", "BH-CLI-04", "cli", "shell-stdin", B, "timing", 1, "0", "eval '-' reads stdin", stdin_fix="scripts/box.blood", argv=["eval", "-"])
row("CLI-05a", "BH-CLI-05", "cli", "blood", B, "none", 1, "1", "syntax error -> exit 1 + ERR stderr", argv=["eval", "{FIX}/scripts/syntax_err.blood"])
row("CLI-05c", "BH-CLI-05", "cli", "blood", B, "none", 1, "3", "strict invariant violation -> exit 3", argv=["eval", "--strict", "{FIX}/scripts/bowtie.blood"])
row("CLI-05d", "BH-CLI-05", "cli", "blood", B, "timing", 1, "3", "--json strict invariant -> exit 3 + ok:false stdout", argv=["eval", "--strict", "--json", "{FIX}/scripts/overlap_array.blood"])
row("CLI-06a", "BH-CLI-06", "cli", "blood", B, "timing", 1, "0", "--out comma list: obj+png dispatched by extension", argv=["eval", "--out", "{TMP}/p.obj,{TMP}/p.png", "{FIX}/scripts/box.blood"], files_out=["p.obj", "p.png"])
row("CLI-06b", "BH-CLI-06", "cli", "blood", B, "paths", 1, "1", "bad extension in list: pre-validated, nothing written", argv=["eval", "--out", "{TMP}/g.obj,{TMP}/b.xyz", "{FIX}/scripts/box.blood"], files_absent=["g.obj"])
row("CLI-07", "BH-CLI-07", "cli", "blood", B, "timing", 1, "0", "no --scene: last-part NOTE on stderr + JSON warnings family", argv=["eval", "--out", "{TMP}/lp.obj", "{FIX}/scripts/two_parts.blood"], files_out=["lp.obj"])
row("CLI-08", "BH-CLI-08", "cli", "blood", B, "timing", 1, "0", "--scene consumed-helper NOTE on stderr", argv=["eval", "--scene", "--out", "{TMP}/s.obj", "{FIX}/scripts/consumed_cut.blood"], files_out=["s.obj"])
row("CLI-09a", "BH-CLI-09", "cli", "blood", B, "none", 1, "3", "strict refuses nudged boolean (exit 3, SCULTA_BOOLEAN_APPROXIMATE)", argv=["eval", "{FIX}/scripts/shifted_tool.blood"])
row("CLI-09b", "BH-CLI-09", "cli", "blood", B, "timing", 1, "0", "--no-strict accepts nudged boolean + boolean_approximate=true", argv=["eval", "--no-strict", "--json", "{FIX}/scripts/shifted_tool.blood"])
row("CLI-10a", "BH-CLI-10", "cli", "blood", B, "none", 1, "0", "lint clean scene: OK lint: 0 findings", argv=["lint", "{FIX}/scripts/box.blood"])
row("CLI-10b", "BH-CLI-10", "cli", "blood", B, "timing", 1, "0", "lint --json report shape", argv=["lint", "--json", "{FIX}/scripts/box.blood"])
row("CLI-11a", "BH-CLI-11", "cli", "blood", B, "timing", 1, "0", "--critique --profile mechanical", argv=["lint", "--critique", "--profile", "mechanical", "{FIX}/scripts/box.blood"])
row("CLI-11b", "BH-CLI-11", "cli", "blood", B, "none", 1, "0", "--critique clean build: no lint[...] lines (golden asserts absence)", argv=["lint", "--critique", "{FIX}/scripts/box.blood"])
row("CLI-12a", "BH-CLI-12", "cli", "blood", B, "timing", 1, "0", "render --size 192 png written", argv=["render", "--out", "{TMP}/r.png", "--size", "192", "{FIX}/scripts/box.blood"], files_out=["r.png"])
row("CLI-12b", "BH-CLI-12", "cli", "blood", B, "none", 1, "2", "--turntable 0 -> exit 2 (range 1..=3600)", argv=["render", "--out", "{TMP}/tt.png", "--turntable", "0", "{FIX}/scripts/box.blood"])
row("CLI-12c", "BH-CLI-12", "cli", "blood", B, "timing", 1, "0", "--turntable 2 -> frame files", argv=["render", "--out", "{TMP}/tt", "--turntable", "2", "{FIX}/scripts/box.blood"], files_out=["tt/frame_0000.png", "tt/frame_0001.png"])
row("CLI-12d", "BH-CLI-12", "cli", "blood", B, "timing", 1, "0", "--size 64 outside 128..2048 -> WARN", argv=["render", "--out", "{TMP}/s.png", "--size", "64", "{FIX}/scripts/box.blood"], files_out=["s.png"])
row("CLI-12e", "BH-CLI-12", "cli", "blood", B, "none", 1, "2", "--camera + --view conflict -> exit 2", argv=["render", "--out", "{TMP}/c.png", "--camera", "{FIX}/camera.json", "--view", "iso", "{FIX}/scripts/box.blood"])
row("CLI-12f", "BH-CLI-12", "cli", "blood", B, "timing", 1, "0", "--camera JSON frame render", argv=["render", "--out", "{TMP}/c.png", "--camera", "{FIX}/camera.json", "{FIX}/scripts/box.blood"], files_out=["c.png"])
row("CLI-13a", "BH-CLI-13", "cli", "blood", B, "timing", 1, "0", "draw svg blueprint", argv=["draw", "--out", "{TMP}/d.svg", "{FIX}/scripts/box.blood"], files_out=["d.svg"])
row("CLI-13b", "BH-CLI-13", "cli", "blood", B, "timing", 1, "0", "draw --fit H7 implies callouts", argv=["draw", "--out", "{TMP}/f.svg", "--fit", "H7", "{FIX}/scripts/box.blood"], files_out=["f.svg"])
row("CLI-13c", "BH-CLI-13", "cli", "blood", B, "paths", 1, "2", "draw rejects .png output -> exit 2", argv=["draw", "--out", "{TMP}/x.png", "{FIX}/scripts/box.blood"])
row("CLI-14a", "BH-CLI-14", "cli", "blood", B, "timing", 1, "0", "--unit mm sets scene unit (unit=mm in observation)", argv=["eval", "--unit", "mm", "{FIX}/scripts/box.blood"])
row("CLI-14b", "BH-CLI-14", "cli", "blood", B, "none", 1, "2", "--chord-tol -1 -> exit 2", argv=["eval", "--chord-tol", "-1", "{FIX}/scripts/box.blood"])
row("CLI-14c", "BH-CLI-14", "cli", "blood", B, "timing", 1, "0", "--smooth 200 clamped <=180 (exit 0 golden)", argv=["eval", "--smooth", "200", "{FIX}/scripts/box.blood"])
row("CLI-15a", "BH-CLI-15", "cli", "blood", B, "none", 1, "1", "--no-fs disables filesystem imports", argv=["eval", "--no-fs", "{FIX}/scripts/load_cube.blood"])
row("CLI-15b", "BH-CLI-15", "cli", "blood", B, "none", 1, "1", "--max-faces 2 override enforced", argv=["eval", "--max-faces", "2", "{FIX}/scripts/torus_ok.blood"])
row("CLI-16a", "BH-CLI-16", "cli", "blood", B, "timing", 1, "0", "inspect obj: OK line + summary_line + features", argv=["inspect", "{FIX}/meshes/cube.obj"])
row("CLI-16b", "BH-CLI-16", "cli", "blood", B, "timing", 1, "0", "inspect --json", argv=["inspect", "--json", "{FIX}/meshes/cube.obj"])
row("CLI-16c", "BH-CLI-16", "cli", "blood", B, "timing", 1, "0", "inspect --yup", argv=["inspect", "--yup", "{FIX}/meshes/cube.obj"])
row("CLI-16d", "BH-CLI-16", "cli", "blood", B, "timing", 1, "0", "inspect --unit mm rescale", argv=["inspect", "--unit", "mm", "{FIX}/meshes/cube.obj"])
row("CLI-17", "BH-CLI-17", "cli", "blood", B, "timing+paths", 1, "0", "convert report golden (formats, units, up-axis, stats, bytes)", argv=["convert", "{FIX}/meshes/cube.obj", "{TMP}/c.glb"], files_out=["c.glb"])
row("CLI-18", "BH-CLI-18", "cli", "blood", B, "none", 1, "0", "ledger JSONL report", argv=["ledger", "{FIX}/ledger/ledger.jsonl"])
row("CLI-18b", "BH-CLI-18", "cli", "blood", B, "none", 1, "0", "ledger --json", argv=["ledger", "--json", "{FIX}/ledger/ledger.jsonl"])
row("CLI-19", "BH-CLI-19", "cli", "blood", B, "none", 0, "any:0,1", "doctor --json: env-sensitive (exe path/node/wasm presence); exit contract only", control="exempt")
row("CLI-19", "BH-CLI-19", "cli", "blood", B, "none", 0, "any:0,1", "dup doctor", control="exempt")
row("CLI-20", "BH-CLI-20", "cli", "shell-pipe", B, "none", 0, "0", "broken pipe (| head -1): quiet exit 0, no ERR", argv=["eval", "--json", "{FIX}/scripts/three_part_edit.blood"])
row("CLI-21", "BH-CLI-21", "cli", "blood", B, "none", 1, "1", "SCULTA_MAX_FACES env limit at startup", env_add=["SCULTA_MAX_FACES=4"], argv=["eval", "{FIX}/scripts/torus_ok.blood"])

# --- Language surface (BH-LANG-01..13) ---
row("LANG-01", "BH-LANG-01", "lang", "blood", B, "timing", 1, "0", "pipe syntax: comments, continuation, floor div", argv=["eval", "{FIX}/scripts/pipe_syntax.blood"])
row("LANG-02a", "BH-LANG-02", "lang", "blood", B, "timing", 1, "0", "primitive cyl golden V/F", argv=["eval", "{FIX}/scripts/cyl.blood"])
row("LANG-02b", "BH-LANG-02", "lang", "blood", B, "timing", 1, "0", "primitive sphere golden", argv=["eval", "{FIX}/scripts/sphere.blood"])
row("LANG-02c", "BH-LANG-02", "lang", "blood", B, "timing", 1, "0", "primitive torus golden", argv=["eval", "{FIX}/scripts/torus_ok.blood"])
row("LANG-02d", "BH-LANG-02", "lang", "blood", B, "timing", 1, "0", "primitive gear golden (provisional args)", argv=["eval", "{FIX}/scripts/gear.blood"])
row("LANG-02e", "BH-LANG-02", "lang", "blood", B, "timing", 1, "0", "primitive capsule golden (provisional args)", argv=["eval", "{FIX}/scripts/capsule.blood"])
row("LANG-03a", "BH-LANG-03", "lang", "blood", B, "timing", 1, "0", "op cut golden", argv=["eval", "{FIX}/scripts/cut_simple.blood"])
row("LANG-03b", "BH-LANG-03", "lang", "blood", B, "timing", 1, "0", "op array(union) golden", argv=["eval", "{FIX}/scripts/array_ok.blood"])
row("LANG-03c", "BH-LANG-03", "lang", "blood", B, "timing", 1, "0", "op shell golden (provisional args)", argv=["eval", "{FIX}/scripts/shell_op.blood"])
row("LANG-03d", "BH-LANG-03", "lang", "blood", B, "timing", 1, "0", "op bevel golden (edges=all w=0.2 segs=2)", argv=["eval", "{FIX}/scripts/bevel_op.blood"])
row("LANG-04a", "BH-LANG-04", "lang", "blood", B, "timing", 1, "0", "topic op deform(bend) golden (provisional args)", argv=["eval", "{FIX}/scripts/deform_bend.blood"])
row("LANG-04b", "BH-LANG-04", "lang", "blood", B, "timing", 1, "0", "topic query clearance golden (query: line)", argv=["eval", "{FIX}/scripts/clearance.blood"])
row("LANG-05a", "BH-LANG-05", "lang", "blood", B, "timing", 1, "0", "python floor-div semantics (1.0//0.3 == 3)", argv=["eval", "{FIX}/scripts/floor_div.blood"])
row("LANG-05b", "BH-LANG-05", "lang", "blood", B, "timing", 1, "0", "comprehension golden", argv=["eval", "{FIX}/scripts/comprehension.blood"])
row("LANG-05c", "BH-LANG-05", "lang", "blood", B, "timing", 1, "0", "macro def/call golden", argv=["eval", "{FIX}/scripts/macro.blood"])
row("LANG-05d", "BH-LANG-05", "lang", "blood", B, "timing", 1, "0", "rand(i,seed) deterministic golden", argv=["eval", "{FIX}/scripts/rand_seed.blood"])
row("LANG-06a", "BH-LANG-06", "lang", "blood", B, "timing", 1, "0", "scalar persists across statements", argv=["eval", "{FIX}/scripts/scalar_persist.blood"])
row("LANG-06b", "BH-LANG-06", "lang", "blood", B, "timing", 1, "0", "_-prefixed name stays local (not a part)", argv=["eval", "{FIX}/scripts/underscore_local.blood"])
row("LANG-06c", "BH-LANG-06", "lang", "blood", B, "timing", 1, "0", "del(name) removes part", argv=["eval", "{FIX}/scripts/del_part.blood"])
row("LANG-07a", "BH-LANG-07", "lang", "blood", B, "none", 1, "1", "4096-statement cap actionable error", argv=["eval", "{FIX}/scripts/stmt_limit.blood"])
row("LANG-07b", "BH-LANG-07", "lang", "blood", B, "none", 1, "1", "array(300) > 256 limit error", argv=["eval", "{FIX}/scripts/array_limit.blood"])
row("LANG-07c", "BH-LANG-07", "lang", "blood", B, "timing", 1, "0", "torus segs clamp + WARN golden", argv=["eval", "{FIX}/scripts/torus_clamp.blood"])
row("LANG-08a", "BH-LANG-08", "lang", "blood", B, "none", 1, "1", "unknown kwarg did-you-mean + fix", argv=["eval", "{FIX}/scripts/kwarg_typo.blood"])
row("LANG-08b", "BH-LANG-08", "lang", "blood", B, "none", 1, "1", "non-finite rejected", argv=["eval", "{FIX}/scripts/nonfinite.blood"])
row("LANG-08c", "BH-LANG-08", "lang", "blood", B, "none", 1, "1", "no 'for' statement actionable error", argv=["eval", "{FIX}/scripts/for_stmt.blood"])
row("LANG-08d", "BH-LANG-08", "lang", "blood", B, "none", 1, "1", "no imperative 'if' block actionable error", argv=["eval", "{FIX}/scripts/if_stmt.blood"])
row("LANG-08e", "BH-LANG-08", "lang", "blood", B, "none", 1, "1", "'//' floor-div-not-comment fix family", argv=["eval", "{FIX}/scripts/slash_comment.blood"])
row("LANG-09a", "BH-LANG-09", "lang", "blood", B, "timing", 1, "0", "compact dialect: new f box", argv=["eval", "-d", "compact", "{FIX}/scripts/compact_box.dsl"])
row("LANG-09a", "BH-LANG-09", "lang", "blood", B, "timing", 1, "0", "dup", argv=["eval", "-d", "compact", "{FIX}/scripts/compact_box.dsl"])
row("LANG-09b", "BH-LANG-09", "lang", "blood", B, "timing", 1, "0", "compact ratio literal 2.0/3", argv=["eval", "-d", "compact", "{FIX}/scripts/compact_ratio.dsl"])
row("LANG-09c", "BH-LANG-09", "lang", "blood", B, "timing", 1, "0", "compact ops add @ placements", argv=["eval", "-d", "compact", "{FIX}/scripts/compact_ops.dsl"])
row("LANG-10", "BH-LANG-10", "lang", "blood", B, "none", 1, "1", "repair: OpenSCAD cube -> verified '; fix: box(...)'", argv=["eval", "{FIX}/scripts/cube_openscad.blood"])
row("LANG-11", "BH-LANG-11", "lang", "blood", B, "none", 1, "1", "op_usage_hint / accepted-ops inline in topic-op error", argv=["eval", "{FIX}/scripts/topic_op_hint.blood"])
row("LANG-12", "BH-LANG-12", "lang", "blood", B, "none", 1, "1", "failing script: ERR + rollback (scene identity = LIB kernel row)", argv=["eval", "{FIX}/scripts/syntax_after.blood"])
row("LANG-13", "BH-LANG-13", "lang", "blood", B, "timing", 1, "0", "units(mm) -> unit=mm + metadata WARN", argv=["eval", "{FIX}/scripts/units_mm.blood"])

# --- Geometry / transactions ---
row("GEOM-02", "BH-GEOM-02", "geom", "blood", B, "timing", 1, "0", "boolean determinism: repeated run byte-identical stdout", argv=["eval", "{FIX}/scripts/exact_bool.blood"], repeat=1)
row("GEOM-06", "BH-GEOM-06", "geom", "blood", B, "timing", 1, "0", "observation diff lines (+a +b +c +d...)", argv=["eval", "{FIX}/scripts/three_part_edit.blood"])
row("TX-01a", "BH-TX-01", "tx", "blood", B, "timing", 1, "0", "checkpoint/rollback via script ops", argv=["eval", "{FIX}/scripts/ckpt_rollback.blood"])
row("TX-01b", "BH-TX-01", "tx", "blood", B, "timing", 1, "0", "checkpoint/rollback restores scene to checkpoint", argv=["eval", "{FIX}/scripts/checkpoint_rollback.blood"])

# --- IO ---
row("IO-01", "BH-IO-01", "io", "blood", B, "timing", 1, "0", "load() imports obj with limits", argv=["eval", "{FIX}/scripts/load_cube.blood"])
row("IO-02", "BH-IO-02", "io", "blood", B, "timing", 1, "0", "export extension dispatch: obj/stl/ply/off/3mf/glb", argv=["eval", "--scene", "--out", "{TMP}/o.obj,{TMP}/o.stl,{TMP}/o.ply,{TMP}/o.off,{TMP}/o.3mf,{TMP}/o.glb", "{FIX}/scripts/two_parts.blood"], files_out=["o.obj", "o.stl", "o.ply", "o.off", "o.3mf", "o.glb"])
row("IO-06a", "BH-IO-06", "io", "blood", B, "none", 1, "1", "malformed 3mf zip rejected (codec cap)", argv=["inspect", "{FIX}/meshes/bad.3mf"])
row("IO-06b", "BH-IO-06", "io", "blood", B, "none", 1, "1", "malformed glb rejected", argv=["inspect", "{FIX}/meshes/bad.glb"])

# --- Render ---
row("REN-01", "BH-REN-01", "ren", "blood", B, "timing", 1, "0", "render determinism: repeated run identical stdout + png", argv=["render", "--out", "{TMP}/r.png", "--size", "192", "{FIX}/scripts/box.blood"], files_out=["r.png"], repeat=1)
row("REN-02a", "BH-REN-02", "ren", "blood", B, "timing", 1, "0", "render --view front --size 128", argv=["render", "--out", "{TMP}/v.png", "--view", "front", "--size", "128", "{FIX}/scripts/box.blood"], files_out=["v.png"])
row("REN-02b", "BH-REN-02", "ren", "blood", B, "timing", 1, "0", "render --mode wire", argv=["render", "--out", "{TMP}/w.png", "--mode", "wire", "--size", "128", "{FIX}/scripts/box.blood"], files_out=["w.png"])
row("REN-04", "BH-REN-04", "ren", "blood", B, "timing", 1, "0", "draw dxf section output", argv=["draw", "--out", "{TMP}/x.dxf", "{FIX}/scripts/box.blood"], files_out=["x.dxf"])

# --- MCP (shell-mcp driver; BSCUL_MCP_BIN) ---
M = "BSCUL_MCP_BIN"
row("MCP-01a", "BH-MCP-01", "mcp", "shell-mcp", M, "timing", 1, "0", "initialize/tools/list/resources/list/prompts/list golden", stdin_fix="mcp/lists.jsonl", argv=[])
row("MCP-03a", "BH-MCP-03", "mcp", "shell-mcp", M, "timing", 1, "0", "inspect tool (topic spec, non-mutating)", stdin_fix="mcp/inspect_tool.jsonl")
row("MCP-01b", "BH-MCP-01", "mcp", "shell-mcp", M, "timing", 1, "0", "error codes -32700/-32601/-32602", stdin_fix="mcp/errors.jsonl")
row("MCP-02a", "BH-MCP-02", "mcp", "shell-mcp", M, "timing", 1, "0", "eval tool call golden", stdin_fix="mcp/eval_tool.jsonl")
row("MCP-04a", "BH-MCP-04", "mcp", "shell-mcp", M, "timing", 1, "0", "tx checkpoint/rollback/undo/reset golden", stdin_fix="mcp/tx_tool.jsonl")
row("MCP-05a", "BH-MCP-05", "mcp", "shell-mcp", M, "timing", 1, "0", "export tool paths[] batching", stdin_fix="mcp/export_tool.jsonl", files_out=["out.png"])
row("MCP-06a", "BH-MCP-06", "mcp", "shell-mcp", M, "timing", 1, "0", "roots sandbox: out-of-root export rejected", stdin_fix="mcp/sandbox_export.jsonl", env_add=["SCULTA_MCP_ROOT={TMP}/root"])

# --- Server (shell-srv driver; BSCUL_SRV_BIN) ---
V = "BSCUL_SRV_BIN"
row("SRV-01a", "BH-SRV-01", "srv", "shell-srv", V, "none", 1, "0", "GET /health golden (--workers 2 fixed)", http="health")
row("SRV-01b", "BH-SRV-01", "srv", "shell-srv", V, "timing", 1, "0", "GET /spec?topic=limits golden", http="spec")
row("SRV-01c", "BH-SRV-01", "srv", "shell-srv", V, "timing", 1, "0", "POST /v1/eval golden", http="eval")
row("SRV-02a", "BH-SRV-02", "srv", "shell-srv", V, "none", 1, "0", "17MB body rejected (reference rejection path recorded)", http="eval-big")
row("SRV-02b", "BH-SRV-02", "srv", "shell-srv", V, "none", 1, "0", "17KB header line rejected (16KB cap)", http="header-big")

# --- Satellites (blocked: no reference binary, surface pending WP-12) ---
row("SAT-03", "BH-SAT-03", "sat", "blocked", "-", "none", 0, "-", "sheet CLI bend/materials/unfold/fold: no sculta release binary for satellites; bSculta surface pending WP-12", control="exempt")
row("SAT-04", "BH-SAT-04", "sat", "blocked", "-", "none", 0, "-", "fem CLI materials/check: same disposition as SAT-03", control="exempt")

# --- Library-level (blocked until WP-00 workspace + src land) ---
row("LIB-GEOM-03", "BH-GEOM-03", "lib", "blocked", "-", "none", 0, "-", "certificate void-on-edit: tests/library/certs_tests.blood", control="exempt")
row("LIB-TX-01", "BH-TX-01", "lib", "blocked", "-", "none", 0, "-", "64-entry undo/checkpoint FIFO caps: tests/library/tx_tests.blood", control="exempt")
row("LIB-TX-03", "BH-TX-03", "lib", "blocked", "-", "none", 0, "-", "nudge gating require_unperturbed_session: tests/library/tx_tests.blood", control="exempt")
row("LIB-WP01", "BH-LANG-02", "lib", "blocked", "-", "none", 0, "-", "Vec3/Aabb/analytic golden numbers: tests/library/math_golden_tests.blood", control="exempt")
row("LIB-KERNEL", "BH-IO-03", "lib", "blocked", "-", "none", 0, "-", "unit/axis byte policy + winding auto-flip + WT=BAD summary + lint findings: tests/library/kernel_tests.blood", control="exempt")

# ------------------------------------------------------------------ write -----
os.makedirs(FIX, exist_ok=True)
os.makedirs(HAR, exist_ok=True)
for rel, content in FIXTURES.items():
    p = os.path.join(FIX, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    mode = "w"
    data = content
    with open(p, mode, encoding="utf-8", newline="") as f:
        f.write(data)

# dedupe guard: unique ids
seen = set()
uniq = []
for r in R:
    if r["id"] in seen:
        print("WARN duplicate id dropped:", r["id"], r["notes"][:40])
        continue
    seen.add(r["id"])
    uniq.append(r)
R = uniq

hdr = ["id", "bh", "surface", "driver", "bin_env", "mask", "cmp_stdout", "exit_spec",
       "stdin_fix", "env_add", "argv", "files_out", "files_absent", "repeat", "control", "http", "notes"]
with open(os.path.join(T, "parity", "rows.tsv"), "w", encoding="utf-8", newline="") as f:
    f.write("\t".join(hdr) + "\n")
    for r in R:
        f.write("\t".join([
            r["id"], r["bh"], r["surface"], r["driver"], r["bin_env"], r["mask"],
            str(r["cmp_stdout"]), r["exit_spec"], r["stdin_fix"],
            US.join(r["env_add"]) if r["env_add"] else "-",
            US.join(r["argv"]) if r["argv"] else "-",
            US.join(r["files_out"]) if r["files_out"] else "-",
            US.join(r["files_absent"]) if r["files_absent"] else "-",
            str(r["repeat"]), r["control"], r["http"], r["notes"],
        ]) + "\n")

# ------------------------------------------------- generated blood tests ------
SURF_FILES = {"cli": "cli_tests.blood", "lang": "lang_tests.blood",
              "geom": "geomtx_tests.blood", "tx": "geomtx_tests.blood",
              "io": "io_tests.blood", "ren": "ren_tests.blood"}
by_surface = {}
for r in R:
    if r["driver"] == "blood":
        by_surface.setdefault(SURF_FILES[r["surface"]], []).append(r)

def blood_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'

for fname, rows in sorted(by_surface.items()):
    lines = ["// GENERATED by tests/tools/gen_suite.py from parity/rows.tsv — do not edit by hand.",
             "// Re-generation is a quality-lane act: suite bytes moving mid-build void verdicts (SUITE.md).",
             "namespace acceptance_rows", ""]
    for r in rows:
        exp_exit = 0
        exit_any = "[]"
        if r["exit_spec"].startswith("any:"):
            exit_any = "[" + ", ".join(str(int(x)) for x in r["exit_spec"][4:].split(",")) + "]"
        else:
            exp_exit = int(r["exit_spec"])
        argv_lit = "[" + ", ".join(blood_str(a) for a in r["argv"]) + "]"
        env_lit = "[" + ", ".join(blood_str(e) for e in r["env_add"]) + "]"
        fo_lit = "[" + ", ".join(blood_str(x) for x in r["files_out"]) + "]"
        fa_lit = "[" + ", ".join(blood_str(x) for x in r["files_absent"]) + "]"
        mt = "true" if "timing" in r["mask"] else "false"
        mp = "true" if "paths" in r["mask"] else "false"
        note = r["notes"].replace('"', "'")[:80]
        lines.append(f'test "{r["id"]} {note} ({r["bh"]})" {{')
        lines.append("    provide { std.sys.SystemFs, std.sys.SystemEnv, std.sys.SystemProcess } {")
        lines.append("        suite.run_row(suite.Row {")
        lines.append(f'            id: {blood_str(r["id"])},')
        lines.append(f"            argv: {argv_lit},")
        lines.append(f"            env_add: {env_lit},")
        lines.append(f"            mask_timing: {mt},")
        lines.append(f"            mask_paths: {mp},")
        lines.append(f'            cmp_stdout: {"true" if r["cmp_stdout"] else "false"},')
        lines.append(f"            exp_exit: {exp_exit},")
        lines.append(f"            exit_any: {exit_any},")
        lines.append(f"            files_out: {fo_lit},")
        lines.append(f"            files_absent: {fa_lit},")
        lines.append(f'            repeat: {"true" if r["repeat"] else "false"},')
        lines.append("        })?")
        lines.append("    }")
        lines.append("}")
        lines.append("")
    with open(os.path.join(HAR, fname), "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))

print(f"rows={len(R)} fixtures={len(FIXTURES)} blood_files={len(by_surface)}")
print("wrote:", os.path.join(T, "parity", "rows.tsv"))