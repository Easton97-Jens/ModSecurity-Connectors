# Gemeinsames Verhalten aller Connectoren

**Sprache:** [English](connector-behavior-target.md) | Deutsch

Alle Connectoren sollen dieselbe Anfrage gleich beantworten. Diese Seite legt das
Ziel dafür fest. Die [Profilübersicht in der README](../README.de.md#choose-profile)
und die verlinkten Connector-Guides erläutern die Integrationsgrenzen.
Ausführungsergebnisse gehören außerhalb des Repositorys abgelegt; der
[Readiness-Leitfaden](../reports/current/readiness.de.md) erklärt ihre Bewertung.

## Geltungsbereich

Das Ziel gilt für diese Profile:

`apache`, `nginx`, `haproxy-htx`, `envoy-ext-proc`, `traefik-native-uds`,
`lighttpd-patched`, `lighttpd-stock`

Envoy erfüllt das Ziel mit `envoy-ext-proc` und Traefik mit `traefik-native-uds`.
`envoy-ext-authz` und `traefik-forwardauth` sind eingeschränkte Varianten. Sie
blockieren in Phase 1 bis 3, können eine späte Antwort aber nicht abbrechen. Deshalb
haben sie keinen Modus `strict`, protokollieren einen späten Treffer in `off` nur und
ändern den Status einer Antwort in Phase 4 nicht. Wo alle Connectoren sich gleich
verhalten müssen, die vollen Varianten verwenden.

`haproxy-spoe-spop` wird entfernt.

## Regeln und Antworten

„Backend“ gibt an, ob die Anfrage die Anwendung erreichen darf.

| Situation | `off` | `safe` | `strict` | Backend |
| --- | --- | --- | --- | --- |
| Keine Regel trifft zu | Vollständige Originalantwort | Vollständige Originalantwort | Vollständige Originalantwort | Ja |
| Phase 1 oder 2 sperrt | Status der Regel | Status der Regel | Status der Regel | Nein |
| Phase 1 leitet um | Status und Ziel der Regel | Status und Ziel der Regel | Status und Ziel der Regel | Nein |
| Phase 3 sperrt oder leitet um | Status und Ziel der Regel | Status und Ziel der Regel | Status und Ziel der Regel | Ja |
| Phase 4 sperrt oder leitet um, Antwort-Header noch nicht gesendet | Status und Ziel der Regel | Status und Ziel der Regel | Status und Ziel der Regel | Ja |
| Phase 4 sperrt oder leitet um, Antwort-Header schon gesendet | Antwort wird abgebrochen | Vollständige Antwort, Treffer wird protokolliert | Antwort wird abgebrochen | Ja |
| `SecResponseBodyLimitAction Reject` oder ein Fehler der Engine, Antwort-Header schon gesendet | Antwort wird abgebrochen | Antwort wird abgebrochen | Antwort wird abgebrochen | Ja |

Kein Connector hält eine Antwort zurück, bis Phase 4 entschieden hat. Phase 4 läuft am
Ende der Antwort, deshalb sind die Header der meisten Antworten dann schon gesendet. Ob
eine kurze Antwort noch den Status der Regel bekommt, hängt vom Host ab: Manche Hosts
geben eine kurze Antwort in einem Stück weiter, andere senden ihre Header sofort.

„Abgebrochen“ heißt: HTTP/1 schließt die Verbindung, HTTP/2 und HTTP/3 beenden nur den
betroffenen Stream. Andere Streams der Verbindung laufen weiter. Wurden die letzten
Daten einer Antwort mit `Content-Length` schon ausgeliefert, bevor ihr Ende gemeldet
wurde, hat der Client die vollständige Antwort und nur das Log zeigt den Treffer.

Ein Request-Body ohne Längenangabe wird wie einer mit `Content-Length` behandelt.
`HEAD` liefert den Status der Anwendung.

`off` ist die Voreinstellung. Der Modus schaltet die Prüfung nicht ab, und ein später
Treffer beendet die Antwort wie in `strict`. Das Verhalten folgt
[ModSecurity-nginx](https://github.com/owasp-modsecurity/ModSecurity-nginx), erweitert um
die Entscheidung in Phase 4 aus dessen Pull Requests
[464](https://github.com/owasp-modsecurity/ModSecurity-nginx/pull/464),
[465](https://github.com/owasp-modsecurity/ModSecurity-nginx/pull/465) und
[466](https://github.com/owasp-modsecurity/ModSecurity-nginx/pull/466).

## Phase-4-Log

Jeder Connector kann seine Treffer und Entscheidungen aus Phase 4 protokollieren. Jeder
Treffer ergibt einen Eintrag mit der Regel-ID, und zwar in allen drei Modi und auch dann,
wenn die Antwort schon ausgeliefert wurde. In einem separaten Log ist ein Eintrag eine
JSON-Zeile.

Der Betreiber wählt für jeden Connector das Ziel:

| Ziel | Ergebnis |
| --- | --- |
| Separates Log | Der Connector schreibt die Zeilen in eine eigene Datei |
| Allgemeines Log | Die Treffer stehen im normalen Log des Hosts |
| Aus (Voreinstellung) | Kein Phase-4-Log |

Die Wahl ändert nur das Log. Der Connector entscheidet mit jedem Ziel gleich.

## Grenzwerte, die jedes Profil erreichen muss

| Eigenschaft | Ziel |
| --- | --- |
| Request-Body | 1 MiB geht durch. Einen niedrigeren Standardwert des Hosts muss das Beispiel anheben. |
| Request-Header | 90 zusätzliche Header gehen durch |
| Gleichzeitige Anfragen | 120 Anfragen von je einer Sekunde sind alle erfolgreich |

Das sind Mindestwerte. Ein Host darf mehr zulassen. Der Status für eine Anfrage über
einer Grenze ist noch nicht vereinheitlicht: Heute ist es je nach Host `413`, `500`
oder `503`.

## Protokolle

| Protokoll | Ziel | Ausnahme |
| --- | --- | --- |
| HTTP/1.1 | Alle Profile | Keine |
| HTTP/2 | Alle Profile | Keine |
| HTTP/3 | NGINX, HAProxy, Envoy, Traefik | Apache httpd und lighttpd |

Weder Apache httpd noch lighttpd enthält HTTP/3 in einer Veröffentlichung (Stand:
25. Dezember 2026). Für Apache gibt es ein
[externes Modul, das seine Entwickler als experimentell bezeichnen](https://codeit.guru/apache-http3-pr-699-mpm-quic-backport-2-4-68/).
Die lighttpd-Entwickler nennen HTTP/3
[geplant, aber nicht fertig](https://redmine.lighttpd.net/boards/3/topics/9787).
Ein Connector kann kein Protokoll ergänzen, das seinem Host fehlt. Wenn Clients mit
diesen Hosts HTTP/3 brauchen, muss ein Proxy mit HTTP/3 davor laufen.

## Einen Connector prüfen

Das Framework enthält das Ziel in maschinenlesbarer Form und vergleicht einen
laufenden Host damit. Den Host mit den Framework-Regeln
`tests/rules/no-crs-baseline.conf` und einem Loopback-Port als Upstream starten und
dann im Framework diesen Befehl ausführen:

```sh
make check-connector-parity PARITY_PROFILE=nginx PARITY_MODE=strict \
  PARITY_URL=http://127.0.0.1:8080 PARITY_BACKEND_PORT=8081
```

Das Ergebnis ist eine Prüfung für die Entwicklung und kein kanonischer
Laufzeitnachweis.
