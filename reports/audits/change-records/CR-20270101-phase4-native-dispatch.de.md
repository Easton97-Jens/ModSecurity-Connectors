# Change Record: CR-20270101-phase4-native-dispatch

**Sprache:** [English](CR-20270101-phase4-native-dispatch.md) | Deutsch

## Identität

| Feld | Wert |
| --- | --- |
| Change-ID | CR-20270101-phase4-native-dispatch |
| Datum (UTC) | 2027-01-01 |
| Basis-Revision | `3abc283314f43d8827dd9060f8e42ec7fa86ad5c` |

## Motivation und Problemstellung

Die Connectoren hielten bis zu 64 KiB einer Antwort zurück, bis Phase 4 entschieden hatte, und `off` protokollierte einen späten Treffer auf manchen Hosts nur. Der Projektinhaber hat entschieden, dass die Connectoren ModSecurity-nginx folgen, erweitert nur um die Phase-4-Entscheidung aus dessen Pull Requests 464, 465 und 466. Diese Entscheidung braucht kein Zurückhalten.

## Akzeptanzkriterien

- Kein Connector hält eine Antwort zurück, bis Phase 4 entschieden hat.
- Header noch nicht gesendet: Jeder Modus antwortet mit Status oder Weiterleitung der Regel.
- Header gesendet: `off` und `strict` beenden die Antwort, `safe` sendet sie vollständig und protokolliert den Treffer.
- `SecResponseBodyLimitAction Reject` und Fehler der Engine beenden die Antwort in jedem Modus.
- `off` ist die Voreinstellung und lässt die Prüfung eingeschaltet.

## Implementierungsentscheidung und Begründung

- `msconnector_phase4_mode_ends_late_response()` in `common` enthält die Entscheidung zwischen `off`, `safe` und `strict` für alle C-Connectoren. `phase4_hold.h` entfällt.
- NGINX, Apache, das lighttpd-Modul und der lighttpd-Sidecar geben Header und Body sofort weiter. Nur die letzten Daten warten auf ihre eigene Phase-4-Entscheidung.
- HAProxy behält kein Antwortende mehr zurück. Eine Antwort, die HAProxy noch nicht gesendet hat, wird zurückgezogen und durch die Antwort der Regel ersetzt. Ein natives Reject beendet die Antwort am Limit statt an ihrem Ende.
- Traefik (natives Plugin) und Envoy (ext_proc) behandeln `off` bei einem späten Treffer wie `strict`. Die Voreinstellung des Envoy-Dienstes ist jetzt `off`, und `late_action_policy` muss gleich `phase4_mode` sein.
- Die NGINX-Direktive `modsecurity_phase4_streaming_only` entfällt, weil sie nur das Zurückhalten schaltete.
- Das Ereignisprotokoll bleibt, wie es ist. Eine Zeile je Eingriff wie in PR 466 gehört nicht zu dieser Änderung.

## Geänderte Dateien

`common/include/msconnector/` und `common/src/`; Quellen, Fähigkeiten und Anleitungen unter `connectors/` für NGINX, Apache, lighttpd, HAProxy, Envoy und Traefik; `docs/connector-behavior-target.md`, `docs/phase4-mode-budget.md`, `docs/connectors/`, ADR-006, `docs/repository-concept.md`; `examples/`; `reports/connector-configuration-inventory.json`; jeweils mit deutscher Fassung; dieses Recordpaar.

## Ausgeführte Befehle

- `check-*`-Ziele des Frameworks (125) mit der passenden Framework-Änderung: gleiche Ergebnisse wie `main`.
- Fälle von `make check-connector-parity` gegen echte Hosts in `off`, `safe` und `strict`: NGINX, Apache (HTTP/1.1 und HTTP/2), lighttpd (Modul und Sidecar) und HAProxy (HTTP/1.1 und HTTP/2, 18 von 18 in jedem von sechs Läufen).
- `live_matrix_run.py` des Frameworks mit HTTP/1.1, h2c und h2: NGINX 144 von 144, Apache 144 von 144.
- `go build`, `go vet` und `go test -race` der Module für Envoy und Traefik mit den Tests des Frameworks. Ein Traefik-Test, `TestConstructorReceiptSelectionMatchesIndependentGoldenVector`, schlägt auf `main` genauso fehl.

## Security-Auswirkung

`off` ist strenger: Ein später Treffer beendet jetzt die Antwort und wird nicht nur protokolliert. Auf Hosts, die Header sofort senden, bekommen kurze Antworten keinen Regel-Status mehr, sondern einen Abbruch; der Anfang einer Antwort kann den Client deshalb erreichen, bevor Phase 4 greift. Das ist das entschiedene Verhalten und das von ModSecurity-nginx. `safe` liefert nach einem späten Treffer die vollständige Antwort, wie bisher schon bei begonnenen Antworten.

## Runtime-Evidence

Die Läufe oben sind lokale Entwicklerprüfungen und keine kanonische Evidenz.

## Bekannte Einschränkungen

- NGINX: Eine Antwort mit `Content-Length` kann vollständig ausgeliefert sein, bevor ihr Ende gemeldet wird. Dann ist der späte Abbruch für den Client nicht sichtbar, nur im Log. Eine kurze HTTP/1.1-Antwort kann als geschlossene Verbindung ganz ohne Daten enden.
- Envoy ext_authz und Traefik ForwardAuth können eine späte Antwort nicht beenden. Sie protokollieren nur und haben keinen Modus `strict`.
- HAProxy ersetzt einen nicht unterstützten Regel-Status, zum Beispiel 418, durch 500.
- Der SPOP-Companion-Pfad von HAProxy wendet Reject weiterhin erst am Ende der Antwort an.
- HTTP/3 lief nicht.

## Verbleibende Risiken

- NGINX startet nicht, solange eine Konfiguration noch `modsecurity_phase4_streaming_only` enthält.
- Der Envoy-Dienst startet nicht, wenn `late_action_policy` und `phase4_mode` verschieden sind.

## Nicht ausgeführte Prüfungen mit Begründung

Echte Hosts mit Envoy und Traefik liefen lokal nicht. Ihre Go-Tests decken die geänderten Entscheidungen ab.

## Finaler Diff- und Review-Status

Als vollständiger Diff geprüft. Das Framework-Submodul ist unverändert; der passende Framework-Stand braucht ein eigenes Submodul-Update, bevor die Checks auf GitHub bestehen können.
