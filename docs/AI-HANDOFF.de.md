# KI-Übergabe

**Sprache:** [English](AI-HANDOFF.md) | Deutsch

## Aktueller Auftrag und Umfang

Stand: 2026-12-27. Den vollständigen Connector-Entwicklungsauftrag umsetzen und die branchlokalen Befehlsproxy- und benannten Analysedienst-Anweisungen entfernen. Der Gesamtauftrag bleibt **IN ARBEIT**.

Parent-Branch: `ModSecurity-conectoren`, Basis `10aa688637ee15303e01e1c5cb53b003a8a153b2`. Framework-Branch: `master2`, Basis `2b9929b561e203a6cb82c7efed47536e565e8bf3`. Andere Arbeiten in beiden Checkouts erhalten. Push, Merge, Release oder produktive Bereitstellung sind nicht freigegeben.

## Implementiert und verifiziert

- Branchlokale Dienst-Policy samt Routing-, Katalog- und Vererbungseinträgen sowie den Befehlsumschreibungs-Hook entfernt. Unabhängige CI-Prüfungen gelten weiterhin.
- Strukturvalidator auf aktive Kontrollplan-Eingaben begrenzt. Drei Regressionsmethoden bestehen; die Archiv-/Produktdokument-Regression schlug vor der Korrektur fehl.
- LF-Policy-Bytes festgelegt und geprüfte Vererbungsdigests aktualisiert. Parent-Struktur, Parent-Vererbung und die separate Framework-Vererbungsprüfung bestehen.
- Sieben native Common-/Connector-Testprogramme bestehen jeweils optimiert und mit ASan/UBSan gegen libModSecurity 3.0.18: 14 erfolgreiche Ausführungen. Dies sind native Unit-Ergebnisse, keine Host-Abnahme.
- Common-Benchmark und TSan-Harness bestehen mit 1-16 Threads einschließlich Eventketten-Prüfung. Die optimierte 16-Thread-Runde maß 9187.5 Transaktionen/s; dies ist eine Common-Messung, kein HTTP-Durchsatz.

## Arbeitsstand und Nachweise

Der lokale Ausführungsplan liegt in `.codex/plans/20261227-connectors.md`. Das lokale TODO-Inventar liegt in `.codex/plans/20261227-todo-inventory.json`: 273 Checkbox-Einträge aus den Quellen, davon 103 offen. Historisch abgehakte Einträge wurden nicht erneut verifiziert. Siehe [Change Record](../reports/audits/change-records/CR-20261227-autonomous-connector-start.de.md).

Isolierte Serverarbeiten liegen unter `/var/tmp/codex/ModSecurity-conector/runs/master-master-20261227-01a2b82e`. Vertrauliche Logs und aufgabeneigene Quellstände erhalten. Framework-Änderungen und deren Nachweise sind separat dokumentiert. Parent-Gitlink und MRTS bleiben unverändert.

## Verbleibende Abnahme

Sechs-Host-Ausführung abschließen und jedes Ergebnis prüfen; anschließend den Backlog je Connector, P1-P4, Kompatibilität, Security-Review, Performance, Stabilität und praktische Dokumentationsprüfungen fortsetzen. Produktionsreife und finale CI-Abnahme des aktuellen Heads sind nicht nachgewiesen. Native Unit-, Inventar- oder statische PASS-Ergebnisse erfüllen diese Anforderungen nicht stellvertretend.

Die angeforderten verbindlichen Last-/Stabilitätskriterien stehen versioniert in der [Produktionsabnahme](production-acceptance.de.md): ohne CRS 1000 RPS / P95 50 ms / P99 100 ms / 128 gleichzeitig / 1 GiB; CRS PL1 300 RPS / P95 100 ms / P99 250 ms / 128 gleichzeitig / 2 GiB; 24-Stunden-Stabilität je logischem Profil bei 100 RPS und höchstens 64 gleichzeitig. Diese HTTP-/Hostziele sind nicht verifiziert.
