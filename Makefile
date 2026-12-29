# bSculta toolchain harness. Every target shells out to docker; the runtime
# image needs no network (toolchain is baked in at build time).
IMAGE         ?= bsculta-toolchain
BLOOD_VERSION ?= 0.0.26
BLOOD_SHA256  ?= 48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6
RUN_FLAGS     ?= --rm --network none

.DEFAULT_GOAL := help
.PHONY: help image build run test shell clean

help: ## list targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "%-8s %s\n", $$1, $$2}'

image: ## build the pinned blood toolchain image (blood $(BLOOD_VERSION))
	docker build -t $(IMAGE):$(BLOOD_VERSION) --build-arg BLOOD_VERSION=$(BLOOD_VERSION) --build-arg BLOOD_SHA256=$(BLOOD_SHA256) .

build: ## compose-build the harness image (same artefact as `image`)
	docker compose build

run: ## compile+run the hello-world smoke fixture inside the image, no network
	docker run $(RUN_FLAGS) $(IMAGE):$(BLOOD_VERSION)

test: ## smoke test with the repo mounted (test harness container)
	docker compose run --rm bsculta smoke-test.sh

shell: ## interactive shell with the repo mounted at /work/bsculpta
	docker run --rm -it -v $(CURDIR):/work/bsculpta -w /work/bsculpta $(IMAGE):$(BLOOD_VERSION) bash

clean: ## remove the local image
	-docker rmi $(IMAGE):$(BLOOD_VERSION)