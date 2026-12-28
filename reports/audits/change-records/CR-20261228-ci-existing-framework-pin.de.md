# Change Record: CR-20261228-ci-existing-framework-pin

**Sprache:** [English](CR-20261228-ci-existing-framework-pin.md) | Deutsch

Nur eine Vorlage. Alle offenen Abschnitte mit tatsächlichen Fakten ausfüllen; keine Validierung wird behauptet.

## Identität

| Feld | Wert |
| --- | --- |
| Change-ID | CR-20261228-ci-existing-framework-pin |
| Datum (UTC) | 2026-12-28 |
| Basis-Revision | `6c91c1254090920793ee25e13c96eeee007a03fa` |

## Motivation und Problemstellung

Die gewöhnlichen CI-Workflow- und Projektlock-Revisionen weichen vom bereits im Parent gespeicherten Framework-Gitlink ab. Die Identitätsprüfung weist diese Abweichung vor dem Teststart zurück.

## Akzeptanzkriterien

Nur die registrierten gewöhnlichen Integrationspins an den vorhandenen Gitlink angleichen. Gitlink, verschachtelte MRTS-Identität, eingefrorene Analyserolle, Berechtigungen, frühe Identitätsprüfungen, Runtime-Quellen und historische Nachweisidentitäten beibehalten.

## Implementierungsentscheidung und Begründung

Der vorhandene Besitzer sync-framework-component-versions.py rekonstruiert die festgelegten Workflow- und Projektlock-Projektionen aus unveränderlicher Parent-Basis und Framework-Daten. Die gewöhnliche CLI wählt den neuen Framework-Ursprung aus einem geschlossenen Paar von Repository-Identitäten; die bisherige Python-API bleibt zur Kompatibilität verfügbar. Exakte SHA-Pins bleiben verbindlich; veraltete, symbolische, fehlende oder doppelte Identitäten werden zurückgewiesen.

## Geänderte Dateien

ci/tools/sync-framework-component-versions.py, ci/tooling/project-versions.lock.json, die vom Generator registrierten gewöhnlichen Framework-Workflow-Projektionen und dieses englisch/deutsche Recordpaar. Keine Framework- oder MRTS-Dateien gehören zur Lieferung.

## Ausgeführte Befehle

Die Prüfverfahren nutzen den Besitzergenerator mit --sync und --check, dessen --verify-primary --base-Rekonstruktion gegen Stage-zero-Gitblobs, die betroffenen bestehenden FrameworkWorkflowPinProjectionTests-Kompatibilitätsmethoden und echte CLI-Negativkontrollen für unzulässige Repository-Namen, den konfigurierten Kompatibilitätsläufer lint_workflows.py, den kanonischen Change-Record-Checker, den Sprach-/Linkchecker und git diff --check. Ausführungsergebnisse und frühere Versuche bleiben im externen Liefernachweis.

## Security-Auswirkung

Exakte Provenienzprüfungen bleiben aktiv. Weder Berechtigungen noch die separat eingefrorene Analyse-Action, Scannerregeln oder Quality-Gate-Einstellungen ändern sich. Ausgewählt wird die bereits im Parent gespeicherte Framework-Revision; kein Submodul wird fortgeschrieben.

## Runtime-Evidence

Dieser Quellrecord enthält nur Verfahren und Umfang. Er enthält keine Messwerte und begründet keine Connector-Laufzeitabnahme. Revisionsbezogene Ausführungsartefakte bleiben außerhalb des Repositorys.

## Bekannte Einschränkungen

Gewöhnliche Caller verwenden Easton97-Jens/ModSecurity-Connector-Tests, wo der vorhandene Gitlink-Commit veröffentlicht ist. Die separat eingefrorene Analyserolle und Wartungsworkflows mit ihren Standardbranch-Prüfungen bleiben eigene Migrationen. Gehostete Prüfungen des endgültigen PRs sind gesondert zu beurteilen; Offline-Rekonstruktion allein belegt deren Erfolg nicht.

## Verbleibende Risiken

Künftige Framework-Updates müssen den gesonderten geprüften Submodul-Updateprozess verwenden, damit Gitlink, gewöhnliche Pins und unveränderliche Caller-Referenzen übereinstimmen.

## Nicht ausgeführte Prüfungen mit Begründung

Diese Änderung startet keine historische I12-Kampagne, keinen geschützten Broker-Dispatch, keinen Submodul-Updater, keine Produktionsauslieferung oder Laufzeitqualifikation. Ihr Umfang ist die vorhandene gewöhnliche CI-Revisionsabweichung.

## Finaler Diff- und Review-Status

Die Lieferung ist eine getrennte CI-Angleichung auf Basis des veröffentlichten Dokumentationsbranches. Dokumentationslieferung und Helferbereinigung bleiben eigenständige PRs. Die Integration benötigt eine ausdrückliche Freigabe.
