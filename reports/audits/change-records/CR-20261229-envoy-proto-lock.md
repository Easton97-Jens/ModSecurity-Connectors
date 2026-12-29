# Change Record: Envoy proto lock consistency

**Language:** English | [Deutsch](CR-20261229-envoy-proto-lock.de.md)

## Identity

| Field | Value |
| --- | --- |
| Change ID | CR-20261229-envoy-proto-lock |
| Date (UTC) | 2026-12-29 |
| Base revision | `27692de69b09002c56ba40f64d2a6528f727fa0d` |

## Motivation and problem statement

The ext_proc builder requires its declared Go proto pin to equal the module
requirement. The separate version file still names `v1.40.0`, while the existing
module and checksum file select `v1.40.1-0.20261014170222-9c4befd3c419`.

## Acceptance criteria

Declare the exact existing module version, retain its existing checksums and
the builder's mismatch rejection, and build with the repository's existing
strict compiler and read-only module flags.

## Implementation decision and rationale

Align `ENVOY_GO_PROTO_VERSION` with the complete version already in `go.mod`.
Keep the pseudo-version suffix: its revision and timestamp are part of the
dependency identity. No Go dependency, Envoy host release or image is upgraded.

## Changed files

`connectors/envoy/config/envoy-ext-proc-versions.env` and this English/German
Change Record pair. Common, processor, module and checksum source remain intact.

## Commands executed

Qualification uses the unchanged `connectors/envoy/build/build_ext_proc.sh`,
its explicit Common-tagged module tests, `go mod verify`, the record and
documentation checks and `git diff --check`. Actual runs, outcomes and receipts
are kept outside the repository under the maintainer's evidence policy.

## Security impact

The exact pin comparison, module checksum verification and strict build flags
remain active. This consistency change introduces no dependency or runtime
security claim.

## Runtime evidence

Build and unit checks do not establish native Envoy host, protocol or production
acceptance. No measurements or host-run artifacts are embedded here.

## Known limitations

The Framework's separate dependency-contract test must compare the complete
proto version; stable semantic-version tuples alone discard pseudo-version
identity. That Framework-owned compatibility work is delivered separately.

## Remaining risks

Future module updates must keep the independently declared proto pin consistent.
The host release pin continues to be managed through its existing owner.

## Checks not run and rationale

Historical I12 campaigns, MRTS tasks, deployment and connector production
acceptance are outside this source-pin consistency correction.

## Final diff and review status

The Parent candidate has its own branch and does not change the Framework
gitlink or merge another PR. Delivery and review state are tracked externally.
