# SPDX-License-Identifier: Apache-2.0
# shellcheck shell=sh
#
# Shared build of the Traefik C services. build-connector.sh and
# build-engine-service.sh set REPO_ROOT, SCRIPT_DIR and the SERVICE_* values,
# source this file and call build_c_service with the mode and their sources.
# build-provenance.py reconstructs the same command graph independently.

service_blocked() {
    echo "BLOCKED: $*" >&2
    exit 77
}

service_check_output() {
    case "$SERVICE_OUT_DIR" in
        /*) ;;
        *) service_blocked "${SERVICE_ENV}_BUILD_DIR must be absolute: $SERVICE_OUT_DIR" ;;
    esac
    if [ -L "$SERVICE_OUT_DIR" ]; then
        service_blocked "$SERVICE_LABEL build output must not be a symlink: $SERVICE_OUT_DIR"
    fi
    case "$SERVICE_OUT_DIR" in
        /|/tmp|/var/tmp)
            service_blocked "$SERVICE_LABEL build output is too broad: $SERVICE_OUT_DIR"
            ;;
        *) ;;
    esac
    case "$SERVICE_BIN" in
        /*) ;;
        *) service_blocked "${SERVICE_ENV}_BIN must be absolute: $SERVICE_BIN" ;;
    esac
    case "$SERVICE_OUT_DIR" in
        "$REPO_ROOT"|"$REPO_ROOT"/*)
            service_blocked "$SERVICE_LABEL build output must be outside the checkout: $SERVICE_OUT_DIR"
            ;;
        *) ;;
    esac
    case "$SERVICE_BIN" in
        "$REPO_ROOT"|"$REPO_ROOT"/*)
            service_blocked "$SERVICE_LABEL binary must be outside the checkout: $SERVICE_BIN"
            ;;
        *) ;;
    esac
}

# Sets modsecurity_library.
service_check_libmodsecurity() {
    if [ -z "${MODSECURITY_INCLUDE_DIR:-}" ]; then
        service_blocked "set MODSECURITY_INCLUDE_DIR to a local libmodsecurity include directory"
    fi
    if [ -z "${MODSECURITY_LIB_DIR:-}" ]; then
        service_blocked "set MODSECURITY_LIB_DIR to a local libmodsecurity library directory"
    fi
    case "$MODSECURITY_INCLUDE_DIR" in
        /*) ;;
        *) service_blocked "MODSECURITY_INCLUDE_DIR must be absolute" ;;
    esac
    case "$MODSECURITY_LIB_DIR" in
        /*) ;;
        *) service_blocked "MODSECURITY_LIB_DIR must be absolute" ;;
    esac
    for header in modsecurity/modsecurity.h modsecurity/rules_set.h modsecurity/transaction.h; do
        if [ ! -f "$MODSECURITY_INCLUDE_DIR/$header" ]; then
            service_blocked "missing libmodsecurity header: $MODSECURITY_INCLUDE_DIR/$header"
        fi
    done
    modsecurity_library=""
    for candidate in \
        "$MODSECURITY_LIB_DIR/libmodsecurity.so" \
        "$MODSECURITY_LIB_DIR/libmodsecurity.dylib" \
        "$MODSECURITY_LIB_DIR/libmodsecurity.a"
    do
        if [ -f "$candidate" ]; then
            modsecurity_library=$candidate
            break
        fi
    done
    if [ -z "$modsecurity_library" ]; then
        service_blocked "no linkable libmodsecurity library found under $MODSECURITY_LIB_DIR"
    fi
}

service_check_toolchain() {
    command -v "$CC_BIN" >/dev/null 2>&1 || service_blocked "missing C compiler: $CC_BIN"
    command -v "$CXX_BIN" >/dev/null 2>&1 || service_blocked "missing C++ linker: $CXX_BIN"
    for source in "$REPO_ROOT"/common/runtime/*.c; do
        if [ -f "$source" ]; then
            return 0
        fi
    done
    service_blocked "common runtime implementation sources are not available"
}

service_compile() {
    source=$1
    relative=${source#"$REPO_ROOT"/}
    object_name=$(printf '%s' "$relative" | tr '/.' '__')
    object="$OBJECT_DIR/$object_name.o"
    # The flags are intentionally split into compiler arguments.
    # shellcheck disable=SC2086
    "$PROVENANCE_PYTHON" "$PROVENANCE_HELPER" command \
        --receipt "$PROVENANCE_RECEIPT" --role compile -- "$CC_BIN" \
        $SERVICE_COMPILE_FLAGS \
        -I "$REPO_ROOT" \
        -I "$REPO_ROOT/common/include" \
        -I "$REPO_ROOT/common/runtime" \
        -I "$REPO_ROOT/connectors/traefik" \
        -I "$REPO_ROOT/connectors/traefik/src" \
        -I "$MODSECURITY_INCLUDE_DIR" \
        -c "$source" \
        -o "$object"
    objects="$objects $object"
}

build_c_service() {
    mode=$1
    shift
    CC_BIN="${CC:-cc}"
    CXX_BIN="${CXX:-c++}"
    OBJECT_DIR="$SERVICE_OUT_DIR/objects"
    PROVENANCE_PYTHON="${PYTHON:-python3}"
    PROVENANCE_HELPER="$SCRIPT_DIR/build-provenance.py"
    PROVENANCE_RECEIPT="$SERVICE_BIN.build-provenance.json"

    service_check_output
    case "$mode" in
        build) ;;
        clean)
            rm -rf "$SERVICE_OUT_DIR"
            printf '%s_clean=pass\n' "$SERVICE_RESULT"
            printf 'output=%s\n' "$SERVICE_OUT_DIR"
            exit 0
            ;;
        *)
            echo "usage: $0 [build|clean]" >&2
            exit 2
            ;;
    esac
    service_check_libmodsecurity
    service_check_toolchain

    rm -rf "$OBJECT_DIR"
    mkdir -p "$OBJECT_DIR" "$(dirname "$SERVICE_BIN")"
    # Receipts bind actual compiler commands and dependencies, never runtime claims.
    chmod 700 "$SERVICE_OUT_DIR"
    "$PROVENANCE_PYTHON" "$PROVENANCE_HELPER" begin \
        --receipt "$PROVENANCE_RECEIPT" --root "$REPO_ROOT" \
        --binary "$SERVICE_BIN" --library "$modsecurity_library" --target "$SERVICE_TARGET"

    objects=""
    for source in "$REPO_ROOT"/common/src/*.c "$REPO_ROOT"/common/runtime/*.c "$@"; do
        [ -f "$source" ] || continue
        service_compile "$source"
    done

    # C sources are compiled in C17 mode. The final link uses the C++ driver because
    # libmodsecurity is a C++ library even though the services consume its C API.
    # shellcheck disable=SC2086
    "$PROVENANCE_PYTHON" "$PROVENANCE_HELPER" command \
        --receipt "$PROVENANCE_RECEIPT" --role link -- "$CXX_BIN" $objects \
        -L "$MODSECURITY_LIB_DIR" \
        -Wl,-rpath,"$MODSECURITY_LIB_DIR" \
        -lmodsecurity \
        -pthread \
        $SERVICE_LINK_FLAGS \
        -o "$SERVICE_BIN"

    "$PROVENANCE_PYTHON" "$PROVENANCE_HELPER" finish --receipt "$PROVENANCE_RECEIPT" \
        --root "$REPO_ROOT" --binary "$SERVICE_BIN" --target "$SERVICE_TARGET"

    printf '%s_build=pass\n' "$SERVICE_RESULT"
    printf 'artifact=%s\n' "$SERVICE_BIN"
    printf 'modsecurity_library=%s\n' "$modsecurity_library"
}
