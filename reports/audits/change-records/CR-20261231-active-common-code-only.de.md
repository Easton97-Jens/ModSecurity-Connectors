# Change Record: CR-20261231-active-common-code-only

**Sprache:** [English](CR-20261231-active-common-code-only.md) | Deutsch

## Identität

| Feld | Wert |
| --- | --- |
| Change-ID | CR-20261231-active-common-code-only |
| Datum (UTC) | 2026-12-31 |
| Basis-Revision | `ea6323878739ae86c15a8d7e9e8cd97bb828ac12` |

## Motivation und Problemstellung

`common` ist der neutrale Bereich, durch den alle Connectors Anfragen, Entscheidungen und Logs gleich verarbeiten. Dort lagen noch Module und Funktionen, die kein Connector aufrief. Das ersetzt die frühere Entscheidung in `CR-20261231-code-cleanup`, nur von Tests benutzte Helfer zu behalten.

## Akzeptanzkriterien

- Kein entferntes Modul und keine entfernte Funktion hat einen Aufrufer in einem Connector.
- Alle Connector-Builds laufen mit dem kleineren `common`.
- Anfragen, Entscheidungen und Logzeilen bleiben gleich.

## Implementierungsentscheidung und Begründung

- Entfernte Module: Adapter, Adapter-Vertrag, Artefakt-Layout, Artefakte, Blocking-Policy, Build-Vertrag, Capability-Matrix, Connector-Manifest, CRS, Lifecycle-Status, Origin-Governance, Phasenfreigabe, Redaction, Regelfehler, Regel-Merge, Laufzeitpfade, Laufzeitbericht und alle C++-Wrapper.
- `limits.h`, `adapter_metadata.h` und `origin.h` bleiben, weil Connectors ihre Typen und Konstanten verwenden. Ihre Funktionen hatten keinen Aufrufer und sind weg.
- Einzelne entfernte Funktionen, darunter das Stream-Reset-Modell für späte Eingriffe, das Laden entfernter Regeln im Rule Loader und mehrere Zugriffe auf Request und Response. NGINX lädt entfernte Regeln selbst über libModSecurity, seine Direktive funktioniert also weiter.
- Etwa 20 kleine Funktionen bleiben, obwohl nur Tests sie aufrufen. Die Tests beobachten damit den Zustand von Code, den die Connectors verwenden.
- Die Build-Listen von HAProxy, NGINX, Apache, Envoy, lighttpd und Traefik nennen die entfernten Dateien nicht mehr.
- `scripts/generate_connector_guides.py` ist weg. Es erzeugte Seiten, die nicht mehr im Repository liegen, und das gepinnte Framework testet es nicht mehr.

## Geänderte Dateien

`common/include/msconnector/`, `common/src/`, `common/runtime/`, `common/tests/`; die Build-Dateien aller sechs Connectors; der HAProxy-Overlay-Patch und das Binding; `scripts/generate_connector_guides.py`; `docs/architecture.md`, `docs/generated/common-sdk.md`, ihre deutschen Fassungen und dieses Record-Paar.

## Ausgeführte Befehle

- `check-common-helpers.sh`, einmal normal und einmal mit AddressSanitizer: bestanden.
- Alle 125 `check-*`-Ziele mit dem Framework aus ModSecurity-Connector-Tests PR 17, verglichen mit `main` und dessen gepinntem Framework: kein neuer Fehler durch den geänderten Code. `check-python-version-contract` schlug damals fehl, weil das Submodul-Update fehlte. `check-connector-guides` gibt es dort nicht mehr. Drei Befunde zu Record und Archiv aus diesem Lauf sind behoben.
- Builds der Komponenten für Apache, NGINX, HAProxy, Envoy, Traefik und lighttpd: bestanden.

## Security-Auswirkung

Keine Änderung an Autorisierungsentscheidungen, Grenzen oder Voreinstellungen. Es muss weniger unbenutzter Code geprüft werden.

## Runtime-Evidence

Nur Builds und Unit-Tests. Ein Host-Lauf wird nicht behauptet.

## Bekannte Einschränkungen

Apache, NGINX und HAProxy rufen libModSecurity weiterhin direkt auf, Envoy, Traefik und lighttpd nutzen `common/runtime/`. Diese Änderung vereinheitlicht das nicht.

## Verbleibende Risiken

Externer Code, der eine entfernte Funktion nutzt, würde nicht mehr linken; bekannt ist keiner.

## Nicht ausgeführte Prüfungen mit Begründung

Läufe hinter einem echten Proxy bleiben den Workflows überlassen.

## Finaler Diff- und Review-Status

Das seit Connectors-PR 15 gepinnte Framework verlangt die entfernten Dateien nicht mehr. Diese Änderung folgt deshalb auf dieses Submodul-Update.
