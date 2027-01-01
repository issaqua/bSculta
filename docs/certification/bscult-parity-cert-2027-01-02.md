# bSculta behaviour-parity certification — 2027-01-02

**Seat:** quality-engineer (org:D-146 acceptance-suite author + independent reproduction certifier)
**Task:** t_0a175be9 · **Root:** t_d5b1e45e · **Suite:** `bscult-acceptance-2026-12-30.1` (117 rows)
**Certified bytes:** repo HEAD `fce311a1f2ebdb408d81928fa709dcf0348101b27a03c5d72fdc62135ccb8c71`
**Authoring commit:** `082cb91a6c1eff030317a9a60fd0f0082e439e2e1741a19ebe427f16ddcedfb7` (t_11ce9bbc)
**Container:** image `192.168.1.201:30500/estate/bsculpta-toolchain@sha256:a0dbc75b63c5cc56c4ebc64fc5c1a7c3598d05c929b8aaeb9924fcff8b1a49f5`, ns `dev`, estate k3s; blood `0.0.26 (#9278c48e, store vintage #33f2e756)` — matches the SUITE.md toolchain pin.

## Verdict

**SUITE VERIFIED · PORT CERTIFICATION BLOCKED — 3 blocking port defects (NEW-1/2/3), 33 ledgered reds, suite infrastructure fully green at certified bytes.**

Full parity cannot be certified while the WP-09 red line is open. The suite itself is proven sound
(golden fidelity, determinism, pin integrity, fail-closed guards all verified by parent-run
reproduction). The three NEW defects are unledgered contract breaks the WP-09 stamp's
"flags accepted" claim masks — they are routing-back to the developer via the root task.

## 0. Digest check line (org:D-146 / A-358 cite form)

| target | cite-time sha (SUITE.md @ fce311a) | run-time sha | result |
|---|---|---|---|
| tests/harness/suite.blood | `1a572f1d939213c36b81840f316133da2aaa9c1b1eba787b1c5849de32fffb1a` | same (host sha256sum; container `pins: ok (13 pinned targets)`) | OK cite==run |
| tests/parity/rows.tsv | `a5932c80817b91ee3af78de6ecf43330e29f1633d3e385110a6da38302b3ba31` | same | OK cite==run |
| tests/run_acceptance.sh | `120655856919992e30ee571a10f853cf2ec491dd13592ed1b2df6325c7286769` | same | OK cite==run |

No suite bytes moved mid-build without a quality-lane edit row. The one edit (`fce311a`) carries a
cause row + re-pins in tests/SUITE.md and is **ratified below (§6)**. H1 admission satisfied:
suite-exists-with-digest at certified bytes.

## 1. Reference binaries (Leg A inputs)

Fresh download from `wrong-nebula/sculta` release v0.6.0 (release id 501217665, target_commitish
`b7079ac750f59270f8466f65af9dbf2e28db71de`), tarball shas verified against BOTH the release sums
file and the SUITE.md pins:

- cli tarball `60230f20dfc6f1474a45084d6529aa972d3f99ad74d78e13446e5ce0f9fa7345` ✓
- server tarball `bb59a04a20282f37a15304dbab0345b4c5fcb2b331575b3ddceaa05dfb78e6c2` ✓

Extracted: `cert/refbin/cli/sculta` (7,596,040 B, musl-static), `cert/refbin/srv/sculta-server`
(7,059,432 B). Probe: `sculta version` → `sculta 0.6.0` rc=0.

## 2. Leg A — golden fidelity + reference determinism (host, scratch copy)

Re-captured all rows through the suite's own mechanism (`tests/run_acceptance.sh --capture`) into
`cert/legA_tests2/` against the fresh reference binaries; byte-compared vs committed goldens
(`cert/legA_cmp.py`):

- **110 rows compared: 109 byte-identical, 1 stdout diff (CLI-20).**
- Capture self-check: 0 CAPTURE-CHECK-FAIL (first attempt had 5× exit-127 self-check fires from a
  wrong `SCULTA_SRV_BIN` path — the suite's guard caught my operator error, exit spec honored;
  fixed path gave clean capture). Full capture log (17 MB, SRV-02a body echo):
  `/opt/data/profiles/quality-engineer/cache/terminal-output/out-1798816592-4129757-1e00.log`.
- **CLI-20 classification:** rows.tsv gives CLI-20 `cmp_stdout=0` — stdout is NOT a compared
  field (broken-pipe row: exit + stderr no-ERR only; both match). The golden's raw
  `"elapsed_ms":0.137808` vs fresh `0.13744599999999998` is reference-side timing
  non-determinism in a field the suite correctly excludes from comparison. **Benign — no
  compared-field divergence anywhere in Leg A.**

## 3. Leg B — in-container certification run at `fce311a` (parent-run, estate k3s)

Sync: `bin/cluster.sh sync bsculta-cert-src repo/` (CTAR_EXCLUDE=`--exclude=.git
--exclude=./tests/parity/fixtures/srv/big_body.bin`) → 8 ConfigMap parts, all PUT 201.

**Sync artifact (documented, not a suite defect):** `tests/parity/fixtures/srv/big_body.bin`
(17,825,792 B) exceeds any ConfigMap transport cap. Its bytes were proven deterministically
reconstructible in-pod: `tr '\0' '0' < /dev/zero | head -c 17825792` → sha256
`8d434822b0616d7e1f4316d1d21fbd3095538f7d8486d91906442536cfdca0c0` == committed fixture sha
(host-proven byte-exact). Reconstructed in-pod before gating; the pin guard then passed cleanly.
Note the guard's fail-closed behaviour is itself evidence: without reconstruction it fired
`PIN MOVED: parity/fixtures … verdicts VOID` — the suite refuses ungradeable bytes.

Gate results (gate2/gate6 scripts, workspace `cert/`):

| step | result | parent claim @ fce311a | reproduction |
|---|---|---|---|
| `run_acceptance.sh --check-pins` | `pins: ok (13 pinned targets)` rc=0 | — | ✓ 13/13 |
| `blood check . --all-errors` | `ok: check` rc=0 | check ok | ✓ |
| `blood build bsculpta.main -o /tmp/bsculpta` | `ok: built` rc=0, 5,007,768 B | build ok | ✓ |
| smoke `bsculpta version` | `sculta 0.6.0` rc=0 — byte-exact vs reference | — | ✓ |
| smoke `bsculpta spec --gbnf` sha | `8884a9d9…` == golden CLI-03d sha `8884a9d9…` | "embedded byte-exact from CLI-03d golden" | ✓ byte-exact |
| root `blood test --engine native` | `picked=592 passed=592 failed=0 refused=0` rc=0 | root native 592/592 | ✓ exact |
| shell `run_acceptance.sh --verify` (BSCULTA_BIN=/tmp/bsculpta) | `okc=2 fail=12 exempt=7` | okc=2 fail=12 exempt=7 | ✓ exact |
| harness `blood test --engine native` (BSCULTA_BIN exported) | `picked=96 passed=60 failed=36 refused=0` | harness 60/96 | ✓ exact |

The 12 shell fails are all `bin env BSCUL_MCP_BIN/BSCUL_SRV_BIN unset` (WP-10/11 binaries unported;
round-9 routing flagged to orchestrator — not certifiable here). The 7 exempt rows match SUITE.md
(SAT-03/04 no satellite release binaries; LIB-* verified by the port's library suites).

Gate-authoring errors found and fixed during certification (recorded for audit): gate runs 3–5
omitted the in-pod build step → fresh pods had no `/tmp/bsculpta` → all 96 harness rows failed
"binary absent"; gate runs with build present reproduce the parent numbers exactly.

## 4. Leg C — independent determinism re-runs (host, reference binary, 3 runs/row)

`cert/legC.py` re-ran the sha-pinned reference binary 3× per risky row (mask=none, cmp_stdout=1),
byte-compare across runs raw + suite timing-masked, vs committed golden:

| row | exit (spec) | raw stable (out/err/exit) | masked stable | vs golden |
|---|---|---|---|---|
| CLI-09a | 3 (3) | True/True/True | True | RAW-MATCH |
| CLI-12b | 2 (2) | True/True/True | True | RAW-MATCH |
| CLI-12e | 2 (2) | True/True/True | True | RAW-MATCH |
| CLI-14b | 2 (2) | True/True/True | True | RAW-MATCH |
| CLI-20 | 0 (0) | True/**False**/True | True | MASKED-MATCH |

Conclusion: every compared unmasked field is byte-stable in the reference; the only unstable
field (CLI-20 elapsed_ms) is excluded from comparison by design. The single-capture golden set is
sound.

## 5. Parity table (all 117 rows)

Counts: green=62 (60 harness blood-pass + 2 shell-verify pass) · ledgered reds=33 · NEW port
defects=3 · bin-env reds=12 · exempt=7 · unclassified=0.

| row | BH | driver | mask | verdict | classification |
|---|---|---|---|---|---|
| CLI-01 | BH-CLI-01 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-01b | BH-CLI-01 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-01c | BH-CLI-01 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-02a | BH-CLI-02 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-02b | BH-CLI-02 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-02c | BH-CLI-02 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-03a | BH-CLI-03 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-03b | BH-CLI-03 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-03c | BH-CLI-03 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-03d | BH-CLI-03 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-03e | BH-CLI-03 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-03f | BH-CLI-03 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-04a | BH-CLI-04 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| CLI-04b | BH-CLI-04 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| CLI-04c | BH-CLI-04 | shell-stdin | timing | GREEN | shell-stdin eval green (exit+stdout byte-match under masks) |
| CLI-05a | BH-CLI-05 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-05c | BH-CLI-05 | blood | none | RED-LEDGERED | ledger:core-card t_9e14cfde dependency (port-plan WP-09 stamp) |
| CLI-05d | BH-CLI-05 | blood | timing | RED-LEDGERED | ledger:core-card t_9e14cfde dependency (port-plan WP-09 stamp) |
| CLI-06a | BH-CLI-06 | blood | timing | RED-LEDGERED | ledger:export-slice-untracked (port-plan WP-09 stamp) |
| CLI-06b | BH-CLI-06 | blood | paths | GREEN | harness blood-test passed (60/96 set) |
| CLI-07 | BH-CLI-07 | blood | timing | RED-LEDGERED | ledger:export-slice-untracked (port-plan WP-09 stamp) |
| CLI-08 | BH-CLI-08 | blood | timing | RED-LEDGERED | ledger:export-slice-untracked (port-plan WP-09 stamp) |
| CLI-09a | BH-CLI-09 | blood | none | RED-LEDGERED | ledger:core-card t_9e14cfde dependency (port-plan WP-09 stamp) |
| CLI-09b | BH-CLI-09 | blood | timing | RED-LEDGERED | ledger:core-card t_9e14cfde dependency (port-plan WP-09 stamp) |
| CLI-10a | BH-CLI-10 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-10b | BH-CLI-10 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| CLI-11a | BH-CLI-11 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| CLI-11b | BH-CLI-11 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-12a | BH-CLI-12 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-12b | BH-CLI-12 | blood | none | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-12c | BH-CLI-12 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-12d | BH-CLI-12 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-12e | BH-CLI-12 | blood | none | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-12f | BH-CLI-12 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-13a | BH-CLI-13 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-13b | BH-CLI-13 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-13c | BH-CLI-13 | blood | paths | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-14a | BH-CLI-14 | blood | timing | RED-NEW | NEW-1 port defect: unit symbol duplicated ('unit=mm mm' vs golden 'unit=mm') |
| CLI-14b | BH-CLI-14 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-14c | BH-CLI-14 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| CLI-15a | BH-CLI-15 | blood | none | RED-NEW | NEW-2 port defect: --no-fs not enforced (port exit 0 + import succeeds; ref exit 1 sandbox rejection) |
| CLI-15b | BH-CLI-15 | blood | none | RED-NEW | NEW-3 port defect: --max-faces rejected as unknown flag (exit 2 usage vs ref exit 1 budget enforcement) |
| CLI-16a | BH-CLI-16 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-16b | BH-CLI-16 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-16c | BH-CLI-16 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-16d | BH-CLI-16 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-17 | BH-CLI-17 | blood | timing+paths | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-18 | BH-CLI-18 | blood | none | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-18b | BH-CLI-18 | blood | none | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| CLI-19 | BH-CLI-19 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| CLI-20 | BH-CLI-20 | shell-pipe | none | GREEN | shell-pipe green (exit-only row; stderr no-ERR check passed) |
| CLI-21 | BH-CLI-21 | blood | none | RED-LEDGERED | ledger:core-card t_9e14cfde dependency (port-plan WP-09 stamp) |
| LANG-01 | BH-LANG-01 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-02a | BH-LANG-02 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-02b | BH-LANG-02 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-02c | BH-LANG-02 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-02d | BH-LANG-02 | blood | timing | RED-LEDGERED | ledger:core-card t_9e14cfde dependency (port-plan WP-09 stamp) |
| LANG-02e | BH-LANG-02 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-03a | BH-LANG-03 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-03b | BH-LANG-03 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-03c | BH-LANG-03 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-03d | BH-LANG-03 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-04a | BH-LANG-04 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-04b | BH-LANG-04 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-05a | BH-LANG-05 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-05b | BH-LANG-05 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-05c | BH-LANG-05 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-05d | BH-LANG-05 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-06a | BH-LANG-06 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-06b | BH-LANG-06 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-06c | BH-LANG-06 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-07a | BH-LANG-07 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| LANG-07b | BH-LANG-07 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| LANG-07c | BH-LANG-07 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-08a | BH-LANG-08 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| LANG-08b | BH-LANG-08 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| LANG-08c | BH-LANG-08 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| LANG-08d | BH-LANG-08 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| LANG-08e | BH-LANG-08 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| LANG-09a | BH-LANG-09 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-09b | BH-LANG-09 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-09c | BH-LANG-09 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| LANG-10 | BH-LANG-10 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| LANG-11 | BH-LANG-11 | blood | none | RED-LEDGERED | ledger:core-card t_9e14cfde dependency (port-plan WP-09 stamp) |
| LANG-12 | BH-LANG-12 | blood | none | GREEN | harness blood-test passed (60/96 set) |
| LANG-13 | BH-LANG-13 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| GEOM-02 | BH-GEOM-02 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| GEOM-06 | BH-GEOM-06 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| TX-01a | BH-TX-01 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| TX-01b | BH-TX-01 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| IO-01 | BH-IO-01 | blood | timing | GREEN | harness blood-test passed (60/96 set) |
| IO-02 | BH-IO-02 | blood | timing | RED-LEDGERED | ledger:export-slice-untracked (port-plan WP-09 stamp) |
| IO-06a | BH-IO-06 | blood | none | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| IO-06b | BH-IO-06 | blood | none | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| REN-01 | BH-REN-01 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| REN-02a | BH-REN-02 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| REN-02b | BH-REN-02 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| REN-04 | BH-REN-04 | blood | timing | RED-LEDGERED | ledger:unported render/draw/inspect/convert/ledger loud stub (port-plan WP-09 stamp) |
| MCP-01a | BH-MCP-01 | shell-mcp | timing | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| MCP-03a | BH-MCP-03 | shell-mcp | timing | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| MCP-01b | BH-MCP-01 | shell-mcp | timing | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| MCP-02a | BH-MCP-02 | shell-mcp | timing | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| MCP-04a | BH-MCP-04 | shell-mcp | timing | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| MCP-05a | BH-MCP-05 | shell-mcp | timing | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| MCP-06a | BH-MCP-06 | shell-mcp | timing | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| SRV-01a | BH-SRV-01 | shell-srv | none | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| SRV-01b | BH-SRV-01 | shell-srv | timing | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| SRV-01c | BH-SRV-01 | shell-srv | timing | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| SRV-02a | BH-SRV-02 | shell-srv | none | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| SRV-02b | BH-SRV-02 | shell-srv | none | RED-BINENV | bin-env unset: WP-10/11 binaries unported (round-9 routing, orchestrator flag) |
| SAT-03 | BH-SAT-03 | blocked | none | EXEMPT | sheet CLI bend/materials/unfold/fold: no sculta release binary for satellites; b |
| SAT-04 | BH-SAT-04 | blocked | none | EXEMPT | fem CLI materials/check: same disposition as SAT-03 |
| LIB-GEOM-03 | BH-GEOM-03 | blocked | none | EXEMPT | certificate void-on-edit: tests/library/certs_tests.blood |
| LIB-TX-01 | BH-TX-01 | blocked | none | EXEMPT | 64-entry undo/checkpoint FIFO caps: tests/library/tx_tests.blood |
| LIB-TX-03 | BH-TX-03 | blocked | none | EXEMPT | nudge gating require_unperturbed_session: tests/library/tx_tests.blood |
| LIB-WP01 | BH-LANG-02 | blocked | none | EXEMPT | Vec3/Aabb/analytic golden numbers: tests/library/math_golden_tests.blood |
| LIB-KERNEL | BH-IO-03 | blocked | none | EXEMPT | unit/axis byte policy + winding auto-flip + WT=BAD summary + lint findings: test |

## 6. Divergence classification (every red, with evidence)

### 6.1 NEW blocking port defects (unledgered — route to developer via root task t_d5b1e45e)

The WP-09 stamp claims "--no-fs and remainder accepted; unknown-flag exit-2 exact" and "--unit via
Unit.parse + header unit=<sym> echo — CLI-14a". In-container reproduction at `fce311a` disproves
the end-to-end claim for three rows. Evidence: port output captured in-pod (gate7), reference
behaviour = committed goldens (Leg A byte-match + Leg C determinism).

**NEW-1 · CLI-14a · BH-CLI-14 — unit symbol duplicated in observation header (contract break).**
argv `eval --unit mm ../parity/fixtures/scripts/box.blood` (spec exit 0, mask=timing, cmp_stdout=1):
- golden stdout: `OK [T] parts=1 unit=mm` + summary lines
- port stdout:    `OK [0.41ms] parts=1 unit=mm mm` + identical summary lines
Timing mask covers only `[Nms]`/elapsed_ms — the doubled `mm` survives masking → stdout byte-mismatch.
The header echo is emitted twice (flag-echo path + observation serializer). Classification: (a)
contract break. Fix: emit the unit field exactly once.

**NEW-2 · CLI-15a · BH-CLI-15 — `--no-fs` accepted but not enforced (contract break).**
argv `eval --no-fs ../parity/fixtures/scripts/load_cube.blood` (spec exit 1, mask=none, cmp_stdout=1):
- golden stderr: `ERR: line 1: load(): filesystem import disabled in sandboxed mode; upload
  '../parity/fixtures/meshes/cube.obj' in request assets (usage: load("path.glb|obj|stl", yup=, union=false))`
  exit 1, stdout empty
- port: exit **0**, stdout full observation (`tags: imported(6)`) — the OBJ import executed despite
  the sandbox flag. Classification: (a) contract break — sandbox boundary not wired into the load
  arm; the flag is parsed but never reaches `read_sandboxed_asset_bytes`/load dispatch. Security-
  adjacent: `--no-fs` is a containment control; silent non-enforcement is worse than a loud stub.

**NEW-3 · CLI-15b · BH-CLI-15 — `--max-faces` rejected as unknown flag (contract break).**
argv `eval --max-faces 2 ../parity/fixtures/scripts/torus_ok.blood` (spec exit 1, mask=none, cmp_stdout=1):
- golden stderr: `ERR: line 1: operation failed: part 'a' has 64 faces, exceeding safety budget (2).
  Lower segs/subsurf levels, decimate(), or split into separate parts / inst()` exit 1
- port stderr: `ERR: unknown flag '--max-faces' for \`sculta eval\`. Run \`sculta --help\`.` exit **2**
The flag ladder accepts the flag at parse time (stamp says so) but the dispatch refuses it — or the
ladder never registered it. Classification: (a) contract break — wrong exit class (usage 2 vs limit
violation 1) and wrong error text. Note CLI-21 (SCULTA_MAX_FACES env limit, same budget surface) is
ledgered to core card t_9e14cfde — NEW-3 is the flag-side twin and must be fixed together with it.

### 6.2 Ledgered reds (33 harness rows — recorded causes, port-plan WP-09 stamp; NOT silent gaps)

| group | rows | cause citation |
|---|---|---|
| export slice untracked (sibling workspace) | CLI-06a, CLI-07, CLI-08, IO-02 | port-plan WP-09 red-line ledger: "export slice (src/io/export.blood untracked in sibling workspace)" |
| core card t_9e14cfde dependency | CLI-05c, CLI-05d, LANG-02d, CLI-09a, CLI-09b, LANG-11, CLI-21 | port-plan WP-09 red-line ledger: "strict invariant / boolean-approximate / pipe-op dispatch / face-safety budget absent from this tree" |
| unported render/draw/inspect/convert/ledger loud stubs | CLI-12a–f, CLI-13a–c, CLI-16a–d, CLI-17, CLI-18, CLI-18b, REN-01, REN-02a, REN-02b, REN-04, IO-06a, IO-06b | port-plan WP-09 red-line ledger: "loud TODO stubs per port-plan rule 3" |

These are mid-build recorded causes with gap/stub discipline intact (loud, not silent). They block
full-parity certification but are not defects in the suite and not new information. Classification:
(c) recorded port-in-progress causes per the port-plan ledger, traceable to the stamp above.

### 6.3 Bin-env reds (12 shell rows)

MCP-01a/01b/02a/03a/04a/05a/06a, SRV-01a/01b/01c/02a/02b: `bin env unset` — WP-10/11 binaries do
not exist at `fce311a`. Round-9 routing flagged this to the orchestrator ("this card cannot build
WP-10/11 binaries; ruling needed"). Classification: out of certifiable scope at this commit — the
rows are correctly wired and will grade once the binaries land; not a suite defect, not a port
defect (surfaces unported by plan order).

### 6.4 Exempt rows (7)

SAT-03/SAT-04 (no sculta release satellite binaries; pending WP-12) and LIB-GEOM-03/LIB-TX-01/
LIB-TX-03/LIB-WP01/LIB-KERNEL (library-level, verified by the port's own tests/library suites per
SUITE.md exemption rows). Classification: exempt per SUITE.md contract, unchanged since authoring.

### 6.5 Non-findings recorded for the authoring card

- **gbnf "drift" resolved benign.** Authoring card reported release `spec --gbnf` sha
  (`8884a9d9…`) ≠ repo asset sha (`07895b2f…`). This certification reproduced it and proved the
  delta is exactly ONE byte: the reference binary emits the grammar file (2979 B, sha 07895b2f…,
  identical at release commit `b7079ac` and analysis commit `36d0cfe` — `git diff` empty between
  the commits) plus a trailing newline (2980 B, empty line 55). The repo asset is a faithful
  byte-copy of the source grammar; the port embeds golden-derived bytes (gen_gbnf.py) and its
  `--gbnf` output is byte-exact vs the CLI-03d golden (Leg B smoke). No action required beyond
  the authoring card's note that the suite pins against release-binary output, not the bare file.
- **SRV-02a reference rejection path** (authoring finding): reference returns 400 "invalid JSON:
  control character" on the 17.8 MB NUL-padded body (fixture is uniform '0'-byte padding — proven
  in §3), not the idealized 413; 20.8 MB valid JSON → connection reset. Golden captured the
  reference behaviour faithfully; Leg A byte-match confirms stability. Port-side grading blocked
  only by bin-env (§6.3).

## 7. Ratification of the `fce311a` suite edit (C-PE-3/7)

The developer edited `tests/harness/suite.blood` at `fce311a` (two hunks: `subst()` line 46 and
`normalize_timing()` line 127 — `.None => break o` → tail-appending break) and re-issued pins +
cause row in tests/SUITE.md, requesting quality-seat ratification.

**Ratified — the edit is a correct quality-lane driver bugfix, not a contract change:**

1. **The bug is real and the fix is right.** On needle-absent or post-last-needle input the old
   code discarded the remaining tail (empty/partial buffer). Every row argv carries exactly one
   `{FIX}` placeholder followed by tail text — the bug corrupted all row argv. The fix appends the
   residual before breaking; substitution semantics preserved.
2. **No golden retro-fitting.** `git log -- tests/parity/` shows fixtures + expected untouched
   since authoring `082cb91`; only suite.blood/SUITE.md moved at `fce311a`. Red-from-birth intact.
3. **Goldens were never exposed to the bug.** The capture path (`run_acceptance.sh` bash
   `${a//\{FIX\}/…}` substitution, verified by reading exec_row) is independent of suite.blood's
   `subst()`; the bug affected only the harness-side `blood test` runs. Leg A (capture via the
   fixed bytes) reproduces the committed goldens 109/110 with the one diff explained (§2), and Leg B
   harness 60/96 + root native 592/592 match the developer's post-fix gate exactly — the fix
   demonstrably moved the harness from the pre-fix red state to the ledgered 60/96 line.
4. **Cite-time == run-time digests** (§0) after the re-pin; no silent re-pin.

Caveat recorded: the re-pin in tests/SUITE.md must stay paired with any future suite.blood change;
a suite-bytes move without a cause row voids verdicts (the in-container pin guard proved this fail-
closed behaviour live during Leg B).

## 8. Reproduction appendix (exact commands)

Host (authoring-side): reference download + sha verify; Leg A capture
`SCULTA_SRV_BIN=.../srv/sculta-server SCULTA_BIN=.../cli/sculta bash tests/run_acceptance.sh --capture`
(scratch copy cert/legA_tests2); Leg A compare `cert/legA_cmp.py`; Leg C `cert/legC.py`;
fixture reconstruction proof `tr '\0' '0' < /dev/zero | head -c 17825792 | sha256sum`.

Container (estate k3s ns dev, image digest as header):
`CTAR_EXCLUDE="--exclude=.git --exclude=./tests/parity/fixtures/srv/big_body.bin" bin/cluster.sh
sync bsculta-cert-src repo/` then `bin/cluster.sh run bsculta-cert-src <gate script> 900`. Gate
scripts preserved at workspace `cert/gate.sh` (run 1), `cert/gate2.sh` (valid full gate),
`cert/gate6.sh` (failed-row extraction), `cert/gate7.sh` (NEW-defect evidence capture). In-pod
sequence: fixture reconstruction → `--check-pins` → `blood check . --all-errors` →
`blood build bsculpta.main -o /tmp/bsculpta` → smoke version/--gbnf → `blood test --engine native`
(root) → `BSCULTA_BIN=/tmp/bsculpta bash tests/run_acceptance.sh --verify` →
`cd tests/harness && BSCULTA_BIN=/tmp/bsculpta blood test --engine native`.

## 9. Routing

- NEW-1/2/3 → developer queue via root task t_d5b1e45e comment (blocking findings; fix + re-run
  Leg B harness rows CLI-14a/15a/15b + full suite before re-certification).
- MCP/SRV bin-env ruling → orchestrator (round-9 flag stands).
- Verdict closes in the receiving cell per D-058; this report is the parent-run evidence base.
- Hotspot flag: tests/harness/suite.blood pins moved at fce311a — sibling t_9e14cfde reformatting
  collision risk already flagged by the developer; any further suite.blood edit needs a fresh
  cause row + re-pin (C-PE-3/7).