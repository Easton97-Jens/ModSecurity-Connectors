# HAProxy examples

**Language:** English | [Deutsch](README.de.md)

Choose native HTX or SPOE/SPOP with its native HTX response companion. Both
require the patched HAProxy filter parser. These references cover HTTP/1.1.

## Files

| Layout | Native HTX | SPOE/SPOP with response companion |
| --- | --- | --- |
| `off` | [haproxy-htx.cfg](off/haproxy-htx.cfg) | [bundle](spoe-spop/off/) |
| `safe` | [haproxy-htx.cfg](safe/haproxy-htx.cfg) | [bundle](spoe-spop/safe/) |
| `strict` | [haproxy-htx.cfg](strict/haproxy-htx.cfg) | [bundle](spoe-spop/strict/) |
| `all` | [haproxy-htx.cfg](all/haproxy-htx.cfg) | [bundle](spoe-spop/all/) |

`off` is the default and cuts off a response that has already started, like
`strict`. `all` exposes the complete
configuration and selects the accepted `phase4-mode strict` value.

## Values to adapt

Set `rules-file`, listener, upstream, and connect/client/server timeouts for the
installation. The references use `127.0.0.1:8080`, `127.0.0.1:8081`, and
`/etc/modsecurity/no-crs-baseline.conf`. Body access, inspection limits, and
limit actions belong in engine rules. Syntax, defaults, and route-specific
settings are in the generated [configuration reference](configuration-reference.md).

For native `safe`, `strict`, and `all`, create the configured
`request-spool-dir` before startup. Use an absolute directory on a Linux
filesystem supporting `O_TMPFILE`, owned and writable by the HAProxy worker,
with mode `0700`. For example, adapt the account and path before running:

~~~sh
install -d -o haproxy -g haproxy -m 0700 /var/lib/haproxy/modsecurity-spool
~~~

The host pins the directory and uses anonymous `0600` replay files. Buffered
requests keep headers and body from the upstream until P2 allows them; a full
HTX channel is drained to the file, rather than treated as a body-size error.
`request-spool-limit` defaults to 67108864 bytes per request and accepts
1..1073741824 bytes. Exhausting this separate storage budget returns 413;
real IO failures remain errors. Configure native engine limits independently.
Budget active uploads, file descriptors, and filesystem quotas; there is no
aggregate reservation and synchronous disk IO can stall a worker. For a
chroot or a changed worker identity, verify actual file creation under that
identity. Streamed and SPOP routes do not gain this direct request gate.

## Profiles

### DetectionOnly profile

[detection-only/haproxy-htx.cfg](detection-only/haproxy-htx.cfg) keeps the filter
active and uses [DetectionOnly rules](rules/detection-only.conf), which evaluate
and log matches while suppressing disruptive engine actions.

### Disabled profile

[disabled/haproxy-htx.cfg](disabled/haproxy-htx.cfg) omits the native filter.
With the filter active, [rules/engine-off.conf](rules/engine-off.conf) disables
engine evaluation through `SecRuleEngine Off`.

## P1--P4 semantics and topology

| Phase | Native HTX | SPOE/SPOP solution |
| --- | --- | --- |
| P1 | Request headers to engine | SPOE request message to SPOP agent |
| P2 | Request body and EOS to engine | Bounded buffered `req.body` to agent |
| P3 | Response headers to engine | HTX companion claims opaque MRC1 handle over private UDS |
| P4 | Response chunks and EOS to engine | HTX companion sends bounded chunks and exactly one EOS |

Safe records every valid P4 rule intervention as log-only, including small,
empty, and header-only responses. Native errors and body limits remain failures.
The SPOE request route retains its host buffering and frame limits.

## Strict profile boundary <a id="strict-profile-boundary"></a>

The filter forwards response data as it arrives and decides P4 at the end of the
response. In `off` and `strict`, a deny after the response has started aborts it.
HTTP/1.1 must close the connection; HTTP/2 must reset that stream and
preserve independent streams. Already delivered bytes cannot be recalled.
Native reset codes may cause clients to retry, so do not equate an abort with
exactly-once application processing. Validate the selected transport/profile;
these controls do not qualify HTTP/3, SSE, gRPC, or the SPOP response companion.

## SPOE/SPOP response-companion solution

Each bundle contains `haproxy.cfg`, `spoe.cfg`, and `spoa-agent.conf`. Adapt the
private socket and log paths together with the process identity.

| Parameter | Reference value |
| --- | --- |
| `tune.bufsize` / `max-frame-size` | 65536 / 65532 |
| `response-body-timeout` / `spoe-timeout` | 2000 / 2000 ms |
| `max-transactions` / `worker-count` | 256 / 16 |
| `maxconn` of the agent server | 8 |
| `response-companion-uid/gid` | 1000 / 1000, matching agent identity |

`response-companion=native-htx`, private UDS, matching UID/GID, bounded frames,
EOS, and timeouts are mandatory startup requirements. Correlation or companion
failure is fail-closed with cleanup. Only opaque handles cross the UDS.

## No-CRS rules

Install a reviewed copy of the [No-CRS baseline](../../modules/ModSecurity-test-Framework/tests/rules/no-crs-baseline.conf)
at the configured rules path. IDs `1100001`, `1100101`, `1100201`, and `1100301`
correspond to P1, P2, P3, and P4. See the
[shared rule guide](../common/rule-examples.md).

## SPOE/SPOP compatibility material

The historical [request-only](compatibility-spoe/haproxy-request-only.cfg) and
[response-header](compatibility-spoe/haproxy-response-headers.cfg) illustrations
use [SPOE mapping](compatibility-spoe/spoe-modsecurity.conf) and
[SPOA process settings](compatibility-spoe/modsecurity-agent.conf).
Response-body controls are disabled with `response-body-timeout=0`.
The [legacy strict-abort sample](compatibility-spoe/legacy-phase4-strict-abort.cfg)
is disabled. Use the response-companion bundles above for P3/P4 body handling.

For compatibility files, align the SPOP backend with agent `listen`, group and
returned-variable names with enforcement expressions, and all rules/log paths.
The sample SPOP endpoint is `127.0.0.1:12345`. Retain frame bounds and protect
metadata logs. Detailed fields are in the configuration reference.

## Validation

After adapting the selected files, use the installed patched host checker.

~~~sh
haproxy -c -f /etc/haproxy/haproxy.cfg
~~~

Select the actual installed configuration path. Runtime enforcement requires
profile-specific traffic evidence. See the
[HAProxy connector guide](../../connectors/haproxy/README.md) and
[examples index](../README.md).

`haproxy -c` checks syntax but does not execute the filter's lifecycle startup
callback. Spool-directory permissions and anonymous-file support are checked
when the patched process actually starts. Verify startup and worker file access
in the intended service/chroot context before routing traffic.
