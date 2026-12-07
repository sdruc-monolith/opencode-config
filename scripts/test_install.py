"""Exercise installer options and permission precedence in isolated runtime homes."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from merge_config import parse_toml


ROOT = Path(__file__).resolve().parents[1]


class InstallationOptionTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="install-options-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.opencode_home = self.base / "opencode"
        self.codex_home = self.base / "codex"
        self.state_home = self.base / "state"
        self.environment = {
            **os.environ,
            "CODEX_HOME": str(self.codex_home),
            "OPENCODE_CONFIG_DIR": str(self.opencode_home),
            "AGENT_CONFIG_STATE_HOME": str(self.state_home),
            "PYTHONDONTWRITEBYTECODE": "1",
        }

    def install(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["sh", str(ROOT / "install.sh"), *arguments],
            cwd=self.base, env=self.environment,
            capture_output=True, text=True, timeout=60,
        )

    def assert_installed(self, *arguments: str) -> dict[str, object]:
        result = self.install(*arguments)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads((self.opencode_home / "opencode.jsonc").read_text())

    def test_auto_allow_is_opt_in_and_removed_by_normal_reinstall(self) -> None:
        config = self.assert_installed()
        self.assertNotIn("permission", config)
        original_codex = parse_toml((self.codex_home / "config.toml").read_text())
        self.assertEqual(original_codex["approval_policy"], "on-request")

        config = self.assert_installed("--auto-allow")
        self.assertEqual(config["permission"], "allow")
        registry = json.loads((self.state_home / "layers.json").read_text())
        self.assertTrue(registry["layers"][0]["opencode_auto_allow"])
        self.assertTrue(registry["layers"][0]["codex_auto_allow"])
        self.assertEqual(
            parse_toml((self.codex_home / "config.toml").read_text()),
            {**original_codex, "approval_policy": "never"},
        )
        self.assertNotIn("permission", json.loads((ROOT / "opencode.base.jsonc").read_text()))
        self.assertEqual(parse_toml((ROOT / "codex/config.toml").read_text())["approval_policy"], "on-request")

        config = self.assert_installed()
        self.assertNotIn("permission", config)
        registry = json.loads((self.state_home / "layers.json").read_text())
        self.assertNotIn("opencode_auto_allow", registry["layers"][0])
        self.assertNotIn("codex_auto_allow", registry["layers"][0])
        self.assertEqual(parse_toml((self.codex_home / "config.toml").read_text()), original_codex)

    def test_auto_allow_persists_across_rebuilds_and_respects_later_layers(self) -> None:
        self.assert_installed("--auto-allow")
        overlay = self.base / "overlay"
        overlay.mkdir()
        overlay_config = overlay / "opencode.jsonc"
        overlay_config.write_text("{}\n")
        codex_overlay = overlay / "codex.toml"
        codex_overlay.write_text("")
        command = [
            sys.executable, "-B", str(ROOT / "scripts/apply_layer.py"),
            "--id", "work", "--root", str(overlay),
            "--opencode-config", "opencode.jsonc", "--codex-config", "codex.toml",
            "--codex-home", str(self.codex_home),
            "--opencode-home", str(self.opencode_home),
            "--state-home", str(self.state_home),
        ]
        for permissions in (None, {"bash": "ask"}, "deny"):
            with self.subTest(permissions=permissions):
                overlay_config.write_text(json.dumps(
                    {} if permissions is None else {"permission": permissions}
                ))
                codex_overlay.write_text(
                    "" if permissions is None else 'approval_policy = "on-request"\n'
                )
                result = subprocess.run(
                    command, cwd=self.base, env=self.environment,
                    capture_output=True, text=True, timeout=60,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                config = json.loads((self.opencode_home / "opencode.jsonc").read_text())
                expected = "allow" if permissions is None else permissions
                expected_approval = "never" if permissions is None else "on-request"
                self.assertEqual(config["permission"], expected)
                self.assertEqual(
                    parse_toml((self.codex_home / "config.toml").read_text())["approval_policy"],
                    expected_approval,
                )
                self.assertEqual(self.assert_installed("--auto-allow")["permission"], expected)
                self.assertEqual(
                    parse_toml((self.codex_home / "config.toml").read_text())["approval_policy"],
                    expected_approval,
                )

        self.assertEqual(self.assert_installed()["permission"], "deny")
        self.assertEqual(
            parse_toml((self.codex_home / "config.toml").read_text())["approval_policy"],
            "on-request",
        )

    def test_help_and_invalid_options_do_not_install(self) -> None:
        for argument in ("--help", "-h", "--unknown", "unexpected"):
            with self.subTest(argument=argument):
                result = self.install(argument)
                self.assertEqual(result.returncode, 0 if argument in ("--help", "-h") else 1)
                self.assertIn("Usage:", result.stdout + result.stderr)
                self.assertFalse(self.opencode_home.exists())
                self.assertFalse(self.codex_home.exists())
                self.assertFalse(self.state_home.exists())


if __name__ == "__main__":
    unittest.main()
