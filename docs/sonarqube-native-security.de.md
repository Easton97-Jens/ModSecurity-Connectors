# Native Zielanalyse mit SonarQube Cloud

**Sprache:** [English](sonarqube-native-security.md) | Deutsch

Der [native Workflow](../.github/workflows/sonar-native-security.yml) analysiert
jedes deklarierte native Ziel mit tatsächlichem Compilerkontext und eigenem
Sonar-Projekt. Er ergänzt die [breite Parent-Analyse](sonarqube-analysis.de.md).
Hostverhalten und Produktionsreife sind damit nicht nachgewiesen.

## Ziele und Eigentümerschaft

Die Workflow-Matrix definiert die zugelassenen Ziel-/Projektpaare. Sie umfasst
Apache, HAProxy HTX und SPOA, die Envoy-Profile ext_proc, ext_authz und Composite,
NGINX, beide lighttpd-Anbindungen, die Traefik-Dienste Engine und ForwardAuth
sowie den gezielten Common-Evaluator. Jedes Paar wird vor dem Tokenzugriff
geprüft. Das Projekt eines anderen Ziels darf nicht als Ersatz dienen. Die breite
Anleitung nennt alle Projektschlüssel; ausführbare Konfiguration bestimmt der
Workflow.

Hilfscode liegt als wörtliches Payload-Inventar im gepinnten
[Framework-Analyseworkflow](../modules/ModSecurity-test-Framework/.github/workflows/sonarqube.yml).
Der Parent-Workflow stellt ausgewählte, hashgeprüfte Helfer in einem externen
Verzeichnis bereit. Framework-Gitlink, Ereignisrevision, Workflow-Identität und
Hilfszuordnung müssen übereinstimmen. Die Helfer gehören nicht in den
Parent-Quellbaum. Die ausdrückliche Trennung von Hilfs- und Quellwurzel bleibt
bestehen.

## Build und Capture

Der SDK-Job baut das gemeinsame ModSecurity-SDK aus dem ausgewählten
Quellvertrag. Sein Archiv aus demselben Lauf enthält SDK und Herkunftsdaten für
die Zieljobs. Vor der Wiederverwendung des festen externen Präfixes werden
Archividentität, Mitgliedspfade, Quellrevision und Bibliotheksidentität geprüft.
MRTS wird nicht rekursiv initialisiert.

Jedes Ziel erfasst erfolgreiche echte Compileraufrufe, deren Abhängigkeiten und
den deklarierten Objekt-/Archiv-/Linkgraphen. Die exportierte
Kompilierungsdatenbank muss zum vollständigen ausgewählten Parent-Quellumfang
passen. Eingebundene Parent-Header werden anhand tatsächlicher
Compilerabhängigkeiten geprüft. Externe Host-, SDK- und erzeugte Go-Eingaben
bleiben Buildkontext und werden dadurch nicht zu Parent-Quellen.

Verwendet ein Producer kopierte Quellen, ändert er die Compilereingabe vor der
Ausführung und prüft die geordneten Include-Inhalte. Eine nachträglich
bearbeitete Capture-Datenbank ersetzt diesen Herkunftsnachweis nicht. Ziele
behalten getrennte Datenbanken, Caches und Scannereinstellungen. Builds,
Captures und Scannerarbeit liegen außerhalb des Quellcheckouts. Ein
fehlgeschlagener SDK-Producer oder ein unvollständiges Capture muss die
abhängige Analyse stoppen.

## Scanner und Zugangsdaten

Der Workflow läuft für Pushes auf `main` und zugelassene Pull Requests desselben
Repositories. Checkouts verwenden die genaue analysierte Revision, Leserechte
und keine dauerhaft gespeicherten Zugangsdaten. Bei nativen PR-Analysen sind
zusätzlich PR-Nummer und Head-/Base-Repository an das Ereignis gebunden.

`SONAR_TOKEN` steht nur der abschließenden, gepinnten offiziellen Scanner-Action
zur Verfügung. Vorbereitungs- und Capture-Helfer erhalten es nicht. Commit der
Scanner-Action, CLI-Version und erzeugte `native.properties` folgen den
versionierten Verträgen. Die erzeugten Einstellungen binden Projekt, genaue
Revision und geprüfte Kompilierungsdatenbank und verlangen ein abschließendes
Quality-Gate-Ergebnis.

CTU- und Taint-Einstellungen beschreiben die angeforderte Analyse. Für die
aktuelle Revision zählt das tatsächliche Serverergebnis. Erfolgreicher Build,
vollständiges Capture oder Upload beweisen allein weder die ausgeführte Analyse
noch ein bestandenes Quality Gate. Bestehende Grenzen und Gate-Wartezeiten
bleiben bei Workflow-Änderungen erhalten.

## Ergebnisse und Grenzen

Tatsächliche Laufergebnisse und private Diagnosen bleiben außerhalb des
Repositories. CI- und Sonar-Ergebnisse gelten nur für ihre genaue analysierte
Revision und das jeweilige Ziel. Eine frühere erfolgreiche Analyse qualifiziert
keinen veränderten Quellbaum.

Header-Code ohne erfassten Consumer, externe Implementierungen, nicht
unterstützte Formate und sprachübergreifende Flüsse benötigen eigene passende
Prüfungen. Build- und Capture-Prüfungen ersetzen keine Laufzeit-, Transport-,
Sanitizer- oder Stabilitätsprüfungen. Unvollständige und nicht verfügbare
Prüfungen müssen ausdrücklich benannt werden.

Mögliche Sicherheitsbefunde werden zuerst über den privaten Meldekanal an die
Maintainer gemeldet. Eine öffentliche Einstufung oder ein zugehöriger Fix
benötigt deren Freigabe. Scannerausgaben, Quellpayloads und private Befunddetails
gehören nicht in öffentliche Workflow-Zusammenfassungen oder Repository-Artefakte.
