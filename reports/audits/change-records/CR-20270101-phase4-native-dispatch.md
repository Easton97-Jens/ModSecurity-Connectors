# Change Record: CR-20270101-phase4-native-dispatch

**Language:** English | [Deutsch](CR-20270101-phase4-native-dispatch.de.md)

## Identity

| Field | Value |
| --- | --- |
| Change ID | CR-20270101-phase4-native-dispatch |
| Date (UTC) | 2027-01-01 |
| Base revision | `3abc283314f43d8827dd9060f8e42ec7fa86ad5c` |

## Motivation and problem statement

The connectors held up to 64 KiB of a response until Phase 4 had decided, and `off` only logged a late match on some hosts. The project owner decided that the connectors follow ModSecurity-nginx, extended only by the Phase 4 decision of its pull requests 464, 465 and 466. That decision needs no hold.

## Acceptance criteria

- No connector holds a response until Phase 4 has decided.
- Headers not sent yet: every mode answers with the status or redirect of the rule.
- Headers sent: `off` and `strict` end the response, `safe` completes it and logs the match.
- `SecResponseBodyLimitAction Reject` and engine errors end the response in every mode.
- `off` is the default and keeps inspection on.

## Implementation decision and rationale

- `msconnector_phase4_mode_ends_late_response()` in `common` holds the decision between `off`, `safe` and `strict` for all C connectors. `phase4_hold.h` is removed.
- NGINX, Apache, the lighttpd module and the lighttpd sidecar pass headers and body on at once. Only the last data waits for its own Phase 4 decision.
- HAProxy no longer keeps a response tail. A response that HAProxy has not sent yet is withdrawn and replaced by the answer of the rule. A native Reject ends the response at the limit instead of at its end.
- Traefik (native plugin) and Envoy (ext_proc) treat `off` like `strict` for a late match. The late-action default of the Envoy service is now `off`, and `late_action_policy` must equal `phase4_mode`.
- The NGINX directive `modsecurity_phase4_streaming_only` is removed, because it only switched the hold.
- The event log stays as it is. One line per intervention, as in PR 466, is not part of this change.

## Changed files

`common/include/msconnector/` and `common/src/`; the sources, capabilities and guides under `connectors/` for NGINX, Apache, lighttpd, HAProxy, Envoy and Traefik; `docs/connector-behavior-target.md`, `docs/phase4-mode-budget.md`, `docs/connectors/`, ADR-006, `docs/repository-concept.md`; `examples/`; `reports/connector-configuration-inventory.json`; each with its German version; this record pair.

## Commands executed

- `check-*` targets of the Framework (125) with the matching Framework change: same results as `main`.
- `make check-connector-parity` cases against real hosts in `off`, `safe` and `strict`: NGINX, Apache (HTTP/1.1 and HTTP/2), lighttpd (module and sidecar) and HAProxy (HTTP/1.1 and HTTP/2, 18 of 18 in each of six runs).
- Framework `live_matrix_run.py` with HTTP/1.1, h2c and h2: NGINX 144 of 144, Apache 144 of 144.
- `go build`, `go vet` and `go test -race` of the Envoy and Traefik modules with the Framework tests. One Traefik test, `TestConstructorReceiptSelectionMatchesIndependentGoldenVector`, fails the same way on `main`.

## Security impact

`off` is stricter: a late match now ends the response instead of only being logged. Short responses on hosts that send headers at once get no rule status any more, but an abort; the start of a response can therefore reach the client before Phase 4 matches. This is the decided behavior and that of ModSecurity-nginx. `safe` delivers the complete response after a late match, as before for committed responses.

## Runtime evidence

The runs above are local developer checks, not canonical evidence.

## Known limitations

- NGINX: a response with `Content-Length` can be delivered completely before its end is reported. Then the late abort is not visible to the client, only in the log. A short HTTP/1.1 response can end as a closed connection without any data.
- Envoy ext_authz and Traefik ForwardAuth cannot end a late response. They only log it and have no `strict` mode.
- HAProxy replaces an unsupported rule status, for example 418, with 500.
- The HAProxy SPOP companion path still applies Reject at the end of the response.
- HTTP/3 was not run.

## Remaining risks

- NGINX does not start while a configuration still contains `modsecurity_phase4_streaming_only`.
- The Envoy service does not start when `late_action_policy` and `phase4_mode` differ.

## Checks not run and rationale

Real Envoy and Traefik hosts were not run locally. Their Go tests cover the changed decisions.

## Final diff and review status

Reviewed as a complete diff. The Framework submodule is unchanged; the matching Framework revision needs its own submodule update before the hosted checks can pass.
