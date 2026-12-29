#!/usr/bin/env bash
# Smoke test: compile and run a trivial blood hello-world inside the toolchain image.
# Contract: exit 0 and a PASS line on success; non-zero + FAIL on stderr otherwise.
# Expects: pinned blood on PATH, Clang 16+ ($BLOOD_CC), non-root user, no network.
set -euo pipefail

fixture="${SMOKE_FIXTURE:-/opt/fixture/hello.blood}"
expected="hello, world"

[[ "$(id -u)" -ne 0 ]] || { echo "FAIL: smoke test must run as non-root" >&2; exit 1; }
command -v blood >/dev/null || { echo "FAIL: blood not on PATH" >&2; exit 1; }
command -v clang >/dev/null || { echo "FAIL: clang not on PATH (blood needs Clang 16+)" >&2; exit 1; }
[[ -f "$fixture" ]] || { echo "FAIL: fixture missing: $fixture" >&2; exit 1; }

blood --version
out="$(blood run "$fixture")"

if [[ "$out" == *"$expected"* ]]; then
  echo "PASS: smoke test emitted '$expected'"
else
  echo "FAIL: expected '$expected', got: $out" >&2
  exit 1
fi