# SonarQube Cloud CI analysis

**Language:** English | [Deutsch](sonarqube-analysis.de.md)

The CI workflows and project properties define repository analysis. Read their
exact committed versions together with the Framework gitlink and the workflow
payload contract. A project key, an earlier analysis or a successful upload does
not replace those source identities or the required current-head Quality Gates.

## Configuration and ownership

| Source | Responsibility |
| --- | --- |
| [Parent Sonar workflow](../.github/workflows/sonarqube.yml) | Complete Parent scope under the separate C++17, C++20 and C++23 project/profile pairs. |
| [Parent native workflow](../.github/workflows/sonar-native-security.yml) | Independent native target builds, capture, exact target scope and scanner gates. |
| [Parent project properties](../sonar-project.properties) | Broad Parent source/test classification, root exclusions and coverage policy. |
| [Framework Sonar workflow](../modules/ModSecurity-test-Framework/.github/workflows/sonarqube.yml) | Framework analysis, reviewed support payloads and the frozen diagnostics contract. |
| [Framework project properties](../modules/ModSecurity-test-Framework/sonar-project.properties) | Independent Framework source/test classification and exclusions. |
| [Passive wrapper source](../modules/ModSecurity-test-Framework/.github/workflows/sonar-trusted-runtime-v2.yml) | Data-only source for the separately reviewed immutable Node runtime. |

Sonar-specific helper sources belong to the Framework workflow's literal
`FILES` payload inventory. The workflow materializes selected, hash-checked
helpers into an external support checkout at the exact selected Framework
revision. The analyzed source checkout remains untouched. `TEST_ROOT`,
`FRAMEWORK_ROOT` and `PYTHONPATH` select support code only for helper calls;
`CONNECTOR_ROOT` and explicit source-root arguments still identify the real
analysis inputs. Support mappings do not create aliases in the canonical source
map or authorize a different source revision.

## Projects and gates

Project keys are exact configuration identities. The broad Parent and Framework
projects are separate from the native target projects.

| Profile | Project key | Gate role |
| --- | --- | --- |
| Parent C++17 | `Easton97-Jens_ModSecurity-Connectors` | Required broad Parent analysis. |
| Parent C++20 | `Easton97-Jens_ModSecurity-Connectors_cpp20_advisory` | Separate advisory analysis; retains the complete Parent scope. |
| Parent C++23 | `Easton97-Jens_ModSecurity-Connectors_cpp23_advisory` | Separate advisory analysis; retains the complete Parent scope. |
| Framework | `Easton97-Jens_ModSecurity-Connector-Tests` | Independent Framework analysis and gate. |

The Parent matrix binds each standard to its exact project. Only C++20 and
C++23 are advisory; the matrix keeps independent execution and the scanner still
waits for the selected project's gate. Advisory status does not authorize
routing a profile to C++17, omitting its analysis or changing its source scope.

The native workflow binds these twelve target/project pairs exactly:

| Native target | Project key |
| --- | --- |
| `traefik-engine-service` | `Easton97-Jens_ModSecurity-Connectors_native_traefik_engine_service` |
| `haproxy-spoa-runtime` | `Easton97-Jens_ModSecurity-Connectors_native_haproxy_spoa_runtime` |
| `apache-native-module` | `Easton97-Jens_ModSecurity-Connectors_native_apache_native_module` |
| `haproxy-htx` | `Easton97-Jens_ModSecurity-Connectors_native_haproxy_htx` |
| `envoy-ext-proc` | `Easton97-Jens_ModSecurity-Connectors_native_envoy_ext_proc` |
| `envoy-composite` | `Easton97-Jens_ModSecurity-Connectors_native_envoy_composite` |
| `lighttpd-patched-module` | `Easton97-Jens_ModSecurity-Connectors_native_lighttpd_patched_module` |
| `nginx-dynamic-module` | `Easton97-Jens_ModSecurity-Connectors_native_nginx_dynamic_module` |
| `lighttpd-stock-sidecar` | `Easton97-Jens_ModSecurity-Connectors_native_lighttpd_stock_sidecar` |
| `envoy-ext-authz` | `Easton97-Jens_ModSecurity-Connectors_native_envoy_ext_authz` |
| `traefik-forwardauth` | `Easton97-Jens_ModSecurity-Connectors_native_traefik_forwardauth` |
| `common-targeted-evaluator` | `Easton97-Jens_ModSecurity-Connectors_native_common_targeted_evaluator` |

Native targets retain strict scanner/gate failures. The binding check runs before
token access and rejects unknown or cross-swapped target/project pairs. Native
analysis does not replace the broad Parent or independent Framework analysis.

## Source and test scope

The Parent properties explicitly classify `sonar.sources=.` and `sonar.tests=.`,
with Python and Go test patterns in `sonar.test.inclusions`. Root `modules/**`
and `reports/**` are excluded from both categories. Nested paths such as
`ci/evidence/reports` and `connectors/*/build` remain in scope. SCM ignore rules
must not silently remove scoped files. Do not replace these definitions with a
blanket `tests/**` exclusion or classify the C/C++ fixture sources out of the
analysis.

The Framework properties define their own source/test patterns. Git metadata,
the independent `tools/MRTS/**` tree and root `reports/**` are excluded there.
A Parent fixture used to construct Framework compiler context remains a separate
repository and revision; its presence does not merge the two project scopes.

Coverage is outside these analysis acceptance criteria through the explicit
`sonar.coverage.exclusions=**` settings. That setting concerns coverage; it does
not authorize source exclusions or remove independent CI and test requirements.
Interpreter and toolchain choices come from each workflow and its own version
sources. Analyzer properties do not attest the installed interpreter, analyzer
execution or the current Cloud result.

## C/C++ compiler context and variants

The broad Parent profile uses its declared CFamily AutoConfig contract. The
`reportingCppStandardOverride` value follows the selected standard, while real
include context comes from the source-bound native-context payload. A reporting
standard override does not reconstruct host compiler flags, configured headers
or a linked program. Arbitrary branch/PR arguments, fabricated compiler rows,
guessed global defines and generated-header substitutes are not permitted.

Native target analysis uses successful real compiler invocations and the
validated translation-unit/header closure for that target. SDK identity,
compiler identity, source revision, configuration, object/archive inputs, link
graph and transferred build artifacts remain separate provenance checks. An
import-eligible manifest must match the exact target and revision, retain the
expected Parent input paths and not be marked development-only. External
upstream and Go-generated translation units can provide verified build context;
they do not broaden the declared Parent source scope or replace Go analysis.

Preserve independent host, protocol, ABI and compile variants. Do not combine
incompatible builds into one apparent program, import a partial database as
complete context or erase copied-source provenance. The generated
`native.properties` binds the exact target project and compiler database.
`project.settings` and `sonar.projectBaseDir` are not combined by this contract;
the scanner runs at the verified checkout root with the validated settings.

Native settings request taint and CTU analysis with their source-defined bounds,
cache and resource limits. A configured request does not prove that the server
executed that analyzer or that every target has complete cross-unit coverage.
The Framework workflow constructs its own declared native compiler context;
Parent build context is not a substitute for Framework source coverage.

## Revision and trust boundaries

Parent and Framework analysis use the exact event revision. Same-repository PR
guards, read-only job permissions and disabled checkout credential persistence
remain required. Forks, arbitrary refs and unrelated repository identities are
not alternate routes for a token-bearing scan. Native PR settings additionally
bind the head revision, head/base repository identities and positive integral
PR number to the actual event.

The Parent authenticates the committed Framework gitlink before selecting
Framework code. The support checkout must name the same revision and satisfy
the existing clean-tree and path checks before materialization. Code and
workflow data used by the frozen provider come from that committed identity,
not a candidate directory or the caller's working directory.

The private wrapper is loaded from a separately reviewed immutable commit. Its
workflow bytes, metadata and executable source each have an exact hash; the
current runtime role remains a singleton. The historical passive predecessor
is data history, not an accepted runtime fallback. Node selection, tokenless
loading and the late token-bearing scanner step remain one complete checked
sequence. Changing an upstream pin, runtime profile or payload requires its
corresponding contract review and coherent source bindings.

## Privacy and evidence

`SONAR_TOKEN` belongs only to the exact final scanner step. It is not a global,
job or helper environment value. Preserve bounded private diagnostics, private
capture/cache directories, explicit source roles and existing cleanup behavior.
Raw scanner output, credentials and unreviewed finding details must not be
replayed into public workflow messages or repository artifacts.

Potential security findings, including uncertain cases, go first through the
maintainers' private reporting channel. Wait for maintainer feedback and
approval before publishing a finding or related fix in a PR, issue, comment,
commit, branch or artifact.

Keep actual run, host, CI and benchmark results in external run artifacts with
their source identities. Repository documentation contains configuration,
source definitions, normative fixtures and acceptance criteria. A clean Secrets
result, unit success, compiler capture, upload completion or an older green
analysis does not establish a current passing Quality Gate.

## Reviewing a change

1. Review the exact workflow, properties, Framework gitlink and selected payload
   identities together. Retain the complete intended source and variant scope.
2. Check preparation/capture eligibility, target/project pairs and explicit
   source/output roots before admitting compiler data or starting the scanner.
3. Preserve the step-local token, immutable runtime/provider sequence and
   source-defined scanner arguments. Do not obtain a passing result by weakening
   rules, gates, tests, coverage policy or source definitions.
4. Check the terminal scanner/server outcome and required gates for the exact
   current PR head or push revision. Pending, stale, failed or inaccessible
   results do not satisfy that requirement.
5. Keep external evidence bound to that source identity. Server-side architecture
   changes require a separate current-model diff and authorized request; project
   properties and workflow YAML are not a server architecture PATCH body.

[Native target analysis details](sonarqube-native-security.md) describe the
source and capture contract of each native profile. Read current results
from the corresponding CI run for the verified commit.
