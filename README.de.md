# ModSecurity Connectors

**Sprache:** [English](README.md) | Deutsch

Dieses eigenständige Repository führt die Arbeit an mehreren Connectoren aus
[ModSecurity-conector](https://github.com/Easton97-Jens/ModSecurity-conector) fort.
Der aktuelle Branch `main` ist ein Entwicklungsstand: Integrationsprüfungen,
generierte Inventare und die CI-Umstellung sind noch in Arbeit. Dieser Stand
stellt keine Produktionsabnahme dar. Das zugehörige Test-Framework liegt in
[ModSecurity Connector Tests](https://github.com/Easton97-Jens/ModSecurity-Connector-Tests)
und wird durch den Submodul-Commit festgelegt.

libModSecurity mit Apache, NGINX, HAProxy, Envoy, Traefik oder lighttpd verbinden:
Dieses Repository stellt die Hostintegrationen, gemeinsame Runtime,
Konfigurationsbeispiele, Build-Steuerung und Werkzeuge zur Verhaltensprüfung
bereit. Die ModSecurity Engine wertet Regeln aus; der jeweilige Connector
liefert die Hostdaten und übersetzt eine Engine-Entscheidung in eine vom Host
unterstützte Aktion.

**Neu im Projekt?** Mit [Einstieg](docs/getting-started.de.md) beginnen und danach
unter [Beispiele](examples/README.de.md) einen Host wählen. **Bestehende Einrichtung
aktualisieren?** Vor der Wiederverwendung alter Konfigurationen
[Migration und aktuelles Verhalten](docs/migration.de.md) lesen: Connector-eigene
Request-/Response-Body-Größenoptionen wurden entfernt, und die
Standard-Testauswahl wurde geändert.

## Inhalt

- [Zusammenspiel der Komponenten](#architecture)
- [Host und Profil wählen](#choose-profile)
- [Voraussetzungen und Schnellstart](#quick-start)
- [Ein Profil konfigurieren und starten](#configure-profile)
- [Build- und Testbefehle](#commands)
- [Body-Inspection und Phase 4](#body-inspection)
- [Fehler eingrenzen](#troubleshooting)
- [Repository-Übersicht](#repository-map)
- [Dokumentation](#dokumentation)

## Zusammenspiel der Komponenten <a id="architecture"></a>

Der Host nimmt HTTP-Traffic an und liefert Request- und Response-Daten an seinen
Connector. Dieser überträgt die Daten in libModSecurity-Transaktionen und setzt
die Engine-Entscheidung mit den verfügbaren Host-APIs um. Der gemeinsame Code
unter `common/` stellt wiederverwendbare Runtime-Verträge bereit; jede Integration
behält ihren eigenen Host-Lebenszyklus, ihre Pufferung, Fehlerbehandlung und
Konfiguration.

```mermaid
flowchart LR
    Client <--> Host["HTTP host / proxy"]
    Host <--> Upstream["Upstream application"]
    Host <--> Adapter["Module, filter, plugin or local service"]
    Adapter <--> Engine["libModSecurity + rules"]
    Tests["ModSecurity Connector Tests"] -. "test traffic and assertions" .-> Host
```

Das Diagramm beschreibt Zuständigkeiten. Native Module und Filter laufen im
jeweiligen Host; andere Profile verwenden einen lokalen Dienst, Unix-Socket oder
gRPC. Zuerst die Deployment-Topologie auswählen und anschließend Dienstbenutzer,
Socket-Zugriff, Listener und Prozessüberwachung konfigurieren. Ein
Response-Observer oder Companion gehört ausdrücklich zu den Profilen, die ihn
benötigen.

| Repository oder Komponente | Zuständigkeit |
| --- | --- |
| [ModSecurity Connectors](https://github.com/Easton97-Jens/ModSecurity-Connectors) | Produktive Module, Filter, Plugins, Dienste, gemeinsame Runtime, Build-Einstiegspunkte und Deployment-Beispiele |
| [ModSecurity Connector Tests](https://github.com/Easton97-Jens/ModSecurity-Connector-Tests) | Wiederverwendbare Fälle, Testadapter und Harnesses, Test-Provisionierung, Auswahl, Normalisierung und Validierung |
| libModSecurity | Regelparser, Transaktionsauswertung, Body-Inspection-Policy und Engine-Entscheidungen |
| Hostanwendung | HTTP-Transport, Hostlimits, Request-/Response-Lebenszyklus und Ausführung unterstützter Hostaktionen |

Das Framework ist ein eigenständig versioniertes Git-Submodul. Sein Checkout-Pfad
bleibt `modules/ModSecurity-test-Framework`, obwohl das Remote-Repository jetzt
`ModSecurity-Connector-Tests` heißt. Bestehende Go-Modulpfade, Python-Paketnamen,
Profil-IDs und Herkunfts-/Lizenznachweise behalten ihre bisherigen Namen.
Für einen reproduzierbaren Checkout die durch den Parent-Gitlink gewählte
Revision verwenden.

Aufgezeichnete Runtime-, Last-, Benchmark- und Stabilitätsmessungen gehören in
externe Laufartefakte. Versionierte Dokumentation beschreibt Schnittstellen,
Konfigurationsgrenzen und reproduzierbare Abläufe. Runtime-Nachweise werden
ausdrücklich aus einem externen Laufverzeichnis ausgewählt.

## Host und Profil wählen <a id="choose-profile"></a>

Es gibt sechs Hostfamilien und zehn logische Connector-Profile. Ein Profil
bezeichnet eine bestimmte Integrationstopologie und garantiert nicht, dass
jedes Protokoll oder jeder späte Eingriff unterstützt wird.

| Hostfamilie | Logische Profile | Einstieg |
| --- | --- | --- |
| Apache | `apache` | [Guide](docs/connectors/apache.de.md) / [Beispiele](examples/apache/README.de.md) |
| NGINX | `nginx` | [Guide](docs/connectors/nginx.de.md) / [Beispiele](examples/nginx/README.de.md) |
| HAProxy | `haproxy-htx`, `haproxy-spoe-spop` | [Guide](docs/connectors/haproxy.de.md) / [Beispiele](examples/haproxy/README.de.md) |
| Envoy | `envoy-ext-proc`, `envoy-ext-authz` | [Guide](docs/connectors/envoy.de.md) / [Beispiele](examples/envoy/README.de.md) |
| Traefik | `traefik-native-uds`, `traefik-forwardauth` | [Guide](docs/connectors/traefik.de.md) / [Beispiele](examples/traefik/README.de.md) |
| lighttpd | `lighttpd-patched`, `lighttpd-stock` | [Guide](docs/connectors/lighttpd.de.md) / [Beispiele](examples/lighttpd/README.de.md) |

Direkte/native Integrationen und Autorisierungswege sind nicht austauschbar.
SPOE/SPOP, ext_authz und forwardAuth benötigen für Response-Phasen den
dokumentierten Response-Companion oder Observer. Dieser hebt die Grenzen für
Request-Stichproben oder gepufferte Requests des Autorisierungswegs nicht auf.
Patched-Native-lighttpd und sein Stock-Sidecar sind getrennte Lösungen und
keine Fallback-Modi.

Der [Connector-Index](docs/connectors/README.de.md) unterscheidet logische
Profil-IDs, Profilnamen der Root-Lifecycle-Targets und aufgezeichnete
Integrationsmodi. Die [Body-Inspection-Matrix](docs/body-inspection-review-matrix.de.md)
beschreibt die tatsächlichen Grenzen aller zehn Profile.

## Schnellstart <a id="quick-start"></a>

Für einen einzelnen Connector an der eigenen Proxyinstallation die
[manuelle Compiler- und Integrationsanleitung](docs/build/manual-components.de.md)
verwenden. Sie behandelt alle sechs Proxyfamilien ohne internen Builder oder Test-Framework.

Git, Make und die im [Build-Guide](docs/build/README.de.md) beschriebenen
Voraussetzungen verwenden. Toolchain- und Framework-Revisionen folgen dem
eingecheckten [Vertrag für Versions-Pins](docs/reference/version-pins.de.md),
nicht der zufällig neuesten Version auf dem Rechner.

### Voraussetzungen

Die folgenden Befehle verwenden eine Linux-/POSIX-Shell. Native Builds benötigen
die für den gewählten Connector dokumentierten Compiler, Header, Bibliotheken
und Hostquellen. Go-Komponenten brauchen zusätzlich die gepinnte Go-Toolchain;
native Engine-Bindings benötigen beim Build und zur Laufzeit ein passendes
libModSecurity-SDK und die zugehörige Bibliothek. Dienstprofile benötigen das
dokumentierte Hostprogramm und die lokale Diensttopologie.

| Arbeit | Benötigte Eingaben |
| --- | --- |
| Repository- und Dokumentationsprüfungen | Git, Make, ausgewählter Python-Interpreter und passende Dependency-Umgebung des Frameworks |
| C-/C++-Modul- oder Filter-Builds | Ausgewählter Compiler, Host-Entwicklungsheader/-quellen sowie libModSecurity-Header/-Bibliotheken |
| Go-Plugins oder -Dienste | Ausgewählte Go-Toolchain und Modulabhängigkeiten; native Bindings zusätzlich mit SDK-/Linker-Umgebung |
| Runtime-Tests | Vorbereitete Host- und Connector-Binaries, Regeln, beschreibbare externe Verzeichnisse und Netzwerk-/Socket-Voraussetzungen des Profils |

Parent- und Framework-Python-Umgebungen getrennt halten, sofern kein geprüfter
Kompatibilitätsvertrag ihre gemeinsame Nutzung ausdrücklich erlaubt.
Delegierte Parent-Targets können ihre verwaltete Umgebung über `make python-env`
vorbereiten. Die vollständige [Variablenreferenz](docs/reference/variables.de.md)
erläutert Overrides für vorbereitete Interpreter und die automatische
Toolvorbereitung.

### Klonen und private Ausgabeverzeichnisse vorbereiten

Für generierte Ausgaben ein neues Laufverzeichnis außerhalb des Checkouts
verwenden. Das Beispiel setzt ausdrückliche Pfade, damit Builds, temporäre
Dateien, Logs und Nachweise zusammenbleiben.

```sh
git clone --recurse-submodules https://github.com/Easton97-Jens/ModSecurity-Connectors.git
cd ModSecurity-Connectors

umask 077
export RUNNER_TEMP="$(mktemp -d /var/tmp/modsecurity-connectors.XXXXXX)"
export PYTHON_ENV_ROOT="$RUNNER_TEMP/python"
export BUILD_ROOT="$RUNNER_TEMP/build"
export TMP_ROOT="$RUNNER_TEMP/tmp"
export LOG_ROOT="$RUNNER_TEMP/logs"
export EVIDENCE_ROOT="$RUNNER_TEMP/evidence"
export RUNTIME_REPORT_OUTPUT_ROOT="$RUNNER_TEMP/reports"
mkdir -p "$BUILD_ROOT" "$TMP_ROOT" "$LOG_ROOT" "$EVIDENCE_ROOT" "$RUNTIME_REPORT_OUTPUT_ROOT"

make check-framework
make check-active-inventory
make quick-check
```

Bei einem vorhandenen Clone ohne Submodule zuerst
`git submodule update --init --recursive` ausführen. `FRAMEWORK_ROOT` zeigt
normalerweise auf `modules/ModSecurity-test-Framework`; nur mit einem
vertrauenswürdigen passenden Checkout überschreiben.

`EVIDENCE_ROOT` enthält rohe Nachweise. `RUNTIME_REPORT_OUTPUT_ROOT` wählt die
generierten Runtime-Berichte für Reportaktualisierung und strenge Validierung.
Dieses Verzeichnis ausdrücklich mit Modus `0700` anlegen; Reportbefehle
verlangen eine Ablage außerhalb beider Quellcheckouts.

`make check-active-inventory` prüft das gesamte ausgewählte Testinventar,
ohne Tests zu starten. `make quick-check` führt statische Prüfungen und
zugelassene funktionale Teilmengen aus. Keiner der Befehle qualifiziert jeden
Host und jedes Profil für den Betrieb. `make test` führt die aktive Auswahl
aus und benötigt deren tatsächliche Compiler-, SDK- und Hostvoraussetzungen.
Fehlende Voraussetzungen dürfen nicht als Erfolg dargestellt werden.

`make check-framework` prüft das Vorhandensein des Frameworks. Bei einem
Revisionskonflikt zusätzlich `git submodule status --recursive` ansehen;
das Vorhandensein allein belegt nicht den Checkout der erwarteten Revision.
Die CI-Umstellung und die Migration generierter Eingaben des neuen Repositories
sind noch in Arbeit. Die Befehle sind deshalb Validierungseinstiegspunkte und
keine Zusage, dass dieser Entwicklungsstand jeden Vertrag erfüllt.

## Ein Profil konfigurieren und starten <a id="configure-profile"></a>

1. Logisches Profil auswählen und dessen Guide sowie Beispiel-README lesen.
   Bei HAProxy und lighttpd den gepatchten/nativen Host von der getrennten Stock-
   oder Agent-Topologie unterscheiden. Bei Envoy und Traefik den direkten
   Verarbeitungsweg vom Autorisierungsweg mit seiner benötigten
   Response-Komponente unterscheiden.
2. Die genauen Host-, Connector- und Engine-Versionen des Profils bauen oder
   vorbereiten. Für NGINX sind `make build-nginx` und `make check-config-nginx`
   die dokumentierten Einstiegspunkte; andere Profile haben ihren eigenen
   Build-Guide.
3. Das gewählte Beispiel in ein deploymentbezogenes Konfigurationsverzeichnis
   kopieren. Vor dem Dienststart Modul-/Binary-Pfade, Upstream-Endpunkte,
   Listener, Regelpfade, Dienstbenutzer, private Sockets und Logziele anpassen.
4. Regel-Engine-Verhalten in der Regeldatei und Hostverhalten in der
   Hostkonfiguration festlegen. Den unterstützten Phase-4-Modus des Profils
   ausdrücklich setzen. `all` bezeichnet ein Beispiellayout und keinen
   Laufzeitmodus.
5. Den Host-Konfigurationstest mit den tatsächlichen Modul- und Dienstpfaden
   ausführen. Bei Dienstprofilen die dokumentierte Startreihenfolge und den
   Dienst-/Socket-Zugriff prüfen, bevor Anfragen gesendet werden.
6. Eine erlaubte Anfrage und eine deterministisch blockierende Regel durch den
   Host prüfen, den passenden Transaktionsnachweis ansehen und anschließend die
   dokumentierten Tests des gewählten Profils ausführen. Die Ergebnisse an
   diesen Build und diese Revision binden.

| Konfigurationsebene | Typischer Inhalt | Einstieg |
| --- | --- | --- |
| Hostkonfiguration | Modul-/Plugin-Aktivierung, Routing, Listener, Upstreams, native Hostlimits | [Beispielpakete](examples/README.de.md) und gewählter Connector-Guide |
| Connector oder lokaler Dienst | Engine-Anbindung, privater Socket/Dienstadresse, Logging, unterstützte späte Aktion | Passendes Profilbeispiel und Referenz |
| Engine-Regeln | `SecRuleEngine`, Body-Zugriff, Inspection-Limits, Audit-Einstellungen, Regeln und optionale CRS-Includes | [Konfigurationsreferenz](docs/configuration.de.md) und gewähltes Regelbeispiel |

Regeldateien und Hostkonfigurationen verwenden getrennte Parser. In einer
Engine-Regeldatei optionale Regel-/CRS-Includes erst aktivieren, wenn die Ziele
vorhanden sind; die dokumentierten `Include`-Zeilen des Beispiels an das
Deployment anpassen. Eine Hostkonfigurationsdirektive gehört nicht in eine
ModSecurity-Regeldatei.

## Befehle nach Aufgabe <a id="commands"></a>

Befehle im Repository-Hauptverzeichnis ausführen. Das Root-`Makefile` ist die
Befehlsreferenz; die verlinkten Guides beschreiben Voraussetzungen und Ausgaben.

| Aufgabe | Befehl oder Guide | Aussage des Ergebnisses |
| --- | --- | --- |
| Checkout prüfen | `make quick-check` | Statische Verträge und ausgewählte funktionale Teilmengen |
| Testauswahl ohne Ausführung prüfen | `make check-active-inventory` | Zulässigkeit des vollständigen aktiven Inventars |
| Standard-Testauswahl ausführen | `make test` | Ergebnisse der tatsächlich ausgewählten und ausgeführten Fälle |
| Eine Integration bauen | `make build-nginx` | Build-Erfolg dieser Route, kein Traffic-Verhalten |
| Hostkonfiguration validieren | `make check-config-apache` | Laden der Konfiguration, kein P1–P4-Laufzeitnachweis |
| Dokumentationspaare und Links prüfen | `make check-bilingual-docs` / `make check-doc-links` | Konsistenz der Dokumentation |
| Einen aufgezeichneten Lauf einordnen | [Tests und Nachweise](docs/testing-and-evidence.de.md) | Exaktes Profil, Regeln, Run-ID, Artefakte und Einschränkungen |

Normale lokale und CI-Tests verwenden eine gemeinsame maßgebliche Auswahl:
[config/testing/active-cases.json](https://github.com/Easton97-Jens/ModSecurity-Connector-Tests/blob/main/connector_suite/config/testing/active-cases.json). Die
Kerngrenze von 100 Fällen und die getrennt autorisierte geschützte
Offline-Python-Ausnahme werden getrennt gezählt; die Ausnahme ergänzt keine
Connector-E2E-Fälle. Für Fallzahlen das Inventar und dessen Prüfausgabe
verwenden, statt aus einem Befehlsnamen vollständige Abdeckung abzuleiten.

Full-Lifecycle-Kampagnen sind Spezialarbeit und nicht der automatische nächste
Schritt. Sie benötigen einen gesonderten aktuellen Auftrag und
`ON_DEMAND_TESTS=1`. Das Flag ist keine allgemeine Umgehung und eröffnet keine
abgeschlossene I12-Arbeit erneut. Geschützte NGINX-Hostprüfungen behalten ihren
separat kontrollierten Ausführungsweg für den exakten Commit.

### Ergebnisse auf der tatsächlich geprüften Ebene lesen

| Prüfebene | Zu betrachtende Aussage |
| --- | --- |
| Statische Prüfung/Dokumentation | Verträge, Links, Dokumentationspaare und Source-/Konfigurationsstruktur |
| Inventarzulassung | Genau ausgewählte IDs, Eingabebindungen, Profile und Voraussetzungen |
| Native oder sprachbezogene Unit-Tests | Tatsächlich geprüfte Bibliothek/Paket und dessen Testergebnisse |
| Hostkonfiguration | Laden der tatsächlichen Konfiguration und des Moduls durch den gewählten Host |
| Hostlaufzeit | Tatsächlicher Traffic, Phasenfolge, Entscheidungen, Bereinigung und externe laufgebundene Artefakte |
| Abnahme | Vollständige geforderte Nachweise für genaues Profil, Revision, Regeln und Build |

Gemessene Ergebnisse, rohe Logs und Traffic im externen Laufverzeichnis halten.
Dieses Verzeichnis bei der Laufvalidierung ausdrücklich auswählen. `BLOCKED`,
`NOT_EXECUTABLE` und `NOT EXECUTED` beschreiben fehlenden oder nicht ausgeführten
Umfang; sie belegen keine Abnahme. Versionierte Berichte dürfen keine Runtime-,
Last-, Benchmark- oder Stabilitätsmessungen einbetten.

## Body-Inspection und Phase 4 <a id="body-inspection"></a>

| Phase | An die Engine gelieferte Daten |
| --- | --- |
| P1 | Request-Header |
| P2 | Request-Body |
| P3 | Response-Header |
| P4 | Response-Body |

**Body-Inspection-Limits gehören zu libModSecurity.** Request-Policy mit
`SecRequestBodyLimit`, `SecRequestBodyNoFilesLimit` und
`SecRequestBodyLimitAction` konfigurieren; Response-Policy mit
`SecResponseBodyLimit` und `SecResponseBodyLimitAction`. Body-Zugriff und
Response-MIME-Auswahl bleiben ebenfalls Engine-Einstellungen. Ohne explizite
Engine-Direktiven gilt die native Engine-Semantik; der Connector darf keine
Ersatzstandards einfügen oder Eingaben auf einen selbst gewählten
Inspection-Präfix kürzen.

| Phase-4-Modus | Bedeutung | Bedeutet nicht |
| --- | --- | --- |
| `off` | Native Interventions-/Fehlerbehandlung ohne zusätzliche Safe-/Strict-Late-Action-Policy | Engine oder Response-Inspection sind deaktiviert |
| `safe` | Unterstützte vorsichtige Behandlung einer Entscheidung nach Beginn der Response-Ausgabe | Native Reject-Ergebnisse oder echte Verarbeitungsfehler dürfen ignoriert werden |
| `strict` | Unterstützte strikte späte Hostaktion des ausgewählten Profils | Jedes Profil kann eine bereits begonnene Response abbrechen |

`all` ist ein Beispiellayout und kein vierter Phase-4-Modus. Eine
Strict-Konfiguration kann bereits beim Start abgewiesen werden, wenn dem
Profil die benötigte Hostaktion fehlt. Modi wählen niemals ein
Body-Größenlimit oder eine Engine-Limitaktion.

Alte Einstellungen wie `request_body_limit`, `response_body_limit`,
`body_limit_action` und `modsecurity_phase4_body_limit` wurden entfernt und
werden nicht stillschweigend als Kompatibilitätsoptionen akzeptiert. Den
[Migrationsguide](docs/migration.de.md) und den maßgeblichen
[Body-Limit-Vertrag](docs/phase4-mode-budget.de.md) beachten.
Arbeitsbuffer, einzelne Frames/Nachrichten, Metadaten, Timeouts, Dateiprüfungen
und die dokumentierten Host-Autorisierungslimits bleiben getrennte
Sicherheitsgrenzen.

## Fehler eingrenzen <a id="troubleshooting"></a>

| Symptom | Nächste Prüfung |
| --- | --- |
| Framework-Checkout fehlt | `git submodule update --init --recursive` ausführen und `FRAMEWORK_ROOT` prüfen |
| Framework-Revision oder Inventarbindung weicht ab | Checkout-Revision mit dem Parent-Gitlink vergleichen und den fehlschlagenden Vertrag ansehen; generierte Daten über ihre Quelle/ihren Generator erneuern |
| Compiler findet Header oder Engine-Bibliothek nicht | Dem Build-Guide des gewählten Hosts folgen und die passenden SDK-Include-, Bibliotheks- und Runtime-Loader-Pfade prüfen |
| Alter Konfigurationsschlüssel wird abgewiesen | Mit [Migration](docs/migration.de.md) und aktueller Konfigurationsreferenz übersetzen |
| Strict wird beim Start abgewiesen | Prüfen, ob das gewählte Profil die benötigte späte Hostaktion bereitstellt |
| Dienstprofil kann keine Verbindung aufbauen | Prozessstart, konfigurierten Endpunkt/Socket, Besitz/Zugriff und dokumentierten Companion des Profils prüfen |
| Prüfung wird durch fehlendes Tool oder fehlenden Host blockiert | Dokumentierte Voraussetzung vorbereiten und dieselbe Prüfung mit gleichem ausdrücklichem Kontext erneut ausführen |
| Externer Bericht passt nicht zum aktuellen Checkout | Revisions-/Laufbindung ansehen und die erforderlichen aktuellen Eingaben generieren oder erfassen |

Für Deployment-Betrieb, Reloads, Logs und Nachweisbehandlung mit
[Betrieb und Sicherheit](docs/operations-and-security.de.md) fortfahren. Bei
neuem Code produktive Änderungen hier und wiederverwendbare Teständerungen im
Framework halten, EN/DE-Dokumentation gemeinsam pflegen und Herkunftshinweise
Dritter erhalten.

## Repository-Übersicht <a id="repository-map"></a>

| Pfad | Inhalt |
| --- | --- |
| `common/` | Connector-neutrale Runtime-Verträge und gemeinsame Unterstützung |
| `connectors/` | Hostspezifischer Source, Integration, Metadaten und Harnesses |
| `docs/` | Nutzeranleitungen, Architektur, Verträge, Betrieb und Referenzen |
| `examples/` | Anzupassende und zu validierende Host-/Profilkonfigurationen |
| `ci/` und `common/tests/` | Parent-Steuerung, kleine native Einstiegspunkte und produktnahe Prüfungen; wiederverwendbare Testinfrastruktur gehört dem Framework |
| `reports/` | Laufbezogene Berichte, aktuelle Zusammenfassungen und historische Aufzeichnungen |
| `licenses/` | Externe Herkunft, Source-Basen und aufbewahrte Upstream-Hinweise |
| `modules/ModSecurity-test-Framework/` | Unabhängiges Framework-Submodule mit wiederverwendbaren Fällen, Schemas, Runnern und Normalizern |

Generierte Builds, Cache, Runtime, Logs und Nachweise außerhalb des Checkouts
halten. Dokumentierte Pfade wie `BUILD_ROOT` und `EVIDENCE_ROOT` sowie nicht
geheime, dateisystemsichere Run-IDs verwenden. Credentials oder sensible
Traffic-Bodies gehören niemals in versionierte Beispiele oder Review-Artefakte.

## Ergebnisse, Sicherheit und Herkunft

Ein erfolgreicher Build, Konfigurationscheck, eine Capability-Deklaration, ein
Smoke-Test oder Scanner belegt nur seinen eigenen Umfang. Diese README
behauptet keine Produktionsreife, CRS-Vollständigkeit, vollständige HTTP/2-
oder HTTP/3-Abdeckung, vollständige Matrix oder Strict-Unterstützung aller
Profile. [Reports](reports/README.de.md) beschreiben aufgezeichnete Läufe;
[Betrieb und Sicherheit](docs/operations-and-security.de.md) behandelt
Deployment-Entscheidungen. Schwachstellen gemäß [SECURITY.de.md](SECURITY.de.md)
melden.

### Lizenz

Projekteigene Inhalte stehen unter der [Apache License, Version 2.0](LICENSE).
Für Inhalte Dritter gelten die jeweiligen Lizenzbedingungen. Die
[Drittquellenhinweise](licenses/README.de.md) dokumentieren die Upstream-Quellen,
lokale Anpassungen und die aufbewahrten Hinweise. Die Herkunft einzelner
Dateien ist in den passenden `ORIGIN.md`- und `SOURCE_MAP.json`-Dateien beschrieben.

## Dokumentation

Der [Dokumentationsindex](docs/README.de.md) verlinkt aktuelle Konfigurations-
und Body-Inspection-Verträge, Compiler-Guides, aktive Tests, Versions-Pins,
CI-/Sonar-Analyse, Evidence-Abschlüsse und Betriebshinweise. Englisch und
Deutsch werden gemeinsam gepflegt. Generierte Referenzen müssen über ihre
Quelle bzw. ihren Generator geändert werden, nicht isoliert von Hand.
