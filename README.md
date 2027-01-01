# bSculta

A top-to-bottom rewrite of [Sculta](https://github.com/wrong-nebula/sculta) in
the [blood](https://github.com/anomalyco/blood) programming language — a
real-world test of blood, done by porting a complete application rather than
toy examples.

## Port status

Measured at repo HEAD `cfdccec`; certified bytes `fce311a` (HEAD adds the
certification doc only — `git diff --stat fce311a..HEAD` is docs-only, proven
2027-01-02). Per-WP detail with commits and gates:
[docs/port-plan.md](docs/port-plan.md).

| WP | Scope | Status at HEAD |
|---|---|---|
| WP-00 | scaffold, toolchain pin, container hook-up | DONE (`e5b69e9`) |
| WP-01 | core types, math, units, analytic surfaces | DONE (`5cbbb1a`) |
| WP-02 | mesh, scene storage, invariants, transactions, selectors, op cache | DONE (`49105d6`, `7191245`, `1c74a10`) |
| WP-03 | geometry kernels: BVH, CDT, boolean, sdf blend, remesh, repair | DONE (`b392373`…`abd0c3f`) |
| WP-04 | primitives, ops, curves, sketch2d, ttf, deform, bevel, topology | COMPLETE (`7c6d0cf`..`3b53242`; decimate `8b16e1b`; op_vcolor `5c208a0`; box_uv/unwrap wiring `1701cc3`) |
| WP-05 | io: codecs, import, export, convert, formats, STEP B-Rep | COMPLETE (`c205c5d`…`516ebc5`; asset-loader slices `7a87b8f`/`0d2de3a`/`516ebc5`) |
| WP-06 | language: pipeline, compact, expr, repair, spec | COMPLETE (`751cf96`…`c859212`) |
| WP-07 | diagnostics: features, spatial, instancing, lint, uv | COMPLETE (`30dc073`; slices `cdcd58e`, `e484295`/`e44195f`/`e6fdf38`, `ca604ba`/`cc8ac23`/`1c0ab14`/`3ccd923`, `d4a5d78`) |
| WP-08 | render + blueprint | **NOT PORTED** — no `src/render/`; REN/CLI-12/13 rows are loud stubs; routed to overall-parity Phase 1 (analysis §12 ruling 1) |
| WP-09 | CLI | **PARTIAL** — config slice `3cdfb55` (gate 330/330); dispatch slice `fce311a` (harness 60/96); red-line ledger open; NEW-1/2/3 defects open; inspect/convert/ledger/doctor slices unported (loud stubs) |
| WP-10 | MCP server | **NOT PORTED** — MCP rows red on bin-env; round-9 routing flagged to orchestrator |
| WP-11 | HTTP server | **NOT PORTED** — SRV rows red on bin-env; same routing |
| WP-12 | satellites: sheet + fem | COMPLETE phase-1 (`0b2b508`, `f8db9b4`; stamps `d2d63d2`/`8862437`; gate 585/585); CLI usage parity deferred to WP-09 |
| QA suite | `t_11ce9bbc` acceptance + parity harness | **SUITE VERIFIED** at `fce311a`; pins ok 13/13 at HEAD (2027-01-02) |
| Phase 2 | print + cad satellites | deferred per §12.2 ruling — not scheduled |

**Certification verdict (2027-01-02, [docs/certification/bscult-parity-cert-2027-01-02.md](docs/certification/bscult-parity-cert-2027-01-02.md)):
SUITE VERIFIED · PORT CERTIFICATION BLOCKED** — 3 open port defects (NEW-1/2/3),
33 ledgered reds, 12 bin-env reds (WP-10/11 binaries absent), 62 green rows of
117. Full gap ledger with ids: [docs/port-plan.md §Residual gaps](docs/port-plan.md);
row-level evidence: cert doc §5–§6.

## Pinned toolchain

| Field | Value |
|---|---|
| blood | 0.0.26 (release tag `v0.0.26`; runtime string `blood 0.0.26 (#9278c48e, store vintage #33f2e756)`) |
| archive SHA-256 | `48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6` |
| image compiler | Clang 19.1.7 (Debian trixie-slim base; blood needs Clang 16+) |
| runtime needs | glibc 2.27+, x86-64-v3 (AVX2) CPU; non-root uid 1000; no network at runtime |

Details and re-verification commands: [docs/toolchain.md](docs/toolchain.md).
The Dockerfile verifies the archive fail-closed against the release's
SHA256SUMS.txt and the pinned SHA-256 build arg; a mismatch fails the build.

## Build and run — container-only

Every compile/test run happens inside the pinned toolchain image. No host
toolchain (blood, clang, rust, make) is required or used on the host side.

### 1. The image

Exact estate image (digest-pinned, proven on estate k3s 2026-12-30 via kaniko;
in-pod certification runs use this digest):

```
192.168.1.201:30500/estate/bsculpta-toolchain:0.0.26
== @sha256:a0dbc75b63c5cc56c4ebc64fc5c1a7c3598d05c929b8aaeb9924fcff8b1a49f5
```

Rebuild locally on any host with a docker daemon (equivalent artefact; `make
image` wraps this with the same build args):

```sh
docker build -t bsculpta-toolchain:0.0.26 \
  --build-arg BLOOD_VERSION=0.0.26 \
  --build-arg BLOOD_SHA256=48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6 .
```

### 2. Toolchain smoke test (acceptance path)

```sh
docker run --rm --network none bsculpta-toolchain:0.0.26
# → blood 0.0.26 (#9278c48e, store vintage #33f2e756)
# → PASS: smoke test emitted 'hello, world'
```

Compiles and executes `tests/hello.blood` (byte-identical copy of blood's own
verified example) inside the container and asserts the output. The runtime
container has no network access. Proven 2026-12-30 on the estate acceptance
pod (digest-pinned, imageID cross-checked); `make smoke` runs the same command
where a docker daemon exists.

### 3. Build and run bSculta itself

From the repo root (repo mounted at `/work/bsculpta`; the image entrypoint runs
the smoke test when given no command, so pass a command to override it —
`scripts/entrypoint.sh` execs its args):

```sh
docker run --rm -v "$PWD":/work/bsculpta -w /work/bsculpta --network none \
  bsculpta-toolchain:0.0.26 bash -lc '
    blood check . --all-errors &&
    blood build bsculpta.main -o /tmp/bsculpta &&
    /tmp/bsculpta version &&
    /tmp/bsculpta eval tests/parity/fixtures/scripts/box.blood'
```

Expected output (measured in-pod at HEAD `cfdccec`, 2027-01-02):

```
ok: check
ok: built bsculpta.main -> /tmp/bsculpta
sculta 0.6.0
OK [0.40ms] parts=1
- a: V=8 F=6 WT=ok NM=0 B=0 g=0 vol=6.000 bbox=... size=[1.00,2.00,3.00]
  tags: back(1) bottom(1) front(1) left(1) right(1) top(1)
diff: +a (vol=6.000)
```

Inside any shell on the image (`docker run --rm -it -v "$PWD":/work/bsculpta
-w /work/bsculpta --network none bsculpta-toolchain:0.0.26 bash`, or an estate
pod on the same digest) run the same raw commands. Two measured caveats:

- **`make` is absent inside the image.** The repo Makefile's container targets
  (`make check`/`test`/`run`) shell out to `blood` on PATH and cannot run
  inside the image as-is; use the raw `blood` commands above.
- **`make run` was broken at `cfdccec` — fixed (card t_88330448).** The old
  `ENTRY ?= src/main.blood` failed as a single file: `[load] rejected
  unbound_name: bsculpta.run is not bound` (exit 1; `run` is defined in
  `src/cli/main.blood:609` and is not linked when `main.blood` runs
  standalone). `ENTRY` is now the package entry `bsculpta.main`; re-verified
  in-pod 2027-01-02 at the fix commit: `blood run bsculpta.main -- version`
  exit 0 (`sculta 0.6.0`), pins ok 13/13 before and after. The raw commands
  above remain the portable in-image form while `make` is absent.

CLI surface: `/tmp/bsculpta <command> [flags] <script>` — `help`, `version`,
`spec` (topics + `--gbnf`), `eval`, `lint`, and six further commands wired by
the dispatch slice (`fce311a`). Exit codes 0/1/2/3 per the CLI contract.

### 4. Hosts without a docker daemon

The same digest-pinned image runs as cluster pods on the estate k3s; the exact
in-pod gate sequence (sync → pins → check → build → shell verify → harness) is
recorded in cert doc §8. Note: the `bin/cluster.sh` sync harness used for
those runs lives outside this repo (workspace-external estate tooling) — it is
not a repo instruction, and the cert doc is the authoritative reproduction
record. Authoring host measured 2027-01-02: docker CLI 26.1.5 present, daemon
absent (`/var/run/docker.sock` unreachable) — all runs above went through the
cluster path.

## Acceptance suite and certification

Suite `bscult-acceptance-2026-12-30.1` (117 rows; contract:
[tests/SUITE.md](tests/SUITE.md)). Goldens were captured from the reference
sculta v0.6.0 release binaries with sha-verified tarballs; workers under test
never edit `tests/parity/**`. Suite bytes are pin-enforced
(`tests/run_acceptance.sh --check-pins` — ok 13/13 at HEAD, 2027-01-02); moving
a pinned target without a quality-lane cause row + re-pin voids verdicts
(C-PE-3/7).

In-container verification sequence (cert §8 order; needs the port binary only):

```sh
bash tests/run_acceptance.sh --check-pins          # pin integrity, rc=0
blood check . --all-errors                        # ok
blood build bsculpta.main -o /tmp/bsculpta        # ok
BSCULTA_BIN=/tmp/bsculpta bash tests/run_acceptance.sh --verify   # shell rows
cd tests/harness && BSCULTA_BIN=/tmp/bsculpta blood test --engine native
```

Current result at certified bytes (reproduced exactly by the quality-engineer
certification run, 2027-01-02): shell rows `okc=2 fail=12 exempt=7` (the 12
fails are MCP/SRV `bin env` unset — WP-10/11 binaries unported); harness
`picked=96 passed=60 failed=36`; root native suite `592/592`. The 36 harness
reds decompose into the ledger groups below. `--engine native` is required
(the row driver spawns real binaries + real FS; the VM engine refuses by
design). Reference-binary capture (`--capture`) is authoring-time only.

## Residual gaps (summary)

Authoritative ledger with ids, blockers, and workaround/stub status:
[docs/port-plan.md §Residual gaps](docs/port-plan.md). Row-level evidence:
cert doc §5–§6. Expressibility gaps G-01..G-15: [docs/gap-register.md](docs/gap-register.md).

| Group | Rows / ids | Blocks | Status at HEAD |
|---|---|---|---|
| NEW-1 port defect | CLI-14a | unit symbol duplicated in observation header (`unit=mm mm` vs golden `unit=mm`) | open; reproduced in-pod at HEAD 2027-01-02; routed to developer via root task |
| NEW-2 port defect | CLI-15a | `--no-fs` parsed but not enforced (port exit 0 vs expected exit 1 sandbox rejection; security-adjacent) | open; routed |
| NEW-3 port defect | CLI-15b | `--max-faces` rejected as unknown flag (exit 2 vs expected exit 1 budget text); twin of ledgered CLI-21 | open; routed |
| Ledger: export slice | CLI-06a, CLI-07, CLI-08, IO-02 | `files_out` bytes + NOTE lines need non-GLB export writers + wiring | sibling-workspace export slice unmerged; merge/routing decision pending with orchestrator; loud stubs where unported |
| Ledger: core card | CLI-05c, CLI-05d, LANG-02d, CLI-09a, CLI-09b, LANG-11, CLI-21 | strict-mode hard InvariantViolation parity | `t_9e14cfde` patch COMPLETE (gate 601/601) but unmerged per worker rule; facade exit-3/JSON wiring pending |
| Ledger: WP-08 stubs | CLI-12a–f, CLI-13a–c, REN-01, REN-02a, REN-02b, REN-04 | render/draw parity | loud TODO stubs per port-plan rule 3; owner: overall-parity Phase 1 |
| Ledger: WP-09 stubs | CLI-16a–d, CLI-17, CLI-18, CLI-18b, IO-06a, IO-06b | inspect/convert/ledger/doctor rows | loud TODO stubs per rule 3 |
| Bin-env WP-10/11 | MCP-01a–06a, SRV-01a–02b | MCP/SRV shell rows | binaries unported; rows correctly wired, grade once binaries land; round-9 routing question open with orchestrator |
| Exempt (7) | SAT-03/04, LIB-GEOM-03, LIB-TX-01, LIB-TX-03, LIB-WP01, LIB-KERNEL | — | per SUITE.md contract; library-level rows verified by the port's own suites |

Expressibility register: G-01/02/03/04/06/08/09/10 workarounds implemented per
WP; G-05 (ownership soundness) and G-11 (pre-alpha churn) risk accepted with
named mitigations (asan/tsan flags, pinned compiler + snapshot, parity suite
re-run on bump); G-07/G-12/G-13/G-14/G-15 out of scope by ruling with revisit
triggers. Loud deviations recorded in module headers + port-plan acceptance
block: D2 (compact placeholder selectors — engine ported, compact fails loudly),
D18 (add_instances identity-Trs loud wrap), D21 (decal_anchor parse unported,
parser.blood:8474), D30/D31 (op_vcolor f64-intermediate-chain deviation),
dormant strict_manifold chain on trunk (strict-validation patch unmerged).

## Documents

- [`docs/architecture-analysis.md`](docs/architecture-analysis.md) — authoritative Sculta
  analysis: module map, responsibilities, public interfaces, invariants, behaviour inventory
  (BH-xx), blood assessment, module mapping, scope rulings.
- [`docs/sculta-core-module-map.md`](docs/sculta-core-module-map.md) — per-file detail of the
  59-file sculta-core kernel.
- [`docs/gap-register.md`](docs/gap-register.md) — every blood expressibility gap (G-xx) with
  a named disposition.
- [`docs/port-plan.md`](docs/port-plan.md) — ordered work packages (WP-xx) with acceptance
  criteria, per-WP status board with commits, residual-gap ledger, discrepancy flags.
- [`docs/blood-port-rules.md`](docs/blood-port-rules.md) — porting idioms and rules.
- [`docs/certification/bscult-parity-cert-2027-01-02.md`](docs/certification/bscult-parity-cert-2027-01-02.md) —
  parity certification at `fce311a`: suite verification, port-defect findings, reproduction commands.
- [`docs/toolchain.md`](docs/toolchain.md) — toolchain pin provenance + re-verification.
- [`tests/SUITE.md`](tests/SUITE.md) — acceptance-suite contract, masks, exemptions, pin rows.

Analysed sources: sculta @ `36d0cfe`, blood @ `c816a99`. Stamp: `domain-architect@estate/standards`.

## Layout

```
Dockerfile          multi-stage: builder fetches+verifies the pinned blood archive; runtime is minimal
.dockerignore       minimal build context
docker-compose.yml  test harness: toolchain + repo mounted, network_mode none
Makefile             image / smoke / shell / build / clean (docker host side) + check / test / run
                     (container-side conveniences; see caveats in "Build and run" — `make` absent
                     in image; `make run` ENTRY fixed to the package entry, card t_88330448)
workspace.blood     workspace manifest; pins the blood compiler (0.0.26, G-11)
package.blood       package metadata (name: bsculpta); entry point live since WP-09
assets/              data assets: sculta_pipe.gbnf byte-copy (BH-LANG-11)
scripts/             entrypoint.sh (CI-friendly), smoke-test.sh
src/                 ported blood modules: core/, geom/, io/, lang/, scene/, sat/, config/, cli/
tests/               hello.blood smoke fixture + acceptance suite (SUITE.md contract) + port tests
docs/                toolchain pin, architecture analysis, gap register, port plan, certification
```

## Verification status

- Toolchain pin proven host-side (download, `sha256sum -c` OK, extract,
  `blood --version` offline): see [docs/toolchain.md](docs/toolchain.md).
- Container build + run EXECUTED 2026-12-30 on the estate k3s (daemonless
  kaniko build — the authoring host has no docker daemon; re-measured
  2027-01-02): image
  `192.168.1.201:30500/estate/bsculpta-toolchain:0.0.26` ==
  `@sha256:a0dbc75b63c5cc56c4ebc64fc5c1a7c3598d05c929b8aaeb9924fcff8b1a49f5`;
  acceptance pod ran the baked smoke test: `PASS: smoke test emitted 'hello,
  world'`. Builder pre-test per D-064; independent acceptance stamp is
  qa-tester's. Details + deviations: [docs/toolchain.md](docs/toolchain.md).
- Fresh in-container gate at HEAD `cfdccec` re-executed 2027-01-02 (cluster
  path, digest-pinned pod): check ok, build ok (5,007,768 B), version
  byte-exact vs reference, eval smoke green, pins 13/13. Full certification
  verdict + evidence: cert doc above.

## Upstream

- blood (toolchain source of truth): https://github.com/anomalyco/blood — MIT
- Sculta (the application being ported): https://github.com/wrong-nebula/sculta
- bSculta: https://github.com/issaqua/bSculta — MIT (see LICENSE)

---
scaffold stamped `shell-devops-engineer@task/t_033f4ff0`; README merge (scaffold + analysis Documents) stamped `rex@org`; port status + dev-loop stamped `developer@task/t_d5b1e45e`; container-only rewrite + port status + residual-gap summary stamped `documenter@task/t_e5633b22` (2027-01-02, measured at HEAD `cfdccec`).