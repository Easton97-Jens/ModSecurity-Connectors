# Änderungsnachweis: CR-20270101-nginx-ended-requests

**Sprache:** [English](CR-20270101-nginx-ended-requests.md) | Deutsch

## Identität

| Feld | Wert |
| --- | --- |
| Change-ID | CR-20270101-nginx-ended-requests |
| Datum (UTC) | 2027-01-01 |
| Basis-Revision | `3abc283314f43d8827dd9060f8e42ec7fa86ad5c` |

## Motivation und Problemstellung

ModSecurity-nginx 1.0.6 hat zwei Sicherheitsprobleme behoben, die auch der NGINX-Connector hat:

- GHSA-9mwg-4g8r-7jrf: NGINX durchläuft die Phasen für eine abgelehnte Anfrage erneut, wenn eine `error_page` oder eine `post_action` sie bedient. Ein `proxy_pass` dort schickte die abgelehnte Anfrage an das Backend.
- GHSA-9f3j-c4wv-h6jg: Ersetzt ein Header-Filter eine Antwort durch eine eigene Seite, zum Beispiel die 412-Seite nach einem fehlgeschlagenen `If-Match`, und kann die Seite nicht sofort geschrieben werden, folgte der Body der ersetzten Antwort ohne Prüfung.

Dieselbe Version erhält außerdem die Regex-Treffer einer Location, wenn `modsecurity_transaction_id` ausgewertet wird, und zeigt Regeln im Durchlauf einer `post_action` das Protokoll des Clients.

Der Vergleich mit den Upstream-Tests fand zusätzlich einen Fehler dieses Connectors: Eine Anfrage ohne Body erhielt 400, wenn eine interne Weiterleitung sie aus einer Location mit `modsecurity off` und einer Proxy-Antwort in eine Location mit eingeschaltetem ModSecurity brachte.

## Akzeptanzkriterien

- Eine vom Connector beendete Anfrage erreicht kein Backend über eine benannte Location oder eine `post_action`.
- Eine `error_page` mit URI liefert weiterhin ihre Seite, aber ohne den Body der Anfrage.
- Nur `modsecurity off` in der Location selbst oder in einer umschließenden Location lässt die Anfrage weiter.
- Nach dem Ende einer Antwort folgen keine Daten.

## Implementierungsentscheidung und Begründung

- Die Transaktion merkt sich den Status, mit dem die Anfrage beendet wurde. Der Access-Handler und der Precontent-Handler beenden die Anfrage erneut mit diesem Status. Ein neuer Rewrite-Handler markiert eine Anfrage, die in eine benannte Location kommt, damit `rewrite`, `if` und `try_files` sie nicht verlieren.
- Der Body-Filter merkt sich, dass der letzte Puffer weitergegeben wurde, und verwirft alles danach.
- Eine `error_page` für eine defekte Upstream-Antwort ist keine Entscheidung des Connectors und darf weiterhin eine Ersatz-Location nennen.
- Ein Anfrage-Body gilt nur als unvollständig, solange NGINX noch Daten erwartet. NGINX lässt bei einer Anfrage ohne Body den Wert -1 stehen.
- Die Regex-Treffer werden vor der Auswertung der Transaktionskennung gesichert und danach wiederhergestellt.
- Verhalten und Konfigurationsregeln entsprechen ModSecurity-nginx 1.0.6. Der Code ist an die getrennten Transaktionen je Policy in diesem Connector angepasst.

## Geänderte Dateien

`connectors/nginx/src/`: Access-Handler, Body-Filter, Header-Filter, Modul, gemeinsamer Header und die Phase-4-Fehlerhilfe; die NGINX-Anleitung in beiden Sprachen; dieses Nachweispaar.

## Ausgeführte Befehle

- Upstream-Testsuite von ModSecurity-nginx 1.0.6 gegen NGINX 1.31.2 und libModSecurity 3.0.19. Fehlgeschlagene Tests vorher und nachher:

| Testdatei | Vorher | Nachher |
| --- | --- | --- |
| `modsecurity-denied-request-served-again.t` | 24 | 0 |
| `modsecurity-denied-request-served-again-h2.t` | 9 | 0 |
| `modsecurity-response-body-after-last-buf.t` | 11 | 0 |
| `modsecurity-transaction-id-captures.t` | 7 | 0 |
| `modsecurity-post-action-protocol.t` | 8 | 1 |
| `modsecurity-post-action-http-version.t` | 5 | 0 |
| `modsecurity-redirect-location-rules.t` | 11 | 3 |

- Keine andere Datei der Suite hat mehr Fehler als vorher.
- Alle `check-*`-Ziele des Frameworks im Stand von Pull Request 18: gleiche Ergebnisse wie auf der Basisrevision.
- 187 NGINX-Testmodule des Frameworks: gleiche Ergebnisse wie auf der Basisrevision, bis auf einen zusätzlichen Fehler in `test_nginx_intervention_url_ownership`. Dieses Modul schlägt schon auf der Basisrevision fehl und läuft nicht in der CI. Es sucht den wörtlichen Text `if (r->header_sent)`; dort steht jetzt eine Hilfsfunktion, die auch `post_action` berücksichtigt.

## Security-Auswirkung

Beide oben genannten Probleme sind für den NGINX-Connector geschlossen. Eine benannte `error_page`-Location, die eine Seite über einen Content-Handler liefert, zum Beispiel eine statische Datei, antwortet jetzt mit der eingebauten Seite. Sie braucht `modsecurity off` in dieser Location, um ihre eigene Seite zu behalten. Ein `return` in der benannten Location antwortet weiterhin.

## Runtime-Evidence

Die Läufe oben sind lokale Entwicklerprüfungen und keine kanonischen Nachweise.

## Bekannte Einschränkungen

- `modsecurity-post-action-protocol.t`: Eine HTTP/0.9-Anfrage wird früher abgelehnt, weil der Connector einen `Host`-Header verlangt.
- Andere Dateien der Upstream-Suite weichen weiterhin ab. Sie gehören nicht zu dieser Änderung.

## Verbleibende Risiken

Der statische NGINX-Build und HTTP/3 wurden nicht ausgeführt.

## Nicht ausgeführte Prüfungen mit Begründung

Die gehosteten Prüfungen laufen mit dem Pull Request.

## Finaler Diff- und Review-Status

Als vollständiger Diff geprüft. Das Framework-Submodul ist unverändert.
