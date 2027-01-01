# bSculta docs

| File | Status | Contents |
|---|---|---|
| [toolchain.md](toolchain.md) | present | pinned blood toolchain: version, checksums, re-verification, runtime requirements |
| [architecture-analysis.md](architecture-analysis.md) | present | authoritative Sculta analysis: module map (§2–§3), behaviour inventory (§6, BH-xx), blood assessment (§9), module mapping (§10), scope rulings (§12) |
| [sculta-core-module-map.md](sculta-core-module-map.md) | present | per-file detail of the 59-file sculta-core kernel |
| [gap-register.md](gap-register.md) | present | blood expressibility gaps G-01..G-15 with named dispositions |
| [port-plan.md](port-plan.md) | present | ordered WPs with acceptance criteria + **port status board** + **residual-gap ledger** + discrepancy flags (updated 2027-01-02) |
| [blood-port-rules.md](blood-port-rules.md) | present | porting idioms and rules |
| [certification/bscult-parity-cert-2027-01-02.md](certification/bscult-parity-cert-2027-01-02.md) | present | parity certification at `fce311a`: suite verification, NEW-1/2/3 port-defect findings, exact reproduction commands |
| [tools/](tools/) | evidence-only | literal generators (spec/uv policy) + evidence artefacts — never build inputs (package.blood `unloaded`) |

Suite contract: [../tests/SUITE.md](../tests/SUITE.md) (suite id, masks, exemptions, pin rows).

**Status snapshot (2027-01-02, HEAD `cfdccec`):** WP-00..WP-07 COMPLETE, WP-12 phase-1
COMPLETE, WP-09 PARTIAL (dispatch `fce311a`), WP-08/10/11 NOT PORTED. Acceptance suite
**VERIFIED** at `fce311a`; port certification **BLOCKED** (3 open defects NEW-1/2/3 + 33
ledgered reds + 12 bin-env reds; 62/117 green). Authoritative ledger: port-plan.md
§Residual gaps; row-level evidence: cert doc §5–§6.