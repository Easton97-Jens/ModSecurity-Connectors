# Change Record: CR-20261228-ci-existing-framework-pin

**Language:** English | [Deutsch](CR-20261228-ci-existing-framework-pin.de.md)

Scaffold only. Replace every pending section with actual facts; no validation is claimed.

## Identity

| Field | Value |
| --- | --- |
| Change ID | CR-20261228-ci-existing-framework-pin |
| Date (UTC) | 2026-12-28 |
| Base revision | `6c91c1254090920793ee25e13c96eeee007a03fa` |

## Motivation and problem statement

The ordinary CI workflow and project-lock revision disagree with the Framework Gitlink already recorded by the Parent. Identity verification rejects that mismatch before tests start.

## Acceptance criteria

Align only the registered ordinary integration pins with the existing Gitlink. Keep the Gitlink, nested MRTS identity, frozen analysis role, permissions, early identity gates, runtime sources and historical proof identities unchanged.

## Implementation decision and rationale

Use the existing sync-framework-component-versions.py owner to reconstruct the fixed workflow and project-lock projections from the immutable Parent base and Framework data. The ordinary CLI selects the new Framework origin from a closed pair of repository identities; the legacy Python API remains available for compatibility. Preserve exact SHA pinning and reject stale, symbolic, missing or duplicate identities.

## Changed files

ci/tools/sync-framework-component-versions.py, ci/tooling/project-versions.lock.json, the generator-registered ordinary Framework workflow projections, and this English/German record pair. No Framework or MRTS files are included.

## Commands executed

Validation uses the owner generator with --sync and --check, its --verify-primary --base reconstruction against the stage-zero Git blobs, the affected existing FrameworkWorkflowPinProjectionTests compatibility methods and real CLI rejection controls for unsupported repository names, the repository-configured lint_workflows.py compatibility runner, the canonical Change Record checker, the bilingual/link checker and git diff --check. Execution results and historical attempts remain in external delivery evidence.

## Security impact

Exact provenance checks remain active. This correction changes neither permissions nor the separately frozen analysis action, scanner rules or Quality Gate settings. It selects the Framework revision already committed by the Parent and does not advance either submodule.

## Runtime evidence

This source record contains procedures and scope only. It includes no measured results and establishes no connector runtime acceptance. Revision-specific execution artifacts remain outside the repository.

## Known limitations

Ordinary callers use Easton97-Jens/ModSecurity-Connector-Tests, where the existing Gitlink commit is published. The separately frozen analysis role and maintenance workflows with their default-branch guards remain separate migrations. Hosted checks on the final PR must be assessed separately; offline reconstruction alone does not establish their success.

## Remaining risks

Future Framework updates must use the dedicated reviewed submodule-update process so the Gitlink, ordinary pins and immutable caller references stay consistent.

## Checks not run and rationale

No historical I12 campaign, protected broker dispatch, submodule updater, production deployment or runtime qualification is initiated by this change. Its scope is the existing ordinary CI revision mismatch.

## Final diff and review status

The delivery is a separate CI alignment change based on the published documentation branch. Documentation delivery and helper cleanup remain separate PRs. Integration requires explicit authorization.
