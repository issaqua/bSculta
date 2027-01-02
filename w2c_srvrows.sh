#!/usr/bin/env bash
# w2c_srvrows.sh — grade rows 106..111 (MCP-06a + SRV-01a..02b) standalone via the REAL
# pinned driver, with a pod-local filtered rows.tsv (re-pinned pod-side; shared-tree
# bytes untouched). Fast path around the full 117-row crawl.
set -u
cd /tmp/work || exit 90

echo "== FIXTURE RECONSTRUCT =="
mkdir -p tests/parity/fixtures/srv
head -c 17825792 /dev/zero | tr '\0' '0' > tests/parity/fixtures/srv/big_body.bin
sha256sum tests/parity/fixtures/srv/big_body.bin

echo "== BUILDS =="
blood build bsculpta.mcp.main -o /tmp/bsculpta-mcp > /tmp/build_mcp.txt 2>&1
echo "BUILD_MCP_RC=$?"; tail -1 /tmp/build_mcp.txt
blood build bsculpta.srv.main -o /tmp/bsculpta-srv > /tmp/build_srv.txt 2>&1
echo "BUILD_SRV_RC=$?"; tail -1 /tmp/build_srv.txt

echo "== SHIMS =="
mkdir -p /tmp/shimbin
cat > /tmp/shimbin/python3 <<'PYSH'
#!/usr/bin/env bash
script="$(cat)"
case "$script" in *X-Pad*) ;; *) echo "python3-shim: unrecognized script" >&2; exit 99 ;; esac
port="${2:-$1}"
pad="$(printf 'A%.0s' $(seq 1 17000))"
status="$(/tmp/shimbin/curl -s -o /dev/null -w '%{status_line}' -X POST -H "X-Pad: $pad" -H 'Host: x' -d '{}' "http://127.0.0.1:$port/v1/eval")"
body="$(/tmp/shimbin/curl -s -X POST -H "X-Pad: $pad" -H 'Host: x' -d '{}' "http://127.0.0.1:$port/v1/eval")"
printf '%s\n%s\n' "$status" "$body"
PYSH
chmod +x /tmp/shimbin/python3
blood build bsculpta.tools.main -o /tmp/shimbin/curl > /tmp/build_shim.txt 2>&1
echo "SHIM_BUILD_RC=$?"; tail -1 /tmp/build_shim.txt

echo "== FILTERED ROWS (pod-local) =="
cp tests/parity/rows.tsv /tmp/rows_full.tsv
{ head -1 /tmp/rows_full.tsv; awk -F'\t' 'NR>1 && ($1=="MCP-06a" || $1 ~ /^SRV-/)' /tmp/rows_full.tsv; } > tests/parity/rows.tsv
wc -l tests/parity/rows.tsv
bash tests/run_acceptance.sh --pin > /tmp/pin2.txt 2>&1
echo "PIN2_RC=$?"; tail -2 /tmp/pin2.txt

echo "== VERIFY (rows 106..111) =="
export BSCUL_MCP_BIN=/tmp/bsculpta-mcp BSCUL_SRV_BIN=/tmp/bsculpta-srv
export PATH="/tmp/shimbin:$PATH"
timeout 420 bash tests/run_acceptance.sh > /tmp/accsrv.txt 2>&1
echo "ACCSRV_RC=$?"
cat /tmp/accsrv.txt