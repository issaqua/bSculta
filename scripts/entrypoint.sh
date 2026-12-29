#!/usr/bin/env bash
# CI-friendly entrypoint: run the given command; with no args, run the smoke test.
set -euo pipefail

if [[ $# -eq 0 ]]; then
  exec smoke-test.sh
fi
exec "$@"