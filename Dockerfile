# syntax=docker/dockerfile:1
# bSculta blood toolchain image.
# Builder stage: fetch the PINNED blood release archive, verify it fail-closed
# against both the release SHA256SUMS.txt and the BLOOD_SHA256 build arg.
# Runtime stage: minimal — blood + std-store + Clang 16+, non-root user,
# hello-world fixture baked in, no network needed at runtime.
# Base image pin + deviations: docs/toolchain.md

ARG DEBIAN_RELEASE=trixie-slim

FROM debian:${DEBIAN_RELEASE} AS builder

ARG BLOOD_VERSION=0.0.26
ARG BLOOD_SHA256=48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6
ARG BLOOD_TARGET=linux-x86_64

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /tmp

RUN set -eux; \
    archive="blood-${BLOOD_VERSION}-${BLOOD_TARGET}.tar.gz"; \
    base="https://github.com/anomalyco/blood/releases/download/v${BLOOD_VERSION}"; \
    curl -fsSL "${base}/${archive}" -o "/tmp/${archive}"; \
    curl -fsSL "${base}/SHA256SUMS.txt" -o /tmp/SHA256SUMS.txt; \
    grep "  ${archive}\$" /tmp/SHA256SUMS.txt > /tmp/archive.sha256; \
    sha256sum -c /tmp/archive.sha256; \
    printf '%s  /tmp/%s\n' "${BLOOD_SHA256}" "${archive}" > /tmp/pin.sha256; \
    sha256sum -c /tmp/pin.sha256; \
    mkdir -p /opt/blood; \
    tar -xzf "/tmp/${archive}" -C /opt/blood; \
    test -x /opt/blood/blood; \
    test -s /opt/blood/std-store/sysroot.k2; \
    rm -f "/tmp/${archive}" /tmp/SHA256SUMS.txt /tmp/archive.sha256 /tmp/pin.sha256

FROM debian:${DEBIAN_RELEASE} AS runtime

ARG BLOOD_VERSION=0.0.26
LABEL org.opencontainers.image.title="bsculpta-toolchain" \
      org.opencontainers.image.version="${BLOOD_VERSION}" \
      org.opencontainers.image.source="https://github.com/anomalyco/blood"

RUN apt-get update \
 && apt-get install -y --no-install-recommends clang \
 && rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/blood/blood /opt/blood/
COPY --from=builder /opt/blood/std-store /opt/blood/std-store/
COPY scripts/entrypoint.sh /usr/local/bin/entrypoint.sh
COPY scripts/smoke-test.sh /usr/local/bin/smoke-test.sh
COPY tests/hello.blood /opt/fixture/hello.blood

# Numeric ownership: kaniko's exec environment on trixie-slim resolves no
# same-name group for useradd (named chown fails even with --user-group;
# measured via diagnostic build 2026-12-30). uid:gid 1000:1000 matches the
# bsculta account useradd creates; runtime contract is non-root uid 1000.
RUN useradd --create-home --uid 1000 bsculta \
 && mkdir -p /work/bsculpta \
 && chown -R 1000:1000 /work/bsculpta /opt/fixture \
 && chmod 0755 /usr/local/bin/entrypoint.sh /usr/local/bin/smoke-test.sh

ENV PATH="/opt/blood:${PATH}" \
    HOME="/home/bsculpta"

USER bsculta
WORKDIR /work/bsculpta

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["smoke-test.sh"]