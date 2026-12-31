# Native target analysis with SonarQube Cloud

**Language:** English | [Deutsch](sonarqube-native-security.de.md)

The [native workflow](../.github/workflows/sonar-native-security.yml) analyzes
each declared native target with its own real compiler context and Sonar project.
It supplements the [broad Parent analysis](sonarqube-analysis.md). It does not
establish connector host behavior or production readiness.

## Targets and ownership

The workflow matrix defines the admitted target/project pairs. It includes
Apache, HAProxy HTX and SPOA, Envoy ext_proc, ext_authz and composite profiles,
NGINX, both lighttpd integrations, the Traefik engine and ForwardAuth services,
and the Common targeted evaluator. Each pair is checked before token access.
Another target's project is not a fallback. The broad guide lists all project
keys; the workflow remains authoritative for executable configuration.

Support code is a literal payload inventory in the pinned
[Framework analysis workflow](../modules/ModSecurity-test-Framework/.github/workflows/sonarqube.yml).
The Parent workflow materializes selected, hash-checked helpers in an external
directory. The Framework gitlink, event revision, workflow identity and support
mapping must agree. Keep those helpers out of the Parent source tree and retain
the explicit support/source-root separation.

## Build and capture

The SDK job builds the shared ModSecurity SDK from the selected source contract.
Its same-run archive carries the SDK and provenance used by the target jobs.
Restoration verifies archive identity, member paths, source revision and library
identity before reusing the fixed external prefix. MRTS is not recursively
initialized.

Each target captures successful real compiler invocations, their dependencies
and the declared object/archive/link graph. The exported compilation database
must match the complete selected Parent source closure. Included Parent headers
are checked against actual compiler dependencies. External host, SDK and
generated Go inputs remain build context rather than Parent source.

When a producer uses copied sources, it changes the compiler input before
execution and verifies the ordered include contents. Editing a captured
database afterward cannot substitute for that provenance. Targets keep separate
compilation databases, caches and scanner settings. Builds, captures and scanner
work stay outside the source checkout. A failed SDK producer or an incomplete
capture must stop dependent analysis.

## Scanner and credentials

The workflow runs for `main` pushes and admitted same-repository pull requests.
Checkouts use the exact analyzed revision, read-only permissions and disabled
credential persistence. The native PR context additionally binds the PR number
and head/base repository identities to the event.

`SONAR_TOKEN` is available only to the final, pinned official scanner Action.
Preparation and capture helpers do not receive it. The scanner Action commit,
CLI version and generated `native.properties` follow the checked-in contracts.
Generated settings bind the selected project, exact revision and validated
compilation database and request a terminal Quality Gate result.

CTU and taint settings describe requested analyzer behavior. Check the actual
server result for the current revision. Successful compilation, complete capture
or upload alone does not establish an analyzer or Quality Gate pass. Preserve
the existing bounds and gate waits when changing the workflow.

## Results and limitations

Keep actual run results and private diagnostics outside the repository. CI and
Sonar results qualify only their exact analyzed revision and target. An earlier
successful analysis does not qualify a changed source tree.

Header-only code without a captured consumer, external implementations,
unsupported formats and cross-language flows need their own applicable checks.
Build/capture checks do not replace runtime, transport, sanitizer or stability
checks. Report incomplete or unavailable checks explicitly.

Possible security findings first go to the maintainers' private reporting
channel. Public disposition or a related fix requires maintainer approval.
Scanner output, source payloads and private finding details must not be copied
into public workflow summaries or repository artifacts.
