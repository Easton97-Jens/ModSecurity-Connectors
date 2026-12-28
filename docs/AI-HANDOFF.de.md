# KI-Übergabe

**Sprache:** [English](AI-HANDOFF.md) | Deutsch

## Aktueller Auftrag und Umfang

Den vollständigen Connector-Entwicklungsauftrag im eigenständigen
[Connector-Repository](https://github.com/Easton97-Jens/ModSecurity-Connectors)
und [Test-Framework](https://github.com/Easton97-Jens/ModSecurity-Connector-Tests)
fortsetzen. Der Gesamtauftrag bleibt **IN ARBEIT**. Andere Arbeiten, den
vorhandenen Framework-Gitlink und die separate MRTS-Grenze erhalten.

Dokumentationslieferung und Connector-Runtime-Änderungen verwenden getrennte
Aufgabenbranches. Vor der Fortsetzung eines dieser Arbeitsbereiche die
tatsächlich ausgewählten Quellrevisionen prüfen.
[Framework-Draft-PR #2](https://github.com/Easton97-Jens/ModSecurity-Connector-Tests/pull/2)
nicht mergen. Private Advisories und zugehörige unveröffentlichte Befunde oder
Korrekturen benötigen vor einer Veröffentlichung die begrenzte Maintainerfreigabe.

## Quellen und Dokumentation

Die [README](../README.de.md) erklärt Repository-Zuständigkeiten und Profilauswahl.
[Manuelle Connector-Builds](build/manual-components.de.md) beschreiben direkte
Compiler-, Linker- und Upstream-Buildbefehle ohne internen Builder. Vor dem Laden
Proxyversion, Header, Modul-ABI und libmodsecurity aufeinander abstimmen.
Englisch und Deutsch gemeinsam pflegen und generierte Guides über ihren Generator
ändern.

Die [Change-Record-Konvention](change-traceability.de.md) und den
[Record-Index](../reports/audits/change-records/README.de.md) verwenden.
Messwerte, Logs und Laufartefakte außerhalb der Repositories aufbewahren.

## Verbleibende Arbeit

Die native Sonar-Migration mit echten Compile-Eingaben und den passenden
Analysen des jeweiligen aktuellen Heads fortsetzen. Die Phase-4-Migration
abschließen: Safe protokolliert gültige Phase-4-Regelinterventionen nur;
Strict blockiert und schließt die betroffene HTTP/1.1-Verbindung beziehungsweise
bricht nur den betroffenen HTTP/2- oder HTTP/3-Stream ab. Echte Engine-Fehler und
Engine-eigene Limits behalten ihre Fehlerbehandlung. Dies sind Migrationsvorgaben,
keine Erklärung, dass alle Hosts sie bereits implementieren oder qualifizieren.

Die Arbeiten am Envoy-Response-Observer und an großen HAProxy-Requests fortsetzen.
Phase 2 muss vor der Upstream-Freigabe abgeschlossen sein; ein Host-Kanalpuffer
ist kein Engine-Limit für Request-Bodys. Backlog je Connector, Kompatibilität,
Security-Review, Stabilität und praktische Konfigurationsprüfungen im aktiven
Arbeitsplan weiterführen.

## Abnahme und Nachweisgrenze

[ADR-006](decisions/ADR-006-production-readiness-criteria.de.md) definiert die
Kriterien für Produktionsreife. [Tests und Nachweise](testing-and-evidence.de.md)
beschreibt die Validierungsebenen. Build, Konfigurationsladen, Inventar und
Scannerergebnisse belegen keine Host-Abnahme, Protokollabdeckung oder
Produktionsreife. Revisionsbezogene Validierung außerhalb des Quellbaums
aufbewahren und jeden ausgewählten Host samt Profil prüfen, bevor eine
Fähigkeit hochgestuft wird.
