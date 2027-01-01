#!/usr/bin/env python3
"""gen_uv_policy_literals.py — evidence-only generator for WP-07 uv_policy port.

Extracts every numeric constant array/scalar from sculta/crates/sculta-core/src/uv_policy.rs
and emits blood literal declarations (docs/tools/uv_policy_literals.blood), then RE-EXTRACTS
from the emitted block and compares byte-for-byte (BYTE-IDENTITY PASS/FAIL per array).

Framing per port-plan criterion-4 ruling (round 4): this host tool writes literals only;
the container gate stays native `blood check` / `blood test --engine native`. No build step.
"""
import re
import sys

SRC = "/opt/data/kanban/boards/tasks/workspaces/t_d5b1e45e/sculta/crates/sculta-core/src/uv_policy.rs"
OUT = "/opt/data/kanban/boards/tasks/workspaces/t_d5b1e45e/repo/docs/tools/uv_policy_literals.blood"

text = open(SRC).read()

failures = []


def block_after(decl_regex):
    """Return the text of the first [ ... ] block following a declaration regex."""
    m = re.search(decl_regex, text)
    if not m:
        failures.append(f"decl not found: {decl_regex}")
        return ""
    i = text.index("[", m.end())
    depth = 0
    for j in range(i, len(text)):
        if text[j] == "[":
            depth += 1
        elif text[j] == "]":
            depth -= 1
            if depth == 0:
                return text[i + 1 : j]
    failures.append(f"unbalanced block: {decl_regex}")
    return ""


def emit(name, values, blood_type, suffix, per_line):
    """Emit a blood const declaration and verify byte identity by re-extraction."""
    if not values:
        failures.append(f"{name}: empty")
        return ""
    lines = []
    for k in range(0, len(values), per_line):
        chunk = values[k : k + per_line]
        lines.append("    " + ", ".join(f"{v}{suffix}" for v in chunk) + ",")
    body = "\n".join(lines)
    decl = f"pub const {name}: {blood_type} = [\n{body}\n];"
    # re-extract from emitted decl and compare
    if suffix == "u8":
        rep = re.findall(r"0x[0-9A-Fa-f]{2}", body)
        want = [str(v) for v in values]
    else:
        rep = re.findall(r"-?\d+(?:\.\d+)?", body.replace(suffix, ""))
        want = [str(v) for v in values]
    if rep != want:
        failures.append(f"{name}: byte identity FAIL (emitted {len(rep)} vs rust {len(values)})")
    return decl


# --- hex byte arrays -------------------------------------------------------
hex_arrays = [
    ("W1_PACKED", r"const W1_PACKED: \[u8; \(H1 \* UV_FEATURE_DIM\) / 2\] =", 192),
    ("W2_PACKED", r"const W2_PACKED: \[u8; \(H2 \* H1\) / 2\] =", 192),
    ("W3_PACKED", r"const W3_PACKED: \[u8; \(UV_NUM_ARMS \* H2\) / 2\] =", 96),
    ("SW1_PACKED", r"const SW1_PACKED: \[u8; \(SH1 \* UV_SPLIT_FEATURE_DIM\) / 2\] =", 192),
    ("SW2_PACKED", r"const SW2_PACKED: \[u8; \(SH2 \* SH1\) / 2\] =", 144),
    ("SW3_PACKED", r"const SW3_PACKED: \[u8; SH2 / 2\] =", 6),
]
out_parts = []
for name, decl_re, expect in hex_arrays:
    blk = block_after(decl_re)
    vals = re.findall(r"0x[0-9A-Fa-f]{2}", blk)
    if len(vals) != expect:
        failures.append(f"{name}: expected {expect} bytes, extracted {len(vals)}")
    out_parts.append(emit(name, vals, "Vec<u8>", "u8", 16))

# --- i32 bias arrays ------------------------------------------------------
int_arrays = [
    ("B1", r"const B1: \[i32; H1\] =", 24),
    ("B2", r"const B2: \[i32; H2\] =", 16),
    ("B3", r"const B3: \[i32; UV_NUM_ARMS\] =", 12),
    ("SB1", r"const SB1: \[i32; SH1\] =", 24),
    ("SB2", r"const SB2: \[i32; SH2\] =", 12),
]
for name, decl_re, expect in int_arrays:
    blk = block_after(decl_re)
    vals = re.findall(r"-?\d+", blk)
    if len(vals) != expect:
        failures.append(f"{name}: expected {expect}, extracted {len(vals)}")
    out_parts.append(emit(name, vals, "Vec<i32>", "", 8))

# --- f32 normalization arrays ---------------------------------------------
float_arrays = [
    ("FEAT_MEAN", r"const FEAT_MEAN: \[f32; UV_FEATURE_DIM\] =", 16),
    ("FEAT_INV_STD", r"const FEAT_INV_STD: \[f32; UV_FEATURE_DIM\] =", 16),
    ("SFEAT_MEAN", r"const SFEAT_MEAN: \[f32; UV_SPLIT_FEATURE_DIM\] =", 16),
    ("SFEAT_INV_STD", r"const SFEAT_INV_STD: \[f32; UV_SPLIT_FEATURE_DIM\] =", 16),
    ("SPLIT_FRACS", r"pub const SPLIT_FRACS: \[f64; 7\] =", 7),
]
for name, decl_re, expect in float_arrays:
    blk = block_after(decl_re)
    vals = re.findall(r"-?\d+\.\d+", blk)
    if len(vals) != expect:
        failures.append(f"{name}: expected {expect}, extracted {len(vals)}")
    sfx = "f32" if "f64" not in decl_re else "f64"
    bt = "Vec<f32>" if sfx == "f32" else "Vec<f64>"
    out_parts.append(emit(name, vals, bt, sfx, 8))

# --- scalars ---------------------------------------------------------------
scalar_re = re.compile(
    r"const (M1|S1|M2|S2|SM1|SS1|SM2|SS2): (?:i32|u32) = (\d+);"
)
for m in scalar_re.finditer(text):
    nm, val = m.group(1), m.group(2)
    out_parts.append(f"pub const {nm}: i64 = {val};")
sb3 = re.search(r"const SB3: i32 = (-?\d+);", text)
if sb3:
    out_parts.append(f"pub const SB3: i32 = {sb3.group(1)};")
else:
    failures.append("SB3 not found")

# --- UV_POLICY_ARMS (12 struct literals x 13 fields) -----------------------
arm_blocks = re.findall(r"(?<!struct )(?<!impl )UvPolicy \{([^}]*)\}", text)
if len(arm_blocks) != 12:
    failures.append(f"UV_POLICY_ARMS: expected 12 arms, found {len(arm_blocks)}")
arm_lines = []
for ai, blk in enumerate(arm_blocks):
    fields = re.findall(r"(\w+):\s*(true|false|\d+\.\d+|\d+),", blk)
    if len(fields) != 13:
        failures.append(f"arm {ai}: expected 13 fields, found {len(fields)}")
        continue
    inner = ", ".join(f"{k}: {v}" for k, v in fields)
    arm_lines.append(f"    UvPolicy {{ {inner} }},")
arm_decl = "pub const UV_POLICY_ARMS: Vec<UvPolicy> = [\n" + "\n".join(arm_lines) + "\n];"
# verify: re-extract field values from emitted arms and compare with rust blocks
rep_arms = re.findall(r"UvPolicy \{([^}]*)\}", arm_decl)
for ai in range(min(len(arm_blocks), len(rep_arms))):
    rf = re.findall(r"(\w+):\s*(true|false|\d+\.\d+|\d+),", arm_blocks[ai])
    ef = re.findall(r"(\w+):\s*(true|false|\d+\.\d+|\d+)", rep_arms[ai])
    if [(k, v.rstrip(",")) for k, v in rf] != ef:
        failures.append(f"arm {ai}: identity FAIL")
out_parts.append(arm_decl)

block = "\n\n".join(p for p in out_parts if p) + "\n"
open(OUT, "w").write(block)

if failures:
    print("GEN FAIL:")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print(f"BYTE-IDENTITY PASS: all constant arrays + 12 policy arms emitted to {OUT}")
print(f"  emitted bytes: {len(block)}")