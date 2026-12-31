# KI-Übergabe

**Sprache:** [English](AI-HANDOFF.md) | Deutsch

## Aktive Repositories

Das unabhängige Connector-Repository heißt `Easton97-Jens/ModSecurity-Connectors`,
das unabhängige Framework `Easton97-Jens/ModSecurity-Connector-Tests`.
Der Defaultbranch heißt in beiden Repositories `main`. Die ursprünglichen
Repositories bleiben Herkunftsquellen. Die [Projekteinführung](../README.de.md)
beschreibt Clone-Befehle, Zuständigkeiten und die Framework-Abhängigkeit.
[Manuelle Connector-Builds](build/manual-components.de.md) beschreiben direkte
Compiler- und Linkerbefehle ohne den internen Builder.

Parent, Framework und MRTS behalten getrennte Zuständigkeits- und Liefergrenzen.
MRTS bleibt schreibgeschützt. Die Rust-Migration gehört nicht zu diesem Auftrag.

## Aktueller Auftrag

Den Backlog für Entwicklung, Konfiguration, Tests und Dokumentation der
Connectoren fortsetzen. Der Gesamtauftrag bleibt in Arbeit; Produktionsreife
muss je ausgewähltem Connector, Host und Einsatzprofil nachgewiesen werden.

Repositorylokale Befehlsproxy-Vorgaben entfernen. Aktuelle globale Anweisungen sowie unabhängig geltende Git-, CI- und
Quality-Gate-Schutzmaßnahmen beibehalten. Die repositorylokale Analyseintegration
gehört in Workflow-YAML und die erlaubte `sonar-project.properties`; benötigte
Analysehelfer werden außerhalb der Quellcheckouts materialisiert.

## Quellen und Laufzeitdaten

Messwerte, Laufmanifeste, Logs, Benchmark-Ausgaben und Laufzeitberichte außerhalb
beider Repositories halten. Berichtserzeuger und -leser verwenden eine ausdrücklich
gewählte private `RUNTIME_REPORT_OUTPUT_ROOT`; rohe Nachweise bleiben in ihrer
getrennt gewählten externen Nachweiswurzel. Versionierte Kataloge,
Akzeptanzverträge und reine Quelldokumentation beschreiben Anforderungen und
Testdefinitionen. Sie bescheinigen kein Laufzeitergebnis.

Ausführungsstand und Prüfnachweise im privaten Aufgabenarbeitsbereich festhalten.
Sicherheitsbefunde und zugehörige Patches bis zur Rückmeldung und Freigabe der
Maintainer vertraulich halten. Details privater Meldungen gehören nicht in
öffentliche Übergabedokumente.

## Verbleibende Arbeit

Die geprüfte Workflow-/Helfermigration abschließen, Quellinventare mit der daraus
entstehenden physischen Quellstruktur abgleichen und die betroffenen
automatisierten Prüfungen abschließen. Passende offene Upstream-PRs ohne Rust
unter genauer Revisionszuordnung integrieren. Quellzuständigkeiten,
Fallkennungen und Akzeptanzassertionen erhalten.

Den Backlog je Connector sowie Lebenszyklus, Kompatibilität, Sicherheitsprüfung,
Performance, Stabilität und praktische Konfigurationsprüfungen fortsetzen.
Implementierung, Build, statische Prüfungen, native Tests und Host-Abnahme
getrennt bewerten. Der [Dokumentationsindex](README.de.md) und die aktuellen
Connector-TODO-Dateien enthalten die versionierten Anforderungen; die privaten
Aufgabenaufzeichnungen enthalten Ausführungsergebnisse.
