"""On-demand regressions for the active control-plane validation boundary."""
from __future__ import annotations

from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import unittest


SOURCE_ROOT = Path(__file__).resolve().parents[2]


class StructureScopeTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(
            prefix="codex-structure-", dir=os.environ.get("CODEX_TEST_TMP")
        )
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        shutil.copytree(SOURCE_ROOT / ".codex/context", self.root / ".codex/context")
        for relative in (
            "AGENTS.md",
            ".codex/hooks.json",
            ".codex/structure-manifest.toml",
            ".codex/inheritance-manifest.toml",
            ".codex/bin/validate-v32-structure.py",
            ".codex/bin/validate-codex-inheritance.py",
        ):
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE_ROOT / relative, target)

    def check(self):
        return subprocess.run(
            [sys.executable, "-B", str(self.root / ".codex/bin/validate-v32-structure.py")],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_active_policy_tree_passes(self):
        result = self.check()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_product_and_archived_docs_are_not_active_policy(self):
        for relative in ("docs/product-paths.md", ".codex/audit/archived.md"):
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("Historical path: /.codex-runtime/old-run\n", encoding="utf-8")
        result = self.check()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_active_policy_legacy_runtime_root_is_rejected(self):
        target = self.root / ".codex/context/obsolete-path.md"
        target.write_text("Active path: /.codex-runtime/old-run\n", encoding="utf-8")
        result = self.check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("legacy runtime root in .codex/context/obsolete-path.md", result.stdout.replace("\\", "/"))

    def test_active_script_legacy_runtime_root_is_rejected(self):
        target = self.root / ".codex/bin/fixture_tool.py"
        target.write_text("RUNTIME_ROOT = '/.codex-runtime/old-run'\n", encoding="utf-8")
        result = self.check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn(".codex/bin/fixture_tool.py", result.stdout.replace("\\", "/"))

    def test_active_config_legacy_runtime_root_is_rejected(self):
        target = self.root / ".codex/config.toml"
        target.write_text("[runtime]\nroot = '/.codex-runtime/old-run'\n", encoding="utf-8")
        result = self.check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn(".codex/config.toml", result.stdout.replace("\\", "/"))

    def test_context_config_legacy_runtime_root_is_rejected(self):
        target = self.root / ".codex/context/profiles/runtime.toml"
        target.write_text("[runtime]\nroot = '/.codex-runtime/old-run'\n", encoding="utf-8")
        result = self.check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn(".codex/context/profiles/runtime.toml", result.stdout.replace("\\", "/"))

    def test_non_object_hook_root_is_rejected(self):
        (self.root / ".codex/hooks.json").write_text("[]\n", encoding="utf-8")
        result = self.check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("invalid Codex hooks.json", result.stdout)

    def test_non_object_hook_table_is_rejected(self):
        (self.root / ".codex/hooks.json").write_text('{"hooks": []}\n', encoding="utf-8")
        result = self.check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("invalid Codex hooks.json", result.stdout)


if __name__ == "__main__":
    unittest.main()
