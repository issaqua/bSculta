#!/usr/bin/env python3
"""gen_spec_literals.py — WP-06 spec slice generator + byte-identity verifier.

Extracts the spec-surface strings from sculta/crates/sculta-lang/src/lib.rs
(SPEC_PIPE :211 raw block, SPEC_COMPACT :365 raw block, spec_topic arms
:273-359 normal strings with \\n/\\\"/\\\\ escapes and \\<newline> line
continuations), generates src/lang/spec.blood + src/lang/spec_tests.blood
with verbatim blood literals, then re-extracts the blood literals and
compares bytes against the rust side.

Run:  python3 docs/tools/gen_spec_literals.py          (generate + verify)
      python3 docs/tools/gen_spec_literals.py --verify-only

Host tool — evidence only, NOT a build step (container gate stays
blood check / blood test --engine native).
"""
import re
import sys

LIB = "../sculta/crates/sculta-lang/src/lib.rs"
SPEC_BLOOD = "src/lang/spec.blood"
TESTS_BLOOD = "src/lang/spec_tests.blood"

TOPICS = [
    ("patterns", '"patterns"'),
    ("deform", '"deform"'),
    ("curves", '"curves"'),
    ("uv", '"uv" | "normals"'),
    ("remesh", '"remesh"'),
    ("scene", '"scene"'),
    ("stdlib", '"stdlib" | "lib" | "library" | "hardware" | "macros" | "idioms"'),
    ("limits", '"limits"'),
]

VALID_LIST = "patterns, deform, curves, uv, remesh, scene, stdlib, limits"


def scan_rust_literal(src, pos):
    """Scan a normal rust string literal starting at the opening quote.
    Returns (processed_content, pos_after_closing_quote). Applies rust escape
    semantics: \\n -> newline, \\\" -> quote, \\\\ -> backslash, \\t -> tab,
    \\<newline> -> continuation (newline + leading whitespace stripped).
    Leading whitespace/newlines before the opening quote are skipped."""
    while src[pos] in " \t\n":
        pos += 1
    assert src[pos] == '"', f"expected opening quote at {pos}"
    pos += 1
    out = []
    while True:
        c = src[pos]
        if c == "\\":
            n = src[pos + 1]
            if n == "\n":
                pos += 2
                while src[pos] in " \t":
                    pos += 1
            elif n == "n":
                out.append("\n"); pos += 2
            elif n == '"':
                out.append('"'); pos += 2
            elif n == "\\":
                out.append("\\"); pos += 2
            elif n == "t":
                out.append("\t"); pos += 2
            else:
                raise ValueError(f"unknown rust escape \\{n!r} at offset {pos}")
        elif c == '"':
            return "".join(out), pos + 1
        else:
            out.append(c); pos += 1


def scan_blood_literal(src, pos):
    """Scan a generated blood single-line literal (opening quote at pos).
    Returns (unescaped_content, pos_after_closing_quote). Inverse of
    blood_escape: \\\\ -> backslash, \\\" -> quote, \\n -> newline."""
    assert src[pos] == '"', f"expected opening quote at {pos}"
    pos += 1
    out = []
    while True:
        c = src[pos]
        if c == "\\":
            n = src[pos + 1]
            if n == "n":
                out.append("\n"); pos += 2
            elif n == '"':
                out.append('"'); pos += 2
            elif n == "\\":
                out.append("\\"); pos += 2
            else:
                raise ValueError(f"unknown blood escape \\{n!r} at offset {pos}")
        elif c == '"':
            return "".join(out), pos + 1
        else:
            out.append(c); pos += 1


def blood_escape(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def check_hazards(name, s):
    if "${" in s:
        raise ValueError(f"{name}: contains '${{' which blood would interpolate — needs workaround")


def extract_all(src):
    """Returns dict: raw SPEC_PIPE, raw SPEC_COMPACT, processed topic strings
    in TOPICS order, processed limits string, exact err template."""
    out = {}
    m = re.search(r'pub const SPEC_PIPE: &str = r#"(.*?)"#;', src, re.S)
    assert m, "SPEC_PIPE raw block not found"
    out["spec_pipe"] = m.group(1)
    m = re.search(r'pub const SPEC_COMPACT: &str = r#"(.*?)"#;', src, re.S)
    assert m, "SPEC_COMPACT raw block not found"
    out["spec_compact"] = m.group(1)
    topics = {}
    for key, pattern in TOPICS:
        idx = src.find(pattern + " => Ok(")
        assert idx >= 0, f"topic arm {pattern!r} not found"
        pos = idx + len(pattern + " => Ok(")
        content, _ = scan_rust_literal(src, pos)
        topics[key] = content
    out["topics"] = topics
    m = re.search(
        r'Err\(format!\("unknown spec topic \'\{other\}\' \(valid: ([^)]+)\)"\)\)',
        src,
    )
    assert m, "unknown-topic Err format not found"
    assert m.group(1) == VALID_LIST, f"valid list mismatch: {m.group(1)!r}"
    return out


def gen_spec_blood(d):
    tmpl = """// spec.blood — port of the sculta sculta-lang/src/lib.rs spec surface
// (developer@task/t_d5b1e45e, WP-06 spec slice, 2027-01-01).
//
// Scope: SPEC_PIPE (lib.rs:211-223), SPEC_COMPACT (lib.rs:365-377),
// spec_topic (lib.rs:271-362). op_usage_hint (lib.rs:226-270) already landed
// verbatim in parser.blood (E4b-1 stamp); LangError::from_scene (lib.rs:31-48)
// landed in parser.blood (E4a).
//
// Byte-identity: every literal below is generated verbatim from lib.rs by
// docs/tools/gen_spec_literals.py, which re-extracts both sides and compares
// bytes (`python3 docs/tools/gen_spec_literals.py --verify-only`). The lib.rs
// eval_script integration tests (:383-662) are owned by the parser/compact
// slices (pins landed there); spec_tests.blood pins the spec surface itself.
//
// Deviations:
//   D1  SPEC_PIPE_GBNF (lib.rs:207, include_str! grammar asset) is NOT a blood
//       constant — blood has no include_str!. The asset bytes/sculta_pipe.gbnf
//       is byte-identical to sculta/grammar/sculta_pipe.gbnf (sha256
//       07895b2f... verified 2027-01-01); the --gbnf output path is CLI card
//       (WP-09) scope and reads the asset file at runtime.
//   D2  spec_topic returns Result<str, str> (owned) vs rust
//       Result<&'static str, String> — no observable difference.
//   D3  rust match arms -> blood if-else chain, arm order preserved; topic
//       normalisation std.text.lower(std.text.trim(x)) == rust
//       topic.trim().to_lowercase() (units.blood precedent).
//   Note: the \\" sequences inside SPEC_PIPE/SPEC_COMPACT are literal
//       backslash+quote characters in the rust raw strings (intentional: the
//       spec text is embedded in MCP tool schemas); preserved byte-for-byte.

/// The Pipe-dialect spec text (lib.rs:211). Verbatim — generated.
pub const SPEC_PIPE: str = "__SPEC_PIPE__"

/// The Compact-dialect spec text (lib.rs:365). Verbatim — generated.
pub const SPEC_COMPACT: str = "__SPEC_COMPACT__"

/// Spec discovery by topic name (lib.rs:271-362). Trim + case-insensitive;
/// unknown topics fail with the exact sculta text listing valid topics.
pub fn spec_topic(topic: str) -> Result<str, str> {
    let t: str = std.text.lower(std.text.trim(topic))
    if t == "patterns" {
        return .Ok("__T_patterns__")
    } else if t == "deform" {
        return .Ok("__T_deform__")
    } else if t == "curves" {
        return .Ok("__T_curves__")
    } else if t == "uv" || t == "normals" {
        return .Ok("__T_uv__")
    } else if t == "remesh" {
        return .Ok("__T_remesh__")
    } else if t == "scene" {
        return .Ok("__T_scene__")
    } else if t == "stdlib" || t == "lib" || t == "library" || t == "hardware" || t == "macros" || t == "idioms" {
        return .Ok("__T_stdlib__")
    } else if t == "limits" {
        return .Ok("__T_limits__")
    }
    return .Err("unknown spec topic '${t}' (valid: __VALID__)")
}
"""
    s = tmpl
    s = s.replace("__SPEC_PIPE__", blood_escape(d["spec_pipe"]))
    s = s.replace("__SPEC_COMPACT__", blood_escape(d["spec_compact"]))
    for key, _ in TOPICS:
        s = s.replace(f"__T_{key}__", blood_escape(d["topics"][key]))
    s = s.replace("__VALID__", VALID_LIST)
    return s


def gen_tests_blood(d):
    tmpl = """// spec_tests.blood — parity pins for the spec surface (WP-06 spec slice,
// developer@task/t_d5b1e45e). Byte-identity of the literals themselves is
// proven by docs/tools/gen_spec_literals.py (host evidence tool, not a build
// step); these pins test spec_topic behaviour: exact texts, trim/case
// normalisation, aliases, non-emptiness. The lib.rs eval_script integration
// tests (:383-662) belong to the parser/compact slices (pins landed there).

fn spec_topic_str(topic: str) -> str fails { bsculpta.LangErr } {
    let r: Result<str, str> = spec_topic(topic)
    let out: str = ""
    match r {
        Result.Ok(v) => { out = v }
        Result.Err(e) => fail bsculpta.LangErr { msg: e }
    }
    return out
}

test "spec_topic limits exact string" {
    let lim: str = spec_topic_str("limits")?;
    assert(lim == "__LIMITS__")
}

test "spec_topic unknown exact error text" {
    let r: Result<str, str> = spec_topic("bogus")
    match r {
        Result.Ok(_) => fail bsculpta.LangErr { msg: "spec_topic('bogus') must fail" }
        Result.Err(e) => assert(e == "unknown spec topic 'bogus' (valid: __VALID__)")
    }
}

test "spec_topic trims and lowercases input" {
    assert(spec_topic_str(" LIMITS ")? == spec_topic_str("limits")?)
    assert(spec_topic_str("PaTtErNs")? == spec_topic_str("patterns")?)
}

test "spec_topic aliases resolve identically" {
    assert(spec_topic_str("uv")? == spec_topic_str("normals")?)
    assert(spec_topic_str("stdlib")? == spec_topic_str("lib")?)
    assert(spec_topic_str("stdlib")? == spec_topic_str("library")?)
    assert(spec_topic_str("stdlib")? == spec_topic_str("hardware")?)
    assert(spec_topic_str("stdlib")? == spec_topic_str("macros")?)
    assert(spec_topic_str("stdlib")? == spec_topic_str("idioms")?)
}

test "spec_topic every topic returns non-empty text" {
    for op in ["patterns", "deform", "curves", "uv", "normals", "remesh", "scene", "stdlib", "limits"] {
        assert(spec_topic_str(op)? != "")
    }
}

test "spec constants are non-empty" {
    assert(SPEC_PIPE != "")
    assert(SPEC_COMPACT != "")
}
"""
    s = tmpl.replace("__LIMITS__", blood_escape(d["topics"]["limits"]))
    s = s.replace("__VALID__", VALID_LIST)
    return s


def verify(spec_src, tests_src, d):
    ok = True
    rows = []

    def cmp(name, rust_s, blood_s):
        nonlocal ok
        if rust_s == blood_s:
            rows.append((name, len(rust_s), "PASS"))
        else:
            ok = False
            i = next((k for k in range(min(len(rust_s), len(blood_s))) if rust_s[k] != blood_s[k]), min(len(rust_s), len(blood_s)))
            rows.append((name, f"FAIL at byte {i}: rust={rust_s[i:i+40]!r} blood={blood_s[i:i+40]!r}"))

    # SPEC_PIPE / SPEC_COMPACT round-trip
    for key, const in (("spec_pipe", "SPEC_PIPE"), ("spec_compact", "SPEC_COMPACT")):
        marker = f'pub const {const}: str = "'
        idx = spec_src.find(marker)
        assert idx >= 0, f"{const} literal not found in {SPEC_BLOOD}"
        content, _ = scan_blood_literal(spec_src, idx + len(marker) - 1)
        cmp(const, d[key], content)

    # topic literals: collect all .Ok literals in arm order (== TOPICS order)
    found = []
    marker = 'return .Ok("'
    idx = 0
    while True:
        j = spec_src.find(marker, idx)
        if j < 0:
            break
        content, nxt = scan_blood_literal(spec_src, j + len(marker) - 1)
        found.append(content)
        idx = nxt
    assert len(found) == len(TOPICS), f"expected {len(TOPICS)} .Ok literals, found {len(found)}"
    for i, (key, _) in enumerate(TOPICS):
        cmp(f"topic:{key}", d["topics"][key], found[i])

    # limits literal in tests
    marker = 'assert(lim == "'
    idx = tests_src.find(marker)
    assert idx >= 0, "limits assert not found in tests"
    content, _ = scan_blood_literal(tests_src, idx + len(marker) - 1)
    cmp("tests:limits", d["topics"]["limits"], content)

    print(f"{'literal':<22} {'bytes':>7}  result")
    for name, size, res in rows:
        print(f"{name:<22} {size:>7}  {res}")
    print("BYTE-IDENTITY:", "PASS" if ok else "FAIL")
    return ok


def main():
    verify_only = "--verify-only" in sys.argv
    src = open(LIB, encoding="utf-8").read()
    d = extract_all(src)
    check_hazards("SPEC_PIPE", d["spec_pipe"])
    check_hazards("SPEC_COMPACT", d["spec_compact"])
    for key, s in d["topics"].items():
        check_hazards(f"topic:{key}", s)
    if not verify_only:
        spec_src = gen_spec_blood(d)
        tests_src = gen_tests_blood(d)
        open(SPEC_BLOOD, "w", encoding="utf-8").write(spec_src)
        open(TESTS_BLOOD, "w", encoding="utf-8").write(tests_src)
        print(f"wrote {SPEC_BLOOD} ({len(spec_src)} bytes) and {TESTS_BLOOD} ({len(tests_src)} bytes)")
    else:
        spec_src = open(SPEC_BLOOD, encoding="utf-8").read()
        tests_src = open(TESTS_BLOOD, encoding="utf-8").read()
    sys.exit(0 if verify(spec_src, tests_src, d) else 1)


if __name__ == "__main__":
    main()