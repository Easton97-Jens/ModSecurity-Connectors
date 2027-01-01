# Build individual connectors for your proxy

**Language:** English | [Deutsch](manual-components.de.md)

These Linux/Bash instructions use the compiler, the proxy's own build system,
and the product sources in this checkout. They do not invoke the repository
builder, provisioning scripts, or test Framework. Build before starting the
service; loading a module at runtime does not compile its C sources.

| Proxy | Artifact | Integration with an existing installation |
| --- | --- | --- |
| Apache | `mod_security3.so` | APXS and headers from that same httpd installation |
| NGINX | `ngx_http_modsecurity_module.so` | Matching NGINX source, distribution patches and build options; load with `load_module` |
| HAProxy native HTX | A rebuilt `haproxy` executable | The versioned source overlay is compiled into the host |
| HAProxy SPOP | Agent executable plus native HTX companion | Build the agent separately and use the native host for response handling |
| Envoy | External processing / authorization executables | Existing Envoy communicates with separate services; no Envoy DSO |
| Traefik | Go plugin source and a native engine executable | Register the local plugin and its private UDS service |
| Traefik forwardAuth | C authorization service and Go response observer | Stage the observer plugin and configure the authorization/response chain |
| lighttpd | `mod_msconnector.so`, optionally a patched host, or a stock sidecar | Match host headers and hook ABI; stock and patched routes are distinct |

## Prerequisites and Common library

Provide a C17 compiler, C++ linker, `ar`, `make`, the selected proxy's development
headers, and an installed libmodsecurity v3 with headers. Envoy and Traefik also
need a Go toolchain satisfying their respective `go.mod`. The engine build is
described in [libmodsecurity](compilers/libmodsecurity.md). Use one compatible
engine installation for compilation and execution.
HAProxy's TLS build and the stock lighttpd sidecar also need the OpenSSL
development files; the sidecar links `libcrypto` explicitly for its digest API.

Run the following in Bash from the connector checkout. Set `MANUAL_ROOT` to a
new writable directory outside every source checkout; it contains objects,
caches and staged artifacts. Set the engine paths to your installation.
Choose source, SDK and build paths without whitespace for these Make/CGO examples.

Git is used to locate the checkout and apply the lighttpd patch; HAProxy also
needs the `patch` utility.

```bash
set -euo pipefail
export CONNECTOR_ROOT="$(git rev-parse --show-toplevel)"
export MANUAL_ROOT=/srv/modsecurity-manual
export MODSECURITY_INCLUDE_DIR=/usr/local/modsecurity/include
export MODSECURITY_LIB_DIR=/usr/local/modsecurity/lib
mkdir -p "$MANUAL_ROOT"
export MANUAL_ROOT="$(cd "$MANUAL_ROOT" && pwd -P)"
case "$MANUAL_ROOT/" in "$CONNECTOR_ROOT/"*) exit 2 ;; esac
test -f "$MODSECURITY_INCLUDE_DIR/modsecurity/modsecurity.h"
test -f "$MODSECURITY_LIB_DIR/libmodsecurity.so"
export CC="${CC:-cc}" CXX="${CXX:-c++}"
mkdir "$MANUAL_ROOT/common-objects"
objects=()
for source in "$CONNECTOR_ROOT"/common/src/*.c \
              "$CONNECTOR_ROOT"/common/runtime/*.c \
              "$CONNECTOR_ROOT"/connectors/profile_registry.c; do
    name="${source#"$CONNECTOR_ROOT"/}"
    object="$MANUAL_ROOT/common-objects/${name//\//_}.o"
    "$CC" -std=c17 -Wall -Wextra -Werror -fPIC -pthread \
        -I "$CONNECTOR_ROOT" -I "$CONNECTOR_ROOT/common/include" \
        -I "$CONNECTOR_ROOT/common/runtime" -I "$MODSECURITY_INCLUDE_DIR" \
        -c "$source" -o "$object"
    objects+=("$object")
done
ar rcs "$MANUAL_ROOT/libmsconnector-common.a" "${objects[@]}"
export GOCACHE="$MANUAL_ROOT/go-cache" GOMODCACHE="$MANUAL_ROOT/go-mod"
```

The archive is needed by the direct Apache, Envoy, Traefik, lighttpd and SPOP
agent examples below. NGINX's module configuration and HAProxy's HTX overlay compile their own
Common inputs. The archive is a build intermediate, not a separately installed
proxy module. Use a fresh `MANUAL_ROOT` when rebuilding with different sources
or options. Choose `lib64` explicitly when that is your engine's actual layout.

## Apache

Select APXS from the installed Apache, for example `/usr/bin/apxs2` on some
distributions. Its header and module directories must belong to the same httpd
that will load the result. APXS is the host's supported DSO compiler interface.
[Apache APXS](https://httpd.apache.org/docs/2.4/programs/apxs.html)

```bash
APXS=/usr/bin/apxs2
"$APXS" -q INCLUDEDIR
"$APXS" -q LIBEXECDIR
APACHE_BUILD_DIR="$(mktemp -d "$MANUAL_ROOT/apache.XXXXXX")"
cp -R "$CONNECTOR_ROOT/connectors/apache/src" "$APACHE_BUILD_DIR/"
cd "$APACHE_BUILD_DIR"
"$APXS" -c -o mod_security3.la -Wc,-std=c17 -Wc,-fPIC \
    -I "$CONNECTOR_ROOT" -I "$CONNECTOR_ROOT/common/include" \
    -I "$MODSECURITY_INCLUDE_DIR" \
    src/mod_security3.c src/msc_config.c src/msc_filters.c \
    src/msc_utils.c src/msc_apache_mapper.c \
    "$MANUAL_ROOT/libmsconnector-common.a" \
    "-L$MODSECURITY_LIB_DIR" -lmodsecurity -lstdc++ -lpthread
test -f .libs/mod_security3.so
ldd .libs/mod_security3.so
```

Stage/install the module using this APXS's `-i -n mod_security3
mod_security3.la` command when you intend to change the installation. Add
`LoadModule security3_module /absolute/module/path/mod_security3.so` and the
[Apache rule configuration](../../examples/apache/configuration-reference.md).
Validate with the matching `apachectl -t` before a planned service reload.
Ensure that the service's dynamic loader can resolve libmodsecurity and its
dependencies; a successful link in your shell does not establish that.

## NGINX

For an existing NGINX, obtain the source matching its exact version and package
patches. Inspect `nginx -V`; review and reproduce the applicable configure
options, architecture and feature set. `--with-compat` does not make arbitrary
NGINX releases or incompatible builds interchangeable. NGINX supports
`--add-dynamic-module` for an external module. [NGINX build options](https://nginx.org/en/docs/configure.html)

```bash
NGINX_BIN=/usr/sbin/nginx
NGINX_SOURCE=/srv/sources/nginx-matching-installed-build
"$NGINX_BIN" -V 2>&1
cd "$NGINX_SOURCE"
# Add the reviewed options from this installation; do not eval nginx -V output.
NGINX_BUILD_ARGS=(--with-compat)
MSCONNECTOR_COMMON_INC="$CONNECTOR_ROOT/common/include" \
MSCONNECTOR_COMMON_SRC="$CONNECTOR_ROOT/common/src" \
MSCONNECTOR_PROFILE_REGISTRY_ROOT="$CONNECTOR_ROOT" \
MODSECURITY_INC="$MODSECURITY_INCLUDE_DIR" \
MODSECURITY_LIB="$MODSECURITY_LIB_DIR" \
./configure "${NGINX_BUILD_ARGS[@]}" \
    --add-dynamic-module="$CONNECTOR_ROOT/connectors/nginx"
make -j"$(getconf _NPROCESSORS_ONLN)" modules
install -m 755 objs/ngx_http_modsecurity_module.so "$MANUAL_ROOT/"
ldd "$MANUAL_ROOT/ngx_http_modsecurity_module.so"
```

Copy the staged module to the module directory selected for that installation.
Add an absolute `load_module` directive at the top level, and the
[NGINX configuration](../../examples/nginx/configuration-reference.md).
Run the installed `nginx -t` against the proposed configuration before reload.
A module signature/version rejection requires correcting the source/build
match, not forcing the module to load.

## HAProxy native HTX

HAProxy's native route is a source overlay, so compile a separate host binary.
Use the version in
[`version-contract.json`](../../connectors/haproxy/htx-overlay/version-contract.json)
and a verified official source archive matching its checksum. Start from a
fresh external source copy. Apply the contract-selected native source patch
before the separate Makefile `OBJS` overlay. The following runs the patch and
compiler commands directly; it does not invoke the internal build wrapper.

```bash
HAPROXY_SOURCE=/srv/sources/haproxy-matching-version-contract
HTX_SOURCE="$(mktemp -d "$MANUAL_ROOT/haproxy.XXXXXX")"
cp -a "$HAPROXY_SOURCE/." "$HTX_SOURCE/"
cat "$HTX_SOURCE/VERSION"
cat "$CONNECTOR_ROOT/connectors/haproxy/htx-overlay/version-contract.json"
# Confirm that VERSION matches the contract before applying the patch.
NATIVE_PATCH="$CONNECTOR_ROOT/connectors/haproxy/htx-overlay/haproxy-native-source.patch"
NATIVE_PATCH_SHA256=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["native_source_patch"]["sha256"])' "$CONNECTOR_ROOT/connectors/haproxy/htx-overlay/version-contract.json")
printf '%s  %s\n' "$NATIVE_PATCH_SHA256" "$NATIVE_PATCH" | sha256sum --check -
(cd "$HTX_SOURCE" && patch --dry-run --fuzz=0 --posix -p1 < "$NATIVE_PATCH")
(cd "$HTX_SOURCE" && patch --fuzz=0 --posix -p1 < "$NATIVE_PATCH")
cp "$CONNECTOR_ROOT/connectors/haproxy/htx-overlay/haproxy_modsecurity_htx_filter.c" "$HTX_SOURCE/src/"
cp "$CONNECTOR_ROOT"/connectors/haproxy/src/haproxy_modsecurity_{binding,mapper}.{c,h} "$HTX_SOURCE/src/"
mkdir -p "$HTX_SOURCE/src/connectors"
cp "$CONNECTOR_ROOT/connectors/profile_registry.c" "$HTX_SOURCE/src/msconnector_profile_registry.c"
cp "$CONNECTOR_ROOT/connectors/profile_registry.h" "$HTX_SOURCE/src/connectors/"
cp -R "$CONNECTOR_ROOT/common/include/msconnector" "$HTX_SOURCE/include/"
cp "$CONNECTOR_ROOT"/common/src/*.h "$HTX_SOURCE/src/"
cp "$CONNECTOR_ROOT"/common/runtime/*.h "$HTX_SOURCE/src/"
cp "$CONNECTOR_ROOT/common/runtime/response_companion_client.c" "$HTX_SOURCE/src/msconnector_response_companion_client.c"
for source in "$CONNECTOR_ROOT"/common/src/*.c; do
    cp "$source" "$HTX_SOURCE/src/msconnector_$(basename "$source")"
done
cd "$HTX_SOURCE"
patch --dry-run --fuzz=0 -p1 < "$CONNECTOR_ROOT/connectors/haproxy/htx-overlay/haproxy-makefile.patch"
patch --fuzz=0 -p1 < "$CONNECTOR_ROOT/connectors/haproxy/htx-overlay/haproxy-makefile.patch"
make -j"$(getconf _NPROCESSORS_ONLN)" TARGET=linux-glibc USE_OPENSSL=1 \
    CFLAGS="-Isrc -Isrc/connectors -I$MODSECURITY_INCLUDE_DIR" \
    ADDLIB="-L$MODSECURITY_LIB_DIR -lmodsecurity -lstdc++ -pthread -Wl,-rpath,$MODSECURITY_LIB_DIR" haproxy
./haproxy -vv
./haproxy -c -f /absolute/path/to/proposed-haproxy.cfg
```

Use the rebuilt executable with the [native HTX configuration](../../connectors/haproxy/README.md).
An existing distribution executable does not acquire the filter by copying a
`.so`. The SPOE/SPOP agent is a separate integration; it is not a native HTX
module and does not provide equivalent response handling by itself.

### HAProxy SPOP agent

Build the request-side agent separately when selecting `haproxy-spoe-spop`.
Use it together with the native HTX response companion from the preceding
section; a stock HAProxy plus the agent alone does not provide the full profile.

```bash
SPOP_BUILD="$(mktemp -d "$MANUAL_ROOT/spop.XXXXXX")"
spop_objects=()
for source in "$CONNECTOR_ROOT/connectors/haproxy/src/haproxy_spop_diagnostic_runtime.c" \
              "$CONNECTOR_ROOT"/connectors/haproxy/src/haproxy_spop_runtime_*.c \
              "$CONNECTOR_ROOT/connectors/haproxy/src/haproxy_modsecurity_binding.c" \
              "$CONNECTOR_ROOT/connectors/haproxy/src/haproxy_modsecurity_mapper.c" \
              "$CONNECTOR_ROOT/connectors/haproxy/src/haproxy_spop_response_companion_backend.c"; do
    object="$SPOP_BUILD/$(basename "$source" .c).o"
    "$CC" -std=c17 -Wall -Wextra -Werror -pthread \
        -I "$CONNECTOR_ROOT" -I "$CONNECTOR_ROOT/common/include" \
        -I "$CONNECTOR_ROOT/common/runtime" -I "$MODSECURITY_INCLUDE_DIR" \
        -c "$source" -o "$object"
    spop_objects+=("$object")
done
"$CXX" "${spop_objects[@]}" "$MANUAL_ROOT/libmsconnector-common.a" \
    -L "$MODSECURITY_LIB_DIR" -lmodsecurity -pthread \
    -Wl,-rpath,"$MODSECURITY_LIB_DIR" -o "$MANUAL_ROOT/haproxy-modsecurity-spoa"
"$MANUAL_ROOT/haproxy-modsecurity-spoa" --describe
```

The source filename contains `diagnostic`, but its main entry also selects the
native production SPOP service. `--describe` checks executable startup only.
Configure the agent address, SPOP messages and private response-companion socket
using the [HAProxy integration guide](../../connectors/haproxy/README.md).

## Envoy

Use an existing compatible Envoy. Build the external processing service with
the Common/libmodsecurity tag; an untagged diagnostic executable does not run
the native rules engine.

```bash
cd "$CONNECTOR_ROOT/connectors/envoy/ext_proc"
go mod verify
CGO_ENABLED=1 GOWORK=off \
CGO_CFLAGS="-D_DEFAULT_SOURCE -std=c17 -I$CONNECTOR_ROOT -I$CONNECTOR_ROOT/common/include -I$CONNECTOR_ROOT/common/runtime -I$MODSECURITY_INCLUDE_DIR" \
CGO_LDFLAGS="$MANUAL_ROOT/libmsconnector-common.a -L$MODSECURITY_LIB_DIR -lmodsecurity -lstdc++ -pthread -Wl,-rpath,$MODSECURITY_LIB_DIR" \
go build -mod=readonly -tags libmodsecurity -trimpath \
    -o "$MANUAL_ROOT/msconnector_envoy_ext_proc" ./cmd/msconnector-envoy-ext-proc
```

For the distinct classic `envoy-ext-authz` route, build both its C service and
the mandatory response observer:

```bash
mkdir "$MANUAL_ROOT/envoy-authz"
objects=()
for source in "$CONNECTOR_ROOT/connectors/envoy/metadata.c" \
    "$CONNECTOR_ROOT/connectors/envoy/src/envoy_modsecurity_mapper.c" \
    "$CONNECTOR_ROOT/connectors/envoy/src/envoy_ext_authz_response_companion.c" \
    "$CONNECTOR_ROOT/connectors/envoy/src/envoy_ext_authz_service_main.c"; do
    object="$MANUAL_ROOT/envoy-authz/$(basename "$source").o"
    "$CC" -std=c17 -Wall -Wextra -Werror -pthread \
        -I "$CONNECTOR_ROOT" -I "$CONNECTOR_ROOT/common/include" \
        -I "$CONNECTOR_ROOT/common/runtime" -I "$MODSECURITY_INCLUDE_DIR" \
        -c "$source" -o "$object"
    objects+=("$object")
done
"$CXX" "${objects[@]}" "$MANUAL_ROOT/libmsconnector-common.a" \
    -L "$MODSECURITY_LIB_DIR" -lmodsecurity -pthread \
    -Wl,-rpath,"$MODSECURITY_LIB_DIR" -o "$MANUAL_ROOT/msconnector_envoy_ext_authz"
cd "$CONNECTOR_ROOT/connectors/envoy/ext_proc"
GOWORK=off go build -mod=readonly -trimpath \
    -o "$MANUAL_ROOT/msconnector_envoy_response_observer" ./cmd/msconnector-envoy-response-observer
```

Configure the selected filter chain, service listener and private companion
socket as described in the [Envoy connector](../../connectors/envoy/README.md).
Use the authorization service, response observer and filter configuration from
the same source revision. A successful build does not establish Strict support:
that mode also requires the selected profile to enforce its close/reset policy
for header-only and streamed responses on every deployed protocol. Follow the
profile's documented capability restrictions. Keep `failure_mode_allow: false`
and `allow_mode_override: false`. Run `envoy --mode validate -c
/absolute/config.yaml`. Validate the service configuration and socket
permissions separately, then start the services before admitting traffic.
Direct `ext_authz` alone does not inspect upstream responses.

## Traefik

Build the native engine as a separate executable. The middleware is a local Go
plugin loaded by Traefik's plugin system; `go build` checks its package but does
not produce an installable Traefik `.so`. [Traefik plugin systems](https://doc.traefik.io/traefik/extend/extend-traefik/)

```bash
cd "$CONNECTOR_ROOT/connectors/traefik/native_middleware"
GOWORK=off go mod verify
GOWORK=off go build -mod=readonly ./...
"$CC" -std=c17 -Wall -Wextra -Werror -pthread \
    -I "$CONNECTOR_ROOT" -I "$CONNECTOR_ROOT/common/include" \
    -I "$CONNECTOR_ROOT/common/runtime" -I "$MODSECURITY_INCLUDE_DIR" \
    -c "$CONNECTOR_ROOT/connectors/traefik/src/traefik_engine_service.c" \
    -o "$MANUAL_ROOT/traefik-engine.o"
"$CXX" "$MANUAL_ROOT/traefik-engine.o" "$MANUAL_ROOT/libmsconnector-common.a" \
    -L "$MODSECURITY_LIB_DIR" -lmodsecurity -pthread \
    -Wl,-rpath,"$MODSECURITY_LIB_DIR" -o "$MANUAL_ROOT/traefik-engine-service"
PLUGIN_MODULE=github.com/Easton97-Jens/ModSecurity-conector/connectors/traefik/native_middleware
TRAEFIK_WORK="$MANUAL_ROOT/traefik"
mkdir -p "$TRAEFIK_WORK/plugins-local/src/$PLUGIN_MODULE"
cp -R "$CONNECTOR_ROOT/connectors/traefik/native_middleware/." \
    "$TRAEFIK_WORK/plugins-local/src/$PLUGIN_MODULE/"
"$MANUAL_ROOT/traefik-engine-service" --check-config --config /absolute/private/engine.conf
```

The module name is the current declared import path, even when your Git remote
uses the new repository name. Use the checked-in
[static local-plugin registration](../../connectors/traefik/config/traefik-native-middleware-static.yaml)
and [dynamic middleware configuration](../../connectors/traefik/config/traefik-native-middleware-dynamic.yaml).
Set a private, matching engine socket and runtime configuration. Start Traefik
with `TRAEFIK_WORK` as its working directory so it can resolve `plugins-local`.
Start the engine with `--serve --config ... --socket ...` under the intended
service identity. A forwardAuth deployment uses a different adapter.

### Traefik forwardAuth and response observer

For `traefik-forwardauth`, compile the C authorization service and stage the
response observer as a local Go plugin. This is separate from the native engine
and native middleware above.

```bash
FORWARDAUTH_BUILD="$(mktemp -d "$MANUAL_ROOT/forwardauth.XXXXXX")"
forwardauth_objects=()
for source in "$CONNECTOR_ROOT/connectors/traefik/metadata.c" \
              "$CONNECTOR_ROOT/connectors/traefik/src/traefik_modsecurity_mapper.c" \
              "$CONNECTOR_ROOT/connectors/traefik/src/traefik_forwardauth_response_companion.c" \
              "$CONNECTOR_ROOT/connectors/traefik/src/traefik_provenance.c" \
              "$CONNECTOR_ROOT/connectors/traefik/src/traefik_forwardauth_service_main.c"; do
    object="$FORWARDAUTH_BUILD/$(basename "$source" .c).o"
    "$CC" -std=c17 -Wall -Wextra -Werror -pthread \
        -I "$CONNECTOR_ROOT" -I "$CONNECTOR_ROOT/common/include" \
        -I "$CONNECTOR_ROOT/common/runtime" -I "$MODSECURITY_INCLUDE_DIR" \
        -c "$source" -o "$object"
    forwardauth_objects+=("$object")
done
"$CXX" "${forwardauth_objects[@]}" "$MANUAL_ROOT/libmsconnector-common.a" \
    -L "$MODSECURITY_LIB_DIR" -lmodsecurity -pthread \
    -Wl,-rpath,"$MODSECURITY_LIB_DIR" -o "$MANUAL_ROOT/traefik-forwardauth"
cd "$CONNECTOR_ROOT/connectors/traefik/response_observer"
GOWORK=off go mod verify
GOWORK=off go build -mod=readonly ./...
OBSERVER_MODULE=github.com/Easton97-Jens/ModSecurity-conector/connectors/traefik/response_observer
FORWARDAUTH_WORK="$MANUAL_ROOT/traefik-forwardauth-work"
mkdir -p "$FORWARDAUTH_WORK/plugins-local/src/$OBSERVER_MODULE"
cp -R "$CONNECTOR_ROOT/connectors/traefik/response_observer/." \
    "$FORWARDAUTH_WORK/plugins-local/src/$OBSERVER_MODULE/"
```

Use the [observer registration](../../connectors/traefik/config/traefik-response-observer-static.yaml)
and [forwardAuth chain](../../connectors/traefik/config/traefik-forwardauth-dynamic.yaml)
with actual addresses and private socket paths. Start Traefik from
`FORWARDAUTH_WORK`. Keep forwardAuth before the response observer and retain
the required request-body and internal-handle settings. The
[observer guide](../../connectors/traefik/response_observer/README.md) explains
the separate trusted-provenance configuration.

## lighttpd

For the patched native route, select the exact source version and patch in
[`lighttpd-version.contract`](../../connectors/lighttpd/lighttpd-version.contract).
Build a separate host before compiling its module. Do not mix patched headers
with a stock binary.

```bash
LIGHTTPD_SOURCE=/srv/sources/lighttpd-matching-version-contract
LIGHTTPD_WORK="$(mktemp -d "$MANUAL_ROOT/lighttpd.XXXXXX")"
LIGHTTPD_PATCHED_SRC="$LIGHTTPD_WORK/src"
LIGHTTPD_BUILD="$LIGHTTPD_WORK/build"
LIGHTTPD_PREFIX="$LIGHTTPD_WORK/install"
LIGHTTPD_MODULE_DIR="$LIGHTTPD_PREFIX/lib"
mkdir "$LIGHTTPD_PATCHED_SRC" "$LIGHTTPD_BUILD"
cp -a "$LIGHTTPD_SOURCE/." "$LIGHTTPD_PATCHED_SRC/"
cd "$LIGHTTPD_PATCHED_SRC"
git apply --check "$CONNECTOR_ROOT/connectors/lighttpd/patches/0001-lighttpd-msconnector-stream-hooks.patch"
git apply "$CONNECTOR_ROOT/connectors/lighttpd/patches/0001-lighttpd-msconnector-stream-hooks.patch"
if [ ! -x ./configure ]; then
    ./autogen.sh
fi
cd "$LIGHTTPD_BUILD"
"$LIGHTTPD_PATCHED_SRC/configure" --prefix="$LIGHTTPD_PREFIX" --libdir="$LIGHTTPD_PREFIX/lib"
make -j"$(getconf _NPROCESSORS_ONLN)"
make install
"$CC" -std=c17 -Wall -Wextra -Werror -fPIC -pthread -DHAVE_CONFIG_H \
    -DMSCONNECTOR_LIGHTTPD_HOST_API -I "$LIGHTTPD_BUILD" \
    -I "$LIGHTTPD_PATCHED_SRC/src" -I "$CONNECTOR_ROOT" \
    -I "$CONNECTOR_ROOT/common/include" -I "$CONNECTOR_ROOT/common/runtime" \
    -I "$MODSECURITY_INCLUDE_DIR" \
    -c "$CONNECTOR_ROOT/connectors/lighttpd/src/lighttpd_modsecurity_mapper.c" \
    -o "$MANUAL_ROOT/lighttpd-mapper.o"
"$CC" -std=c17 -Wall -Wextra -Werror -fPIC -pthread -DHAVE_CONFIG_H \
    -I "$LIGHTTPD_BUILD" -I "$LIGHTTPD_PATCHED_SRC/src" -I "$CONNECTOR_ROOT" \
    -I "$CONNECTOR_ROOT/common/include" -I "$CONNECTOR_ROOT/common/runtime" \
    -I "$MODSECURITY_INCLUDE_DIR" \
    -c "$CONNECTOR_ROOT/connectors/lighttpd/module/mod_msconnector.c" \
    -o "$MANUAL_ROOT/lighttpd-module.o"
"$CXX" -shared "$MANUAL_ROOT/lighttpd-module.o" "$MANUAL_ROOT/lighttpd-mapper.o" \
    "$MANUAL_ROOT/libmsconnector-common.a" -L "$MODSECURITY_LIB_DIR" \
    -lmodsecurity -pthread -Wl,-rpath,"$MODSECURITY_LIB_DIR" \
    -o "$LIGHTTPD_MODULE_DIR/mod_msconnector.so"
"$LIGHTTPD_PREFIX/sbin/lighttpd" -tt -f /absolute/proposed/lighttpd.conf -m "$LIGHTTPD_MODULE_DIR"
```

Use a fresh, unconfigured source tree. The conditional `autogen.sh` step needs
Autoconf, Automake, Libtool, M4 and pkg-config when `configure` is absent.
The private module directory contains both the installed upstream modules and
`mod_msconnector.so`; selecting only the connector's directory would hide
upstream modules that the configuration also loads. Configure
`server.modules += ( "mod_msconnector" )` and the
[lighttpd runtime settings](../../connectors/lighttpd/README.md).
Unresolved lighttpd host symbols in the module are supplied by the matching
host at load time; do not suppress a missing libmodsecurity dependency.

For the stock sidecar route, keep the stock host and build a separate front
service instead of claiming the patched module ABI:

```bash
"$CC" -std=c17 -Wall -Wextra -Werror -pthread -DMSCONNECTOR_STOCK_SIDECAR_MAIN \
    -I "$CONNECTOR_ROOT" -I "$CONNECTOR_ROOT/common/include" \
    -I "$CONNECTOR_ROOT/common/runtime" -I "$MODSECURITY_INCLUDE_DIR" \
    -c "$CONNECTOR_ROOT/connectors/lighttpd/stock_sidecar/stock_sidecar.c" \
    -o "$MANUAL_ROOT/lighttpd-sidecar.o"
"$CXX" "$MANUAL_ROOT/lighttpd-sidecar.o" "$MANUAL_ROOT/libmsconnector-common.a" \
    -L "$MODSECURITY_LIB_DIR" -lmodsecurity -lcrypto -pthread \
    -Wl,-rpath,"$MODSECURITY_LIB_DIR" -o "$MANUAL_ROOT/lighttpd-stock-sidecar"
```

## Install and activate deliberately

Keep the current proxy executable/module available for rollback. First inspect
the selected artifact's architecture and dynamic dependencies, load the proposed
configuration with the actual installed host, and test allow/block behavior on
an isolated listener. Then install only the selected artifacts and perform the
proxy's planned reload/restart. Envoy/Traefik companion services need their own
service definitions, private runtime directories and lifecycle ordering.

These commands produce build artifacts. They do not generate or replace
Framework provenance/admission records and do not bypass the repository's
automated test gates. Build success alone establishes no production readiness
or HTTP/2/HTTP/3 behavior.
