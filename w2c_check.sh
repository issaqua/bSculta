#!/usr/bin/env bash
# w2c_check.sh — surface ALL parse/check errors in one pod run.
set -x
cd /tmp/work
blood check --all-errors 2>&1 | tail -60
echo "CHECK_RC=$?"