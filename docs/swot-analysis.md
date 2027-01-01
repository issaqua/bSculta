# bSculta SWOT analysis and lessons learnt

Stamp: `rex@task/t_910eeef4` (root-task synthesis) · 2027-01-02
Purpose: a real-world test of the blood programming language, carried as a top-to-bottom
rewrite of Sculta. This document is the principal-facing synthesis of the whole run.
It cites primary artefacts by commit id and document path. It does not replace them.

Sources of record: sculta @ `36d0cfe` (wrong-nebula/sculta main, v0.6.0) ·
blood @ `c816a99` (anomalyco/blood dev, 2026-12-30) · toolchain blood `0.0.26`
(archive sha256 `48d85595…2c1e6`, fail-closed verified in-container) ·
certified bSculta bytes `f379df7` (main tip, re-certification APPROVED).

## Executive summary

- The rewrite is built, containerised, and certified. The port binary builds in the pinned
  toolchain container; the CLI runs end to end; the independent certification at `f379df7`
  is APPROVED with zero regressions.
- Parity state at certified bytes: 117 suite rows — 66 green, 32 ledgered with recorded
  causes, 0 unledgered defects, 12 bin-env rows (surfaces unported by plan order), 7 exempt
  per the suite contract. Root native tests 592/592. Determinism proven 3× on all compared
  fields. Suite pins 13/13 cite==run.
- The acceptance suite was authored red-from-birth before the port, with goldens captured
  from real Sculta v0.6.0 release binaries. Independent certification found 3 unledgered
  contract breaks the builder stamps had masked (one security-adjacent: the `--no-fs`
  sandbox control was parsed but never enforced). All were fixed at `e30e307` and
  re-certified at `f379df7`.
- Blood performed as a credible systems-language test vehicle: the substrate is real and
  the toolchain works end to end. It is pre-alpha, and its expressibility gaps forced a
  rewrite style rather than a transliteration. That is the honest verdict of this test.
- One estate-wide risk surfaced and is routed out: estate k3s has no NetworkPolicy
  enforcement agent. Container isolation claims for this test were behavioural, not
  policy-enforced.

## 1. What was done, stage by stage

| Stage | Seat | Artefact | State |
|---|---|---|---|
| Architecture analysis | domain-architect@estate/standards | `docs/architecture-analysis.md` (73-item BH-xx inventory, module map for all 10 crates + 9 non-crate surfaces), `docs/sculta-core-module-map.md` (59-file core detail) | delivered @ `1169a02` |
| Gap register | domain-architect | `docs/gap-register.md` (G-01..G-15, every gap with a named disposition: workaround / out-of-scope ruling / risk accepted) | delivered @ `1169a02` |
| Port plan | domain-architect | `docs/port-plan.md` (WP-00..WP-12, BH-traceable acceptance criteria, dependency graph) | delivered @ `1169a02`, board maintained through the port |
| Container toolchain | builder lane | `Dockerfile`, `docker-compose.yml`, `docs/toolchain.md`; image `estate/bsculpta-toolchain:0.0.26` == `@sha256:a0dbc75b…`, built daemonless via kaniko on estate k3s, acceptance pod digest-pinned, smoke test PASS | delivered @ `01cd835` |
| Acceptance suite | quality-engineer | `tests/` — suite `bscult-acceptance-2026-12-30.1`, 117 rows, goldens from sculta v0.6.0 release binaries (cli sha `60230f20…`, server sha `bb59a04a…`), 13 sha256 pins, red-from-birth | delivered @ `082cb91a` |
| Port build | developer lane | WP-00..WP-07 COMPLETE with container gates at each commit; WP-09 CLI dispatch slice landed @ `fce311a` | board stamped in `docs/port-plan.md` |
| Certification | quality-engineer (independent) | three-leg parent-run reproduction @ `fce311a`: SUITE VERIFIED / PORT BLOCKED, 3 NEW defects routed to developer | `docs/certification/bscult-parity-cert-2027-01-02.md` @ `cfdccec` |
| Defect fixes | developer | NEW-1/2/3 + CLI-21 twin discharged | `e30e307` |
| Re-certification | quality-engineer review lane | full battery re-run from pristine git-archive @ `f379df7`: APPROVED, fail set == baseline−4, zero regressions | handoff at root task t_d5b1e45e |

Root acceptance criteria (all five mapped to primary evidence at re-certification):
1. Builds in container — BUILD_RC=0 on fresh pod, pinned image.
2. CLI end-to-end sample — CLI-04a stdout MATCH rc=0; version `sculta 0.6.0` rc=0;
   `spec --gbnf` sha exact vs golden CLI-03d; blood-run rc=0.
3. Port-plan done marks — WP-00..07 COMPLETE with done-mark commits; WP-08/10/11 not
   ported per board ruling; WP-09 partial with ledger.
4. Gaps listed with ids — 32 ledgered harness categories + 12 bin-env + 7 exempt +
   G-01..G-15 register; zero unledgered.
5. No host-only steps — container-only path documented; docker path documented as an
   equivalent option, not a requirement.

## 2. SWOT

### 2.1 Strengths (what the test proved works)

Blood, as revealed by this workload:

- The substrate is real for systems work. 680 `std/` files; `pkg/math` proves
  allocation-free method-based geometry under `@budget(max_heap_allocs: 0)`; `pkg/mcp` +
  `pkg/mcp/stdio` is a pure-blood sans-I/O MCP server core with typed events and three
  protocol versions; `pkg/http`, `pkg/jsonrpc`, `pkg/regex` cover the server surfaces
  first-party. The MCP surface ports onto a library, not a hand-rolled JSON-RPC loop.
- Determinism is a first-class property. Insertion-ordered `Map`/`Set` is stronger than
  Sculta's fasthash ordering for byte-stable goldens. The deterministic VM engine with
  virtual time supports reproducible concurrency tests Sculta cannot offer.
- Verification story is stronger than the reference for allocation-free code: property
  tests, `pkg/verify` model checking, budget-annotated tests, `--asan/--tsan`, pinned-seed
  replay.
- The toolchain ran the whole load end to end: `blood check . --all-errors`, native engine
  (Clang 16+, x86-64-v3 target), 592/592 root tests green repeatedly across many commits,
  byte-determinism held 3× on every compared field.
- Certificate fingerprints port directly on `u128`/`u256`/`u512`; SIGPIPE-guarded stdio
  makes the broken-pipe contract (BH-CLI-20) expressible natively.

The test vehicle itself:

- Red-from-birth suite design: goldens captured from reference binaries before the port
  existed; control run 14/14 green against Sculta; clean red path with no port binaries.
  This is proof of sequencing, not suspicion of the suite.
- Fail-closed pin discipline worked live: the pin guard fired on a fixture ConfigMap
  transport could not carry, and refused to grade until the bytes were reconstructed and
  sha-proven in-pod.
- Independent certification caught what builder stamps masked (see lessons 2 and 4). The
  separation-of-duties rule paid for itself on its first real exercise.
- Ledger discipline: every non-green row carries a cause, a group, and an unblock
  condition. Loud TODO stubs make absence visible instead of faked.

### 2.2 Weaknesses (what the test exposed)

Blood expressibility gaps — all 15 carry a disposition in `docs/gap-register.md`:

- G-01 no arithmetic operator overloading: pervasive mechanical churn in every numeric
  kernel; infix readability lost in review. Workaround: `pkg/math` methods + local helpers.
- G-02 no `dyn`/trait objects/associated types: selector predicates, curve evaluators and
  format writers lean on enums and `service`+`layer` instead. Architectural rework, not
  transliteration.
- G-03 second-class closures: capturing closures cannot be stored; adapter chains become
  `for` loops; language lambdas port as data structs.
- G-04 no guaranteed tail calls: recursive BVH, subdivision and expression evaluation
  become worklists and arena+index structures. Deep-recursion crash risk is designed out.
- G-05 ownership checker admits some unsafe programs (upstream SECURITY.md L28): a
  100k+-LOC kernel leans harder on the checker than a toy. Risk accepted with asan/tsan +
  parity oracle mitigations. This is the single largest correctness risk the test carries.
- G-06 arena confinement, G-08 SIMD not lane-generic, G-09 `str` slicing traps, G-10 no
  CAD/geometry-kernel ecosystem: workarounds landed with their work packages. G-10 was
  favourable only because Sculta is zero-dep; a dependency-bearing real-world port would
  have had no substitute path in blood.
- G-11 pre-alpha churn is measurable, not theoretical: the std+pkg tree moved 59 commits /
  109 files / +21k−10k lines between snapshots within days. No backward compatibility
  before 1.0.

Platform and fleet friction:

- Native engine requires Clang 16+ and an AVX2-class CPU (x86-64-v3 release target); older
  CPUs need `BLOOD_CPU=generic`. Authoring host had no container runtime at all, which
  forced the container-gated testing design.
- Blood cache falls back to `/tmp` when `$HOME` is unwritable (graceful, ephemeral).
- Kaniko/trixie-slim build quirks: `useradd` resolves no same-name group; named chown
  fails even with `--user-group`; numeric ownership was the fix.

Port residuals at certified bytes (all ledgered, none silent):

- 32 ledgered harness rows in four groups: export slice unmerged (4 rows), core-card
  dependency t_9e14cfde (6 rows), render/draw unported loud stubs (17 rows), WP-09
  inspect/convert/ledger slices (7 rows, incl. IO-06).
- 12 bin-env rows: MCP/SRV binaries do not exist yet; rows are correctly wired and will
  grade once the binaries land.
- Render surface (WP-08) absent from the tree — see consistency-watch item below.

### 2.3 Opportunities

- Wave-2 completion is a known-quantity job: the WP template, BH-traceable acceptance and
  pinned suite make the remaining surfaces (render/blueprint, MCP over `pkg/mcp`, HTTP
  over `pkg/http`, inspect/convert/ledger slices, export-slice merge, t_9e14cfde strict
  validation merge) tractable. The first-party packages remove the hand-rolling risk from
  the MCP and server surfaces.
- Upstream feedback: this test produced concrete findings reportable to anomalyco/blood —
  the ownership-checker admission, the gbnf trailing-newline authoring nuance, and the
  SRV-02a error-mapping truth (17 MB body yields 400 invalid-JSON, not the idealized 413;
  20.8 MB valid JSON yields a connection reset). A real workload exercising a pre-alpha
  language is the cheapest maturity feedback a language team can get.
- Estate pattern reuse: digest-pinned kaniko builds, ConfigMap source sync, in-pod pin
  guards and parent-run reproduction form a reusable containerised-test pattern for the
  estate fleet, which has no docker daemons on hosts.
- If blood ships 1.0 with backward compatibility, the pin + `blood rewrite --to` +
  suite-re-run migration story is cheap to re-run and keeps goldens valid.

### 2.4 Threats

- Upstream volatility mid-test (G-11): a compiler or stdlib bump can break a multi-week
  port. Mitigations are in place (compiler pin in `workspace.blood`, snapshot at `c816a99`,
  suite re-run on any bump), but a 0.0.27 migration could invalidate toolchain assumptions
  under the goldens.
- Reference drift: goldens are pinned to sculta v0.6.0 release binaries at target
  commitish `b7079ac`. A sculta release bump voids parity claims until re-capture. The
  cite==run pin enforcement makes drift loud, not silent — that is the control.
- Estate infrastructure: k3s has no NetworkPolicy enforcement agent (measured: a
  policy-matched pod's egress to 1.1.1.1:53 stayed open, rc=0). Isolation claims for this
  test were behavioural, not enforced. Workload isolation is unenforceable estate-wide
  until the owning seat fixes it. Card routed to operations-manager.
- Transport-layer unreliability: a base64 kanban attachment upload corrupted a ~30 KB
  certification report (first divergence byte 4899, 22,954 differing bytes). The git
  commit `cfdccec` is the authoritative copy. Any attachment or push surface used for
  evidence needs an integrity check against the source bytes.
- Self-authored-eval risk (D-074): the builder cannot author the suite that accepts the
  builder's work. Mitigated by seat separation — the quality-engineer seat certified by
  reproduction, and did find defects the builder had passed. Keep this separation for
  wave 2.
- Scope creep: the phase-1 boundary (§12) must hold. The print/cad satellites (~27k LOC
  of additive domain libraries) stay deferred with named revisit triggers.

## 3. Consistency-watch item (flagged, not silently reconciled)

`docs/architecture-analysis.md` §12.1 names phase 1 as including PNG render and blueprint.
The port-plan board stamps WP-08 (render) as not ported, citing "§12 ruling 1". The two
citations do not reconcile on their face: one says render is in phase-1 scope, the other
treats it as deferred. This is flagged for orchestrator disposition (wave-2 card covers
WP-08); it is not silently fixed here. Per the consistency-watch discipline, the clash is
named at the moment it was seen.

## 4. Lessons learnt

1. **Red-from-birth is the proof of sequencing.** Author the acceptance suite against the
   reference before writing the port. The control run (14/14 green vs Sculta) and the clean
   red path proved suite correctness independently of the port. Goldens were never exposed
   to the later driver bug — the capture path is independent of the harness driver, proven
   at ratification.
2. **Independent certification catches what builder stamps mask.** The WP-09 stamp claimed
   the flag ladder was exact; in-container reproduction disproved three rows end to end,
   including a security-adjacent sandbox control that parsed but never fired. D-058
   separation of duties earned its keep on first exercise. Never accept a builder's own
   acceptance run as certification.
3. **Fail-closed pin enforcement works, and is itself evidence.** The pin guard fired on
   ungradeable bytes during certification. A suite that refuses to grade its own inputs is
   a suite whose verdicts mean something.
4. **Timing non-determinism must be masked by design.** The reference binary's `elapsed_ms`
   is unstable across runs. The suite excludes such fields from comparison and Leg C
   proved every compared unmasked field byte-stable 3×. Do not let timing noise leak into
   parity verdicts, and do not let it hide real breaks (the CLI-14a unit duplication
   survived the timing mask and was correctly caught).
5. **A driver bug can masquerade as port failure.** The harness sat at 2/96 because
   `subst()`/`normalize_timing()` returned an empty buffer on needle-absent input,
   corrupting every row argv. Root cause was found, a cause row recorded, quality seat
   ratified per C-PE-3/7, goldens untouched. The fix legitimately moved the harness to
   60/96, and post-fix re-certification to 64/96. Always ask whether the red is the
   subject's fault or the instrument's.
6. **Transport caps and corruption are real.** A 17.8 MB fixture exceeds ConfigMap limits;
   the in-pod reconstruct-and-sha-prove pattern cleared it. Base64 attachment transport
   corrupted a 30 KB report. Cite commits for byte-level evidence, never attachments.
7. **Daemonless estate builds work, with quirks.** Kaniko on trixie-slim needs numeric
   ownership fixes; blood cache degrades gracefully to /tmp; NetworkPolicy POSTs need the
   `networking.k8s.io/v1` API path (the core-group path 403s). These are estate-tooling
   lessons, reusable beyond this task.
8. **Pre-alpha churn is manageable only with pins.** Compiler pin in the manifest, snapshot
   commit for analysis, suite re-run on every bump, `blood rewrite --to` for mechanical
   migration. Without these, a days-scale churn window breaks a weeks-scale port.
9. **Ledger discipline keeps reds honest.** Every non-green row has a cause, a group and
   an unblock condition; zero unledgered at certified bytes. "Loud not silent" stub
   discipline means absence is visible. A parity report with unexplained reds is not a
   certification; a parity report with ledgered reds is a measurement.
10. **Board hygiene is part of delivery.** A supersession (t_5b55f559 → t_0a175be9,
    principal-approved 2027-01-02) and a stale root leg linking into a circular completion
    gate had to be cleaned for the root task to close. Completion mechanics are delivery
    mechanics.
11. **Side-effect findings must leave the task.** The estate-wide NetworkPolicy
    enforcement gap was measured inside this test. It was recorded on the builder card but
    no register row was minted (not that seat's register). Root synthesis raises it to the
    owning seat now — a noticed anomaly without a routed owner has not happened.

## 5. Residual open items (named owners)

| Item | Owner | Disposition |
|---|---|---|
| Wave-2 port completion: export-slice merge/routing, t_9e14cfde strict-validation patch merge + facade exit-3/JSON wiring, WP-08 render/blueprint, WP-09 remaining slices, WP-10 MCP, WP-11 HTTP, package.blood merge sequencing | developer seat | card created under this root task; revisit trigger: phase-1 board green + principal go, or §12.2 trigger |
| MCP/SRV bin-env ruling (12 shell rows) | orchestrator (Rex) | ruled: defer with wave-2, do not exempt; rows correctly wired, grade on binaries landing |
| §12.1 vs WP-08 citation reconciliation | orchestrator (Rex) | flagged in §3 above; resolved by wave-2 scope decision |
| Estate k3s NetworkPolicy enforcement gap | operations-manager | card created; evidence: t_033f4ff0 comment 281, measured open egress rc=0 |
| Upstream findings feed (gbnf nuance, SRV-02a truth, ownership-checker admission) | rex@org via innovation lane | optional follow-on; not blocking |

## 6. Evidence index

- Analysis: `docs/architecture-analysis.md`, `docs/sculta-core-module-map.md` @ `1169a02`.
- Gaps: `docs/gap-register.md` (G-01..G-15) @ `1169a02`.
- Plan board: `docs/port-plan.md` (WP stamps, residual ledger at `fce311a`/`cfdccec`,
  post-fix counts at `e30e307`).
- Suite: `tests/SUITE.md` (suite id `bscult-acceptance-2026-12-30.1`, 13 pins, quality-lane
  edit rows) @ `082cb91a`; edit ratified @ `fce311a`.
- Certification: `docs/certification/bscult-parity-cert-2027-01-02.md` @ `cfdccec`
  (authoritative bytes; attachment transport was corrupted — cite the commit).
- Fixes: `e30e307` (NEW-1/2/3 + CLI-21 twin). Re-certification approval: root task
  t_d5b1e45e handoff @ `f379df7` (battery: pins 13/13, harness 64/96 fail set ==
  baseline−4, native 592/592, determinism ×3, shell == baseline).
- Container: `Dockerfile`, `docker-compose.yml`, `docs/toolchain.md`; image
  `192.168.1.201:30500/estate/bsculpta-toolchain:0.0.26` ==
  `sha256:a0dbc75b63c5cc56c4ebc64fc5c1a7c3598d05c929b8aaeb9924fcff8b1a49f5`.
- Workspace evidence: `/opt/data/kanban/boards/tasks/workspaces/t_d5b1e45e`
  (battery script + full pod log), `t_033f4ff0` (cluster scripts), `t_11ce9bbc` (suite).
