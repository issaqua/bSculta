# bSculta

A top-to-bottom rewrite of [Sculta](https://github.com/wrong-nebula/sculta) in the
[blood](https://github.com/anomalyco/blood) language, as a real-world test of blood.

## Documents

- [`docs/architecture-analysis.md`](docs/architecture-analysis.md) — authoritative Sculta
  analysis: module map, responsibilities, public interfaces, invariants, behaviour inventory
  (BH-xx), blood assessment, module mapping, scope rulings.
- [`docs/sculta-core-module-map.md`](docs/sculta-core-module-map.md) — per-file detail of the
  59-file sculta-core kernel.
- [`docs/gap-register.md`](docs/gap-register.md) — every blood expressibility gap (G-xx) with
  a named disposition.
- [`docs/port-plan.md`](docs/port-plan.md) — ordered work packages (WP-xx) with acceptance
  criteria, for splitting the port across workers.

Analysed sources: sculta @ `36d0cfe`, blood @ `c816a99`. Stamp: `domain-architect@estate/standards`.

## Build / run

Planned inside the Docker test toolchain (see the kanban container task); build/run
instructions land with the first scaffold work package (WP-00).