# Change Record: CR-20261230-submodule-updater-new-origin

**Language:** English | [Deutsch](CR-20261230-submodule-updater-new-origin.de.md)

## Identity

| Field | Value |
| --- | --- |
| Change ID | CR-20261230-submodule-updater-new-origin |
| Date (UTC) | 2026-12-30 |
| Base revision | `eea8b7188eec6d174c1789d0f37f14a54284662f` |

## Motivation and problem statement

The dedicated updater still selects the former repositories and `master`. The independent Parent and Framework use `main`, so the fixed updater identity must follow the new origin.

Migration documentation also retains obsolete README anchors and a removed local policy link. Resolve these against the maintained profile overview and workflow directory.

## Acceptance criteria

Select `Easton97-Jens/ModSecurity-Connectors`, `main`, `https://github.com/Easton97-Jens/ModSecurity-Connector-Tests.git` and `refs/heads/main`. Retain exact-ref resolution, candidate validation, job permissions and separation of publication. Leave the existing Framework gitlink and revision pins unchanged.

## Implementation decision and rationale

Update only the fixed repository/default-branch values and their existing guard expressions. Preserve `validate_only`, the repair-branch allowlist and the complete publisher job. The separate Framework contract supports the original and independent fixed identities.

## Changed files

`.github/workflows/update-submodules.yml`, `reports/audits/change-records/CR-20261230-submodule-updater-new-origin.md`, `reports/audits/change-records/CR-20261230-submodule-updater-new-origin.de.md`.

`docs/connector-behavior-target.md`, `docs/connector-behavior-target.de.md`, `docs/sonarqube-analysis.md`, `docs/sonarqube-analysis.de.md`.

## Commands executed

Framework-owned Python ran the following regressions against the candidate and the original workflow with explicit checkout context. YAML/shell syntax, the selected-source secret scan and `git diff --check` completed successfully. Full invocations and outputs remain outside the repository.

```sh
ON_DEMAND_TESTS=1 python -m unittest -v \
  modsecurity_connector_tests.test_ci_security_workflows.CiSecurityWorkflowTest.test_submodule_updater_keeps_complete_repository_identity_pairs \
  modsecurity_connector_tests.test_ci_security_workflows.CiSecurityWorkflowTest.test_update_submodules_separates_validation_from_publishing \
  modsecurity_connector_tests.test_update_submodules_local_git
```

## Security impact

Repository admission moves to the independent official origin. Resolver, validator and publisher remain separate; candidate ancestry and GitHub App identity checks remain enforced. The publisher was not dispatched during qualification.

## Runtime evidence

This is a workflow configuration change. Local Git fixtures exercise updater behavior; connector host execution is outside this change. Execution output is retained outside the repository.

## Known limitations

The reviewed Framework dependency and its dedicated submodule handoff remain separate delivery steps. This patch changes neither the gitlink nor its pins and does not perform that integration.

## Remaining risks

A future default-branch candidate must still satisfy the existing exact-revision validation. Qualification of this change does not certify another Framework revision or connector runtime.

## Checks not run and rationale

Live GitHub App publication and default-branch dispatch were omitted under the private review boundary. Hosted analyses for this candidate await approved publication; a skipped analysis is not a pass.

## Final diff and review status

The scoped source diff and its Framework dependency are reviewed privately. The native paired scaffold is filled with the final scope. Publication and integration require their separate authorizations.
