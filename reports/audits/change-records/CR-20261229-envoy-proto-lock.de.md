# Change Record: konsistenter Envoy-Proto-Pin

**Sprache:** [English](CR-20261229-envoy-proto-lock.md) | Deutsch

## Identität

| Feld | Wert |
| --- | --- |
| Change-ID | CR-20261229-envoy-proto-lock |
| Datum (UTC) | 2026-12-29 |
| Basis-Revision | `27692de69b09002c56ba40f64d2a6528f727fa0d` |

## Motivation und Problemstellung

Der ext_proc-Builder verlangt denselben deklarierten Go-Proto-Pin wie die
Modulanforderung. Die separate Versionsdatei nennt noch `v1.40.0`, während die
bestehenden Modul- und Prüfsummendateien
`v1.40.1-0.20261014170222-9c4befd3c419` auswählen.

## Akzeptanzkriterien

Exakte bestehende Modulversion deklarieren, ihre Prüfsummen und die
Abweichungsablehnung des Builders erhalten und mit den vorhandenen strengen
Compiler- sowie schreibgeschützten Modulflags bauen.

## Implementierungsentscheidung und Begründung

`ENVOY_GO_PROTO_VERSION` an die vollständige bestehende Version in `go.mod`
angleichen. Das Pseudo-Version-Suffix bleibt erhalten: Revision und Zeitstempel
sind Teil der Abhängigkeitsidentität. Keine Go-Abhängigkeit, Envoy-Hostversion
oder Image wird aktualisiert.

## Geänderte Dateien

`connectors/envoy/config/envoy-ext-proc-versions.env` und dieses englisch/deutsche
Change-Record-Paar. Common-, Prozessor-, Modul- und Prüfsummenquellen bleiben
erhalten.

## Ausgeführte Befehle

Die Qualifikation verwendet den unveränderten
`connectors/envoy/build/build_ext_proc.sh`, dessen ausdrücklich ausgewählte
Common-getaggte Modultests, `go mod verify`, Record- und Dokumentationsprüfungen
sowie `git diff --check`. Tatsächliche Läufe, Ergebnisse und Belege bleiben
gemäß der Maintainer-Vorgabe außerhalb des Repositories.

## Security-Auswirkung

Exakter Pinvergleich, Modulprüfsummenprüfung und strenge Buildflags bleiben
aktiv. Die Konsistenzänderung führt keine Abhängigkeit oder
Laufzeitsicherheitsaussage ein.

## Runtime-Evidence

Build- und Unitprüfungen belegen keine native Envoy-Host-, Protokoll- oder
Produktionsabnahme. Hier werden keine Messwerte oder Host-Laufartefakte abgelegt.

## Bekannte Einschränkungen

Der getrennte Abhängigkeitsvertragstest im Framework muss die vollständige
Proto-Version vergleichen; stabile semantische Versionstupel verlieren die
Identität der Pseudo-Version. Diese Framework-eigene Kompatibilitätsarbeit wird
separat geliefert.

## Verbleibende Risiken

Künftige Modulaktualisierungen müssen den separat deklarierten Proto-Pin
konsistent halten. Der Hostversionspin bleibt beim bestehenden Owner.

## Nicht ausgeführte Prüfungen mit Begründung

Historische I12-Kampagnen, MRTS-Aufgaben, Deployment und produktive
Connector-Abnahme gehören nicht zu dieser Quellpin-Konsistenzkorrektur.

## Finaler Diff- und Review-Status

Der Parent-Kandidat hat einen eigenen Branch, ändert keinen Framework-Gitlink
und integriert keinen anderen PR. Liefer- und Reviewstatus werden extern
verfolgt.
