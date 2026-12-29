"""Exercise pinned downloads, patch application, rebuilds, and safe publication."""

from __future__ import annotations

import difflib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from installer_fixtures import create_install_fixture, git
from prepare_advisor import AdvisorInstaller


class AdvisorInstallationTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="advisor-install-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.source, self.environment = create_install_fixture(self.base)
        self.manifest = self.source / "patches/opencode-advisor/source.json"
        self.definition = json.loads(self.manifest.read_text())
        self.target = self.base / "external/opencode-advisor"

    def prepare(self, success: bool = True) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(
            [
                sys.executable, "-B", str(self.source / "scripts/prepare_advisor.py"),
                "--root", str(self.source),
            ],
            env=self.environment, capture_output=True, text=True, timeout=60,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(list(self.target.parent.glob(".opencode-advisor-stage-*")), [])
        return result

    def save_definition(self) -> None:
        self.manifest.write_text(json.dumps(self.definition))

    def patch(self, name: str, before: str, after: str) -> None:
        diff = difflib.unified_diff(
            [f"export const message = '{before}';\n"],
            [f"export const message = '{after}';\n"],
            fromfile="a/src/index.js", tofile="b/src/index.js",
        )
        (self.manifest.parent / name).write_text("".join(diff))

    def assert_message(self, message: str) -> None:
        expected = f"export const message = '{message}';\n"
        self.assertEqual((self.target / "src/index.js").read_text(), expected)
        self.assertEqual((self.target / "dist/index.js").read_text(), expected)

    def test_patches_apply_once_in_declared_order_on_every_build(self) -> None:
        self.patch("20-first.patch", "upstream", "first")
        self.patch("10-second.patch", "first", "second")
        self.definition["patches"] = ["20-first.patch", "10-second.patch"]
        self.save_definition()
        for iteration in range(2):
            with self.subTest(iteration=iteration):
                self.prepare()
                self.assert_message("second")
                self.assertEqual(git(self.target, "rev-parse", "HEAD"), self.definition["revision"])
        self.definition["patches"] = []
        self.save_definition()
        self.prepare()
        self.assert_message("upstream")
        calls = (self.base / "npm.jsonl").read_text().splitlines()
        self.assertEqual(len(calls), 6)

    def test_only_the_pinned_commit_is_used_until_the_pin_changes(self) -> None:
        upstream = self.base / "upstream"
        (upstream / "src/index.js").write_text("export const message = 'newer';\n")
        git(upstream, "add", ".")
        git(upstream, "commit", "--quiet", "-m", "New upstream revision")
        newer = git(upstream, "rev-parse", "HEAD")
        self.prepare()
        self.assert_message("upstream")
        self.definition["revision"] = newer
        self.save_definition()
        self.prepare()
        self.assert_message("newer")

    def test_failed_patches_and_builds_leave_the_previous_plugin_intact(self) -> None:
        self.prepare()
        state = (self.target / ".opencode-advisor-install.json").read_bytes()
        self.patch("broken.patch", "not-the-source", "changed")
        self.definition["patches"] = ["broken.patch"]
        self.save_definition()
        self.prepare(success=False)
        self.assert_message("upstream")
        self.assertEqual((self.target / ".opencode-advisor-install.json").read_bytes(), state)
        self.definition["patches"] = []
        self.save_definition()
        for command in ("ci", "run"):
            with self.subTest(command=command):
                self.environment["FIXTURE_NPM_FAIL"] = command
                self.prepare(success=False)
                self.assert_message("upstream")
                self.assertEqual((self.target / ".opencode-advisor-install.json").read_bytes(), state)

    def test_failed_download_leaves_the_previous_plugin_intact(self) -> None:
        self.prepare()
        self.definition["revision"] = "0" * 40
        self.save_definition()
        self.prepare(success=False)
        self.assert_message("upstream")

    def assert_local_work_is_preserved(self, kind: str) -> None:
        self.prepare()
        edited = self.target / ("notes.txt" if kind == "untracked" else "src/index.js")
        edited.write_text("local work\n")
        if kind in ("staged", "committed"):
            git(self.target, "add", str(edited.relative_to(self.target)))
        if kind == "committed":
            git(self.target, "commit", "--quiet", "-m", "Local work")
        calls = (self.base / "npm.jsonl").read_bytes()
        self.prepare(success=False)
        self.assertEqual(edited.read_text(), "local work\n")
        self.assertEqual((self.base / "npm.jsonl").read_bytes(), calls)

    def test_unstaged_work_is_preserved(self) -> None:
        self.assert_local_work_is_preserved("unstaged")

    def test_staged_work_is_preserved(self) -> None:
        self.assert_local_work_is_preserved("staged")

    def test_local_commits_are_preserved(self) -> None:
        self.assert_local_work_is_preserved("committed")

    def test_untracked_work_is_preserved(self) -> None:
        self.assert_local_work_is_preserved("untracked")

    def test_invalid_pin_patch_paths_and_duplicate_patches_are_rejected(self) -> None:
        self.prepare()
        original = dict(self.definition)
        invalid = (
            {"revision": "main"},
            {"patches": ["missing.patch"]},
            {"patches": ["../escape.patch"]},
            {"patches": ["one.patch", "one.patch"]},
        )
        for change in invalid:
            with self.subTest(change=change):
                self.definition = {**original, **change}
                self.save_definition()
                self.prepare(success=False)
                self.assert_message("upstream")

    def test_clean_existing_checkout_is_adopted_without_resetting_it(self) -> None:
        self.target.parent.mkdir()
        subprocess.run(
            ["git", "clone", "--quiet", self.definition["repository"], str(self.target)],
            check=True, capture_output=True, text=True,
        )
        self.prepare()
        self.assert_message("upstream")
        self.assertTrue((self.target / ".opencode-advisor-install.json").is_file())

    def test_interrupted_publication_recovers_the_previous_directory(self) -> None:
        self.prepare()
        previous = self.target.with_name(".opencode-advisor.previous")
        self.target.rename(previous)
        self.prepare()
        self.assert_message("upstream")
        self.assertFalse(previous.exists())

    def test_publication_failure_restores_the_previous_directory(self) -> None:
        self.prepare()
        replacement = self.target.parent / "replacement"
        replacement.mkdir()
        original_rename = Path.rename

        def fail_replacement(path: Path, target: Path) -> Path:
            if path == replacement:
                raise OSError("Simulated publication failure")
            return original_rename(path, target)

        with mock.patch.object(Path, "rename", autospec=True, side_effect=fail_replacement):
            with self.assertRaisesRegex(OSError, "Simulated publication failure"):
                AdvisorInstaller(self.source).publish(replacement)
        self.assert_message("upstream")
        self.assertFalse(self.target.with_name(".opencode-advisor.previous").exists())

    def test_concurrent_preparations_are_serialized(self) -> None:
        command = [
            sys.executable, "-B", str(self.source / "scripts/prepare_advisor.py"),
            "--root", str(self.source),
        ]
        with subprocess.Popen(
            command, env=self.environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True,
        ) as first, subprocess.Popen(
            command, env=self.environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True,
        ) as second:
            for process in (first, second):
                stdout, stderr = process.communicate(timeout=60)
                self.assertEqual(process.returncode, 0, stdout + stderr)
        self.assert_message("upstream")
        calls = [json.loads(line) for line in (self.base / "npm.jsonl").read_text().splitlines()]
        self.assertEqual([call[0] for call in calls], ["ci", "run", "ci", "run"])

    def test_symlink_targets_are_not_replaced(self) -> None:
        other = self.base / "other"
        other.mkdir()
        (other / "notes.txt").write_text("keep me")
        self.target.parent.mkdir()
        self.target.symlink_to(other, target_is_directory=True)
        self.prepare(success=False)
        self.assertTrue(self.target.is_symlink())
        self.assertEqual((other / "notes.txt").read_text(), "keep me")

    def test_non_workspace_checkout_is_rejected(self) -> None:
        (self.base / ".git-store").rmdir()
        result = self.prepare(success=False)
        self.assertIn("repo-workspace checkout", result.stderr)
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
