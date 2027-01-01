# NGINX-Planung

**Sprache:** [English](TODO.md) | Deutsch

## Aktuelle Prüfung (15.12.2026)

Ausgewählte Kernroute: `native-nginx-http-module`. Die Prüfungsbasis ist Parent `506f8e06`
mit Framework `0bf377f8`. Der zentrale
[Readiness-Bericht](../../reports/current/readiness.de.md) ist die einzige
Quelle für das zuletzt validierte Kernergebnis. Ältere Smoke- und
Kompatibilitätsnotizen unten sind historische Teilnachweise.

Das gepinnte Framework enthält NGINX-PR #299 (Merge `adafdf0c`) mit
`h1-h2`-CI-Verdrahtung. Das Inventar umfasst 77 aktive Selektoren mit
100 Fällen sowie 1.156 zusätzliche Offline-Selektoren mit 2.644 Fällen.
Diese Katalogzahlen belegen keine Ausführung und keinen PASS.

Ausgeführte Tests (15.12.2026): Der echte H1-Basishostlauf
`nginx-basic-fresh-r11` auf Parent `506f8e06` / Framework `0bf377f8` bestand
2/2 Fälle (Allow HTTP 200, Deny HTTP 403) mit Exit 0. Sein Aufbau verwendete
den vorhandenen Phase-4-Log-Sink `location_if_missing` und die erforderliche
Docroot-Projektion. Der native HTTP/2-Hostnachlauf bestand 7/7 Fälle auf
sauberen Parent-`506f8e06`-/Framework-Pin-`0bf377f8`-Quellen mit passendem
`h1-h2`-Binär-/Modulbau und hashgebundenen Fall-Receipts. Der frühere
H2-Lauf auf Parent `d3297c2e` bleibt historisch; die Wiederholung ergänzt
keine neuen Fall-IDs. Die Verhaltenstests des Header-Helfers bestanden 6/6
Methoden mit GCC und
dieselben 6/6 mit Clang. Ein Fokuslauf auf dem Parent-Framework-Pin bestand
3/3 native First-Byte-Fälle; seine Hauptstufe war wegen eines fehlenden
Komponentenmanifests zum externen Binary blockiert. Ein späterer verwalteter
gepinnter Gesamtkatalog-Hostlauf erzeugte 44 native Operationsbelege. Ein
abgewiesener Phase-2-Limitfall mit 17 Bytes scheiterte nur daran, dass das
gepinnte Framework null gespeicherte Bytes statt des beobachteten begrenzten
16-Byte-Präfixes erwartete. Die Zielanfrage erhielt HTTP 403 und erreichte das
Backend nicht. Ein isolierter echter Host-Nachlauf und sein unabhängiger
Validator bestanden nach Korrektur dieser Erwartung in Framework-PR #305;
der gepinnte Gesamtkatalog-Finalizer schlug weiter fehl. Diese getrennten,
teilweise überlappenden Ergebnisse schließen weder den vollständigen Kern
noch CRS, echte Chunked-Phase-2-Nichtzustellung ans Backend oder die
Inspektion komprimierter Antworten ab. Siehe den
[ausführlichen NGINX-Testbericht](../../reports/testing/2026-12-15-nginx-test-results.de.md).

Status: natives NGINX-Modul; kanonisches Capability-Manifest vorhanden
Aktueller kanonischer No-CRS-Status: siehe [Readiness](../../reports/current/readiness.de.md).

Der Framework-Katalog und die Integrationsanleitung befinden sich in
`modules/ModSecurity-test-Framework/docs/catalog-and-cases.md` und
`modules/ModSecurity-test-Framework/docs/connector-integration.md`.

- [x] Lizenzanforderungen des importierten Codes: Apache-2.0, je Datei in
  [ORIGIN.de.md](ORIGIN.de.md) und `SOURCE_MAP.json` erfasst, Text in
  `licenses/nginx/`. Jeden weiteren Import vor dem Anpassen prüfen.
- [x] Build-Strategie: Das dynamische Modul ist der
  [unterstützte Build](../../docs/build/compilers/nginx.de.md). `config` behält
  einen statischen Zweig, den die reine Body-Buffer-Test-Fixture verwendet.
- [x] Capability-Flags für Request-Body, Response-Body, HTTP/2 und
  Transaction-ID sind in `capabilities.json` definiert.
- [ ] Für Audit-Log und Reload gibt es kein Capability-Flag. Der Flag-Katalog
  gehört dem Framework, das sie zuerst definieren muss.
- Von nginx-tests abgeleitete Cases in
  `modules/ModSecurity-test-Framework/tests/cases/connector-specific/nginx/`
  behalten.
- [x] Die Filter-Reihenfolge ist unter
  [Filter-Reihenfolge](README.de.md#filter-reihenfolge) dokumentiert.

## Coverage-/Runtime-Entscheidungsmatrix

Das eingecheckte `capabilities.json` ist der Source-Contract für die neue
Baseline. Es erfasst die nativen Phase-1- bis Phase-4-Pfade als
`implemented_not_asserted`. Das gilt auch für `phase4_pre_commit_deny`, das nur
Responses abdeckt, deren Header beim Eintreffen der letzten Daten noch nicht
gesendet sind. Kein
Wert wird zu `verified` hochgestuft, bis ein aktuelles kanonisches
Ergebnis unter `$EVIDENCE_ROOT/nginx/<run-id>/` vorliegt.

- [x] Coverage-Entscheidungsmatrix geprüft.
- [x] Kein lokaler Testordner.
- [x] Externe Framework-Testpfade referenziert.
- [x] Build-Contract `MSCONNECTOR_COMMON_INC=$CONNECTOR_ROOT/common/include`
      dokumentiert.
- [x] Legacy-`phase1_header_block`-Runtime-Smoke-Evidence dokumentiert.
- [x] Legacy-Ergebnis von `/src` `make test-no-crs` dokumentiert; es ist nicht
      die durch diesen Branch eingeführte kanonische No-CRS-Baseline.
- [ ] Aktueller PASS von `/src` `make test-with-crs` dokumentiert; das aktuelle
      Ergebnis ist FAIL, weil `action_status_401_phase1_block` 401 erwartete und
      403 beobachtete.
- [x] Aktueller PASS von `/src` With-CRS `crs_sqli_anomaly_block` dokumentiert.
- [ ] Phase-1-Runtime-Evidence für mehr als den aktuellen Smoke-Case
      dokumentiert.
- [ ] Phase-2-Request-Body-Runtime-Evidence dokumentiert.
      (Update 15.12.2026: Framework #299 gemergt (`adafdf0c`) - die kanonische
      NGINX-Lane baut das h1-h2-Profil, der HTTP/2-Anwendbarkeits-Record ist
      damit verfügbar; offene Tore bleiben die Backend-Receipt-Evidence für
      ein Phase-2-Deny und die HTTP/2-Transport-Laufzeitfälle.)
- [ ] Phase-3-Response-Header-Runtime-Evidence dokumentiert.
- [ ] Phase-4-Response-Body-Runtime-Evidence dokumentiert.
- [x] Die gepinnte CI-Lane wählt das Profil `nginx-h1-h2` und die
      aktive No-CRS-NGINX-Ausführung setzt `NGINX_PROTOCOL_PROFILE=h1-h2`.
      Der kanonische Sechser-Kernlauf bleibt HTTP/1.1; ein aktueller
      HTTP/2-Host-Laufzeitnachweis wird gesondert geprüft.
- [ ] RESPONSE_BODY-Blockierung verifiziert.
- [ ] Audit-/Log-Evidence dokumentiert.
- [ ] Negativer Pass-through-Case dokumentiert.
- [x] Connector-Status bleibt `partial`, bis die Matrix vollständig ist.
- [ ] `make no-crs-baseline-nginx` erzeugt aktuelle kanonische Evidence.
- [ ] `make evidence-check-nginx` validiert Schema, Claims, Layout, Events und
      Capability-Konsistenz für denselben Run.

## Kanonische Phase-4-Evidence

Der Source-Contract belässt die ausführbaren Response-Body- und Late-
Intervention-Facetten bei `implemented_not_asserted`, bis ein aktueller
kanonischer NGINX-Host-Run jedes Verhalten getrennt beweist.
`phase4_pre_commit_deny` hat denselben Zustand: Safe und Strict können Phase 4
auswerten, bevor die Header einer kleinen lokalen Response NGINX verlassen. Jede
andere Response hat ihre Header dann bereits freigegeben.

- [ ] `phase4_rule_observed` mit Regel `1100301` aufzeichnen; eine
      Rule-Observation darf nicht in eine sichtbare 403-Anforderung
      umgeschrieben werden.
- [ ] `phase4_deny_before_commit` nur für diesen Pfad lokaler Responses
      aufzeichnen. Eine proxierte, größere oder gestreamte Response kann keine
      uncommitted Response begründen.
- [ ] Sicheres Post-Commit-Verhalten als angefordertes `deny`, tatsächliches
      `log_only`, unveränderter sichtbarer Status und
      `late_intervention=true` verifizieren.
- [ ] Striktes Post-Commit-Verhalten als tatsächliches `abort_connection` mit
      `connection_aborted=true` verifizieren; ein vorheriger Client-Status kann
      sichtbar bleiben.
- [ ] Reine Metadata-Events mit ursprünglichem Host-Status, angefordertem
      WAF-Status, sichtbarem Client-Status, angeforderter Aktion und
      tatsächlicher Aktion verifizieren.
- [ ] `NOT EXECUTED` beibehalten, wenn ein aktueller kanonischer Run fehlt;
      niemals `PASS` aus Filter-Verdrahtung oder einer Phase-4-Rule-ID folgern.
