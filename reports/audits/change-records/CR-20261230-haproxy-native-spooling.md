# Change Record: CR-20261230-haproxy-native-spooling

**Language:** English | [Deutsch](CR-20261230-haproxy-native-spooling.de.md)

## Identity

| Field | Value |
| --- | --- |
| Change ID | CR-20261230-haproxy-native-spooling |
| Date (UTC) | 2026-12-30 |
| Base revision | `3b2eb9b0a24ea92bf45c9857ffd5220c398e0967` |

## Motivation and problem statement

Direct HTX requests previously had to fit the HAProxy channel before Phase 2. Buffered mode now uses bounded file-backed replay. Direct Strict must retain response completion until the Phase-4 decision instead of reporting an unattempted abort.

## Acceptance criteria

Do not forward request headers or body before real EOS and Phase-2 Allow. Replay the complete allowed request, including trailers, with bounded memory. Safe preserves valid-rule response bytes; Strict blocks the affected HTTP/1.1 connection or HTTP/2 stream while preserving independent multiplexed work. Engine errors and engine-owned limits retain their handling.

## Implementation decision and rationale

Pin a worker-owned private O_TMPFILE directory and a separate per-request storage budget. Drain inspected HTX slices to an anonymous file and replay bounded slices through native buffer wait/wakeup handling. Retain a bounded terminal response tail for Strict. Apply the closed native source patch before the existing object overlay; verify exact source, patch and result digests. Accept the exact HTTP/3.0 request version emitted by the host; reject unknown or partial versions.

## Changed files

`connectors/haproxy/htx-overlay/build-overlay.sh`, `connectors/haproxy/htx-overlay/haproxy_modsecurity_htx_filter.c`, `connectors/haproxy/htx-overlay/version-contract.json`, `connectors/haproxy/htx-overlay/version_contract.py`, `connectors/haproxy/htx-overlay/haproxy-native-source.patch`, `connectors/haproxy/src/haproxy_modsecurity_mapper.c`, `reports/connector-configuration-inventory.json`, `connectors/haproxy/README.md`, `connectors/haproxy/README.de.md`, `docs/connectors/haproxy.md`, `docs/connectors/haproxy.de.md`, `docs/connectors/request-body-hold-policy.md`, `docs/connectors/request-body-hold-policy.de.md`, `examples/haproxy/README.md`, `examples/haproxy/README.de.md`, `examples/haproxy/configuration-reference.md`, `examples/haproxy/configuration-reference.de.md`, `docs/build/manual-components.md`, `docs/build/manual-components.de.md`, `examples/haproxy/safe/haproxy-htx.cfg`, `examples/haproxy/strict/haproxy-htx.cfg`, `examples/haproxy/all/haproxy-htx.cfg`, `reports/audits/change-records/CR-20261230-haproxy-native-spooling.md`, `reports/audits/change-records/CR-20261230-haproxy-native-spooling.de.md`.

## Commands executed

The regular build-overlay.sh entry completed with the selected native SDK and unchanged compiler warnings. Framework-owned native_source_patch_regression.py ran real GNU patch application and its negative controls. sh -n, the unchanged standard secret scan and exact native result-digest checks completed. The selected normal Safe/Strict cleartext/TLS transport checks completed against a fresh build using the published Common sources. Full invocations, source bindings and output remain outside Git. Final documentation/catalog checks and hosted checks are tracked separately until completed.

## Security impact

Phase 2 remains a pre-upstream gate. Spool capacity is distinct from native inspection limits; storage-budget exhaustion returns 413 and IO failures remain errors. No public temporary-directory or environment fallback is introduced. Safe is limited to valid Phase-4 rule interventions and does not suppress engine errors. Native patch targets are closed and verified before application.

## Runtime evidence

Selected normal native transports were exercised after the isolated regular build. Results, client observations, source hashes and artifacts remain outside the repository. These bounded checks do not establish complete protocol/profile, sanitizer or production acceptance.

## Known limitations

The spool uses synchronous filesystem IO and a per-request cap, not an aggregate reservation. Provision worker/chroot access and filesystem capacity explicitly. Already delivered response bytes cannot be recalled. The SPOP companion is separate; this change does not qualify every HTTP/3, SSE or gRPC deployment.

## Remaining risks

Service sizing, cancellation under sustained load and every deployed host/protocol/profile still require their applicable checks. A successful build, syntax check or static source contract does not prove complete runtime support.

## Checks not run and rationale

Complete multi-profile, fully instrumented sanitizer, extended stability and production acceptance are not claimed. Current-head hosted CI/Sonar and the official separate Framework handoff remain required before integration. Historical I12 campaigns and MRTS changes are outside this scope.

## Final diff and review status

The isolated diff preserves Common/Envoy work and the Parent Framework gitlink. The Framework generator/regressions are a separate delivery. Source review and current task publication authorization are recorded externally; integration depends on current-head checks and the official handoff.
