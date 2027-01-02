# bSculta toolchain harness. Container-internal targets (check/test/run) shell
# out to the pinned blood toolchain and run INSIDE the container image; the
# docker targets below are the host-side entry into that image.
IMAGE         ?= bsculta-toolchain
BLOOD_VERSION ?= 0.0.26
BLOOD_SHA256  ?= 48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6
RUN_FLAGS     ?= --rm --network none
BLOOD         ?= blood
ENTRY         ?= bsculpta.main
ARGS          ?=

.DEFAULT_GOAL := help
.PHONY: help image build run test check shell clean smoke build-mcp build-srv

build-mcp: ## compile the WP-10 MCP stdio binary (t_6c5229c1; BSCUL_MCP_BIN)
	$(BLOOD) build bsculpta.mcp.main -o /tmp/bsculpta-mcp

build-srv: ## compile the WP-11 HTTP server binary (t_6c5229c1; BSCUL_SRV_BIN)
	$(BLOOD) build bsculpta.srv.main -o /tmp/bsculpta-srv

help: ## list targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "%-8s %s\n", $$1, $$2}'

check: ## blood check/lint — run inside the container (WP-00 gate)
	$(BLOOD) check .

test: ## acceptance suite entrypoint — delegates to tests/Makefile (red-from-birth until the port lands)
	$(MAKE) -C tests test

run: ## compile+run the bSculta CLI entry inside the container (exists from WP-09)
	$(BLOOD) run $(ENTRY) -- $(ARGS)

smoke: ## docker: compile+run the hello-world smoke fixture inside the image, no network
	docker run $(RUN_FLAGS) $(IMAGE):$(BLOOD_VERSION)

image: ## build the pinned blood toolchain image (blood $(BLOOD_VERSION))
	docker build -t $(IMAGE):$(BLOOD_VERSION) --build-arg BLOOD_VERSION=$(BLOOD_VERSION) --build-arg BLOOD_SHA256=$(BLOOD_SHA256) .

build: ## compose-build the harness image (same artefact as `image`)
	docker compose build

shell: ## interactive shell with the repo mounted at /work/bsculpta
	docker run --rm -it -v $(CURDIR):/work/bsculpta -w /work/bsculpta $(IMAGE):$(BLOOD_VERSION) bash

clean: ## remove the local image
	-docker rmi $(IMAGE):$(BLOOD_VERSION)