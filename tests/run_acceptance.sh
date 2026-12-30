#!/usr/bin/env bash
# tests/run_acceptance.sh — capture/verify driver for the bSculta parity suite.
# Contract and pins: tests/SUITE.md. Modes:
#   --capture      record goldens from REFERENCE binaries (authoring-time act, quality lane)
#   --verify       (default) diff shell rows against goldens; blood rows run via `blood test`
#   --pin          (re)write pin lines in tests/SUITE.md from current suite bytes
#   --check-pins   fail if suite bytes moved since --pin (moved bytes void verdicts)
# Reference binaries (capture): SCULTA_BIN, SCULTA_MCP_BIN, SCULTA_SRV_BIN.
# Port binaries (verify):      BSCULTA_BIN, BSCUL_MCP_BIN, BSCUL_SRV_BIN (row bin_env names).
# Blood rows are executed by `blood test --engine vm` in tests/harness (tests/Makefile);
# this script owns shell-* rows and the golden files both sides compare against.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
HARNESS="$HERE/harness"
ROWS="$HERE/parity/rows.tsv"
EXPECTED="$HERE/parity/expected"
FIXTURES="$HERE/parity/fixtures"
SRV_PORT="${SRV_PORT:-18087}"
MODE="verify"
case "${1:-}" in
  --capture) MODE="capture" ;;
  --verify) MODE="verify" ;;
  --pin) MODE="pin" ;;
  --check-pins) MODE="check-pins" ;;
  "") ;;
  *) echo "usage: run_acceptance.sh [--capture|--verify|--pin|--check-pins]" >&2; exit 2 ;;
esac

# ------------------------------------------------------------------- helpers --
sha_file() { sha256sum "$1" | cut -d' ' -f1; }
sha_tree() { (cd "$1" && find . -type f | sort | xargs sha256sum) | sha256sum | cut -d' ' -f1; }

pin_target_sha() { # rel path -> sha (file or tree)
  local p="$HERE/$1"
  if [ -d "$p" ]; then sha_tree "$p"; else sha_file "$p"; fi
}

do_check_pins() {
  local bad=0 n=0
  if [ ! -f "$HERE/SUITE.md" ]; then echo "pins: no SUITE.md yet (run --pin)"; return 0; fi
  while read -r line; do
    case "$line" in pin:*) ;; *) continue ;; esac
    local rel="${line#pin: }"; local want="${rel##* }"; rel="${rel% *}"; n=$((n+1))
    local got; got="$(pin_target_sha "$rel")"
    if [ "$got" != "$want" ]; then
      echo "PIN MOVED: $rel (want $want got $got)" >&2; bad=1
    fi
  done < <(grep '^pin: ' "$HERE/SUITE.md" || true)
  if [ "$bad" = 1 ]; then
    echo "suite bytes moved without a quality-lane edit row — verdicts VOID; re-pin with cause (SUITE.md)" >&2
    return 1
  fi
  echo "pins: ok ($n pinned targets)"
}

do_pin() {
  {
    echo "pin: parity/rows.tsv $(sha_file "$ROWS")"
    echo "pin: parity/fixtures $(sha_tree "$FIXTURES")"
    if [ -d "$EXPECTED" ]; then echo "pin: parity/expected $(sha_tree "$EXPECTED")"; fi
    for f in "$HARNESS"/*.blood; do echo "pin: harness/$(basename "$f") $(sha_file "$f")"; done
    echo "pin: tools/gen_suite.py $(sha_file "$HERE/tools/gen_suite.py")"
    echo "pin: run_acceptance.sh $(sha_file "$0")"
    echo "pin: Makefile $(sha_file "$HERE/Makefile")"
  } > "$HERE/SUITE.md.pins"
  # splice pins into SUITE.md between pin markers
  if grep -q '^<!-- pins:start -->' "$HERE/SUITE.md" 2>/dev/null; then
    awk 'BEGIN{p=0} /^<!-- pins:start -->/{print; while((getline l < pinfile)>0) print l; p=1; next} /^<!-- pins:end -->/{if(p){print; p=0; next}} {if(!p)print}' pinfile="$HERE/SUITE.md.pins" "$HERE/SUITE.md" > "$HERE/SUITE.md.new"
    mv "$HERE/SUITE.md.new" "$HERE/SUITE.md"
  else
    cat "$HERE/SUITE.md.pins" >> "$HERE/SUITE.md"
  fi
  rm -f "$HERE/SUITE.md.pins"
  echo "pins written to SUITE.md"
}

# masks — mirror suite.blood normalize_timing/normalize_paths exactly (timing first, then paths)
apply_masks() { # $1=textfile $2=mask $3=tmp $4=id $5=driver
  local f="$1" mask="$2" tmp="$3" id="$4" driver="${5:-}"
  if [[ "$mask" == *timing* ]]; then
    sed -E -e 's/\[[0-9]+\.[0-9]+ms\]/[T]/g' -e 's/"elapsed_ms":[-0-9.eE+]+/"elapsed_ms":T/g' -i "$f"
  fi
  if [ -n "$tmp" ]; then
    sed -i "s|$tmp|{T}|g" "$f"
  fi
  # identity-string masks (recorded, never compared byte-wise): serverInfo/health version
  if [ "$driver" = "shell-mcp" ] || [ "$id" = "SRV-01a" ]; then
    sed -E -i 's/"version":"[^"]*"/"version":"V"/' "$f"
  fi
}

# ------------------------------------------------------------ row execution --
# exec_row -> sets ACT_OUT/ACT_ERR (file paths), ACT_EXIT; cwd for shell rows = $TMPD.
SRVPID=""
srv_stop() { if [ -n "$SRVPID" ]; then kill "$SRVPID" 2>/dev/null; wait "$SRVPID" 2>/dev/null; SRVPID=""; fi; }
trap 'srv_stop; rm -rf -- "${TMPD:-}"' EXIT

exec_row() { # id driver bin_env mask stdin_fix env_add argv_s files_out files_absent repeat bin tmp http
  local id="$1" driver="$2" bin_env="$3" mask="$4" stdin_fix="$5" env_add="$6" argv_s="$7"
  local files_out="$8" files_absent="$9" repeat="${10}" bin="${11}" tmp="${12}" http="${13}"
  local fixvar
  if [ "$driver" = "blood" ]; then fixvar="../parity/fixtures"; else fixvar="$FIXTURES"; fi
  # build argv array with {FIX}/{TMP} substitution
  local -a argv=()
  if [ "$argv_s" != "-" ] && [ -n "$argv_s" ]; then
    local IFS=$'\x1f'
    read -r -a argv <<< "$argv_s"
    local i=0 a
    for a in "${argv[@]}"; do
      a="${a//\{FIX\}/$fixvar}"; a="${a//\{TMP\}/$tmp}"
      argv[$i]="$a"; i=$((i+1))
    done
  fi
  # env additions ({TMP} substitution; SCULTA_MCP_ROOT dir must exist)
  local -a envadd=()
  if [ "$env_add" != "-" ] && [ -n "$env_add" ]; then
    local IFS=$'\x1f'
    read -r -a envadd <<< "$env_add"
    local j=0 e
    for e in "${envadd[@]}"; do
      e="${e//\{TMP\}/$tmp}"; envadd[$j]="$e"; j=$((j+1))
      case "$e" in SCULTA_MCP_ROOT=*) mkdir -p "${e#SCULTA_MCP_ROOT=}" ;; esac
    done
  fi
  local out="$tmp/.act_out" err="$tmp/.act_err"
  : > "$out"; : > "$err"
  local rc=0
  case "$driver" in
    blood)
      ( cd "$HARNESS" && env "${envadd[@]+"${envadd[@]}"}" "$bin" "${argv[@]+"${argv[@]}"}" </dev/null >"$out" 2>"$err" ); rc=$?
      ;;
    shell-stdin)
      ( cd "$tmp" && env "${envadd[@]+"${envadd[@]}"}" "$bin" "${argv[@]+"${argv[@]}"}" < "$FIXTURES/$stdin_fix" >"$out" 2>"$err" ); rc=$?
      ;;
    shell-mcp)
      ( cd "$tmp" && env "${envadd[@]+"${envadd[@]}"}" "$bin" "${argv[@]+"${argv[@]}"}" < "$FIXTURES/$stdin_fix" >"$out" 2>"$err" ); rc=$?
      ;;
    shell-pipe)
      ( cd "$tmp" && env "${envadd[@]+"${envadd[@]}"}" "$bin" "${argv[@]+"${argv[@]}"}" 2>"$err" | head -1 >"$out"; exit ${PIPESTATUS[0]} ); rc=$?
      ;;
    shell-srv)
      rc=0
      srv_stop
      "$bin" --bind "127.0.0.1:$SRV_PORT" --workers 2 >"$tmp/.srvlog" 2>&1 &
      SRVPID=$!
      local up=0 i
      for i in $(seq 1 150); do
        if curl -sf "http://127.0.0.1:$SRV_PORT/health" >/dev/null 2>&1; then up=1; break; fi
        sleep 0.2
      done
      if [ "$up" != 1 ]; then
        echo "server did not come up on port $SRV_PORT" > "$out"; rc=127
      else
        case "$http" in
          health|spec)
            local path="/health"; [ "$http" = "spec" ] && path="/spec?topic=limits"
            local body code
            body=$(curl -s "http://127.0.0.1:$SRV_PORT$path"); code=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$SRV_PORT$path")
            printf 'HTTP %s\n%s\n' "$code" "$body" > "$out"
            ;;
          eval)
            local body code
            body=$(curl -s -X POST -H 'Content-Type: application/json' -d '{"code":"a = box(1,2,3)\n"}' "http://127.0.0.1:$SRV_PORT/v1/eval")
            code=$(curl -s -o /dev/null -w '%{http_code}' -X POST -H 'Content-Type: application/json' -d '{"code":"a = box(1,2,3)\n"}' "http://127.0.0.1:$SRV_PORT/v1/eval")
            printf 'HTTP %s\n%s\n' "$code" "$body" > "$out"
            ;;
          eval-big)
            printf '{"code":"'; head -c 17000000 /dev/zero | tr '\0' 'a'; printf '"}\n' > "$tmp/.bigbody"
            local resp rrc
            resp=$(curl -s -w '\n%{http_code}' --data-binary @"$tmp/.bigbody" -H 'Content-Type: application/json' "http://127.0.0.1:$SRV_PORT/v1/eval"); rrc=$?
            if [ "$rrc" != 0 ] || [ -z "$resp" ]; then printf 'CONNECTION_RESET\n' > "$out"; else printf '%s\n' "$resp" > "$out"; fi
            rm -f "$tmp/.bigbody"
            ;;
          header-big)
            python3 - "$SRV_PORT" > "$out" <<'PYEOF'
import socket, sys
port = int(sys.argv[1])
s = socket.create_connection(("127.0.0.1", port), timeout=15)
pad = "A" * 17000
req = f"POST /v1/eval HTTP/1.1\r\nHost: x\r\nX-Pad: {pad}\r\nContent-Length: 2\r\n\r\n{{}}"
s.sendall(req.encode())
data = b""
try:
    while True:
        chunk = s.recv(4096)
        if not chunk: break
        data += chunk
except Exception:
    pass
s.close()
head, _, body = data.partition(b"\r\n\r\n")
status = head.split(b"\r\n")[0].decode("utf-8", "replace")
print(status)
print(body.decode("utf-8", "replace"))
PYEOF
            rc=$?
            ;;
        esac
      fi
      ;;
    *) echo "unknown driver $driver" >&2; rc=127 ;;
  esac
  ACT_EXIT=$rc
  apply_masks "$out" "$mask" "$tmp" "$id" "$driver"
  apply_masks "$err" "$mask" "$tmp" "$id" "$driver"
  ACT_OUT="$out"; ACT_ERR="$err"
  # files_out / files_absent (relative to the row tmp dir — matches suite.blood check_row(td))
  local base="$tmp"
  local fo_fail=0 rel
  if [ "$files_out" != "-" ] && [ -n "$files_out" ]; then
    local IFS=$'\x1f'; read -r -a fo_arr <<< "$files_out"
    for rel in "${fo_arr[@]}"; do [ -e "$base/$rel" ] || fo_fail=1; done
  fi
  local fa_fail=0
  if [ "$files_absent" != "-" ] && [ -n "$files_absent" ]; then
    local IFS=$'\x1f'; read -r -a fa_arr <<< "$files_absent"
    for rel in "${fa_arr[@]}"; do [ -e "$base/$rel" ] && fa_fail=1; done
  fi
  ACT_FO_FAIL=$fo_fail; ACT_FA_FAIL=$fa_fail
}

exit_spec_ok() { # id exit_spec actual -> 0 ok
  local id="$1" spec="$2" act="$3" x
  case "$spec" in
    any:*)
      local IFS=','
      for x in ${spec#any:}; do [ "$act" = "$x" ] && return 0; done
      return 1 ;;
    *)
      [ "$act" = "$spec" ] && return 0
      return 1 ;;
  esac
}

# ------------------------------------------------------------------- pin mode --
if [ "$MODE" = "pin" ]; then do_pin; exit 0; fi
if [ "$MODE" = "check-pins" ]; then do_check_pins; exit $?; fi
if [ "$MODE" = "verify" ] || [ "$MODE" = "capture" ]; then
  do_check_pins || exit 1
fi

# ref-bin remap for capture mode
if [ "$MODE" = "capture" ]; then
  [ -n "${SCULTA_BIN:-}" ] && export BSCULTA_BIN="$SCULTA_BIN"
  [ -n "${SCULTA_MCP_BIN:-}" ] && export BSCUL_MCP_BIN="$SCULTA_MCP_BIN"
  [ -n "${SCULTA_SRV_BIN:-}" ] && export BSCUL_SRV_BIN="$SCULTA_SRV_BIN"
fi
[ "$MODE" = "capture" ] && mkdir -p "$EXPECTED"

okc=0 fail=0 exempt=0 checkfail=0 skipped_blood=0
TMPD="$(mktemp -d)"

while IFS=$'\t' read -r id bh surface driver bin_env mask cmp_stdout exit_spec stdin_fix env_add argv files_out files_absent repeat control http notes; do
  [ "$id" = "id" ] && continue
  if [ "$driver" = "blocked" ]; then
    echo "EXEMPT $id ($control: ${notes:-no reference surface})"
    exempt=$((exempt+1)); continue
  fi
  bin="${!bin_env:-}"
  if [ -z "$bin" ]; then
    if [ "$driver" = "blood" ] && [ "$MODE" = "verify" ]; then
      skipped_blood=$((skipped_blood+1)); continue
    fi
    echo "FAIL $id: bin env $bin_env unset"
    fail=$((fail+1)); continue
  fi
  if [ "$driver" = "blood" ] && [ "$MODE" = "verify" ]; then
    skipped_blood=$((skipped_blood+1)); continue
  fi
  T2="$(mktemp -d "$TMPD/row.XXXXXX")"
  exec_row "$id" "$driver" "$bin_env" "$mask" "$stdin_fix" "$env_add" "$argv" "$files_out" "$files_absent" "$repeat" "$bin" "$T2" "$http"
  if [ "$MODE" = "capture" ]; then
    cp "$ACT_OUT" "$EXPECTED/$id.stdout"
    cp "$ACT_ERR" "$EXPECTED/$id.stderr"
    echo "$ACT_EXIT" > "$EXPECTED/$id.exit"
    # self-check: recorded exit vs row spec (authoring bug guard)
    if ! exit_spec_ok "$id" "$exit_spec" "$ACT_EXIT"; then
      echo "CAPTURE-CHECK-FAIL $id: exit $ACT_EXIT vs spec $exit_spec (${notes:-})"
      checkfail=$((checkfail+1))
    fi
    if [ "$ACT_FO_FAIL" = 1 ]; then echo "CAPTURE-CHECK-FAIL $id: files_out missing on reference run"; checkfail=$((checkfail+1)); fi
    if [ "$ACT_FA_FAIL" = 1 ]; then echo "CAPTURE-CHECK-FAIL $id: files_absent violated on reference run"; checkfail=$((checkfail+1)); fi
    okc=$((okc+1))
  else
    row_fail=0
    if [ "$cmp_stdout" = "1" ]; then
      if ! cmp -s "$ACT_OUT" "$EXPECTED/$id.stdout"; then echo "FAIL $id: stdout differs"; row_fail=1; fi
    fi
    if ! cmp -s "$ACT_ERR" "$EXPECTED/$id.stderr"; then echo "FAIL $id: stderr differs"; row_fail=1; fi
    if [ "$ACT_EXIT" != "$(cat "$EXPECTED/$id.exit" 2>/dev/null)" ]; then echo "FAIL $id: exit $ACT_EXIT vs golden $(cat "$EXPECTED/$id.exit" 2>/dev/null)"; row_fail=1; fi
    [ "$ACT_FO_FAIL" = 1 ] && { echo "FAIL $id: missing output file"; row_fail=1; }
    [ "$ACT_FA_FAIL" = 1 ] && { echo "FAIL $id: unexpected file written"; row_fail=1; }
    if [ "$row_fail" = 0 ]; then okc=$((okc+1)); else fail=$((fail+1)); fi
  fi
  rm -rf -- "$T2"
done < "$ROWS"

echo "---"
echo "mode=$MODE shell_rows: okc=$okc fail=$fail exempt=$exempt"
if [ "$MODE" = "verify" ]; then
  echo "blood rows: $skipped_blood — run via: cd tests/harness && blood test --engine vm"
fi
if [ "$MODE" = "capture" ]; then
  [ "$checkfail" != 0 ] && exit 2
  exit 0
fi
[ "$fail" != 0 ] && exit 1
exit 0