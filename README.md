# bSculta

A top-to-bottom rewrite of [Sculta](https://github.com/wrong-nebula/sculta) in
the [blood](https://github.com/anomalyco/blood) programming language — a
real-world test of blood, done by porting a complete application rather than
toy examples.

**Port in progress (WP-04).** Ported so far, all verified by `blood check` +
`blood test --engine native` inside the pinned toolchain container:
`src/core/` (analytic, invariants, math, mesh, op_cache, selector, units),
`src/geom/` (boolean, boolean_boxes, bvh4, cdt, primitives, remesh, repair,
sdf_blend, ops, curves) and `src/scene/` (scene). Within WP-04, remaining:
deform/solidify, bevel + bevel_pro, decimate, imprint, sketch2d, ttf, topology;
WP-05…WP-12 not started. The port lands module by module following the
architecture analysis (see [docs/README.md](docs/README.md)); per-module done
marks and the gap list live in the port plan and gap register.

## Documents

- [`docs/architecture-analysis.md`](docs/architecture-analysis.md) — authoritative Sculta
  analysis: module map, responsibilities, public interfaces, invariants, behaviour inventory
  (BH-xx), blood assessment, module mapping, scope rulings.
- [`docs/sculta-core-module-map.md`](docs/sculta-core-module-map.md) — per-file detail of the
  59-file sculta-core kernel.
- [`docs/gap-register.md`](docs/gap-register.md) — every blood expressibility gap (G-xx) with
  a named disposition.
- [`docs/port-plan.md`](docs/port-plan.md) — ordered work packages (WP-xx) with acceptance
  criteria, for splitting the port across workers.

Analysed sources: sculta @ `36d0cfe`, blood @ `c816a99`. Stamp: `domain-architect@estate/standards`.

## Pinned toolchain

| Field | Value |
|---|---|
| blood | 0.0.26 (release tag `v0.0.26`, tag commit `5e39bf1df33b6f948a10ad29dc8060682bf0233d`) |
| archive SHA-256 | `48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6` |
| runtime needs | Clang 16+, glibc 2.27+, x86-64-v3 (AVX2) CPU; no network at runtime |

Details and re-verification commands: [docs/toolchain.md](docs/toolchain.md).
The Dockerfile verifies the archive fail-closed against the release's
SHA256SUMS.txt and the pinned SHA-256 build arg; a mismatch fails the build.

## Quickstart

Container-internal targets (run inside the pinned blood toolchain image — the
acceptance path; no host toolchain needed):

```sh
make check   # blood check on the package (WP-00 gate)
make test    # acceptance suite entrypoint (delegates to tests/Makefile;
             # red-from-birth until ported binaries exist)
make run     # compile+run the bSculta CLI entry (src/main.blood, from WP-09)
```

Host-side docker entry points (where a docker daemon exists):

```sh
make image   # build the toolchain image (pinned blood 0.0.26)
make smoke   # compile + run the hello-world smoke fixture inside the image, no network
make shell   # interactive shell with the repo mounted at /work/bsculpta
```

`make smoke` is the toolchain acceptance path: it compiles and executes
`tests/hello.blood` (a byte-identical copy of blood's own verified example)
inside the container and asserts the output. The runtime container has no
network access (`--network none`).

Where no docker daemon exists (estate hosts), the same image runs as a
digest-pinned cluster pod (`estate/bsculpta-toolchain:0.0.26`,
`@sha256:a0dbc75b…`); compile/test runs happen there, never on the host.

Dev-loop commands used for the port (k8s raw-API sync/run, no docker needed):

```sh
# sync the tree into a uniquely-named ConfigMap, then run check/tests in a pod
CTAR_EXCLUDE="--exclude=./.git --exclude=./docs --exclude=./tests/parity/expected \
  --exclude=./tests/parity/fixtures/meshes" \
  bash bin/cluster.sh sync <unique-cm-name> repo
bash bin/cluster.sh run <unique-cm-name> 'blood check . 2>&1 | tail -20' 400
bash bin/cluster.sh run <unique-cm-name> 'blood test --engine native 2>&1 | tail -6' 400
```

Foreground runs must stay under 600s (the harness auto-promotes longer runs to
tracked background processes). `blood test --engine native` is required; the
parity suite under `tests/parity/` is pinned (never edit expected fixtures).

## Layout

```
Dockerfile          multi-stage: builder fetches+verifies the pinned blood archive; runtime is minimal
.dockerignore       minimal build context
docker-compose.yml  test harness: toolchain + repo mounted, network_mode none
Makefile            image / smoke / shell (docker host side) + check / test / run (container side)
workspace.blood     workspace manifest; pins the blood compiler (0.0.26, G-11)
package.blood       package metadata (name: bsculpta); entry lands with WP-09
assets/             data assets: sculta_pipe.gbnf byte-copy (BH-LANG-11)
scripts/            entrypoint.sh (CI-friendly), smoke-test.sh
src/                ported blood modules land here (port plan order)
tests/              hello.blood smoke fixture + acceptance suite (t_11ce9bbc) + port tests
docs/               toolchain pin + architecture analysis, gap register, port plan (see Documents)
```

## Verification status

- Toolchain pin proven host-side (download, `sha256sum -c` OK, extract,
  `blood --version` offline): see [docs/toolchain.md](docs/toolchain.md).
- Container build + run EXECUTED 2026-12-30 on the estate k3s (daemonless
  kaniko build — the authoring host has no docker daemon): image
  `192.168.1.201:30500/estate/bsculpta-toolchain:0.0.26` ==
  `@sha256:a0dbc75b63c5cc56c4ebc64fc5c1a7c3598d05c929b8aaeb9924fcff8b1a49f5`;
  acceptance pod (digest-pinned, imageID cross-checked) ran the baked smoke
  test: `blood 0.0.26 (#9278c48e, store vintage #33f2e756)` then
  `PASS: smoke test emitted 'hello, world'`. Builder pre-test per D-064;
  the independent acceptance stamp is qa-tester's. Details + deviations:
  [docs/toolchain.md](docs/toolchain.md).

## Upstream

- blood (toolchain source of truth): https://github.com/anomalyco/blood — MIT
- Sculta (the application being ported): https://github.com/wrong-nebula/sculta
- bSculta: https://github.com/issaqua/bSculta — MIT (see LICENSE)

---
scaffold stamped `shell-devops-engineer@task/t_033f4ff0`; README merge (scaffold + analysis Documents) stamped `rex@org`; port status + dev-loop stamped `developer@task/t_d5b1e45e`.
