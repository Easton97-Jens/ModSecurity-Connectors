# Change Record: CR-20270101-nginx-ended-requests

**Language:** English | [Deutsch](CR-20270101-nginx-ended-requests.de.md)

## Identity

| Field | Value |
| --- | --- |
| Change ID | CR-20270101-nginx-ended-requests |
| Date (UTC) | 2027-01-01 |
| Base revision | `3abc283314f43d8827dd9060f8e42ec7fa86ad5c` |

## Motivation and problem statement

ModSecurity-nginx 1.0.6 closed two security problems that the NGINX connector also has:

- GHSA-9mwg-4g8r-7jrf: NGINX runs the phases again for a denied request when an `error_page` or a `post_action` serves it. A `proxy_pass` there sent the denied request to the backend.
- GHSA-9f3j-c4wv-h6jg: when a header filter replaces a response with its own page, for example the 412 page for a failed `If-Match`, and the page cannot be written at once, the body of the replaced response followed without inspection.

The same release also keeps the regex captures of a location when `modsecurity_transaction_id` is evaluated, and shows rules the protocol of the client in a `post_action` pass.

The comparison with the upstream tests also found a defect of this connector: a request without a body got a 400 when an internal redirect brought it from a location with `modsecurity off` and a proxied response into a location with ModSecurity on.

## Acceptance criteria

- A request that the connector has ended does not reach a backend through a named location or a `post_action`.
- An `error_page` with a URI still serves the page, but without the request body.
- Only `modsecurity off` in the location itself or in an enclosing location passes the request on.
- No data follows the end of a response.

## Implementation decision and rationale

- The transaction records the status that ended the request. The access handler and the precontent handler end the request again with that status. A new rewrite handler marks a request that enters a named location, so that `rewrite`, `if` and `try_files` do not lose it.
- The body filter records that the last buffer was passed on and drops everything after it.
- An `error_page` for a broken upstream response is not a decision of the connector and can still name a fallback location.
- A request body counts as unfinished only while NGINX still expects data. NGINX leaves the value -1 for a request without a body.
- The captures are saved before the transaction identifier is evaluated and restored afterwards.
- The behavior and the configuration rules are those of ModSecurity-nginx 1.0.6. The code is adapted to the separate transaction of each policy in this connector.

## Changed files

`connectors/nginx/src/`: access handler, body filter, header filter, module, common header and Phase 4 error helper; the NGINX guide in both languages; this record pair.

## Commands executed

- Upstream test suite of ModSecurity-nginx 1.0.6 against NGINX 1.31.2 and libModSecurity 3.0.19. Failed tests before and after:

| Test file | Before | After |
| --- | --- | --- |
| `modsecurity-denied-request-served-again.t` | 24 | 0 |
| `modsecurity-denied-request-served-again-h2.t` | 9 | 0 |
| `modsecurity-response-body-after-last-buf.t` | 11 | 0 |
| `modsecurity-transaction-id-captures.t` | 7 | 0 |
| `modsecurity-post-action-protocol.t` | 8 | 1 |
| `modsecurity-post-action-http-version.t` | 5 | 0 |
| `modsecurity-redirect-location-rules.t` | 11 | 3 |

- No other file of the suite has more failures than before.
- All `check-*` targets of the Framework at pull request 18: same results as on the base revision.
- 187 NGINX test modules of the Framework: same results as on the base revision, except one more error in `test_nginx_intervention_url_ownership`. That module already fails on the base revision and is not part of CI. It searches for the literal text `if (r->header_sent)`, which is now a helper that also handles `post_action`.

## Security impact

Both problems above are closed for the NGINX connector. A named `error_page` location that serves a page with a content handler, for example a static file, now answers with the built-in page. It needs `modsecurity off` in that location to keep its own page. A `return` in the named location still answers.

## Runtime evidence

The runs above are local developer checks, not canonical evidence.

## Known limitations

- `modsecurity-post-action-protocol.t`: an HTTP/0.9 request is rejected earlier, because the connector requires a `Host` header.
- Other files of the upstream suite still differ. They are outside this change.

## Remaining risks

The NGINX static build and HTTP/3 were not run.

## Checks not run and rationale

Hosted checks run with the pull request.

## Final diff and review status

Reviewed as a complete diff. The Framework submodule is unchanged.
