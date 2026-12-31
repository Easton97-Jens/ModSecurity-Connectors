# SonarQube-Cloud-CI-Analyse

**Sprache:** [English](sonarqube-analysis.md) | Deutsch

CI-Workflows und Projekteinstellungen definieren die Repositoryanalyse. Ihre
exakten committed Versionen sind gemeinsam mit Framework-Gitlink und
Workflow-Payload-Vertrag zu prüfen. Ein Projektkey, eine ältere Analyse oder ein
erfolgreicher Upload ersetzen weder diese Quellidentitäten noch die geforderten
Quality Gates auf dem aktuellen Head.

## Konfiguration und Eigentümerschaft

| Quelle | Zuständigkeit |
| --- | --- |
| [Parent-Sonar-Workflow](../.github/workflows/sonarqube.yml) | Vollständiger Parent-Scope in den getrennten C++17-, C++20- und C++23-Projekt-/Profilpaaren. |
| [Nativer Parent-Workflow](../.github/workflows/sonar-native-security.yml) | Unabhängige native Zielbuilds, Capture, exakter Zielscope und Scanner-Gates. |
| [Parent-Projekteinstellungen](../sonar-project.properties) | Breite Parent-Quell-/Testklassifikation, Root-Ausschlüsse und Coverage-Regel. |
| [Framework-Sonar-Workflow](../modules/ModSecurity-test-Framework/.github/workflows/sonarqube.yml) | Frameworkanalyse, geprüfte Support-Payloads und eingefrorener Diagnosevertrag. |
| [Framework-Projekteinstellungen](../modules/ModSecurity-test-Framework/sonar-project.properties) | Unabhängige Framework-Quell-/Testklassifikation und Ausschlüsse. |
| [Passive Wrapperquelle](../modules/ModSecurity-test-Framework/.github/workflows/sonar-trusted-runtime-v2.yml) | Reine Datenquelle der getrennt geprüften unveränderlichen Node-Runtime. |

Sonar-spezifische Helferquellen gehören zum literalen `FILES`-Payloadinventar des
Framework-Workflows. Der Workflow materialisiert ausgewählte, hashgeprüfte
Helfer in einen externen Support-Checkout auf exakt der gewählten
Framework-Revision. Der analysierte Quellcheckout bleibt unverändert.
`TEST_ROOT`, `FRAMEWORK_ROOT` und `PYTHONPATH` wählen nur bei Helferaufrufen den
Supportcode; `CONNECTOR_ROOT` und explizite Quellwurzelargumente bezeichnen
weiterhin die echten Analyseeingaben. Supportmappings erzeugen keine Aliasse in
der kanonischen Source-Map und autorisieren keine andere Quellrevision.

## Projekte und Gates

Projektkeys sind exakte Konfigurationsidentitäten. Die breiten Parent- und
Framework-Projekte sind von den nativen Zielprojekten getrennt.

| Profil | Projektkey | Gate-Rolle |
| --- | --- | --- |
| Parent C++17 | `Easton97-Jens_ModSecurity-Connectors` | Erforderliche breite Parent-Analyse. |
| Parent C++20 | `Easton97-Jens_ModSecurity-Connectors_cpp20_advisory` | Getrennte Advisory-Analyse mit vollständigem Parent-Scope. |
| Parent C++23 | `Easton97-Jens_ModSecurity-Connectors_cpp23_advisory` | Getrennte Advisory-Analyse mit vollständigem Parent-Scope. |
| Framework | `Easton97-Jens_ModSecurity-Connector-Tests` | Unabhängige Frameworkanalyse und eigenes Gate. |

Die Parent-Matrix bindet jeden Standard an sein exaktes Projekt. Nur C++20 und
C++23 sind Advisory; die Matrix erhält unabhängige Ausführung und der Scanner
wartet weiterhin auf das Gate des gewählten Projekts. Advisory-Status erlaubt
weder die Umleitung eines Profils nach C++17 noch das Auslassen seiner Analyse
oder die Änderung seines Quellscopes.

Der native Workflow bindet diese zwölf Ziel-/Projektpaare exakt:

| Natives Ziel | Projektkey |
| --- | --- |
| `traefik-engine-service` | `Easton97-Jens_ModSecurity-Connectors_native_traefik_engine_service` |
| `haproxy-spoa-runtime` | `Easton97-Jens_ModSecurity-Connectors_native_haproxy_spoa_runtime` |
| `apache-native-module` | `Easton97-Jens_ModSecurity-Connectors_native_apache_native_module` |
| `haproxy-htx` | `Easton97-Jens_ModSecurity-Connectors_native_haproxy_htx` |
| `envoy-ext-proc` | `Easton97-Jens_ModSecurity-Connectors_native_envoy_ext_proc` |
| `envoy-composite` | `Easton97-Jens_ModSecurity-Connectors_native_envoy_composite` |
| `lighttpd-patched-module` | `Easton97-Jens_ModSecurity-Connectors_native_lighttpd_patched_module` |
| `nginx-dynamic-module` | `Easton97-Jens_ModSecurity-Connectors_native_nginx_dynamic_module` |
| `lighttpd-stock-sidecar` | `Easton97-Jens_ModSecurity-Connectors_native_lighttpd_stock_sidecar` |
| `envoy-ext-authz` | `Easton97-Jens_ModSecurity-Connectors_native_envoy_ext_authz` |
| `traefik-forwardauth` | `Easton97-Jens_ModSecurity-Connectors_native_traefik_forwardauth` |
| `common-targeted-evaluator` | `Easton97-Jens_ModSecurity-Connectors_native_common_targeted_evaluator` |

Native Ziele behalten strikte Scanner-/Gate-Fehler. Die Bindungsprüfung erfolgt
vor Tokenzugriff und lehnt unbekannte oder vertauschte Ziel-/Projektpaare ab.
Native Analyse ersetzt weder die breite Parent- noch die unabhängige
Frameworkanalyse.

## Quell- und Testscope

Die Parent-Einstellungen klassifizieren ausdrücklich `sonar.sources=.` und
`sonar.tests=.`, mit Python- und Go-Testmustern in `sonar.test.inclusions`.
Root `modules/**` und `reports/**` sind aus beiden Kategorien ausgeschlossen.
Verschachtelte Pfade wie `ci/evidence/reports` und `connectors/*/build` bleiben im
Scope. SCM-Ignore-Regeln dürfen keine erfassten Dateien still entfernen. Diese
Definitionen nicht durch einen pauschalen Ausschluss von `tests/**` ersetzen oder
die C/C++-Fixturequellen aus der Analyse klassifizieren.

Die Framework-Einstellungen definieren eigene Quell-/Testmuster. Git-Metadaten,
der unabhängige Baum `tools/MRTS/**` und Root `reports/**` sind dort
außenvor. Eine Parent-Fixture zur Erzeugung des Framework-Compilerkontexts bleibt
ein getrenntes Repository mit eigener Revision; ihre Anwesenheit verschmilzt
nicht die beiden Projektscopes.

Coverage liegt durch die expliziten Einstellungen
`sonar.coverage.exclusions=**` außerhalb dieser Analyse-Abnahmekriterien. Diese
Einstellung betrifft Coverage; sie autorisiert keine Quellausschlüsse und hebt
keine unabhängigen CI- oder Testanforderungen auf. Interpreter und Toolchains
werden durch den jeweiligen Workflow und seine Versionsquellen festgelegt.
Analyzer-Properties attestieren weder den installierten Interpreter noch
Analyzerausführung oder das aktuelle Cloud-Ergebnis.

## C/C++-Compilerkontext und Varianten

Das breite Parent-Profil verwendet seinen deklarierten CFamily-AutoConfig-Vertrag.
`reportingCppStandardOverride` folgt dem gewählten Standard; echte Includes
stammen aus dem quellengebundenen Native-Context-Payload. Ein Reportingstandard
rekonstruiert keine Host-Compilerflags, konfigurierten Header oder ein gelinktes
Programm. Beliebige Branch-/PR-Argumente, erfundene Compilerzeilen, geratene
globale Defines und Ersatzdateien für generierte Header sind nicht zulässig.

Native Zielanalyse verwendet erfolgreiche echte Compileraufrufe und den
validierten Übersetzungseinheiten-/Header-Abschluss dieses Ziels. SDK-Identität,
Compileridentität, Quellrevision, Konfiguration, Objekt-/Archiveingaben,
Linkgraph und übertragene Buildartefakte bleiben getrennte Provenienzprüfungen.
Ein importfähiges Manifest muss exaktes Ziel und Revision treffen, die
erwarteten Parent-Eingabepfade erhalten und darf nicht als Development-only
markiert sein. Externe Upstream- und Go-generierte Übersetzungseinheiten können
geprüften Buildkontext liefern; sie erweitern nicht den deklarierten
Parent-Quellscope und ersetzen keine Go-Analyse.

Unabhängige Host-, Protokoll-, ABI- und Compilevarianten bleiben erhalten.
Inkompatible Builds nicht zu einem scheinbaren Programm verbinden, keine
unvollständige Datenbank als vollständigen Kontext importieren und keine
Provenienz kopierter Quellen verwerfen. Die generierte `native.properties`
bindet das exakte Zielprojekt und seine Compilerdatenbank. `project.settings`
und `sonar.projectBaseDir` werden in diesem Vertrag nicht kombiniert; der
Scanner läuft an der geprüften Checkoutwurzel mit den validierten Einstellungen.

Native Einstellungen fordern Taint- und CTU-Analyse mit den quellseitig
definierten Grenzen, Caches und Ressourcenlimits an. Eine konfigurierte
Anforderung belegt weder deren Ausführung auf dem Server noch vollständige
zielübergreifende Abdeckung. Der Framework-Workflow erzeugt seinen eigenen
deklarierten nativen Compilerkontext; Parent-Buildkontext ersetzt keinen
Framework-Quellscope.

## Revisions- und Vertrauensgrenzen

Parent- und Frameworkanalyse verwenden die exakte Eventrevision. Same-Repository-
PR-Guards, lesende Jobberechtigungen und deaktivierte Credentialpersistenz beim
Checkout bleiben erforderlich. Forks, beliebige Refs und fremde
Repositoryidentitäten sind keine alternativen Routen für einen Scan mit Token.
Native PR-Einstellungen binden zusätzlich Headrevision, Head-/Base-Repository-
Identitäten und positive ganzzahlige PR-Nummer an das tatsächliche Event.

Der Parent authentifiziert den committed Framework-Gitlink vor der Auswahl von
Frameworkcode. Der Support-Checkout muss dieselbe Revision nennen und vor der
Materialisierung die vorhandenen Clean-Tree- und Pfadprüfungen erfüllen. Code
und Workflowdaten des eingefrorenen Providers stammen aus dieser committed
Identität, nicht aus einem Kandidatenverzeichnis oder dem Arbeitsverzeichnis
des Aufrufers.

Der private Wrapper wird aus einem getrennt geprüften unveränderlichen Commit
geladen. Workflowbytes, Metadaten und ausführbare Quelle haben jeweils einen
exakten Hash; die aktuelle Runtimerolle bleibt ein Singleton. Der historische
passive Vorgänger ist Datenhistorie, kein akzeptierter Runtimefallback.
Nodeauswahl, tokenloses Laden und später Scannerstep mit Token bleiben eine
vollständig geprüfte Sequenz. Änderungen an Upstream-Pin, Runtimeprofil oder
Payload erfordern die zugehörige Vertragsprüfung und konsistente Quellbindungen.

## Vertraulichkeit und Nachweise

`SONAR_TOKEN` gehört ausschließlich in den exakten letzten Scannerstep. Es ist
kein globaler, Job- oder Helfer-Umgebungswert. Begrenzte private Diagnosen,
private Capture-/Cacheverzeichnisse, explizite Quellrollen und bestehendes
Cleanupverhalten bleiben erhalten. Rohe Scannerausgabe, Zugangsdaten und
ungeprüfte Befunddetails dürfen nicht in öffentlichen Workflowmeldungen oder
Repositoryartefakten wiedergegeben werden.

Mögliche Sicherheitsbefunde, auch bei unklarer Relevanz, gehen zuerst über den
privaten Meldekanal an die Maintainer. Vor Veröffentlichung eines Befunds oder
zugehörigen Fixes in PR, Issue, Kommentar, Commit, Branch oder Artefakt auf
Rückmeldung und Freigabe der Maintainer warten.

Tatsächliche Lauf-, Host-, CI- und Benchmarkresultate gehören mit ihren
Quellidentitäten in externe Laufartefakte. Repositorydokumentation enthält
Konfiguration, Quelldefinitionen, normative Fixtures und Abnahmekriterien. Ein
sauberer Secrets-Check, Unit-Erfolg, Compilercapture, erfolgreicher Upload oder
eine ältere grüne Analyse belegen kein aktuell bestandenes Quality Gate.

## Änderungen prüfen

1. Exakten Workflow, Properties, Framework-Gitlink und gewählte
   Payloadidentitäten gemeinsam prüfen. Vollständigen vorgesehenen Quell- und
   Variantenscope erhalten.
2. Präparations-/Capture-Eignung, Ziel-/Projektpaare und explizite Quell-/
   Ausgabewurzeln vor Zulassung von Compilerdaten oder Scannerstart prüfen.
3. Step-lokales Token, unveränderliche Runtime-/Providersequenz und quellseitige
   Scannerargumente erhalten. Regeln, Gates, Tests, Coverage-Regel oder
   Quelldefinitionen nicht abschwächen, um einen Erfolg zu erhalten.
4. Terminalen Scanner-/Serverabschluss und Pflichtgates für den exakten
   aktuellen PR-Head oder Push prüfen. Ausstehende, veraltete, gescheiterte oder
   unzugängliche Ergebnisse erfüllen diese Anforderung nicht.
5. Externe Nachweise an diese Quellidentität binden. Serverseitige
   Architekturänderungen benötigen einen getrennten aktuellen Modelldiff und
   autorisierten Request; Properties und Workflow-YAML sind kein
   Architektur-PATCH-Body des Servers.

[Details der nativen Zielanalyse](sonarqube-native-security.de.md) beschreiben
den Quell- und Capture-Vertrag der einzelnen nativen Profile. Aktuelle Ergebnisse
müssen am geprüften Commit im jeweiligen CI-Lauf nachgelesen werden.
