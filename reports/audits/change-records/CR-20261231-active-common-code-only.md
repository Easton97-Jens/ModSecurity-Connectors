# Change Record: CR-20261231-active-common-code-only

**Language:** English | [Deutsch](CR-20261231-active-common-code-only.de.md)

## Identity

| Field | Value |
| --- | --- |
| Change ID | CR-20261231-active-common-code-only |
| Date (UTC) | 2026-12-31 |
| Base revision | `ea6323878739ae86c15a8d7e9e8cd97bb828ac12` |

## Motivation and problem statement

`common` is the neutral area that makes all connectors process requests, decisions, and logs in the same way. It still held modules and functions that no connector called. This replaces the earlier decision in `CR-20261231-code-cleanup` to keep helpers that only tests use.

## Acceptance criteria

- No removed module or function has a caller in a connector.
- All connector builds pass with the reduced `common`.
- Requests, decisions, and log lines stay the same.

## Implementation decision and rationale

- Removed modules: adapter, adapter contract, artifact layout, artifacts, blocking policy, build contract, capability matrix, connector manifest, CRS, lifecycle status, origin governance, phase release, redaction, rule error, rule merge, runtime paths, runtime report, and all C++ wrappers.
- `limits.h`, `adapter_metadata.h`, and `origin.h` stay, because connectors use their types and constants. Their functions had no caller and are gone.
- Removed single functions, among them the stream-reset model for late interventions, remote rule loading in the rule loader, and several request and response accessors. NGINX loads remote rules through libModSecurity itself, so its directive still works.
- About 20 small functions stay although only tests call them. The tests use them to observe the state of code that the connectors do use.
- The build lists of HAProxy, NGINX, Apache, Envoy, lighttpd, and Traefik no longer name the removed files.
- `scripts/generate_connector_guides.py` is gone. It generated pages that are no longer in the repository, and the pinned Framework no longer tests it.

## Changed files

`common/include/msconnector/`, `common/src/`, `common/runtime/`, `common/tests/`; the build files of all six connectors; the HAProxy overlay patch and binding; `scripts/generate_connector_guides.py`; `docs/architecture.md`, `docs/generated/common-sdk.md`, their German companions, and this record pair.

## Commands executed

- `check-common-helpers.sh`, once plain and once with AddressSanitizer: passed.
- All 125 `check-*` targets with the Framework of ModSecurity-Connector-Tests PR 17, compared with `main` and its pinned Framework: no new failure from the changed code. `check-python-version-contract` failed at that time because the submodule update was missing. `check-connector-guides` no longer exists there. Three record and archive findings of that run are fixed.
- Builds of the Apache, NGINX, HAProxy, Envoy, Traefik, and lighttpd components: passed.

## Security impact

No change to authorization decisions, limits, or defaults. Less unused code has to be reviewed.

## Runtime evidence

Builds and unit tests only. No host run is claimed.

## Known limitations

Apache, NGINX, and HAProxy still call libModSecurity directly, while Envoy, Traefik, and lighttpd use `common/runtime/`. This change does not unify that.

## Remaining risks

External code that used a removed function would no longer link; none is known.

## Checks not run and rationale

Runs behind a real proxy are left to the workflows.

## Final diff and review status

The Framework pinned since Connectors PR 15 no longer requires the removed files. This change therefore follows that submodule update.
