# Change Record: CR-20261230-envoy-metadata-value-contract

**Language:** English | [Deutsch](CR-20261230-envoy-metadata-value-contract.de.md)

## Identity

| Field | Value |
| --- | --- |
| Change ID | CR-20261230-envoy-metadata-value-contract |
| Date (UTC) | 2026-12-30 |
| Base revision | `ffb87d2724033f95383a1597d70e5d73ea105b84` |

## Motivation and problem statement

The direct request-metadata helper must enforce the existing header-value grammar for ordinary headers as well as request-line metadata.

## Acceptance criteria

Reject forbidden control bytes and malformed UTF-8 before interpreting ordinary header values. Preserve existing pseudo-header and Host metadata diagnostics. Preserve empty values, horizontal tabs and valid ordinary values beyond the request-line metadata bound. Validate header names before composing diagnostic context.

## Implementation decision and rationale

Reuse validEnvoyHeaderValue in the ordinary-header branch after name validation in requestMetadataState.addHeader. Keep the existing size limits, decoder validation and modern-protocol rules unchanged.

## Changed files

The Envoy processor and this paired Change Record. No Framework revision or test selection changes.

## Commands executed

Use the exact recorded Framework Go overlay runner with GO_TEST_MODULE=connectors/envoy/ext_proc and the selected Go toolchain; run formatting, whitespace and scoped secret checks. Keep execution results and the additional boundary probe outside Git.

## Security impact

The helper reuses the already enforced decoder policy. Permissions, credentials, scanner gates, rules and source scope remain unchanged. Review this bounded change before public delivery.

## Runtime evidence

No connector host or production qualification is included.

## Known limitations

Ordinary Go regressions do not qualify the separately tagged native bridge or every host profile.

## Remaining risks

Preserve the independent decoder guard and all protocol, header-size and lifecycle requirements.

## Checks not run and rationale

Native bridge instrumentation and host campaigns are separate work. Hosted checks must certify the published head before integration.

## Final diff and review status

One existing production function and the paired record are in scope. Maintainer approval is required before publication; execution receipts remain private.
