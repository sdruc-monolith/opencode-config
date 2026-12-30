"""Exercise installer options and permission precedence in isolated runtime homes."""

from __future__ import annotations

import difflib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from merge_config import parse_toml
from installer_fixtures import create_install_fixture


ROOT = Path(__file__).resolve().parents[1]
EXTERNAL_DIRECTORY_PERMISSION = {
    "action": "external_directory", "resource": "*", "effect": "ask",
}
AUTO_ALLOW_PERMISSION = {"action": "*", "resource": "*", "effect": "allow"}


class InstallationOptionTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="install-options-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.source, environment = create_install_fixture(self.base)
        self.advisor = self.base.resolve() / "external/opencode-advisor"
        self.expected_plugins = [
            "opencode-todolist",
            {
                "package": str(self.advisor),
                "options": {
                    "enabled": True,
                    "activation": {"auto": {"enabled": True, "model": "openai/gpt-6-luna"}},
                },
            },
        ]
        self.opencode_home = self.base / "opencode"
        self.codex_home = self.base / "codex"
        self.state_home = self.base / "state"
        self.environment = {
            **environment,
            "CODEX_HOME": str(self.codex_home),
            "OPENCODE_CONFIG_DIR": str(self.opencode_home),
            "AGENT_CONFIG_STATE_HOME": str(self.state_home),
            "PYTHONDONTWRITEBYTECODE": "1",
        }

    def install(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["sh", str(self.source / "install.sh"), *arguments],
            cwd=self.base, env=self.environment,
            capture_output=True, text=True, timeout=60,
        )

    def assert_installed(self, *arguments: str) -> dict[str, object]:
        result = self.install(*arguments)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads((self.opencode_home / "opencode.jsonc").read_text())

    def apply_overlay(self, config: dict[str, object], codex: str = "") -> dict[str, object]:
        overlay = self.base / "overlay"
        overlay.mkdir(exist_ok=True)
        (overlay / "opencode.jsonc").write_text(json.dumps(config))
        (overlay / "codex.toml").write_text(codex)
        result = subprocess.run(
            [
                sys.executable, "-B", str(self.source / "scripts/apply_layer.py"),
                "--id", "work", "--root", str(overlay),
                "--opencode-config", "opencode.jsonc", "--codex-config", "codex.toml",
                "--codex-home", str(self.codex_home),
                "--opencode-home", str(self.opencode_home),
                "--state-home", str(self.state_home),
            ],
            cwd=self.base, env=self.environment,
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads((self.opencode_home / "opencode.jsonc").read_text())

    def test_auto_allow_is_opt_in_and_removed_by_normal_reinstall(self) -> None:
        config = self.assert_installed()
        self.assertNotIn("permission", config)
        self.assertEqual(config["permissions"], [EXTERNAL_DIRECTORY_PERMISSION])
        original_codex = parse_toml((self.codex_home / "config.toml").read_text())
        self.assertEqual(original_codex["approval_policy"], "on-request")

        config = self.assert_installed("--auto-allow")
        self.assertNotIn("permission", config)
        self.assertEqual(config["permissions"], [AUTO_ALLOW_PERMISSION])
        registry = json.loads((self.state_home / "layers.json").read_text())
        self.assertTrue(registry["layers"][0]["opencode_auto_allow"])
        self.assertTrue(registry["layers"][0]["codex_auto_allow"])
        self.assertEqual(
            parse_toml((self.codex_home / "config.toml").read_text()),
            {**original_codex, "approval_policy": "never"},
        )
        self.assertNotIn("permission", json.loads((ROOT / "opencode.base.jsonc").read_text()))
        self.assertEqual(
            json.loads((ROOT / "opencode.base.jsonc").read_text())["permissions"],
            [EXTERNAL_DIRECTORY_PERMISSION],
        )
        self.assertEqual(parse_toml((ROOT / "codex/config.toml").read_text())["approval_policy"], "on-request")

        config = self.assert_installed()
        self.assertNotIn("permission", config)
        self.assertEqual(config["permissions"], [EXTERNAL_DIRECTORY_PERMISSION])
        registry = json.loads((self.state_home / "layers.json").read_text())
        self.assertNotIn("opencode_auto_allow", registry["layers"][0])
        self.assertNotIn("codex_auto_allow", registry["layers"][0])
        self.assertEqual(parse_toml((self.codex_home / "config.toml").read_text()), original_codex)

    def test_auto_allow_persists_across_rebuilds_and_respects_later_layers(self) -> None:
        self.assert_installed("--auto-allow")
        for permissions in (
            None,
            [{"action": "shell", "resource": "*", "effect": "ask"}],
            [{"action": "*", "resource": "*", "effect": "deny"}],
        ):
            with self.subTest(permissions=permissions):
                config = self.apply_overlay(
                    {} if permissions is None else {"permissions": permissions},
                    "" if permissions is None else 'approval_policy = "on-request"\n',
                )
                expected = [AUTO_ALLOW_PERMISSION] if permissions is None else permissions
                expected_approval = "never" if permissions is None else "on-request"
                self.assertNotIn("permission", config)
                self.assertEqual(config["permissions"], expected)
                self.assertEqual(
                    parse_toml((self.codex_home / "config.toml").read_text())["approval_policy"],
                    expected_approval,
                )
                self.assertEqual(self.assert_installed("--auto-allow")["permissions"], expected)
                self.assertEqual(
                    parse_toml((self.codex_home / "config.toml").read_text())["approval_policy"],
                    expected_approval,
                )

        self.assertEqual(
            self.assert_installed()["permissions"],
            [{"action": "*", "resource": "*", "effect": "deny"}],
        )
        self.assertEqual(
            parse_toml((self.codex_home / "config.toml").read_text())["approval_policy"],
            "on-request",
        )

    def test_installed_opencode_config_uses_native_v2_fields(self) -> None:
        config = self.assert_installed()
        self.assertEqual(config["$schema"], "https://opencode.ai/config.json")
        for legacy in ("small_model", "snapshot", "agent", "provider", "permission", "plugin"):
            self.assertNotIn(legacy, config)
        self.assertFalse(config["snapshots"])
        self.assertEqual(config["plugins"], self.expected_plugins)
        self.assertEqual(config["agents"]["title"]["model"], "openai/gpt-6-luna")
        for agent in ("explore", "general"):
            self.assertEqual(
                config["agents"][agent]["model"], "openai/gpt-6-luna-fast#max",
            )
            self.assertNotIn("variant", config["agents"][agent])
        for model in config["providers"]["openai"]["models"].values():
            self.assertEqual(
                model["limit"], {"context": 500000, "input": 500000, "output": 32000},
            )
        self.assertIn("gpt-6-luna-fast", config["providers"]["openai"]["models"])
        self.assertEqual(set(config["mcp"]), {"servers"})
        servers = config["mcp"]["servers"]
        self.assertEqual(set(servers), {"duckduckgo", "alphaxiv", "zotero", "playwright"})
        self.assertEqual(servers["duckduckgo"]["command"], ["uvx", "duckduckgo-mcp-server"])
        self.assertNotIn("oauth", servers["alphaxiv"])
        self.assertEqual(
            servers["zotero"]["timeout"], {"catalog": 120000, "execution": 120000},
        )
        self.assertEqual(
            servers["zotero"]["environment"]["ZOTERO_API_KEY"], "{env:ZOTERO_API_KEY}",
        )
        self.assertEqual(servers["playwright"]["command"], ["npx", "-y", "@playwright/mcp"])
        self.assertNotIn("openTelemetry", config.get("experimental", {}))

    def test_native_overlay_preserves_nested_settings_across_reinstalls(self) -> None:
        self.assert_installed()
        overlay = {
            "agents": {"general": {"model": "openai/gpt-6.1-sol#max"}},
            "providers": {
                "openai": {"models": {"gpt-6.1-sol": {"limit": {"output": 64000}}}},
            },
            "mcp": {"servers": {
                "zotero": {"timeout": {"catalog": 180000}},
                "work": {"type": "remote", "url": "https://example.com/mcp"},
            }},
        }
        configs = [self.apply_overlay(overlay), self.assert_installed()]
        for config in configs:
            with self.subTest(config=config):
                self.assertEqual(
                    config["agents"]["general"]["model"], "openai/gpt-6.1-sol#max",
                )
                self.assertEqual(
                    config["agents"]["explore"]["model"], "openai/gpt-6-luna-fast#max",
                )
                self.assertEqual(
                    config["providers"]["openai"]["models"]["gpt-6.1-sol"]["limit"],
                    {"context": 500000, "input": 500000, "output": 64000},
                )
                servers = config["mcp"]["servers"]
                self.assertEqual(
                    servers["zotero"]["timeout"], {"catalog": 180000, "execution": 120000},
                )
                self.assertEqual(servers["zotero"]["command"], ["zotero-mcp"])
                self.assertEqual(servers["work"]["url"], "https://example.com/mcp")
                self.assertIn("duckduckgo", servers)
                self.assertEqual(config["plugins"], self.expected_plugins)

    def test_every_install_builds_advisor_before_publishing_config(self) -> None:
        self.assert_installed()
        built = self.advisor / "dist/index.js"
        self.assertEqual(built.read_text(), "export const message = 'upstream';\n")
        self.assertFalse(self.advisor.is_relative_to(self.source))
        self.assertFalse((self.source / "external").exists())
        config_before = (self.opencode_home / "opencode.jsonc").read_bytes()
        self.assert_installed()
        self.assertEqual((self.opencode_home / "opencode.jsonc").read_bytes(), config_before)
        calls = [json.loads(line) for line in (self.base / "npm.jsonl").read_text().splitlines()]
        self.assertEqual([call[:1] for call in calls], [["ci"], ["run"], ["ci"], ["run"]])

        self.environment["FIXTURE_NPM_FAIL"] = "run"
        failed = self.install()
        self.assertNotEqual(failed.returncode, 0)
        self.assertEqual((self.opencode_home / "opencode.jsonc").read_bytes(), config_before)
        self.assertEqual(built.read_text(), "export const message = 'upstream';\n")

    def test_relative_plugin_paths_use_the_owning_layer_directory(self) -> None:
        self.assert_installed()
        config = self.apply_overlay({
            "plugins": [
                "registry-plugin@1.2.3",
                "./plugin",
                {"package": "../shared/plugin", "options": {"enabled": False}},
                "-disabled.plugin",
            ],
        })
        self.assertEqual(config["plugins"], [
            "registry-plugin@1.2.3",
            str((self.base / "overlay/plugin").resolve()),
            {
                "package": str((self.base / "shared/plugin").resolve()),
                "options": {"enabled": False},
            },
            "-disabled.plugin",
        ])

    def test_disabled_advisor_survives_ordered_patch_rebuilds(self) -> None:
        source_config_path = self.source / "opencode.base.jsonc"
        source_config = json.loads(source_config_path.read_text())
        advisor = next(
            entry for entry in source_config["plugins"]
            if isinstance(entry, dict) and "opencode-advisor" in entry.get("package", "")
        )
        advisor["options"]["enabled"] = False
        advisor["options"]["activation"]["auto"]["enabled"] = False
        source_config_path.write_text(json.dumps(source_config))
        self.expected_plugins[1]["options"]["enabled"] = False
        self.expected_plugins[1]["options"]["activation"]["auto"]["enabled"] = False
        patches = self.source / "patches/opencode-advisor"
        manifest = patches / "source.json"
        definition = json.loads(manifest.read_text())
        series = [
            ("session-model.patch", "upstream", "session-model"),
            ("supervision.patch", "session-model", "goal-aware"),
            ("activation.patch", "goal-aware", "scoped"),
            ("scope.patch", "scoped", "scope-aware"),
        ]
        for name, before, after in series:
            (patches / name).write_text("".join(difflib.unified_diff(
                [f"export const message = '{before}';\n"],
                [f"export const message = '{after}';\n"],
                fromfile="a/src/index.js", tofile="b/src/index.js",
            )))
        definition["patches"] = [name for name, _, _ in series]
        manifest.write_text(json.dumps(definition))
        source_config = (self.source / "opencode.base.jsonc").read_bytes()
        for _ in range(2):
            config = self.assert_installed()
            self.assertEqual(config["plugins"], self.expected_plugins)
            self.assertEqual(
                (self.advisor / "dist/index.js").read_text(),
                "export const message = 'scope-aware';\n",
            )
            self.assertEqual((self.source / "opencode.base.jsonc").read_bytes(), source_config)
            self.assertFalse((self.source / "external").exists())
            self.assertFalse((self.source / "data").exists())

    def test_install_does_not_write_bytecode_into_checkout(self) -> None:
        self.environment.pop("PYTHONDONTWRITEBYTECODE", None)
        self.assert_installed()
        self.assertEqual(list(self.source.rglob("__pycache__")), [])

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
