# Change Record: CR-20261228-manual-native-builds

**Sprache:** [English](CR-20261228-manual-native-builds.md) | Deutsch

## Identität

| Feld | Wert |
| --- | --- |
| Change-ID | CR-20261228-manual-native-builds |
| Datum (UTC) | 2026-12-28 |
| Basis-Revision | `2b6a6ca335d120ef0fe2184e2515ea52e7f66db1` |

## Motivation und Problemstellung

Die Builddokumentation muss erklären, wie einzelne Connectoren für eine vorhandene Proxyinstallation ohne internen Repository-Builder kompiliert werden. Die Einstiegsdokumentation benötigt außerdem funktionierende Links und eine quellenbezogene Übergabe.

## Akzeptanzkriterien

Sprachgleiche direkte Compiler- und Linkerbefehle für alle sechs Proxyfamilien einschließlich alternativer Dienstprofile bereitstellen. Voraussetzungen, ABI-Abgleich, Konfigurationsladen und Trafficfreigabe unterscheiden. Generatorzuständigkeit und Repository-Grenzen erhalten.

## Implementierungsentscheidung und Begründung

Eine eigenständige manuelle Anleitung ergänzen und aus Buildindex sowie generierten Hostguides verlinken. Repository-gesteuerte Builds als getrennten Weg erhalten. Root-READMEs erweitern und veraltete Übergabeziele ersetzen. Erfolgreicher Build oder Konfigurationsladen belegen weder eine Hostfähigkeit noch Produktionsreife.

## Geänderte Dateien

`README.md` und `README.de.md`; `docs/AI-HANDOFF.md` und `docs/AI-HANDOFF.de.md`; Buildindex und neue `docs/build/manual-components.md` / `.de.md`; `scripts/generate_compiler_guides.py` und dessen sechs generierte Hostguide-Paare; die Clone-Links in `docs/getting-started.md` / `.de.md` und die Kontaktlinks in `.github/ISSUE_TEMPLATE/config.yml`; dieses Recordpaar.

## Ausgeführte Befehle

Zur Validierung dienen der Eigentümergenerator der Compilerguides, `python -B -m unittest modsecurity_connector_tests.test_compiler_guides -v`, der bilinguale Dokumentationsprüfer des gepinnten Frameworks, der kanonische Change-Record-Prüfer, Bash-Syntaxprüfungen der manuellen Befehlsblöcke und `git diff --check`. Laufergebnisse gehören in externe Liefernachweise.

## Security-Auswirkung

Die Änderung dokumentiert Kompilierung und Deploymentvorbereitung. Connector-Runtime, Scannervorgaben, Authentifizierung und Transportkontrollen werden nicht geändert. Private Befunde und unveröffentlichte Runtime-Patches bleiben außerhalb dieser Dokumentationslieferung.

## Runtime-Evidence

Dieser Record enthält Quellen und Prüfverfahren. Er enthält keine Messwerte und belegt keine Runtime-Abnahme; revisionsgebundene Artefakte bleiben außerhalb des Repositories.

## Bekannte Einschränkungen

Befehle hängen von Proxyversion, Headern, Modul-ABI, Toolchain und libmodsecurity-Installation ab. Die manuelle Anleitung beschreibt diese Eingaben. Strict benötigt die tatsächliche protokollspezifische Durchsetzungsfähigkeit des ausgewählten Profils.

## Verbleibende Risiken

Ein gegen inkompatible Header oder Bibliotheken kompiliertes Artefakt kann beim Laden scheitern. Bei Änderungen der Host-ABI oder Abhängigkeiten neu bauen und vor der geplanten Trafficfreigabe die Konfiguration prüfen.

## Nicht ausgeführte Prüfungen mit Begründung

Produktionsdeployment, neue Protokollqualifikation, CRS-Matrizen und historische I12-Kampagnen liegen außerhalb dieser Dokumentationsänderung. Das Erzeugen der Anleitung aktiviert keinen Dienst.

## Finaler Diff- und Review-Status

Der abgegrenzte Diff enthält Dokumentation und den Dokumentationsgenerator. Private Runtime-Featurearbeit und der bestehende Helferbereinigungs-PR bleiben getrennt. Framework-Gitlink und MRTS bleiben unverändert; Integration benötigt eine eigene Freigabe.
