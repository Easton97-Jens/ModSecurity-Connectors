# AI handoff

**Language:** English | [Deutsch](AI-HANDOFF.de.md)

## Active repositories

The independent connector repository is `Easton97-Jens/ModSecurity-Connectors`;
the independent Framework is `Easton97-Jens/ModSecurity-Connector-Tests`.
Both repositories use `main` as their default branch. The original repositories
remain provenance sources. See the [project introduction](../README.md) for
clone commands, responsibilities and the Framework dependency.
[Manual connector builds](build/manual-components.md) describe direct compiler
and linker commands without the internal builder.

Parent, Framework and MRTS retain separate ownership and delivery boundaries.
MRTS remains read-only. Rust migration is outside this assignment.

## Current assignment

Continue the connector development, configuration, testing and documentation
backlog. The overall assignment remains in progress; production readiness must
be established for each selected connector, host and deployment profile.

Remove repository-local command-proxy requirements. Retain applicable current global instructions and independently applicable
Git, CI and Quality Gate protections. Repository-local analysis integration belongs in workflow YAML
and the permitted `sonar-project.properties`; required analysis helpers are
materialized outside source checkouts.

## Source and runtime separation

Keep measured results, run manifests, logs, benchmark output and runtime reports
outside both repositories. Use an explicitly selected private
`RUNTIME_REPORT_OUTPUT_ROOT` for report producers and consumers; keep raw evidence
under its separately selected external evidence root. Checked-in catalogs,
acceptance contracts and source-only documentation describe requirements and
test definitions. They do not certify a runtime outcome.

Record execution state and validation evidence in the private task workspace.
Keep security findings and related patches private until maintainer feedback and
release. Do not copy private advisory details into public handoff documents.

## Remaining work

Complete the reviewed workflow/helper migration, reconcile source inventories
against the resulting physical source layout, and finish the relevant automated
checks. Integrate applicable non-Rust upstream PR changes with exact revision
tracking. Preserve source ownership, case identifiers and acceptance assertions.

Continue the per-connector backlog, lifecycle, compatibility, security review,
performance, stability and practical configuration checks. Keep implementation,
build, static checks, native tests and host acceptance distinct. Consult the
[documentation index](README.md) and current connector TODO files for the
versioned requirements; consult private task records for execution results.
