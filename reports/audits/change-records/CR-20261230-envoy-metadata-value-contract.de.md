# Change Record: CR-20261230-envoy-metadata-value-contract

**Sprache:** [English](CR-20261230-envoy-metadata-value-contract.md) | Deutsch

## Identität

| Feld | Wert |
| --- | --- |
| Change-ID | CR-20261230-envoy-metadata-value-contract |
| Datum (UTC) | 2026-12-30 |
| Basis-Revision | `ffb87d2724033f95383a1597d70e5d73ea105b84` |

## Motivation und Problemstellung

Der direkte Request-Metadatenhelfer muss die bestehende Headerwert-Grammatik sowohl für gewöhnliche Header als auch für Request-Line-Metadaten erzwingen.

## Akzeptanzkriterien

Verbotene Steuerbytes und ungültiges UTF-8 vor der Interpretation gewöhnlicher Headerwerte ablehnen. Bestehende Metadatendiagnosen für Pseudo-Header und Host erhalten. Leere Werte, horizontale Tabs und gültige gewöhnliche Werte oberhalb der Request-Line-Metadatengrenze erhalten. Headernamen vor der Bildung des Diagnosekontexts validieren.

## Implementierungsentscheidung und Begründung

validEnvoyHeaderValue im Zweig für gewöhnliche Header nach der Namensvalidierung in requestMetadataState.addHeader wiederverwenden. Vorhandene Größenlimits, Decodervalidierung und Regeln moderner Protokolle bleiben erhalten.

## Geänderte Dateien

Envoy-Processor und dieser gepaarte Change Record. Keine Änderung der Framework-Revision oder Testauswahl.

## Ausgeführte Befehle

Den exakt aufgezeichneten Framework-Go-Overlayläufer mit GO_TEST_MODULE=connectors/envoy/ext_proc und der gewählten Go-Toolchain verwenden; Formatierung, Whitespace und abgegrenzte Secrets prüfen. Ausführungsergebnisse und zusätzliche Grenzprobe bleiben außerhalb von Git.

## Security-Auswirkung

Der Helfer verwendet die bereits erzwungene Decoder-Policy. Berechtigungen, Zugangsdaten, Scanner-Gates, Regeln und Quellumfang bleiben erhalten. Die begrenzte Änderung vor öffentlicher Lieferung prüfen.

## Runtime-Evidence

Keine Connector-Host- oder Produktionsqualifikation enthalten.

## Bekannte Einschränkungen

Gewöhnliche Go-Regressionen qualifizieren weder die getrennt getaggte native Bridge noch jedes Hostprofil.

## Verbleibende Risiken

Den unabhängigen Decoder-Guard sowie alle Protokoll-, Headergrößen- und Lifecycle-Anforderungen erhalten.

## Nicht ausgeführte Prüfungen mit Begründung

Instrumentierung der nativen Bridge und Hostkampagnen sind getrennte Arbeit. Hosted-Prüfungen müssen den veröffentlichten Head vor der Integration bestätigen.

## Finaler Diff- und Review-Status

Eine bestehende Produktfunktion und das Record-Paar liegen im Umfang. Vor der Veröffentlichung ist die Maintainer-Freigabe erforderlich; Ausführungsbelege bleiben privat.
