# Change Record: CR-20261231-code-cleanup

**Language:** English | [Deutsch](CR-20261231-code-cleanup.de.md)

## Identity

| Field | Value |
| --- | --- |
| Change ID | CR-20261231-code-cleanup |
| Date (UTC) | 2026-12-31 |
| Base revision | `790cb7329d891980ac1d18a9f12f278a41772e13` |

## Motivation and problem statement

The tree still held code that nothing calls, references to the former repository and its `master` branch, and several copies of the same code. Each of them has to be read, reviewed, and kept in step although it has no effect.

## Acceptance criteria

- No removed function, script, or constant has a caller in this repository or in the pinned Framework.
- The compiler-guide generator writes the same pages as before.
- `common` stays the shared part: it keeps its public helpers, including those that only tests use today, and receives the code that the Envoy and Traefik services shared by copy.
- Public names, default paths, build outputs, environment variables, and exit codes stay the same.

## Implementation decision and rationale

- Dead code: 25 C functions, four Go functions, disabled `#if 0` blocks, unused Python helpers, the unreachable part of `scripts/generate_compiler_guides.py`, and `scripts/generate_current_documentation.py`.
- Functions that look unused but stay: Framework contracts or tests name `msconnector_non_crypto_hash_*`, `msconnector_rule_collection_from_config`, the `config_init` functions of the Envoy and Traefik mappers, and `load_project_version_pins`.
- Former repository: policies and guides name `main` and this repository. `.gitleaksignore` is gone, because all of its entries name commits that do not exist here. Historical references in origin files and in older records stay.
- Shared code: `common/runtime/response_companion_service.h` holds the response companion of the HTTP authorization services. The Envoy and Traefik adapters keep their names, default socket path, profile, and ready flag. It is a header because the Framework tests compile the adapters against fixed source lists.
- Shared code: `common/runtime/runtime_helpers.h` holds one monotonic clock and one bounded text length for four files. Copies that Framework tests extract by name stay, and so does `response_companion_client.c`, which the HAProxy overlay copies into the HAProxy tree.
- `response_companion_transport.c` locks and unlocks its backend in one pair of functions instead of seven copies.
- `connectors/traefik/build/build-c-service.sh` holds the steps of both Traefik C service builds. The build receipt binds this file in the new field `shared_driver`.
- CI: `lint.yml` runs two existing test files that no workflow ran before.

## Changed files

`common/include/msconnector/`, `common/src/`, and `common/runtime/`; adapters under `connectors/`; the Traefik build scripts, receipt helper, its test, and `SOURCE_MAP.json`; `ci/lib/`, `ci/tools/`, and `scripts/`; `.github/workflows/lint.yml`; `.codex/` and `AGENTS.md`; `SECURITY.md`, `docs/build/README.md`, `docs/change-traceability.md`, ADR-006, and the `reports/` indexes with their German companions; `.gitleaksignore`; this record pair.

## Commands executed

- `connectors/traefik/build/build-connector.sh`, `build-engine-service.sh`, and `connectors/envoy/build/build_connector.sh` against libModSecurity v3.0.19: passed.
- `common/tests/run-unit-tests.sh` with `MODE=plain` and `MODE=asan`: passed.
- `make -C connectors/haproxy build-starter build-spoa-runtime build-modsecurity-binding`: passed.
- Syntax check of all Apache module sources against the packaged Apache headers: passed.
- `go vet ./...` and `go test ./...` for the Envoy service and the Traefik middleware: passed.
- `connectors/traefik/tests/test_build_provenance.py` (25 tests) and `ci/tools/test-frozen-sonar-updater.py` (4 tests): passed.
- `scripts/generate_compiler_guides.py`: no change in the generated pages.
- Gitleaks 8.30.1 over all commits with and without `.gitleaksignore`: 72 findings both times.
- All 126 Framework `check-*` targets on this change and on `main` f098ce7e: same exit codes, after `check-common-security-contract` was repaired by restoring the hash helpers.
- `run-active-tests.py` for the groups inventory, supply-chain, common, and protocol: passed.
- SPDX header, readiness evidence, configuration reference, and V3.2 structure checks: passed.

## Security impact

No change to authorization decisions, limits, or defaults. Both Traefik builds still record every compiler command; the receipt also binds the shared build file, so a change of that file invalidates the receipt. Removing `.gitleaksignore` hides nothing and suppresses nothing.

## Runtime evidence

Both authorization services were started locally with the changed code. Each answered an allowed request with 200 and a response handle, a blocked request with 403, created its private companion socket, and removed it on shutdown. This is a local smoke test without a proxy, not canonical runtime evidence.

## Known limitations

- The protected NGINX root broker still accepts only the former repository. The immutable broker revision itself checks that name, so new callers alone cannot fix it; it needs a newly published broker.
- `scripts/generate_connector_guides.py` stays until the Framework no longer tests it.
- The reviewed NGINX transition code stays, because the version updater and a Framework test import it.

## Remaining risks

Receipts of earlier Traefik builds lack `shared_driver` and are rejected; a new build writes a valid receipt. External code that used a removed `common` function would no longer link; none is known.

## Checks not run and rationale

- NGINX module and lighttpd host builds, and runs behind a real proxy: not run locally; the workflows cover them.
- The inheritance validator reports outdated digests in the pinned Framework until its separate update is merged.

## Final diff and review status

The Framework gitlink and the workflow pins are unchanged. Integration needs a separate approval.
