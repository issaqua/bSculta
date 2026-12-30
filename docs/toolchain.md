# Pinned blood toolchain

Reproducibility anchor: a pinned blood release archive, verified fail-closed by
SHA-256 at image build time. No floating refs anywhere in the build.

## Pin

| Field | Value |
|---|---|
| blood version | 0.0.26 |
| release tag | `v0.0.26` (tag commit `5e39bf1df33b6f948a10ad29dc8060682bf0233d`) |
| archive | `blood-0.0.26-linux-x86_64.tar.gz` |
| archive SHA-256 | `48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6` |
| reported version | `blood 0.0.26 (#9278c48e, store vintage #33f2e756)` |
| upstream | https://github.com/anomalyco/blood (MIT) |

The builder stage downloads the archive plus the release's `SHA256SUMS.txt`,
checks the archive against both sources (release sums file AND the `BLOOD_SHA256`
build arg), and only then extracts. A mismatch fails the build.

## Runtime requirements (from upstream docs)

- Linux x86-64: glibc 2.27+, **Clang 16+** (`$BLOOD_CC`), Intel Haswell / AMD Zen
  or newer (the `linux-x64` release target is x86-64-v3/AVX2; use `BLOOD_CPU=generic`
  to build for older CPUs). The runtime image installs Debian trixie's `clang`.
- The archive root must contain `blood` and `std-store/sysroot.k2`; the builder
  asserts both. Only `blood` + `std-store` are copied into the runtime stage
  (`blood-dev`, man pages and docs are build-time extras, not runtime needs).
- The blood cache lives in `$HOME/.cache/blood`; the image runs as non-root
  user `bsculpta` (uid 1000) with a writable home, and needs no network.

## Re-verify the pin (host-side, no docker needed)

```sh
ver=0.0.26
host=linux-x86_64
archive="blood-$ver-$host.tar.gz"
base="https://github.com/anomalyco/blood/releases/download/v$ver"
curl -fsSL "$base/$archive" -o "$archive"
curl -fsSL "$base/SHA256SUMS.txt" -o SHA256SUMS.txt
grep "  $archive\$" SHA256SUMS.txt > archive.sha256
sha256sum -c archive.sha256   # must print OK
# expected digest: 48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6
```

## Verification status (measured 2026-12-30, task t_033f4ff0)

- Host-side (Debian 13, glibc 2.41, AVX2 CPU): archive downloaded, `sha256sum -c`
  OK, extracted, `blood --version` printed the pin above with no network access.
- Container-side (EXECUTED 2026-12-30, estate k3s ns `dev`, daemonless kaniko
  build — the authoring host has no docker daemon): image built from the
  scaffold context and pushed to the estate registry as
  `192.168.1.201:30500/estate/bsculpta-toolchain:0.0.26` ==
  `@sha256:a0dbc75b63c5cc56c4ebc64fc5c1a7c3598d05c929b8aaeb9924fcff8b1a49f5`
  (tag `scaffold-5273938` carries the same digest; its label predates the two
  ownership-fix commits `a2d9ad7`/`957047e` — the digest is the identity).
  The builder-stage fail-closed verification ran in-container and passed
  (release SHA256SUMS.txt AND the `BLOOD_SHA256` build arg). The acceptance
  pod (digest-pinned; `imageID` cross-checked against the push digest) ran
  the baked smoke test and printed:
  `blood 0.0.26 (#9278c48e, store vintage #33f2e756)` then
  `PASS: smoke test emitted 'hello, world'`.
  This is a builder pre-test per D-064; the independent acceptance stamp is
  qa-tester's. Full evidence + re-verification recipe: task t_033f4ff0 comment.

## Deviations

- Runtime ownership is numeric (`chown -R 1000:1000`), not `bsculpta:bsculpta`:
  kaniko's exec environment on trixie-slim resolves no same-name group for
  `useradd` — named chown fails even with `--user-group` (measured 2026-12-30
  via diagnostic build: `useradd_rc=0`, `CHOWN-NAMED-FAILED`,
  `CHOWN-NUMERIC-OK`). The runtime contract is unchanged: non-root uid 1000.
- The `--network none` contract maps to a deny-egress NetworkPolicy in the
  cluster acceptance harness. This estate's k3s carries no NetworkPolicy
  enforcement agent (no kube-router/cilium/calico in kube-system; measured
  2026-12-30: a policy-matched pod's egress to 1.1.1.1:53 stayed open, rc=0),
  so the no-network property is demonstrated behaviourally — the smoke path
  makes no network calls (local clang compile of the baked fixture; the blood
  cache fell back to `/tmp/blood-cache-1000`) — not policy-enforced. The
  netpol manifest ships with the task evidence for re-verification on an
  enforcing cluster.
- The blood cache directory falls back to `/tmp/blood-cache-<uid>` because
  `/home` is not writable by uid 1000 in the built image (graceful upstream
  fallback, measured in the acceptance run). Cache is ephemeral across pod
  recreation — fine for a test image; consumers wanting a warm cache should
  mount one.
- Base image `debian:trixie-slim` is pinned by tag, not digest (hadolint
  DL3006/DL3007 ignored): a digest pin was attempted on 2026-12-30 but the
  registry manifest fetch returned 401 from this host; tag + trixie suite is
  the accepted drift boundary. Re-pin to a digest when a registry-authenticated
  host is available.
- `apt-get` package versions are not pinned (hadolint DL3008 ignored): the
  reproducibility anchor is the checksum-pinned blood archive; Clang only needs
  to satisfy the documented `>= 16` contract, so point releases may drift
  within the trixie suite.