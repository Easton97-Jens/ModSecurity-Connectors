# ModSecurity Connectors

**Language:** English | [Deutsch](README.de.md)

This independent repository continues the multi-connector work from
[ModSecurity-conector](https://github.com/Easton97-Jens/ModSecurity-conector).
The current `main` branch is a development snapshot: integration checks,
generated inventories, and CI migration are still in progress. This snapshot
does not constitute production acceptance. The matching test framework lives in
[ModSecurity Connector Tests](https://github.com/Easton97-Jens/ModSecurity-Connector-Tests)
and is pinned by the submodule commit.

Connect libModSecurity to Apache, NGINX, HAProxy, Envoy, Traefik, or lighttpd.
This repository supplies the host integrations, shared runtime, configuration
examples, build orchestration, and tools for checking their behavior. The
ModSecurity engine evaluates the rules; each connector supplies the host data
and translates an engine decision into an action the host can perform.

**New to the project?** Read [Getting started](docs/getting-started.md), then
choose a host in [Examples](examples/README.md). **Updating an existing setup?**
Read [Migration and current behavior](docs/migration.md) before reusing an old
configuration: connector-owned request/response body-size options have been
removed, and the standard test selection has changed.

## On this page

- [How the components fit together](#architecture)
- [Choose a host and profile](#choose-profile)
- [Prerequisites and quick start](#quick-start)
- [Configure and start a profile](#configure-profile)
- [Build and test commands](#commands)
- [Body inspection and Phase 4](#body-inspection)
- [Troubleshooting](#troubleshooting)
- [Repository map](#repository-map)
- [Documentation](#documentation)

## How the components fit together <a id="architecture"></a>

The host receives HTTP traffic and supplies request and response data to its
connector. The connector translates that data into libModSecurity transactions
and applies the engine's decision using the host's available APIs. The shared
`common/` code provides reusable runtime contracts; each integration retains its
own host lifecycle, buffering, error handling, and configuration.

```mermaid
flowchart LR
    Client <--> Host["HTTP host / proxy"]
    Host <--> Upstream["Upstream application"]
    Host <--> Adapter["Module, filter, plugin or local service"]
    Adapter <--> Engine["libModSecurity + rules"]
    Tests["ModSecurity Connector Tests"] -. "test traffic and assertions" .-> Host
```

The diagram describes responsibilities. Native modules and filters execute
inside their host; other profiles use a local service, Unix socket, or gRPC.
Choose the deployment topology before configuring service users, socket access,
listeners, and process supervision. A response observer or companion is an
explicit part of the profiles that require it.

| Repository or component | Responsibility |
| --- | --- |
| [ModSecurity Connectors](https://github.com/Easton97-Jens/ModSecurity-Connectors) | Productive modules, filters, plugins, services, shared runtime, build entrypoints, and deployment examples |
| [ModSecurity Connector Tests](https://github.com/Easton97-Jens/ModSecurity-Connector-Tests) | Reusable cases, test adapters and harnesses, provisioning for tests, selection, normalization, and validation |
| libModSecurity | Rule parsing, transaction evaluation, body-inspection policy, and engine decisions |
| Host application | HTTP transport, host limits, request/response lifecycle, and execution of supported host actions |

The Framework is a separately versioned Git submodule. Its checkout path remains
`modules/ModSecurity-test-Framework`, even though its remote repository is now
named `ModSecurity-Connector-Tests`. Existing Go module paths, Python package
names, profile IDs, and origin/license records retain their established names.
Use the revision selected by the Parent gitlink when reproducing a checkout.

Recorded runtime, load, benchmark, and stability measurements belong in external
run artifacts. Versioned documentation describes interfaces, configuration
limits, and reproducible procedures. Runtime evidence is selected explicitly
from an external run directory.

## Choose a host and profile <a id="choose-profile"></a>

There are six host families and ten logical connector profiles. A profile is a
particular integration topology, not a guarantee that every protocol or late
intervention is supported.

| Host family | Logical profiles | Where to begin |
| --- | --- | --- |
| Apache | `apache` | [Guide](docs/connectors/apache.md) / [Examples](examples/apache/README.md) |
| NGINX | `nginx` | [Guide](docs/connectors/nginx.md) / [Examples](examples/nginx/README.md) |
| HAProxy | `haproxy-htx`, `haproxy-spoe-spop` | [Guide](docs/connectors/haproxy.md) / [Examples](examples/haproxy/README.md) |
| Envoy | `envoy-ext-proc`, `envoy-ext-authz` | [Guide](docs/connectors/envoy.md) / [Examples](examples/envoy/README.md) |
| Traefik | `traefik-native-uds`, `traefik-forwardauth` | [Guide](docs/connectors/traefik.md) / [Examples](examples/traefik/README.md) |
| lighttpd | `lighttpd-patched`, `lighttpd-stock` | [Guide](docs/connectors/lighttpd.md) / [Examples](examples/lighttpd/README.md) |

Direct/native routes and authorization routes are not interchangeable.
SPOE/SPOP, ext_authz, and forwardAuth need their documented response companion
or observer for response phases. That companion does not remove the request
sampling/buffering limits of the authorization route. Patched-native lighttpd
and its Stock sidecar are separate solutions, not fallback modes.

The [connector index](docs/connectors/README.md) distinguishes logical profile
IDs, root lifecycle profile names, and recorded integration modes. See the
[body-inspection matrix](docs/body-inspection-review-matrix.md) for the actual
boundaries of all ten profiles.

## Quick start <a id="quick-start"></a>

To build only the connector for your existing proxy, use the
[manual compiler and integration instructions](docs/build/manual-components.md).
They cover all six proxy families without the internal builder or test Framework.

Use Git, Make, and the prerequisites documented in the [build guide](docs/build/README.md).
Toolchain and Framework revisions are selected by the checked-in
[version-pin contract](docs/reference/version-pins.md), not by the newest
version available on the machine.

### Prerequisites

The commands below use a Linux/POSIX shell. Native builds need the compiler,
headers, libraries, and host sources documented for the selected connector.
Go-based components also need the pinned Go toolchain; native engine bindings
need a matching libModSecurity SDK and library at build and runtime. Service
profiles need the documented host executable and local service topology.

| Work | Required inputs |
| --- | --- |
| Repository and documentation checks | Git, Make, the selected Python interpreter, and the Framework's matching dependency environment |
| C/C++ module or filter builds | The selected compiler, host development headers/sources, and libModSecurity headers/libraries |
| Go plugins or services | The selected Go toolchain and module dependencies; native bindings additionally need the SDK/linker environment |
| Runtime tests | Prepared host and connector binaries, rules, writable external directories, and the selected profile's network/socket prerequisites |

Keep the Parent and Framework Python environments separate unless a reviewed
compatibility contract explicitly permits sharing them. Delegated Parent targets
can prepare their managed environment through `make python-env`. The complete
[variable reference](docs/reference/variables.md) explains prepared-interpreter
overrides and automatic tool preparation.

### Clone and prepare private output directories

Use a new run directory outside the checkout for generated output. The example
sets explicit paths so builds, temporary files, logs, and evidence stay together.

```sh
git clone --recurse-submodules https://github.com/Easton97-Jens/ModSecurity-Connectors.git
cd ModSecurity-Connectors

umask 077
export RUNNER_TEMP="$(mktemp -d /var/tmp/modsecurity-connectors.XXXXXX)"
export PYTHON_ENV_ROOT="$RUNNER_TEMP/python"
export BUILD_ROOT="$RUNNER_TEMP/build"
export TMP_ROOT="$RUNNER_TEMP/tmp"
export LOG_ROOT="$RUNNER_TEMP/logs"
export EVIDENCE_ROOT="$RUNNER_TEMP/evidence"
export RUNTIME_REPORT_OUTPUT_ROOT="$RUNNER_TEMP/reports"
mkdir -p "$BUILD_ROOT" "$TMP_ROOT" "$LOG_ROOT" "$EVIDENCE_ROOT" "$RUNTIME_REPORT_OUTPUT_ROOT"

make check-framework
make check-active-inventory
make quick-check
```

For an existing clone without its submodules, first run
`git submodule update --init --recursive`. `FRAMEWORK_ROOT` normally points to
`modules/ModSecurity-test-Framework`; only override it with a trusted matching
checkout.

`EVIDENCE_ROOT` holds raw evidence. `RUNTIME_REPORT_OUTPUT_ROOT` selects the
generated runtime reports consumed by report refresh and strict validation.
Create this directory explicitly with mode `0700`; report commands require it
to remain outside both source checkouts.

`make check-active-inventory` validates the complete selected test inventory
without starting tests. `make quick-check` runs static checks and admitted
functional subsets. Neither command qualifies every host/profile for deployment.
`make test` executes the active selection and needs its real compiler, SDK, and
host prerequisites. Missing prerequisites must not be disguised as a pass.

`make check-framework` checks the Framework's presence. Inspect
`git submodule status --recursive` as well when diagnosing a revision mismatch;
presence alone does not establish that the expected revision is checked out.
The new repository's CI and generated-input migration are still in progress,
so these commands are validation entrypoints rather than a promise that this
development snapshot passes every contract.

## Configure and start a profile <a id="configure-profile"></a>

1. Select the logical profile and read its guide and example README. For HAProxy
   and lighttpd, distinguish the patched/native host from the separate stock or
   agent topology. For Envoy and Traefik, distinguish the direct processing route
   from the authorization route and its required response component.
2. Build or prepare the exact host, connector, and engine versions required by
   that profile. For NGINX, the documented entrypoints are `make build-nginx`
   and `make check-config-nginx`; other profiles have their own build guide.
3. Copy the chosen example into a deployment-specific configuration directory.
   Adapt module/binary paths, upstream endpoints, listeners, rules paths, service
   users, private sockets, and log destinations before starting services.
4. Configure rule-engine behavior in the rules file and host behavior in the
   host configuration. Set the profile's supported Phase-4 mode explicitly.
   `all` denotes an example layout, not a runtime mode.
5. Run the host's configuration test with the actual module and service paths.
   For service profiles, verify the documented startup order and service/socket
   access before sending requests.
6. Exercise an allowed request and a deterministic blocking rule through the
   host, inspect the matching transaction evidence, and then run the selected
   profile's documented tests. Keep results bound to that build and revision.

| Configuration layer | Typical contents | Where to start |
| --- | --- | --- |
| Host configuration | Module/plugin activation, routing, listeners, upstreams, native host limits | [Example bundles](examples/README.md) and the selected connector guide |
| Connector or local service | Engine connection, private socket/service address, logging, supported late action | The matching profile's example and reference |
| Engine rules | `SecRuleEngine`, body access, inspection limits, audit settings, rules, and optional CRS includes | [Configuration reference](docs/configuration.md) and the selected rules example |

The rule files and host configurations are separate parsers. In an engine rule
file, enable optional rule/CRS includes only after their targets exist; adapt
the example's documented `Include` lines to the deployment. Do not copy a host
configuration directive into a ModSecurity rules file.

## Commands by task <a id="commands"></a>

Run commands from the repository root. The root `Makefile` is the command
reference; the linked guides describe prerequisites and outputs.

| Task | Command or guide | What the result establishes |
| --- | --- | --- |
| Check the checkout | `make quick-check` | Static contracts and the selected functional subsets |
| Check test selection without execution | `make check-active-inventory` | Admission of the complete active inventory |
| Run the standard test selection | `make test` | Results for the cases actually selected and executed |
| Build a selected integration | `make build-nginx` | Build success for that route, not traffic behavior |
| Validate host configuration | `make check-config-apache` | Configuration loading, not P1–P4 runtime proof |
| Check documentation pairing and links | `make check-bilingual-docs` / `make check-doc-links` | Documentation consistency |
| Interpret a recorded run | [Testing and evidence](docs/testing-and-evidence.md) | The exact profile, rules, run ID, artifacts, and limitations |

Normal local and CI tests use one authority:
[config/testing/active-cases.json](https://github.com/Easton97-Jens/ModSecurity-Connector-Tests/blob/main/connector_suite/config/testing/active-cases.json). The
100-case core ceiling and the separately authorized guarded offline Python
exception are distinct counts; the exception does not add connector E2E cases.
Use the inventory and its admission output for the selected counts instead of
assuming a command name means complete coverage.

Full-lifecycle campaigns are specialist work, not the default next step. They
require a separate current authorization and `ON_DEMAND_TESTS=1`. The flag is
not a general bypass and does not reopen closed I12 work. Protected NGINX host
checks retain their separately controlled exact-head execution boundary.

### Read the result at the layer that was exercised

| Validation layer | What to inspect |
| --- | --- |
| Static/documentation | Contracts, links, paired documentation, and source/configuration structure |
| Inventory admission | Exact selected IDs, input bindings, profiles, and prerequisites |
| Native or language unit tests | The exercised library/package and its actual test results |
| Host configuration | Whether the selected host loads the actual configuration and module |
| Host runtime | Actual traffic, phase order, decisions, cleanup, and external run-bound artifacts |
| Acceptance | The complete required evidence for the exact profile, revision, rules, and build |

Keep measured results, raw logs, and traffic in the external run directory.
Select that directory explicitly when validating a run. `BLOCKED`,
`NOT_EXECUTABLE`, and `NOT EXECUTED` describe missing or unexecuted scope;
they do not establish acceptance. Versioned reports must not embed runtime,
load, benchmark, or stability measurements.

## Body inspection and Phase 4 <a id="body-inspection"></a>

| Phase | Data supplied to the engine |
| --- | --- |
| P1 | Request headers |
| P2 | Request body |
| P3 | Response headers |
| P4 | Response body |

**Body inspection limits belong to libModSecurity.** Configure request policy
with `SecRequestBodyLimit`, `SecRequestBodyNoFilesLimit`, and
`SecRequestBodyLimitAction`; configure response policy with
`SecResponseBodyLimit` and `SecResponseBodyLimitAction`. Access and response
MIME selection also remain engine settings. Omitted engine directives retain
native engine semantics; the connector must not inject replacement defaults
or truncate input to a connector-selected inspection prefix.

| Phase-4 mode | Meaning | Does not mean |
| --- | --- | --- |
| `off` | Native intervention/error handling without the additional Safe/Strict late-action policy | The engine or response inspection is disabled |
| `safe` | The supported conservative handling of a decision after response output has started | Native Reject results or genuine processing errors may be ignored |
| `strict` | The supported strict late action of the selected host/profile | Every profile can abort an already-started response |

`all` is an example layout, not a fourth Phase-4 mode. A strict configuration
can be rejected at startup when the profile lacks the required host action.
Modes never choose a body-size limit or an engine limit action.

Old settings such as `request_body_limit`, `response_body_limit`,
`body_limit_action`, and `modsecurity_phase4_body_limit` are removed, not
silently accepted compatibility controls. Follow the [migration guide](docs/migration.md)
and the authoritative [body-limit ownership contract](docs/phase4-mode-budget.md).
Working buffers, individual frames/messages, metadata, timeouts, file checks,
and the documented host authorization ceilings remain separate safety limits.

## Troubleshooting <a id="troubleshooting"></a>

| Symptom | Next check |
| --- | --- |
| Framework checkout is missing | Run `git submodule update --init --recursive` and check `FRAMEWORK_ROOT` |
| Framework revision or inventory binding differs | Compare the checked-out revision with the Parent gitlink and inspect the failing contract; refresh generated data through its source/generator |
| Compiler cannot find headers or the engine library | Follow the selected host's build guide and check the matching SDK include, library, and runtime-loader paths |
| A legacy configuration key is rejected | Translate it with [Migration](docs/migration.md) and the current configuration reference |
| Strict mode is rejected at startup | Check whether the selected profile provides the required late host action |
| A service-based profile cannot connect | Check process startup, the configured endpoint/socket, ownership/access, and the profile's documented companion |
| A check is blocked by a missing tool or host | Prepare its documented prerequisite and rerun that check with the same explicit context |
| An external report does not match the current checkout | Inspect its revision/run binding and generate or collect the required current inputs |

For deployment operation, reloads, logs, and evidence handling, continue with
[Operations and security](docs/operations-and-security.md). For new code, keep
productive changes in this repository and reusable test changes in the Framework,
maintain EN/DE documentation together, and preserve third-party origin notices.

## Repository map <a id="repository-map"></a>

| Path | What belongs here |
| --- | --- |
| `common/` | Connector-neutral runtime contracts and shared support |
| `connectors/` | Host-specific source, integration, metadata, and harnesses |
| `docs/` | User guides, architecture, contracts, operations, and references |
| `examples/` | Host/profile configurations to adapt and validate |
| `ci/` and `common/tests/` | Parent orchestration, small native entrypoints, and product-local checks; reusable test infrastructure is Framework-owned |
| `reports/` | Run-scoped reports, current summaries, and historical records |
| `licenses/` | External origins, source bases, and retained upstream notices |
| `modules/ModSecurity-test-Framework/` | Independent Framework submodule with reusable cases, schemas, runners, and normalizers |

Keep generated build, cache, runtime, logs, and evidence outside the checkout.
Use documented paths such as `BUILD_ROOT` and `EVIDENCE_ROOT` and non-secret,
filesystem-safe run IDs. Never put credentials or sensitive traffic bodies in
versioned examples or review artifacts.

## Results, security, and provenance

A successful build, configuration load, capability declaration, smoke, or
scanner proves only its own scope. This README does not claim production
readiness, CRS completeness, full HTTP/2 or HTTP/3 coverage, a complete matrix,
or strict behavior for all profiles. Consult [Reports](reports/README.md)
for the recorded run and [Operations and security](docs/operations-and-security.md)
for deployment decisions. Report vulnerabilities as described in [SECURITY.md](SECURITY.md).

### License

Project-owned material is licensed under the [Apache License, Version 2.0](LICENSE).
Third-party material is subject to its applicable license terms. The
[third-party notices](licenses/README.md) document upstream sources, local
adaptations, and retained notices. See the relevant `ORIGIN.md` and
`SOURCE_MAP.json` files for file-level provenance.

## Documentation

Start at the [documentation index](docs/README.md). It links the current
configuration and body-inspection contracts, compiler guides, active testing,
version pins, CI/Sonar analysis, evidence closeouts, and operational guidance.
English and German companions are maintained together. Generated references
must be changed through their source/generator, not edited in isolation.
