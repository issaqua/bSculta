# tests/

| File | Provenance |
|---|---|
| `hello.blood` | byte-identical copy of `skills/blood/examples/hello.blood` from anomalyco/blood @ `v0.0.26` (verified with `cmp`; sha256 recorded in the task handoff) |

`hello.blood` is the smoke fixture: `scripts/smoke-test.sh` compiles and runs
it inside the toolchain image (`blood run hello.blood`) and asserts the output
contains `hello, world`. It is also a worked example of blood syntax for
porters: `namespace`, `pub fn`, `needs`/`fails` effects, `?` propagation, and
a `test` block.

Ported-module tests land here as the port progresses (same `*_tests.blood`
convention blood uses).