#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu
umask 077

SCRIPT_DIR=$(CDPATH='' cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(CDPATH='' cd "$SCRIPT_DIR/../../.." && pwd)
BUILD_ROOT="${BUILD_ROOT:-${TMPDIR:-/var/tmp}/ModSecurity-conector-verified/build}"
export BUILD_ROOT

# build-c-service.sh reads these values and holds every step of the build.
SERVICE_ENV=TRAEFIK_ENGINE_SERVICE
SERVICE_LABEL="Traefik engine-service"
SERVICE_RESULT=traefik_engine_service
SERVICE_TARGET=traefik-native-engine
SERVICE_OUT_DIR="${TRAEFIK_ENGINE_SERVICE_BUILD_DIR:-$BUILD_ROOT/traefik-engine-service}"
SERVICE_BIN="${TRAEFIK_ENGINE_SERVICE_BIN:-$SERVICE_OUT_DIR/traefik-engine-service}"
SERVICE_COMPILE_FLAGS="-std=c17 -Wall -Wextra -Werror -pthread ${TRAEFIK_ENGINE_SERVICE_CFLAGS:-}"
SERVICE_LINK_FLAGS="${TRAEFIK_ENGINE_SERVICE_LDFLAGS:-}"

# shellcheck source=connectors/traefik/build/build-c-service.sh
. "$SCRIPT_DIR/build-c-service.sh"

build_c_service "${1:-build}" \
    "$REPO_ROOT/connectors/profile_registry.c" \
    "$REPO_ROOT/connectors/traefik/src/traefik_engine_service.c"
