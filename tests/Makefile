# tests/Makefile — acceptance-suite entrypoint (contract: SUITE.md).
# Exits non-zero on any failure. Blood rows run in the harness package via the
# blood VM/native engine; shell rows run through run_acceptance.sh.
# NOTE for WP-00: the repo-root `make test` should delegate here (findings handoff).
BLOOD ?= blood
# native engine required: the row driver spawns real binaries + real FS (host
# effects). The VM engine refuses host-effect tests by design. Native needs
# Clang 16+ -> run inside the container toolchain (t_033f4ff0).
ENGINE ?= native

test:
	./run_acceptance.sh --check-pins
	./run_acceptance.sh
	cd harness && $(BLOOD) test --engine $(ENGINE)