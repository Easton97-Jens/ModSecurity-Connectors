# Change Record: CR-20261228-manual-native-builds

**Language:** English | [Deutsch](CR-20261228-manual-native-builds.de.md)

## Identity

| Field | Value |
| --- | --- |
| Change ID | CR-20261228-manual-native-builds |
| Date (UTC) | 2026-12-28 |
| Base revision | `2b6a6ca335d120ef0fe2184e2515ea52e7f66db1` |

## Motivation and problem statement

The build documentation must explain how to compile individual connectors for an existing proxy installation without invoking the repository's internal builder. The entry documentation also needs working links and a source-only handoff.

## Acceptance criteria

Provide equivalent English/German direct compiler and linker commands for all six proxy families, including alternate service profiles. Distinguish prerequisites, ABI matching, configuration loading and traffic admission. Preserve generated-guide ownership and repository boundaries.

## Implementation decision and rationale

Add a standalone manual guide and link it from the build index and generated host guides. Keep repository-controlled builds available as a separate path. Expand the root READMEs and replace outdated handoff targets. A successful build or configuration load does not establish a host capability or production readiness.

## Changed files

`README.md` and `README.de.md`; `docs/AI-HANDOFF.md` and `docs/AI-HANDOFF.de.md`; the build index and new `docs/build/manual-components.md` / `.de.md`; `scripts/generate_compiler_guides.py` and its six generated host-guide pairs; the clone links in `docs/getting-started.md` / `.de.md` and the contact links in `.github/ISSUE_TEMPLATE/config.yml`; this record pair.

## Commands executed

Validation uses the compiler-guide owner generator, `python -B -m unittest modsecurity_connector_tests.test_compiler_guides -v`, the pinned Framework's bilingual documentation checker, the canonical Change Record checker, Bash syntax checks for the manual command blocks and `git diff --check`. Execution results belong in external delivery evidence.

## Security impact

The change documents compilation and deployment preparation. It changes no connector runtime, scanner policy, authentication or transport control. Private findings and unpublished runtime patches remain outside this documentation delivery.

## Runtime evidence

This record contains source and validation procedures. It does not contain measured results or establish runtime acceptance; revision-specific artifacts remain outside the repository.

## Known limitations

Commands depend on the selected proxy version, headers, module ABI, toolchain and libmodsecurity installation. The manual guide documents those inputs. Strict requires the selected profile's actual protocol-specific enforcement capability.

## Remaining risks

An artifact compiled against incompatible headers or libraries may fail to load. Rebuild when its host ABI or dependencies change, and validate configuration before planned traffic admission.

## Checks not run and rationale

Production deployment, new protocol qualification, CRS matrices and historical I12 campaigns are outside this documentation change. No service is activated by generating the guide.

## Final diff and review status

The scoped diff contains documentation and the documentation generator. Private runtime feature work and the existing helper-cleanup PR remain separate. The Framework gitlink and MRTS are unchanged; integration requires its own authorization.
