# Common behavior of all connectors

**Language:** English | [Deutsch](connector-behavior-target.de.md)

Every connector should answer the same request in the same way. This page is the
target for that work. The [profile overview in the README](../README.md#choose-profile)
and the linked connector guides explain the integration boundaries. Execution
results belong outside the repository; the
[readiness guide](../reports/current/readiness.md) explains how to assess them.

## Scope

The target applies to these profiles:

`apache`, `nginx`, `haproxy-htx`, `envoy-ext-proc`, `traefik-native-uds`,
`lighttpd-patched`, `lighttpd-stock`

Envoy meets the target with `envoy-ext-proc` and Traefik with `traefik-native-uds`.
`envoy-ext-authz` and `traefik-forwardauth` are limited variants. They block in
phases 1 to 3, but cannot abort a late response. Therefore they have no `strict`
mode, only log a late match in `off`, and do not change the status of a
response in Phase 4. Use the full variants where all connectors must behave the
same.

`haproxy-spoe-spop` is being removed.

## Rules and responses

"Backend" states whether the request may reach the application.

| Situation | `off` | `safe` | `strict` | Backend |
| --- | --- | --- | --- | --- |
| No rule matches | Complete original response | Complete original response | Complete original response | Yes |
| Phase 1 or 2 denies | Status of the rule | Status of the rule | Status of the rule | No |
| Phase 1 redirects | Status and target of the rule | Status and target of the rule | Status and target of the rule | No |
| Phase 3 denies or redirects | Status and target of the rule | Status and target of the rule | Status and target of the rule | Yes |
| Phase 4 denies or redirects, response headers not sent yet | Status and target of the rule | Status and target of the rule | Status and target of the rule | Yes |
| Phase 4 denies or redirects, response headers already sent | Response is cut off | Complete response, match is logged | Response is cut off | Yes |
| `SecResponseBodyLimitAction Reject` or an engine error, response headers already sent | Response is cut off | Response is cut off | Response is cut off | Yes |

No connector holds a response back until Phase 4 has decided. Phase 4 runs at the end
of the response, so the headers of most responses are already sent by then. Whether a
short response still gets the status of the rule depends on the host: some hosts pass
a short response on in one piece, others send its headers at once.

"Cut off" means that HTTP/1 closes the connection, while HTTP/2 and HTTP/3 end only the
affected stream. Other streams of the connection continue. If the last data of a
response with `Content-Length` was already delivered before its end was reported, the
client has the complete response, and only the log shows the match.

A request body that is sent without a length is handled like one with
`Content-Length`. `HEAD` returns the status of the application.

`off` is the default. It does not switch inspection off, and a late match ends the
response as in `strict`. The behavior follows
[ModSecurity-nginx](https://github.com/owasp-modsecurity/ModSecurity-nginx), extended by
the Phase 4 decision of its pull requests
[464](https://github.com/owasp-modsecurity/ModSecurity-nginx/pull/464),
[465](https://github.com/owasp-modsecurity/ModSecurity-nginx/pull/465), and
[466](https://github.com/owasp-modsecurity/ModSecurity-nginx/pull/466).

## Phase 4 log

Each connector can log its Phase 4 matches and decisions. Every match gives an entry with
the rule ID, in all three modes and also when the response was already delivered. In a
separate log, an entry is one JSON line.

The operator chooses the destination for each connector:

| Destination | Result |
| --- | --- |
| Separate log | The connector writes the lines to its own file |
| General log | The matches appear in the normal log of the host |
| Off (default) | No Phase 4 log |

The choice changes only the log. The connector decides the same way with every
destination.

## Limits that every profile must reach

| Property | Target |
| --- | --- |
| Request body | 1 MiB passes. A lower host default has to be raised in the example. |
| Request headers | 90 additional headers pass |
| Simultaneous requests | 120 requests of one second each all succeed |

These are minimum values. A host may allow more. The status for a request above
a limit is not unified yet: today it is `413`, `500` or `503`, depending on the host.

## Protocols

| Protocol | Target | Exception |
| --- | --- | --- |
| HTTP/1.1 | All profiles | None |
| HTTP/2 | All profiles | None |
| HTTP/3 | NGINX, HAProxy, Envoy, Traefik | Apache httpd and lighttpd |

Neither Apache httpd nor lighttpd has HTTP/3 in a release (as of 25 December
2026). For Apache there is an
[external module that its developers call experimental](https://codeit.guru/apache-http3-pr-699-mpm-quic-backport-2-4-68/).
The lighttpd developers describe HTTP/3 as
[planned but not ready](https://redmine.lighttpd.net/boards/3/topics/9787).
A connector cannot add a protocol that its host lacks. Where clients need
HTTP/3 with these hosts, a proxy with HTTP/3 has to run in front of them.

## Check a connector

The Framework contains the target in machine-readable form and compares a
running host with it. Start the host with the Framework rules
`tests/rules/no-crs-baseline.conf` and a loopback port as its upstream, then run
this command in the Framework:

```sh
make check-connector-parity PARITY_PROFILE=nginx PARITY_MODE=strict \
  PARITY_URL=http://127.0.0.1:8080 PARITY_BACKEND_PORT=8081
```

The result is a developer check. It is not canonical runtime evidence.
