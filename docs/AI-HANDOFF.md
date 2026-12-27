# AI handoff

**Language:** English | [Deutsch](AI-HANDOFF.de.md)

## Current task and scope

Snapshot: 2026-12-27. Execute the user's complete connector-development assignment and remove branch-local command-proxy and named analysis-service instructions. The overall assignment remains **IN PROGRESS**.

Parent branch: `ModSecurity-conectoren`, base `10aa688637ee15303e01e1c5cb53b003a8a153b2`. Framework branch: `master2`, base `2b9929b561e203a6cb82c7efed47536e565e8bf3`. Preserve other work in both checkouts. No push, merge, release or production deployment is authorized.

## Implemented and verified

- Removed the branch-local service policy, its routing/catalog/inheritance entries and command-rewriting hook. Independent CI checks remain applicable.
- Limited the structure validator to active control-plane inputs. Three regression methods pass; the archive/product-document regression failed before the fix.
- Enforced LF policy bytes and refreshed reviewed inheritance digests. Parent structure, Parent inheritance and the separate Framework inheritance check pass.
- Seven native Common/connector test programs pass in optimized and ASan/UBSan builds against libModSecurity 3.0.18: 14 successful executions. These are native unit results, not host acceptance.
- The Common benchmark and TSan harness pass for 1-16 threads, including event-chain validation. The optimized 16-thread round measured 9187.5 transactions/s; this is a Common measurement, not HTTP throughput.

## Work state and evidence

The local execution plan is `.codex/plans/20261227-connectors.md`. The local TODO inventory is `.codex/plans/20261227-todo-inventory.json`: 273 source checkbox entries, 103 open. Historical checked entries have not been reverified. See [the Change Record](../reports/audits/change-records/CR-20261227-autonomous-connector-start.md).

Isolated server work is under `/var/tmp/codex/ModSecurity-conector/runs/master-master-20261227-01a2b82e`. Preserve private logs and task-owned source snapshots. Framework changes and their evidence are recorded separately. Parent gitlink and MRTS remain unchanged.

## Remaining acceptance

Finish the six-host execution and inspect every result, then continue the per-connector backlog, P1-P4, compatibility, security review, performance, stability and practical documentation checks. Production readiness and final current-head CI acceptance remain unproven. Do not substitute native unit, inventory or static PASS results for those requirements.

The requested binding load/stability criteria are versioned in [production acceptance](production-acceptance.md): No CRS 1000 RPS / P95 50 ms / P99 100 ms / 128 in flight / 1 GiB; CRS PL1 300 RPS / P95 100 ms / P99 250 ms / 128 in flight / 2 GiB; 24-hour stability per logical profile at 100 RPS and up to 64 in flight. These HTTP/host targets have not been verified.
