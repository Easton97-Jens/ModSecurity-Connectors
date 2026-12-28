# AI handoff

**Language:** English | [Deutsch](AI-HANDOFF.de.md)

## Current task and scope

Continue the full connector-development assignment in the independent
[Connector repository](https://github.com/Easton97-Jens/ModSecurity-Connectors)
and [test Framework](https://github.com/Easton97-Jens/ModSecurity-Connector-Tests).
The overall assignment remains **IN PROGRESS**. Preserve unrelated work, the
existing Framework gitlink and the separate MRTS boundary.

Documentation delivery and connector runtime changes use separate task branches.
Verify the actual selected source revisions before continuing either workstream.
Keep [Framework draft PR #2](https://github.com/Easton97-Jens/ModSecurity-Connector-Tests/pull/2)
unmerged. Private advisories and associated unpublished findings or fixes
require scoped maintainer approval before publication.

## Source and documentation

The [README](../README.md) explains repository responsibilities and profile
selection. [Manual connector builds](build/manual-components.md) describe
direct compiler, linker and upstream build commands without the internal
builder. Match proxy versions, headers, module ABI and libmodsecurity before
loading an artifact. Maintain English and German together and change generated
guides through their generator.

Use the [Change Record convention](change-traceability.md) and
[record index](../reports/audits/change-records/README.md).
Keep measurements, logs and run artifacts outside the repositories.

## Remaining work

Continue the native Sonar migration with real compile inputs and the applicable
current-head analysis checks. Complete the Phase-4 migration: Safe only logs
valid Phase-4 rule interventions; Strict blocks and closes the affected HTTP/1.1
connection, or aborts only the affected HTTP/2 or HTTP/3 stream. Actual engine
errors and engine-owned limits retain their error handling. These are migration
requirements, not a declaration that all hosts already implement or qualify them.

Continue the Envoy response observer and HAProxy large-request work. Phase 2
must finish before upstream release; a host channel buffer is not the engine's
request-body limit. Continue each connector's backlog, compatibility, security
review, stability and practical configuration checks in the active work plan.

## Acceptance and evidence boundary

[ADR-006](decisions/ADR-006-production-readiness-criteria.md) owns the
production-readiness criteria. [Testing and evidence](testing-and-evidence.md)
defines the validation layers. Build, configuration load, inventory and scanner
results do not establish host acceptance, protocol coverage or production
readiness. Retain revision-specific validation outside the source tree and
review each selected host/profile before promoting a capability.
