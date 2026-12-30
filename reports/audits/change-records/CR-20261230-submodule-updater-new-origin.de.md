# Change Record: CR-20261230-submodule-updater-new-origin

**Sprache:** [English](CR-20261230-submodule-updater-new-origin.md) | Deutsch

## Identität

| Feld | Wert |
| --- | --- |
| Change-ID | CR-20261230-submodule-updater-new-origin |
| Datum (UTC) | 2026-12-30 |
| Basis-Revision | `eea8b7188eec6d174c1789d0f37f14a54284662f` |

## Motivation und Problemstellung

Der dedizierte Updater wählt noch die früheren Repositories und `master`. Der unabhängige Parent und das Framework verwenden `main`; die feste Updater-Identität muss deshalb dem neuen Ursprung folgen.

Die Migrationsdokumentation enthält außerdem veraltete README-Anker und einen entfernten lokalen Policylink. Diese werden auf die gepflegte Profilübersicht und das Workflowverzeichnis umgestellt.

## Akzeptanzkriterien

`Easton97-Jens/ModSecurity-Connectors`, `main`, `https://github.com/Easton97-Jens/ModSecurity-Connector-Tests.git` und `refs/heads/main` auswählen. Exakte Ref-Auflösung, Kandidatenvalidierung, Jobrechte und getrennte Veröffentlichung beibehalten. Bestehenden Framework-Gitlink und Revisionspins unverändert lassen.

## Implementierungsentscheidung und Begründung

Nur die festen Repository-/Defaultbranchwerte und ihre bestehenden Guardausdrücke ändern. `validate_only`, die Repairbranch-Allowlist und den vollständigen Publisherjob erhalten. Der getrennte Framework-Vertrag unterstützt die ursprüngliche und die unabhängige feste Identität.

## Geänderte Dateien

`.github/workflows/update-submodules.yml`, `reports/audits/change-records/CR-20261230-submodule-updater-new-origin.md`, `reports/audits/change-records/CR-20261230-submodule-updater-new-origin.de.md`.

`docs/connector-behavior-target.md`, `docs/connector-behavior-target.de.md`, `docs/sonarqube-analysis.md`, `docs/sonarqube-analysis.de.md`.

## Ausgeführte Befehle

Framework-eigenes Python führte die folgenden Regressionen mit explizitem Checkout-Kontext gegen Kandidat und ursprünglichen Workflow aus. YAML-/Shellsyntax, Secret-Scan der ausgewählten Quellen und `git diff --check` wurden erfolgreich abgeschlossen. Vollständige Aufrufe und Ausgaben bleiben außerhalb des Repositorys.

```sh
ON_DEMAND_TESTS=1 python -m unittest -v \
  modsecurity_connector_tests.test_ci_security_workflows.CiSecurityWorkflowTest.test_submodule_updater_keeps_complete_repository_identity_pairs \
  modsecurity_connector_tests.test_ci_security_workflows.CiSecurityWorkflowTest.test_update_submodules_separates_validation_from_publishing \
  modsecurity_connector_tests.test_update_submodules_local_git
```

## Security-Auswirkung

Die Repository-Zulassung wechselt zum unabhängigen offiziellen Ursprung. Resolver, Validator und Publisher bleiben getrennt; Kandidatenabstammung und GitHub-App-Identität werden weiter geprüft. Der Publisher wurde während der Qualifikation nicht gestartet.

## Runtime-Evidence

Dies ist eine Workflow-Konfigurationsänderung. Lokale Git-Fixtures prüfen das Updater-Verhalten; Connector-Hostausführung gehört nicht zu dieser Änderung. Ausführungsausgaben bleiben außerhalb des Repositorys.

## Bekannte Einschränkungen

Geprüfte Framework-Abhängigkeit und dedizierte Submodulübergabe bleiben getrennte Lieferschritte. Dieser Patch ändert weder Gitlink noch Pins und führt diese Integration nicht durch.

## Verbleibende Risiken

Ein künftiger Defaultbranch-Kandidat muss weiterhin die bestehende Prüfung der exakten Revision erfüllen. Die Qualifikation dieser Änderung bestätigt keine andere Framework-Revision oder Connector-Runtime.

## Nicht ausgeführte Prüfungen mit Begründung

Echte GitHub-App-Veröffentlichung und Defaultbranch-Dispatch wurden innerhalb der privaten Reviewgrenze ausgelassen. Gehostete Analysen dieses Kandidaten benötigen die freigegebene Veröffentlichung; eine übersprungene Analyse ist kein Pass.

## Finaler Diff- und Review-Status

Der begrenzte Quelldiff und seine Framework-Abhängigkeit werden privat geprüft. Die native zweisprachige Vorlage beschreibt den finalen Umfang. Veröffentlichung und Integration benötigen ihre getrennten Freigaben.
