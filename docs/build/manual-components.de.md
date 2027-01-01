# Einzelne Connectoren für den eigenen Proxy bauen

**Sprache:** [English](manual-components.md) | Deutsch

Diese Anleitung für Linux/Bash verwendet Compiler, das Buildsystem des Proxys
und die Produktquellen dieses Checkouts. Sie ruft weder den internen Builder
noch Provisionierungsskripte oder das Test-Framework auf. Vor dem Dienststart
kompilieren: Das Laden eines Moduls zur Laufzeit kompiliert keinen C-Quellcode.

| Proxy | Artefakt | Integration in eine vorhandene Installation |
| --- | --- | --- |
| Apache | `mod_security3.so` | APXS und Header derselben httpd-Installation |
| NGINX | `ngx_http_modsecurity_module.so` | Passende NGINX-Quellen, Distributionspatches und Buildoptionen; Laden mit `load_module` |
| HAProxy native HTX | Neu gebautes `haproxy`-Binary | Der versionierte Source-Overlay wird in den Host kompiliert |
| HAProxy SPOP | Agent-Binary und nativer HTX-Companion | Den Agenten separat bauen und für Responses den nativen Host verwenden |
| Envoy | Externe Processing-/Authorization-Dienste | Vorhandenes Envoy spricht mit separaten Diensten; kein Envoy-DSO |
| Traefik | Go-Pluginquellen und nativer Engine-Dienst | Lokales Plugin und privaten UDS-Dienst registrieren |
| Traefik forwardAuth | C-Authorization-Dienst und Go-Response-Observer | Observer-Plugin bereitstellen und Authorization-/Response-Kette konfigurieren |
| lighttpd | `mod_msconnector.so`, gegebenenfalls gepatchter Host, oder Stock-Sidecar | Hostheader und Hook-ABI abstimmen; Stock- und Patched-Wege sind getrennt |

## Voraussetzungen und Common-Bibliothek

Benötigt werden C17-Compiler, C++-Linker, `ar`, `make`, die Entwicklerheader des
ausgewählten Proxys und libmodsecurity v3 samt Headern. Envoy und Traefik brauchen
zusätzlich eine Go-Toolchain entsprechend ihrer jeweiligen `go.mod`. Den Engine-Build
beschreibt [libmodsecurity](compilers/libmodsecurity.de.md). Beim Kompilieren und
Ausführen dieselbe kompatible Engine-Installation verwenden.
Für HAProxys TLS-Build und den Stock-lighttpd-Sidecar zusätzlich die OpenSSL-
Entwicklungsdateien bereitstellen; der Sidecar linkt seine Digest-API ausdrücklich
mit `libcrypto`.

Die folgenden Befehle in Bash aus dem Connector-Checkout ausführen. `MANUAL_ROOT`
muss ein neues beschreibbares Verzeichnis außerhalb aller Source-Checkouts sein;
es enthält Objekte, Caches und bereitgestellte Artefakte. Die Engine-Pfade an die
eigene Installation anpassen.
Für diese Make-/CGO-Beispiele Quell-, SDK- und Buildpfade ohne Leerraum wählen.

Git wird für den Checkoutpfad und den lighttpd-Patch benötigt; für HAProxy
zusätzlich das Werkzeug `patch` bereitstellen.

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

Das Archiv benötigen die direkten Apache-, Envoy-, Traefik-, lighttpd- und SPOP-
Agent-Beispiele unten. Die NGINX-Modulkonfiguration und der HAProxy-HTX-Overlay kompilieren ihre Common-
Quellen selbst. Das Archiv ist ein Build-Zwischenergebnis und kein separat zu
installierendes Proxymodul. Bei anderen Quellen oder Optionen ein frisches
`MANUAL_ROOT` verwenden. `lib64` ausdrücklich auswählen, wenn die Engine dort liegt.

## Apache

APXS der installierten Apache-Version auswählen, beispielsweise `/usr/bin/apxs2`
bei manchen Distributionen. Header- und Modulverzeichnis müssen zu genau dem httpd
gehören, das das Ergebnis lädt. APXS ist die DSO-Compiler-Schnittstelle des Hosts.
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

Das Modul mit diesem APXS und `-i -n mod_security3 mod_security3.la` installieren,
wenn die Installation geändert werden soll. `LoadModule security3_module
/absoluter/modulpfad/mod_security3.so` und die
[Apache-Regelkonfiguration](../../examples/apache/configuration-reference.de.md)
ergänzen. Vor einem geplanten Reload mit dem passenden `apachectl -t` prüfen.
Der dynamische Loader des Dienstes muss libmodsecurity und dessen Abhängigkeiten
finden; ein erfolgreicher Link in der eigenen Shell belegt das noch nicht.

## NGINX

Für ein vorhandenes NGINX die Quellen der exakten Version samt Paketpatches
besorgen. `nginx -V` prüfen und die passenden Configure-Optionen, Architektur und
Features nachvollziehen. `--with-compat` macht beliebige NGINX-Versionen oder
inkompatible Builds nicht austauschbar. NGINX unterstützt externe dynamische Module
über `--add-dynamic-module`. [NGINX-Buildoptionen](https://nginx.org/en/docs/configure.html)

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

Das bereitgestellte Modul in das gewählte Modulverzeichnis der Installation
kopieren. Eine absolute `load_module`-Direktive auf oberster Ebene und die
[NGINX-Konfiguration](../../examples/nginx/configuration-reference.de.md) ergänzen.
Vor dem Reload das installierte `nginx -t` mit der vorgesehenen Konfiguration
ausführen. Eine abgelehnte Modulsignatur oder Version durch passende Quellen und
Buildoptionen beheben; das Laden nicht erzwingen.

## HAProxy native HTX

Der native HAProxy-Weg ist ein Source-Overlay und benötigt daher ein separates
Hostbinary. Die Version aus
[`version-contract.json`](../../connectors/haproxy/htx-overlay/version-contract.json)
und ein verifiziertes offizielles Quellarchiv mit dessen Prüfsumme verwenden.
Mit einer frischen externen Quellkopie beginnen. Zuerst den vom Vertrag gewählten
nativen Sourcepatch und danach den getrennten Makefile-`OBJS`-Overlay anwenden.
Folgende Befehle rufen Patch und Compiler direkt auf; der interne Buildwrapper
wird dabei nicht verwendet.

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

Das neu gebaute Binary mit der [nativen HTX-Konfiguration](../../connectors/haproxy/README.de.md)
verwenden. Ein vorhandenes Distributionsbinary erhält den Filter nicht durch
Kopieren einer `.so`. Der SPOE/SPOP-Agent ist eine separate Integration, kein
natives HTX-Modul und allein kein gleichwertiger Response-Pfad.

### HAProxy-SPOP-Agent

Für `haproxy-spoe-spop` den Request-Agenten separat bauen. Dazu den nativen
HTX-Response-Companion aus dem vorigen Abschnitt verwenden; ein Stock-HAProxy
mit dem Agenten allein stellt das vollständige Profil nicht bereit.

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

Der Quelldateiname enthält `diagnostic`; dessen Main-Einstieg wählt auch den
nativen produktiven SPOP-Dienst aus. `--describe` prüft nur den Programmstart.
Agentadresse, SPOP-Nachrichten und privaten Response-Companion-Socket anhand
der [HAProxy-Integration](../../connectors/haproxy/README.de.md) konfigurieren.

## Envoy

Ein vorhandenes kompatibles Envoy verwenden. Den External-Processing-Dienst mit
dem Common-/libmodsecurity-Tag bauen; ein ungetaggtes Diagnosebinary führt die
native Regel-Engine nicht aus.

```bash
cd "$CONNECTOR_ROOT/connectors/envoy/ext_proc"
go mod verify
CGO_ENABLED=1 GOWORK=off \
CGO_CFLAGS="-D_DEFAULT_SOURCE -std=c17 -I$CONNECTOR_ROOT -I$CONNECTOR_ROOT/common/include -I$CONNECTOR_ROOT/common/runtime -I$MODSECURITY_INCLUDE_DIR" \
CGO_LDFLAGS="$MANUAL_ROOT/libmsconnector-common.a -L$MODSECURITY_LIB_DIR -lmodsecurity -lstdc++ -pthread -Wl,-rpath,$MODSECURITY_LIB_DIR" \
go build -mod=readonly -tags libmodsecurity -trimpath \
    -o "$MANUAL_ROOT/msconnector_envoy_ext_proc" ./cmd/msconnector-envoy-ext-proc
```

Für den getrennten klassischen `envoy-ext-authz`-Weg sowohl den C-Dienst als auch
den verpflichtenden Response-Observer bauen:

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

Die gewählte Filterkette, den Service-Listener und den privaten Companion-Socket
nach der [Envoy-Anleitung](../../connectors/envoy/README.de.md) konfigurieren.
Authorization-Dienst, Response-Observer und Filterkonfiguration aus derselben
Quellrevision verwenden. Ein erfolgreicher Build belegt keine Strict-Unterstützung:
Das gewählte Profil muss dessen Schließen-/Reset-Politik auch für Antworten ohne
Body und gestreamte Antworten auf jedem eingesetzten Protokoll durchsetzen können.
Die dokumentierten Fähigkeitsgrenzen des Profils beachten.
`failure_mode_allow: false` und `allow_mode_override: false` beibehalten.
`envoy --mode validate -c /absolut/config.yaml` ausführen.
Die Dienstkonfiguration und Socketberechtigungen separat prüfen und die Dienste
starten, bevor Traffic freigegeben wird. Direktes `ext_authz` allein prüft keine
Upstream-Antworten.

## Traefik

Die native Engine als separates Binary bauen. Die Middleware ist ein lokales
Go-Plugin, das Traefiks Pluginsystem lädt; `go build` prüft das Paket, erzeugt
jedoch keine installierbare Traefik-`.so`.
[Traefik-Pluginsysteme](https://doc.traefik.io/traefik/extend/extend-traefik/)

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

Der Modulname entspricht dem aktuell deklarierten Importpfad, auch wenn der
Git-Remote den neuen Repositorynamen trägt. Die eingecheckte
[statische Pluginregistrierung](../../connectors/traefik/config/traefik-native-middleware-static.yaml)
und [dynamische Middlewarekonfiguration](../../connectors/traefik/config/traefik-native-middleware-dynamic.yaml)
verwenden. Einen privaten passenden Engine-Socket und eine Laufzeitkonfiguration
einrichten. Traefik aus `TRAEFIK_WORK` starten, damit `plugins-local` gefunden wird.
Die Engine unter der vorgesehenen Dienstidentität mit `--serve --config ...
--socket ...` starten. Ein ForwardAuth-Deployment verwendet einen anderen Adapter.

### Traefik forwardAuth und Response-Observer

Für `traefik-forwardauth` den C-Authorization-Dienst kompilieren und den
Response-Observer als lokales Go-Plugin bereitstellen. Dies verwendet andere
Adapter als die native Engine und die native Middleware im vorigen Abschnitt.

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

Die [Observerregistrierung](../../connectors/traefik/config/traefik-response-observer-static.yaml)
und [forwardAuth-Kette](../../connectors/traefik/config/traefik-forwardauth-dynamic.yaml)
mit tatsächlichen Adressen und privaten Socketpfaden konfigurieren. Traefik aus
`FORWARDAUTH_WORK` starten. ForwardAuth vor dem Response-Observer lassen und die
erforderlichen Request-Body- und internen Handle-Einstellungen beibehalten.
Die [Observer-Anleitung](../../connectors/traefik/response_observer/README.de.md)
erläutert die separate Trusted-Provenance-Konfiguration.

## lighttpd

Für den gepatchten nativen Weg die exakte Source-Version und den Patch aus
[`lighttpd-version.contract`](../../connectors/lighttpd/lighttpd-version.contract)
auswählen. Vor dem Modul einen separaten Host bauen. Gepatchte Header nicht mit
einem Stock-Binary mischen.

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

Einen frischen, noch nicht konfigurierten Quellbaum verwenden. Der bedingte
`autogen.sh`-Schritt benötigt Autoconf, Automake, Libtool, M4 und pkg-config,
wenn `configure` fehlt. Im privaten Modulverzeichnis liegen sowohl die
installierten Upstream-Module als auch `mod_msconnector.so`. Nur das Verzeichnis
des Connectors anzugeben würde andere benötigte Module beim Laden ausblenden.
`server.modules += ( "mod_msconnector" )` und die
[lighttpd-Laufzeitoptionen](../../connectors/lighttpd/README.de.md) konfigurieren.
Nicht aufgelöste lighttpd-Hostsymbole im Modul liefert der passende Host beim
Laden; fehlendes libmodsecurity nicht unterdrücken.

Beim Stock-Sidecar-Weg den Stock-Host behalten und einen getrennten vorgeschalteten
Dienst bauen. Dieser Weg beansprucht nicht die gepatchte Modul-ABI:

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

## Installation und Aktivierung

Das bisherige Proxybinary beziehungsweise Modul für einen Rollback aufbewahren.
Zuerst Architektur und dynamische Abhängigkeiten des gewählten Artefakts prüfen,
die geplante Konfiguration mit dem tatsächlich installierten Host laden und das
Allow-/Block-Verhalten auf einem isolierten Listener testen. Danach nur die
gewählten Artefakte installieren und den vorgesehenen Reload/Neustart ausführen.
Envoy-/Traefik-Begleitdienste brauchen eigene Dienstdefinitionen, private Runtime-
Verzeichnisse und eine abgestimmte Start-/Stoppreihenfolge.

Diese Befehle erzeugen Buildartefakte. Sie erzeugen oder ersetzen keine Framework-
Provenienz-/Admission-Records und umgehen keine automatischen Test-Gates des
Repositorys. Ein erfolgreicher Build belegt weder Produktionsreife noch
HTTP/2-/HTTP/3-Verhalten.
