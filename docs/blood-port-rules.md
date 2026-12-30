# blood port rules (bSculta) — blood 0.0.26 syntax + parity conventions

Hard-won in WP-00/WP-01 (task t_d5b1e45e). Every port MUST follow these; the
container check/test loop is the arbiter. Reference exemplars: `src/core/units.blood`,
`src/core/math.blood`, `src/core/analytic.blood` (+ `*_tests.blood`) — all check-green
and 27/27 tests passing as of commit 5cbbb1a.

## Verification loop (container-only, no host builds)

```bash
cd /opt/data/kanban/boards/tasks/workspaces/t_d5b1e45e
CTAR_EXCLUDE="--exclude=./docs --exclude=./tests/parity --exclude=./.git" \
  bin/cluster.sh sync <UNIQUE-CM-NAME> repo        # your own ConfigMap name!
bin/cluster.sh run <UNIQUE-CM-NAME> 'blood check . 2>&1 | tail -40' 300
bin/cluster.sh run <UNIQUE-CM-NAME> 'blood test --engine native 2>&1 | tail -10' 590
```

- Use a UNIQUE configmap name per worker (e.g. `bsculpta-dev-mesh`) — the CM is
  shared state; concurrent syncs clobber each other's pod context.
- `blood test --engine native` is required (blood rows need the native engine;
  Clang 16+ in image). Foreground timeouts >600s auto-promote to background —
  keep run timeouts <= 590.
- `rm` is blocked in single-query mode: to "delete" a file, patch it to a
  `//` comment (NOT `///` — doc comments need a target) and note it for the owner.

## blood 0.0.26 syntax (v0.0.25+ rules; verified against the pinned compiler)

1. **No `impl` blocks.** `impl` is trait-only (`impl std.Show for T`). Methods are
   free functions: `pub fn T.method(receiver: T, ...) -> R { ... }`. No `self`
   anywhere — name the receiver like any parameter.
2. **`let` is mutable.** No `let mut`. Locals are mutable until borrowed. For a
   mutating parameter write `mut b: Aabb` in the signature (not `b: mut Aabb`).
3. **Call sites of mut-taking functions need `mut` on the argument:**
   `solve_3x3(mut j, mut [-f0, -f1, -f2])`. Convention errors name the argument.
4. **Struct literals need an expected type.** `.{ x: .. }` only where the type is
   known (declared return/field/param/const). In `let` bindings write the full
   name: `Vec3 { x: .., y: .., z: .. }`.
5. **Enum variants as expressions need the owner:** `Unit.Micrometer`, not
   `.Micrometer`. Pattern positions (`is .Some(p)`, match arms) are fine bare.
6. **Bare `.Some(x)` / `.None` in `let` bindings need a type annotation:**
   `let perp_scale: Option<f64> = if ... { .Some(ay) } else { .None }` then
   `let ps = perp_scale?`. A trailing `?` on the if-expression itself is rejected.
7. **Untyped float literals:** first element suffix (`[0.0f64, 0.0, 0.0]`) or
   annotate the binding (`let x: f64 = ...`) or suffix the literal (`2.0f64 / 10.0`).
   Method receivers do NOT pin argument literal types.
8. **Pattern bindings do not persist past the expression.** `assert x is .Some(p)`
   then `p.x` → unbound. Use `if x is .Some(p) { ... } else { assert false }` or
   `match x { .Some(p) => ..., .None => ... }`.
9. **Tuples:** avoid `let (a, b) = opt?` destructuring of Options; use two
   annotated Options or a match. `let (s, c) = rad.sin_cos()` (direct tuple
   return) is fine.
10. **`@derive(Copy, Eq)`** on value types (structs/enums of Copy fields). f64
    fields are Eq-derivable in this compiler.
11. **`@budget(max_heap_allocs: 0)` goes on a wrapper `fn`, not on a `test`.**
12. **Tests:** `test "name" { ... }`. IO inside tests: `provide { std.sys.Stdio }`
    is REJECTED at test top level in this snapshot; to reveal values, use a
    deliberately-failing assert with string interpolation:
    `assert "$a|$b" == "x"` (failure message prints both operands).
    Tests in `*_tests.blood` allow `?` and provide per docs, but the pinned
    compiler rejected `provide` — avoid it; prefer assert-reveals or pure logic.
13. **Doc comments `///` must attach to a declaration** (a bare `///` line at
    file top after `namespace` is fine only if followed by a decl; a stray `///`
    with no target is rejected). Use `//` for notes.
14. **Namespaces:** one namespace `bsculpta` per package; dot-path access
    (`Vec3.dot(a, b)` or `a.dot(b)`); no imports. `pub`/`priv` per visibility;
    `priv fn` is reachable from `*_tests.blood` in the same package by bare name.
15. **Strings:** interpolation `"$name"`, `"${expr}"`. `std.text.lower` for
    lowercasing (case.blood). f64 methods: `sqrt/sin/cos/sin_cos/atan2/min/max/
    abs/is_finite/to_f32/to_f64/hypot/tan/atan/clamp`; constants `std.f64.PI/
    HALF_PI/NAN/INFINITY/NEG_INFINITY`. `sin_cos()` returns `(sin, cos)`.
    NOTE: `std.f64.HALF_PI / 4.0` is pi/8, NOT pi/4 — compute angles explicitly.
16. **Effects:** `fn f() needs { std.sys.Stdio } fails { std.sys.IoError }`;
    `?` propagates. Pure math needs no effects.
17. **Ranges/loops:** `for i in 0..n`, `(col+1)..3`, `while`, `loop` + `continue`.
    `if/else` expressions return values. `match` exhaustive on enums.
18. **Arrays:** `[f64; 3]` fixed, `Vec<T>` growable; index `a[i]`; `.len()`.
    Mutation of array elements through a `let` binding works (`r[col] = 0.0`).
19. **No operator overloading (G-01):** method arithmetic `add/sub/scale/div/neg`
    with sculta operation order preserved for bit-parity (e.g. `normalized`
    divides component-wise, never scale-by-reciprocal).
20. **Maps:** blood `std.Map` is insertion-ordered (determinism win vs Rust
    HashMap). Where sculta uses BTreeMap/BTreeSet (sorted iteration), preserve
    SORTED iteration explicitly in the port (sort keys before iterating) —
    observable output order is parity-critical.

## Parity rules (port-plan standing rules)

- Rewrite idiomatically; do NOT transliterate Rust line-by-line.
- Keep the observable contract: same commands/outputs/exit codes unless a §12
  ruling says otherwise. Golden fixtures: expected values from real sculta runs.
- Where blood cannot express a behaviour: implement the recorded workaround from
  `docs/gap-register.md`, else stub with a LOUD runtime error + `TODO(G-xx)`.
- Port sculta's own `#[cfg(test)]` tests as `*_tests.blood` fixtures where they
  exist; add golden-fixture tests for parity-critical numbers.
- Stamp every file: `/// Stamp: developer@task/t_d5b1e45e` (or your worker stamp).
- Commit messages name the module/WP id. Workers under test do NOT commit/push —
  the owner (developer seat) commits after review. Do NOT edit `tests/parity/**`
  or `tests/SUITE.md` (pinned suite bytes; a move voids QA verdicts).
- Do not touch other workers' files, `docs/`, or the git repo state.

## sculta source map (WP-02)

| sculta (crates/sculta-core/src/) | LOC | blood target |
|---|---|---|
| mesh.rs | 6072 | src/core/mesh.blood |
| scene.rs (+ scene/preview.rs) | 5164 | src/scene/scene.blood |
| invariants.rs | 2253 | src/core/invariants.blood |
| selector.rs | 536 | src/core/selector.blood |
| op_cache.rs | 661 | src/core/op_cache.blood |

Reference sculta tree: `/opt/data/kanban/boards/tasks/workspaces/t_d5b1e45e/sculta`
(@ 36d0cfe). blood reference clone: `../blood-ref` (docs/guide/*, pkg/, std/).