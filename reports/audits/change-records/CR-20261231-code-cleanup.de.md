# Change Record: CR-20261231-code-cleanup

**Sprache:** [English](CR-20261231-code-cleanup.md) | Deutsch

## Identität

| Feld | Wert |
| --- | --- |
| Change-ID | CR-20261231-code-cleanup |
| Datum (UTC) | 2026-12-31 |
| Basis-Revision | `790cb7329d891980ac1d18a9f12f278a41772e13` |

## Motivation und Problemstellung

Im Repository lag noch Code, den nichts aufruft, dazu Verweise auf das frühere Repository und dessen Branch `master` sowie mehrere Kopien desselben Codes. All das muss gelesen, geprüft und mitgepflegt werden, obwohl es keine Wirkung hat.

## Akzeptanzkriterien

- Keine entfernte Funktion, kein entferntes Skript und keine entfernte Konstante hat einen Aufrufer in diesem Repository oder im gepinnten Framework.
- Der Generator der Compilerguides schreibt dieselben Seiten wie vorher.
- `common` bleibt der gemeinsame Teil: Es behält seine öffentlichen Helfer, auch jene, die heute nur Tests benutzen, und nimmt den Code auf, den die Dienste für Envoy und Traefik als Kopie teilten.
- Öffentliche Namen, Standardpfade, Build-Ergebnisse, Umgebungsvariablen und Exit-Codes bleiben gleich.

## Implementierungsentscheidung und Begründung

- Toter Code: 25 C-Funktionen, vier Go-Funktionen, abgeschaltete `#if 0`-Blöcke, unbenutzte Python-Helfer, der unerreichbare Teil von `scripts/generate_compiler_guides.py` und `scripts/generate_current_documentation.py`.
- Funktionen, die unbenutzt aussehen, aber bleiben: Framework-Verträge oder -Tests nennen `msconnector_non_crypto_hash_*`, `msconnector_rule_collection_from_config`, die `config_init`-Funktionen der Mapper für Envoy und Traefik und `load_project_version_pins`.
- Früheres Repository: Regeln und Anleitungen nennen `main` und dieses Repository. `.gitleaksignore` entfällt, weil alle Einträge Commits nennen, die es hier nicht gibt. Historische Verweise in Origin-Dateien und älteren Records bleiben.
- Gemeinsamer Code: `common/runtime/response_companion_service.h` enthält den Response-Companion der HTTP-Autorisierungsdienste. Die Adapter für Envoy und Traefik behalten Namen, Standard-Socketpfad, Profil und Bereitschaftsflag. Es ist ein Header, weil die Framework-Tests die Adapter mit festen Quelllisten kompilieren.
- Gemeinsamer Code: `common/runtime/runtime_helpers.h` enthält eine monotone Uhr und eine begrenzte Textlänge für vier Dateien. Kopien, die Framework-Tests namentlich herauslösen, bleiben, ebenso `response_companion_client.c`, das das HAProxy-Overlay in den HAProxy-Baum kopiert.
- `response_companion_transport.c` sperrt und entsperrt sein Backend in einem Funktionspaar statt in sieben Kopien.
- `connectors/traefik/build/build-c-service.sh` enthält die Schritte beider Traefik-C-Dienst-Builds. Die Build-Quittung bindet diese Datei im neuen Feld `shared_driver`.
- CI: `lint.yml` führt zwei vorhandene Testdateien aus, die bisher kein Workflow ausführte.

## Geänderte Dateien

`common/include/msconnector/`, `common/src/` und `common/runtime/`; Adapter unter `connectors/`; die Traefik-Buildskripte, der Quittungshelfer, dessen Test und `SOURCE_MAP.json`; `ci/lib/`, `ci/tools/` und `scripts/`; `.github/workflows/lint.yml`; `.codex/` und `AGENTS.md`; `SECURITY.md`, `docs/build/README.md`, `docs/change-traceability.md`, ADR-006 und die Indizes unter `reports/` mit ihren deutschen Fassungen; `.gitleaksignore`; dieses Recordpaar.

## Ausgeführte Befehle

- `connectors/traefik/build/build-connector.sh`, `build-engine-service.sh` und `connectors/envoy/build/build_connector.sh` gegen libModSecurity v3.0.19: bestanden.
- `common/tests/run-unit-tests.sh` mit `MODE=plain` und `MODE=asan`: bestanden.
- `make -C connectors/haproxy build-starter build-spoa-runtime build-modsecurity-binding`: bestanden.
- Syntaxprüfung aller Apache-Modulquellen gegen die paketierten Apache-Header: bestanden.
- `go vet ./...` und `go test ./...` für den Envoy-Dienst und die Traefik-Middleware: bestanden.
- `connectors/traefik/tests/test_build_provenance.py` (25 Tests) und `ci/tools/test-frozen-sonar-updater.py` (4 Tests): bestanden.
- `scripts/generate_compiler_guides.py`: keine Änderung an den erzeugten Seiten.
- Gitleaks 8.30.1 über alle Commits mit und ohne `.gitleaksignore`: beide Male 72 Funde.
- Alle 126 `check-*`-Ziele des Frameworks mit dieser Änderung und auf `main` f098ce7e: gleiche Exit-Codes, nachdem die zurückgeholten Hash-Helfer `check-common-security-contract` repariert haben.
- `run-active-tests.py` für die Gruppen inventory, supply-chain, common und protocol: bestanden.
- Prüfungen für SPDX-Header, Readiness-Nachweis, Konfigurationsreferenz und V3.2-Struktur: bestanden.

## Security-Auswirkung

Keine Änderung an Autorisierungsentscheidungen, Grenzwerten oder Standardwerten. Beide Traefik-Builds zeichnen weiterhin jeden Compilerbefehl auf; die Quittung bindet zusätzlich die gemeinsame Build-Datei, sodass eine Änderung daran die Quittung ungültig macht. Das Entfernen von `.gitleaksignore` verbirgt und unterdrückt nichts.

## Runtime-Evidence

Beide Autorisierungsdienste wurden mit dem geänderten Code lokal gestartet. Jeder beantwortete eine erlaubte Anfrage mit 200 und einem Response-Handle, eine blockierte mit 403, legte seinen privaten Companion-Socket an und entfernte ihn beim Beenden. Das ist ein lokaler Smoke-Test ohne Proxy und keine kanonische Runtime-Evidence.

## Bekannte Einschränkungen

- Der geschützte NGINX-Root-Broker akzeptiert weiterhin nur das frühere Repository. Die unveränderliche Broker-Revision prüft diesen Namen selbst, deshalb reichen neue Aufrufer nicht; nötig ist ein neu veröffentlichter Broker.
- `scripts/generate_connector_guides.py` bleibt, bis das Framework es nicht mehr testet.
- Der geprüfte NGINX-Übergangscode bleibt, weil der Versionsupdater und ein Framework-Test ihn importieren.

## Verbleibende Risiken

Quittungen früherer Traefik-Builds fehlt `shared_driver`; sie werden abgelehnt. Ein neuer Build schreibt eine gültige Quittung. Externer Code, der eine entfernte `common`-Funktion benutzte, ließe sich nicht mehr linken; bekannt ist keiner.

## Nicht ausgeführte Prüfungen mit Begründung

- Builds des NGINX-Moduls und des lighttpd-Hosts sowie Läufe hinter einem echten Proxy: nicht lokal ausgeführt; die Workflows decken sie ab.
- Der Vererbungsprüfer meldet veraltete Digests im gepinnten Framework, bis dessen eigene Aktualisierung gemergt ist.

## Finaler Diff- und Review-Status

Framework-Gitlink und Workflow-Pins sind unverändert. Die Integration benötigt eine eigene Freigabe.
