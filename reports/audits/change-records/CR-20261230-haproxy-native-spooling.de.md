# Change Record: CR-20261230-haproxy-native-spooling

**Sprache:** [English](CR-20261230-haproxy-native-spooling.md) | Deutsch

## Identität

| Feld | Wert |
| --- | --- |
| Change-ID | CR-20261230-haproxy-native-spooling |
| Datum (UTC) | 2026-12-30 |
| Basis-Revision | `3b2eb9b0a24ea92bf45c9857ffd5220c398e0967` |

## Motivation und Problemstellung

Direkte HTX-Anfragen mussten bisher vor Phase 2 in den HAProxy-Kanal passen. Buffered verwendet jetzt begrenztes dateibasiertes Replay. Direct Strict muss den Antwortabschluss bis zur Phase-4-Entscheidung zurückhalten, statt einen nicht versuchten Abbruch zu melden.

## Akzeptanzkriterien

Anfrageheader und Body erst nach tatsächlichem EOS und Phase-2-Allow weitergeben. Erlaubte Anfragen einschließlich Trailer mit begrenztem Arbeitsspeicher vollständig wiedergeben. Safe erhält Antwortbytes bei gültigen Regeltreffern; Strict sperrt die betroffene HTTP/1.1-Verbindung beziehungsweise den HTTP/2-Stream und erhält unabhängige multiplexte Arbeit. Enginefehler und Engine-eigene Limits behalten ihre Behandlung.

## Implementierungsentscheidung und Begründung

Ein worker-eigenes privates O_TMPFILE-Verzeichnis und ein separates Speicherbudget pro Anfrage binden. Inspizierte HTX-Abschnitte in eine anonyme Datei ableiten und über native Puffer-Warte-/Aufweckbehandlung begrenzt wiedergeben. Für Strict einen begrenzten terminalen Antwortrest zurückhalten. Den geschlossenen nativen Quellpatch vor dem bestehenden Objekt-Overlay anwenden; exakte Quell-, Patch- und Ergebnishashes prüfen. Die vom Host ausgegebene exakte Anfrageversion HTTP/3.0 zulassen; unbekannte oder unvollständige Versionen ablehnen.

## Geänderte Dateien

`connectors/haproxy/htx-overlay/build-overlay.sh`, `connectors/haproxy/htx-overlay/haproxy_modsecurity_htx_filter.c`, `connectors/haproxy/htx-overlay/version-contract.json`, `connectors/haproxy/htx-overlay/version_contract.py`, `connectors/haproxy/htx-overlay/haproxy-native-source.patch`, `connectors/haproxy/src/haproxy_modsecurity_mapper.c`, `reports/connector-configuration-inventory.json`, `connectors/haproxy/README.md`, `connectors/haproxy/README.de.md`, `docs/connectors/haproxy.md`, `docs/connectors/haproxy.de.md`, `docs/connectors/request-body-hold-policy.md`, `docs/connectors/request-body-hold-policy.de.md`, `examples/haproxy/README.md`, `examples/haproxy/README.de.md`, `examples/haproxy/configuration-reference.md`, `examples/haproxy/configuration-reference.de.md`, `docs/build/manual-components.md`, `docs/build/manual-components.de.md`, `examples/haproxy/safe/haproxy-htx.cfg`, `examples/haproxy/strict/haproxy-htx.cfg`, `examples/haproxy/all/haproxy-htx.cfg`, `reports/audits/change-records/CR-20261230-haproxy-native-spooling.md`, `reports/audits/change-records/CR-20261230-haproxy-native-spooling.de.md`.

## Ausgeführte Befehle

Der reguläre Einstieg build-overlay.sh wurde mit dem ausgewählten nativen SDK und unveränderten Compilerwarnungen ausgeführt. Framework-eigenes native_source_patch_regression.py prüfte tatsächliche GNU-patch-Anwendung und negative Kontrollen. sh -n, unveränderter Standard-Secret-Scan und exakte native Ergebnishashprüfungen wurden ausgeführt. Die ausgewählten normalen Safe-/Strict-Klartext-/TLS-Transportprüfungen wurden an einem frischen Build mit den öffentlichen Common-Quellen ausgeführt. Vollständige Aufrufe, Quellbindungen und Ausgaben bleiben außerhalb von Git. Abschließende Dokumentations-/Katalogkontrollen und Hosted Checks bleiben bis zu ihrer Ausführung separat erfasst.

## Security-Auswirkung

Phase 2 bleibt eine Sperre vor Upstream-Freigabe. Spoolkapazität ist von nativen Inspektionslimits getrennt; erschöpftes Speicherbudget liefert 413, IO-Fehler bleiben Fehler. Kein öffentliches temporäres Verzeichnis und kein Umgebungsfallback werden eingeführt. Safe gilt nur für gültige Phase-4-Regelinterventionen und unterdrückt keine Enginefehler. Native Patchziele sind geschlossen und werden vor Anwendung geprüft.

## Runtime-Evidence

Ausgewählte normale native Transporte wurden nach dem isolierten regulären Build ausgeführt. Ergebnisse, Clientbeobachtungen, Quellhashes und Artefakte bleiben außerhalb des Repositories. Diese begrenzten Prüfungen belegen keine vollständige Protokoll-/Profil-, Sanitizer- oder Produktionsabnahme.

## Bekannte Einschränkungen

Der Spool verwendet synchrone Dateisystem-IO und eine Grenze pro Anfrage, keine Gesamtreservierung. Worker-/Chroot-Zugriff und Dateisystemkapazität ausdrücklich bereitstellen. Bereits ausgelieferte Antwortbytes lassen sich nicht zurückholen. Der SPOP-Companion bleibt getrennt; die Änderung qualifiziert nicht jeden HTTP/3-, SSE- oder gRPC-Einsatz.

## Verbleibende Risiken

Dienstdimensionierung, Abbruch unter Dauerlast und jeder eingesetzte Host-/Protokoll-/Profilstand benötigen weiterhin ihre zutreffenden Prüfungen. Erfolgreicher Build, Syntaxprüfung oder statischer Quellvertrag beweisen keine vollständige Runtime-Unterstützung.

## Nicht ausgeführte Prüfungen mit Begründung

Vollständige Mehrprofil-, durchgängig instrumentierte Sanitizer-, erweiterte Stabilitäts- und Produktionsabnahme werden nicht beansprucht. Hosted CI/Sonar am aktuellen Head und die offizielle getrennte Framework-Übergabe bleiben vor Integration erforderlich. Historische I12-Kampagnen und MRTS-Änderungen liegen außerhalb des Umfangs.

## Finaler Diff- und Review-Status

Der isolierte Diff erhält Common-/Envoy-Arbeit und den Parent-Framework-Gitlink. Framework-Generator und Regressionen werden getrennt geliefert. Quellreview und aktuelle Veröffentlichungsfreigabe sind extern erfasst; Integration hängt von aktuellen Headprüfungen und offizieller Übergabe ab.
