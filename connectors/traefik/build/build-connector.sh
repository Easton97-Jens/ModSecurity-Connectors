#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu
umask 077

SCRIPT_DIR=$(CDPATH='' cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(CDPATH='' cd "$SCRIPT_DIR/../../.." && pwd)
BUILD_ROOT="${BUILD_ROOT:-${TMPDIR:-/var/tmp}/ModSecurity-conector-verified/build}"
export BUILD_ROOT

# build-c-service.sh reads these values and holds every step of the build.
SERVICE_ENV=TRAEFIK_CONNECTOR
SERVICE_LABEL="Traefik connector"
SERVICE_RESULT=traefik_connector
SERVICE_TARGET=traefik-mrc1-forwardauth
SERVICE_OUT_DIR="${TRAEFIK_CONNECTOR_BUILD_DIR:-$BUILD_ROOT/traefik-connector}"
SERVICE_BIN="${TRAEFIK_CONNECTOR_BIN:-$SERVICE_OUT_DIR/traefik-forwardauth}"
SERVICE_COMPILE_FLAGS="-std=c17 -Wall -Wextra -Werror -pthread ${TRAEFIK_CONNECTOR_CFLAGS:-}"
SERVICE_LINK_FLAGS="${TRAEFIK_CONNECTOR_LDFLAGS:-}"

# shellcheck source=connectors/traefik/build/build-c-service.sh
. "$SCRIPT_DIR/build-c-service.sh"

build_c_service "${1:-build}" \
    "$REPO_ROOT/connectors/profile_registry.c" \
    "$REPO_ROOT/connectors/traefik/metadata.c" \
    "$REPO_ROOT/connectors/traefik/src/traefik_modsecurity_mapper.c" \
    "$REPO_ROOT/connectors/traefik/src/traefik_forwardauth_response_companion.c" \
    "$REPO_ROOT/connectors/traefik/src/traefik_provenance.c" \
    "$REPO_ROOT/connectors/traefik/src/traefik_forwardauth_service_main.c"
