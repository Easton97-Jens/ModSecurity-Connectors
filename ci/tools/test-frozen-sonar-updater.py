#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Focused regression for the Parent's frozen Sonar update boundary."""

from copy import deepcopy
import importlib.util
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "workflow_tool_updater", ROOT / "ci/tools/update-workflow-tools.py"
)
UPDATER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = UPDATER
SPEC.loader.exec_module(UPDATER)


class FrozenSonarResolverTest(unittest.TestCase):
    def setUp(self):
        _, self.lock, self.digest = UPDATER.load_lock(ROOT)
        self.name = UPDATER.PRIVATE_SONAR_UPSTREAM_NAME

    def _policy_fixture(self):
        # Synthetic pure-data fixture: the patched digest is confined to this
        # unit test. It is never returned by the real committed exporter.
        commit = "b" * 40
        reference = (
            UPDATER.WORKFLOW_SONAR_REPOSITORY
            + "/"
            + UPDATER.WORKFLOW_SONAR_ACTION_PATH
            + "@"
            + commit
        )
        steps = [
            {
                "name": "Fixture Node runtime",
                "uses": UPDATER.FROZEN_NODE_ACTION + "@" + UPDATER.FROZEN_NODE_SHA,
                "with": {"node-version": "24", "check-latest": "false"},
            },
            {
                "name": "Fixture tokenless loader",
                "id": "trusted-wrapper",
                "shell": "bash",
                "env": {"TRUSTED_BOOTSTRAP_COMMIT": commit},
                "run": "printf fixture",
            },
            {
                "name": "Fixture scanner",
                "id": "scan",
                "shell": "bash",
                "env": {"SONAR_TOKEN": "${{ secrets.SONAR_TOKEN }}"},
                "run": "node fixture.cjs",
            },
        ]
        projection = {
            "api_version": 2,
            "loader_sha256": "d" * 64,
            "contract_sha256": "e" * 64,
            "bootstrap_commit": commit,
            "reference": reference,
            "upstream": UPDATER.PRIVATE_SONAR_UPSTREAM_NAME
            + "@"
            + UPDATER.PRIVATE_SONAR_UPSTREAM_SHA,
            "scanner_version": "8.2.0.6438",
            "runtime_steps": steps,
        }
        packet = {
            "format_version": 1,
            "parent_revision": "a" * 40,
            "framework_revision": "c" * 40,
            "projection": projection,
        }
        digest = hashlib.sha256(
            UPDATER._canonical_sonar_data(projection).encode()
        ).hexdigest()
        return packet, projection, digest

    def _admitted_fixture(self):
        packet, projection, digest = self._policy_fixture()
        with (
            patch.object(
                UPDATER, "_policy_source_identity", return_value=("a" * 40, "c" * 40)
            ),
            patch.object(UPDATER, "APPROVED_PARENT_SONAR_PROJECTION_SHA256", digest),
        ):
            policy = UPDATER.parse_frozen_sonar_policy(json.dumps(packet), ROOT)
        return policy, projection

    def test_frozen_action_is_not_resolved_as_latest(self):
        with patch.object(UPDATER, "selected_action_release") as release:
            self.assertIsNone(
                UPDATER.action_candidate(self.name, self.lock["actions"][self.name])
            )
            policy, _ = self._admitted_fixture()
            with UPDATER.frozen_sonar_policy(policy):
                self.assertIsNone(
                    UPDATER.action_candidate(
                        UPDATER.FROZEN_NODE_ACTION,
                        self.lock["actions"][UPDATER.FROZEN_NODE_ACTION],
                    )
                )
            release.assert_not_called()

    def test_changed_frozen_baseline_is_rejected(self):
        record = deepcopy(self.lock["actions"][self.name])
        record["immutable_commit"] = "a" * 40
        with self.assertRaisesRegex(
            UPDATER.UpdateError, "separate reviewed contract change"
        ):
            UPDATER.action_candidate(self.name, record)
        policy, _ = self._admitted_fixture()
        with UPDATER.frozen_sonar_policy(policy):
            baseline = deepcopy(self.lock["actions"][UPDATER.FROZEN_NODE_ACTION])
            self.assertIsNotNone(
                UPDATER.release_identity(baseline, UPDATER.FROZEN_NODE_ACTION)
            )
            self.assertIsNone(
                UPDATER.action_candidate(UPDATER.FROZEN_NODE_ACTION, baseline)
            )
            for field, value in (
                ("immutable_commit", "a" * 40),
                ("version", "v99.0.0"),
            ):
                changed = deepcopy(baseline)
                changed[field] = value
                if field == "version":
                    # Keep ordinary release provenance internally valid so this
                    # mutation reaches the separate frozen-role boundary.
                    changed["upstream_release"] = (
                        "https://github.com/"
                        + UPDATER.FROZEN_NODE_ACTION
                        + "/releases/tag/"
                        + value
                    )
                self.assertIsNotNone(
                    UPDATER.release_identity(changed, UPDATER.FROZEN_NODE_ACTION)
                )
                with (
                    self.subTest(field=field),
                    self.assertRaisesRegex(
                        UPDATER.UpdateError, "separate reviewed contract change"
                    ),
                ):
                    UPDATER.action_candidate(UPDATER.FROZEN_NODE_ACTION, changed)
        packet, projection, digest = self._policy_fixture()
        with patch.object(
            UPDATER, "_policy_source_identity", return_value=("a" * 40, "c" * 40)
        ):
            # No bootstrap slot or unreviewed digest is admitted by inactive code.
            with patch.object(UPDATER, "APPROVED_PARENT_SONAR_PROJECTION_SHA256", None):
                with self.assertRaisesRegex(UPDATER.UpdateError, "final reviewed"):
                    UPDATER.parse_frozen_sonar_policy(json.dumps(packet), ROOT)
            with patch.object(
                UPDATER, "APPROVED_PARENT_SONAR_PROJECTION_SHA256", digest
            ):
                for change in (
                    lambda p: p.update(parent_revision="f" * 40),
                    lambda p: p.update(framework_revision="f" * 40),
                    lambda p: p.update(format_version=True),
                    lambda p: p.update(unapproved=True),
                    lambda p: p["projection"].update(unapproved=True),
                    lambda p: p["projection"]["runtime_steps"][0]["with"].update(
                        {"node-version": "26"}
                    ),
                    lambda p: p["projection"]["runtime_steps"][-1]["env"].update(
                        {"EXTRA_TOKEN": "unreviewed"}
                    ),
                ):
                    changed = deepcopy(packet)
                    change(changed)
                    with (
                        self.subTest(change=repr(change)),
                        self.assertRaises(UPDATER.UpdateError),
                    ):
                        UPDATER.parse_frozen_sonar_policy(json.dumps(changed), ROOT)
                duplicate = json.dumps(packet)[:-1] + ',"format_version":1}'
                with self.assertRaisesRegex(UPDATER.UpdateError, "duplicate"):
                    UPDATER.parse_frozen_sonar_policy(duplicate, ROOT)
                with self.assertRaisesRegex(UPDATER.UpdateError, "bounded"):
                    UPDATER.parse_frozen_sonar_policy(
                        "x" * (UPDATER.MAX_FROZEN_SONAR_POLICY_BYTES + 1), ROOT
                    )
                # API1 is independent and never reinterprets an old action SHA as A.
                legacy = {
                    "format_version": 1,
                    "parent_revision": "a" * 40,
                    "framework_revision": "c" * 40,
                    "projection": {
                        "api_version": 1,
                        "scanner_step": UPDATER.private_sonar_step(),
                    },
                }
                admitted = UPDATER.parse_frozen_sonar_policy(json.dumps(legacy), ROOT)
                with UPDATER.frozen_sonar_policy(admitted):
                    self.assertIsNone(UPDATER._workflow_sonar_policy())
                self.assertIsNone(UPDATER.parse_frozen_sonar_policy(None, ROOT))

    def test_explicit_mixed_candidate_is_rejected_before_publication(self):
        self.assertEqual(
            UPDATER.WORKFLOW_SONAR_REPOSITORY,
            "Easton97-Jens/ModSecurity-Connector-Tests",
        )
        self.assertEqual(
            UPDATER.WORKFLOW_SONAR_ACTION_PATH,
            ".github/workflows/sonar-trusted-runtime-v2.yml",
        )
        record = self.lock["actions"][self.name]
        sonar_identity = UPDATER.release_identity(record, self.name)
        checkout_name = "actions/checkout"
        checkout_identity = UPDATER.release_identity(
            self.lock["actions"][checkout_name], checkout_name
        )
        checkout = UPDATER.immutable_release_candidate(
            checkout_identity, "v99.0.0", "b" * 40
        )
        candidate = UPDATER.candidate_payload(
            self.digest,
            actions={
                self.name: UPDATER.immutable_release_candidate(
                    sonar_identity, "v99.0.0", "c" * 40
                ),
                checkout_name: checkout,
            },
            tools={},
        )
        with self.assertRaisesRegex(
            UPDATER.UpdateError, "separate reviewed contract change"
        ):
            UPDATER.validate_candidate_shape(candidate, self.lock, self.digest)
        del candidate["actions"][self.name]
        self.assertIn(
            checkout_name,
            UPDATER.validate_candidate_shape(candidate, self.lock, self.digest)[
                "actions"
            ],
        )
        legacy_text = UPDATER.yaml.safe_dump(
            {"jobs": {"sonarqube": {"steps": [UPDATER.private_sonar_step()]}}},
            sort_keys=False,
        )
        legacy_tuple = {
            "version": UPDATER.PRIVATE_SONAR_UPSTREAM_VERSION,
            "immutable_commit": UPDATER.PRIVATE_SONAR_UPSTREAM_SHA,
        }
        self.assertIsNone(
            UPDATER.validate_private_sonar_update(
                legacy_text,
                Path(UPDATER.PRIVATE_SONAR_WORKFLOW),
                self.name,
                legacy_tuple,
            )
        )
        for field, value in (("version", "v99.0.0"), ("immutable_commit", "f" * 40)):
            changed = dict(legacy_tuple)
            changed[field] = value
            with (
                self.subTest(legacy_noop_field=field),
                self.assertRaisesRegex(
                    UPDATER.UpdateError, "separate reviewed contract change"
                ),
            ):
                UPDATER.validate_private_sonar_update(
                    legacy_text,
                    Path(UPDATER.PRIVATE_SONAR_WORKFLOW),
                    self.name,
                    changed,
                )
        policy, projection = self._admitted_fixture()
        with UPDATER.frozen_sonar_policy(policy):
            revision = json.loads(policy["json"])["framework_revision"]
            context = (
                UPDATER.WORKFLOW_SONAR_REPOSITORY
                + "/.github/actions/connector-context@"
                + revision
            )
            action_names = set(self.lock["actions"])
            for workflow in (
                UPDATER.PRIVATE_SONAR_WORKFLOW,
                ".github/workflows/sonar-native-security.yml",
            ):
                self.assertIsNone(
                    UPDATER.managed_workflow_action_name(
                        context,
                        action_names,
                        UPDATER.WORKFLOW_DESCRIPTION_PREFIX + workflow,
                    )
                )
            description = (
                UPDATER.WORKFLOW_DESCRIPTION_PREFIX + UPDATER.PRIVATE_SONAR_WORKFLOW
            )
            invalid_contexts = (
                (context.rsplit("@", 1)[0] + "@" + "f" * 40, description),
                (
                    context.replace(
                        "/connector-context@", "/connector-ci/sonarqube/analysis@"
                    ),
                    description,
                ),
                (
                    context,
                    UPDATER.WORKFLOW_DESCRIPTION_PREFIX + ".github/workflows/other.yml",
                ),
            )
            for reference, caller in invalid_contexts:
                # Even a same-name central-lock record cannot widen this role.
                with self.assertRaisesRegex(
                    UPDATER.UpdateError, "new Framework context"
                ):
                    UPDATER.managed_workflow_action_name(
                        reference,
                        action_names | {UPDATER.WORKFLOW_SONAR_REPOSITORY},
                        caller,
                    )
            legacy_packet = {
                "format_version": 1,
                "parent_revision": "a" * 40,
                "framework_revision": revision,
                "projection": {
                    "api_version": 1,
                    "scanner_step": UPDATER.private_sonar_step(),
                },
            }
            with patch.object(
                UPDATER, "_policy_source_identity", return_value=("a" * 40, revision)
            ):
                legacy_policy = UPDATER.parse_frozen_sonar_policy(
                    json.dumps(legacy_packet), ROOT
                )
            for absent_or_legacy in (None, legacy_policy):
                with UPDATER.frozen_sonar_policy(absent_or_legacy):
                    with self.assertRaisesRegex(
                        UPDATER.UpdateError, "new Framework context"
                    ):
                        UPDATER.managed_workflow_action_name(
                            context, action_names, description
                        )
                    legacy_context = (
                        UPDATER.FRAMEWORK_REPOSITORY
                        + "/.github/actions/connector-context@"
                        + revision
                    )
                    self.assertIsNone(
                        UPDATER.managed_workflow_action_name(
                            legacy_context, action_names, description
                        )
                    )
            node = UPDATER.FROZEN_NODE_ACTION
            node_identity = UPDATER.release_identity(self.lock["actions"][node], node)
            candidate["actions"][node] = UPDATER.immutable_release_candidate(
                node_identity, "v99.0.0", "c" * 40
            )
            with self.assertRaisesRegex(
                UPDATER.UpdateError, "separate reviewed contract change"
            ):
                UPDATER.validate_candidate_shape(candidate, self.lock, self.digest)
            del candidate["actions"][node]
            self.assertIn(
                checkout_name,
                UPDATER.validate_candidate_shape(candidate, self.lock, self.digest)[
                    "actions"
                ],
            )
            description = (
                UPDATER.WORKFLOW_DESCRIPTION_PREFIX + UPDATER.PRIVATE_SONAR_WORKFLOW
            )

            def encoded(steps):
                return UPDATER.yaml.safe_dump(
                    {"jobs": {"sonarqube": {"steps": steps}}}, sort_keys=False
                )

            valid = deepcopy(projection["runtime_steps"])
            actual = UPDATER.workflow_uses_values(encoded(valid), description)
            self.assertIn(projection["reference"], actual)
            self.assertIn(projection["upstream"], actual)
            self.assertIn(node + "@" + UPDATER.FROZEN_NODE_SHA, actual)
            for action, version, commit in (
                (
                    self.name,
                    UPDATER.PRIVATE_SONAR_UPSTREAM_VERSION,
                    UPDATER.PRIVATE_SONAR_UPSTREAM_SHA,
                ),
                (node, UPDATER.FROZEN_NODE_VERSION, UPDATER.FROZEN_NODE_SHA),
            ):
                unchanged = {"version": version, "immutable_commit": commit}
                self.assertIsNone(
                    UPDATER.validate_private_sonar_update(
                        encoded(valid),
                        Path(UPDATER.PRIVATE_SONAR_WORKFLOW),
                        action,
                        unchanged,
                    )
                )
                for field, value in (
                    ("version", "v99.0.0"),
                    ("immutable_commit", "f" * 40),
                ):
                    changed = dict(unchanged)
                    changed[field] = value
                    with (
                        self.subTest(runtime_noop_action=action, field=field),
                        self.assertRaisesRegex(
                            UPDATER.UpdateError, "separate reviewed contract change"
                        ),
                    ):
                        UPDATER.validate_private_sonar_update(
                            encoded(valid),
                            Path(UPDATER.PRIVATE_SONAR_WORKFLOW),
                            action,
                            changed,
                        )
            invalid = []
            invalid.append(valid[1:])
            invalid.append([valid[1], valid[0], valid[2]])
            invalid.append(valid + [deepcopy(valid[1])])
            extra = deepcopy(valid)
            extra[-1]["env"]["UNAPPROVED"] = "value"
            invalid.append(extra)
            invalid.append(
                valid + [{"run": "true", "env": {"SONAR_TOKEN": "unexpected"}}]
            )
            invalid.append([{"uses": projection["reference"]}])
            for steps in invalid:
                with (
                    self.subTest(steps=repr(steps)),
                    self.assertRaises(UPDATER.UpdateError),
                ):
                    UPDATER.workflow_uses_values(encoded(steps), description)
            with self.assertRaises(UPDATER.UpdateError):
                UPDATER.workflow_uses_values(
                    encoded(valid), "workflow .github/workflows/other.yml"
                )
            with self.assertRaises(UPDATER.UpdateError):
                UPDATER.workflow_uses_values(
                    encoded([UPDATER.private_sonar_step()]), description
                )

    def test_ordinary_action_still_resolves(self):
        name = "actions/checkout"
        policy, _ = self._admitted_fixture()
        for admitted, action in (
            (None, name),
            (policy, name),
            (None, UPDATER.FROZEN_NODE_ACTION),
        ):
            with (
                UPDATER.frozen_sonar_policy(admitted),
                patch.object(
                    UPDATER,
                    "selected_action_release",
                    return_value={
                        "tag_name": "v99.0.0",
                        "draft": False,
                        "prerelease": False,
                    },
                ),
                patch.object(UPDATER, "release_tag_commit", return_value="b" * 40),
            ):
                candidate = UPDATER.action_candidate(
                    action, self.lock["actions"][action]
                )
            self.assertEqual(candidate["version"],"v99.0.0")


if __name__ == "__main__":
    unittest.main()
