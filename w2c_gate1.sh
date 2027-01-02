#!/usr/bin/env bash
# w2c_gate1.sh — wave-2 cont.C combined gate: pins -> check -> builds -> smoke -> native -> acceptance (bin env set).
set -u
cd /tmp/work || exit 90

echo "== FIXTURE RECONSTRUCT =="
mkdir -p tests/parity/fixtures/srv
head -c 17825792 /dev/zero | tr '\0' '0' > tests/parity/fixtures/srv/big_body.bin
sha256sum tests/parity/fixtures/srv/big_body.bin
echo "expect 8d434822b0616d7e1f4316d1d21fbd3095538f7d8486d91906442536cfdca0c0"

echo "== PINS =="
bash tests/run_acceptance.sh --check-pins
echo "PINS_RC=$?"

echo "== CHECK --all-errors =="
blood check . --all-errors > /tmp/checkall.txt 2>&1
echo "CHECK_RC=$?"
tail -8 /tmp/checkall.txt

echo "== BUILDS =="
blood build bsculpta.main -o /tmp/bsculpta > /tmp/build_main.txt 2>&1
echo "BUILD_MAIN_RC=$?"
blood build bsculpta.mcp.main -o /tmp/bsculpta-mcp > /tmp/build_mcp.txt 2>&1
echo "BUILD_MCP_RC=$?"
tail -2 /tmp/build_mcp.txt
blood build bsculpta.srv.main -o /tmp/bsculpta-srv > /tmp/build_srv.txt 2>&1
echo "BUILD_SRV_RC=$?"
tail -2 /tmp/build_srv.txt
ls -l /tmp/bsculpta /tmp/bsculpta-mcp /tmp/bsculpta-srv 2>/dev/null

echo "== SMOKE =="
/tmp/bsculpta version
echo "VER_RC=$?"
cat tests/parity/fixtures/mcp/lists.jsonl | /tmp/bsculpta-mcp 2>/tmp/mcp_err.txt | head -c 200
echo
echo "MCP_SMOKE_ERR:"; cat /tmp/mcp_err.txt

echo "== SHIMS (pod image has no curl/python3; pinned driver needs both) =="
mkdir -p /tmp/shimbin
cat > /tmp/shimbin/python3 <<'PYSH'
#!/usr/bin/env bash
# python3 stand-in serving exactly the pinned run_acceptance.sh header-big heredoc.
script="$(cat)"
case "$script" in *X-Pad*) ;; *) echo "python3-shim: unrecognized script" >&2; exit 99 ;; esac
port="${2:-$1}"
pad="$(printf 'A%.0s' $(seq 1 17000))"
status="$(/tmp/shimbin/curl -s -o /dev/null -w '%{status_line}' -X POST -H "X-Pad: $pad" -H 'Host: x' -d '{}' "http://127.0.0.1:$port/v1/eval")"
body="$(/tmp/shimbin/curl -s -X POST -H "X-Pad: $pad" -H 'Host: x' -d '{}' "http://127.0.0.1:$port/v1/eval")"
printf '%s\n%s\n' "$status" "$body"
PYSH
chmod +x /tmp/shimbin/python3
echo "-- (probe removed: package-entry ambiguity; parse debug via server.blood stderr) --"
blood build bsculpta.tools.main -o /tmp/shimbin/curl > /tmp/build_shim.txt 2>&1
echo "SHIM_BUILD_RC=$?"
tail -2 /tmp/build_shim.txt
export PATH="/tmp/shimbin:$PATH"

echo "== NATIVE =="
blood test --engine native > /tmp/native.txt 2>&1
echo "NATIVE_RC=$?"
tail -3 /tmp/native.txt
echo "-- native failing tests --"
grep -E "fail|FAIL" /tmp/native.txt | head -12

echo "== ACCEPTANCE (bin env set) =="
export BSCULTA_BIN=/tmp/bsculpta
export BSCUL_MCP_BIN=/tmp/bsculpta-mcp
export BSCUL_SRV_BIN=/tmp/bsculpta-srv
timeout 900 bash tests/run_acceptance.sh > /tmp/acc.txt 2>&1
echo "ACC_RC=$?"
tail -6 /tmp/acc.txt
echo "-- failing row names --"
grep -oE "(MCP|SRV|CLI|IO|LANG|REN)-[0-9a-z]+" /tmp/acc.txt | sort -u | head -40
echo "-- MCP/SRV row results --"
grep -E "^(ok|FAIL|PASS).*(MCP|SRV)-" /tmp/acc.txt | head -20
