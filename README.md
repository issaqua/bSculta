# bSculta

A top-to-bottom rewrite of [Sculta](https://github.com/wrong-nebula/sculta) in
the [blood](https://github.com/anomalyco/blood) programming language — a
real-world test of blood, done by porting a complete application rather than
toy examples.

**This repository currently contains the toolchain container and the repo
scaffold only.** No Sculta logic has been ported yet; the port lands module by
module following the architecture analysis (see [docs/README.md](docs/README.md)).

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

```sh
make image   # build the toolchain image (pinned blood 0.0.26)
make run     # compile + run the hello-world smoke fixture inside the image, no network
make test    # smoke test with this repo mounted (test harness container)
make shell   # interactive shell with this repo mounted at /work/bsculpta
```

`make run` is the acceptance path: it compiles and executes `tests/hello.blood`
(a byte-identical copy of blood's own verified example) inside the container
and asserts the output. The runtime container has no network access
(`--network none`).

## Layout

```
Dockerfile          multi-stage: builder fetches+verifies the pinned blood archive; runtime is minimal
.dockerignore       minimal build context
docker-compose.yml  test harness: toolchain + repo mounted, network_mode none
Makefile            image / build / run / test / shell / clean
scripts/            entrypoint.sh (CI-friendly), smoke-test.sh
src/                ported blood modules land here (port plan pending)
tests/              hello.blood smoke fixture + provenance; module tests land here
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
scaffold stamped `shell-devops-engineer@task/t_033f4ff0`; README merge (scaffold + analysis Documents) stamped `rex@org`.
