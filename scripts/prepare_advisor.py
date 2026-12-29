#!/usr/bin/env python3
"""Materialize the pinned advisor, apply local patches, and publish a fresh build."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import fcntl
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


STATE_FILE = ".opencode-advisor-install.json"


@dataclass(frozen=True)
class AdvisorSource:
    repository: str
    revision: str
    patches: tuple[Path, ...]

    @classmethod
    def load(cls, manifest: Path) -> AdvisorSource:
        data = json.loads(manifest.read_text())
        if not isinstance(data, dict):
            raise ValueError("Advisor source manifest must be a JSON object.")
        repository = data.get("repository")
        revision = data.get("revision")
        names = data.get("patches")
        if not isinstance(repository, str) or not repository.strip():
            raise ValueError("Advisor repository must be a non-empty Git URL or path.")
        if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
            raise ValueError("Advisor revision must be a full, lowercase 40-character commit ID.")
        if not isinstance(names, list) or any(not isinstance(name, str) for name in names):
            raise ValueError("Advisor patches must be an ordered list of relative .patch paths.")
        if len(names) != len(set(names)):
            raise ValueError("Advisor patch list contains duplicate entries.")
        patches = []
        for name in names:
            patch = (manifest.parent / name).resolve()
            if (
                Path(name).is_absolute()
                or not patch.is_relative_to(manifest.parent.resolve())
                or patch.suffix != ".patch"
                or not patch.is_file()
            ):
                raise ValueError(f"Advisor patch must be an existing .patch file under {manifest.parent}: {name}")
            patches.append(patch)
        return cls(repository, revision, tuple(patches))


def git(directory: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(directory), *arguments],
        check=True, capture_output=True, text=True, timeout=180,
    )
    return result.stdout.strip()


class AdvisorInstaller:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.source = AdvisorSource.load(self.root / "patches/opencode-advisor/source.json")
        self.workspace = self.root.parent.parent
        if self.root.parent.name != "worktrees" or not (self.workspace / ".git-store").is_dir():
            raise ValueError(
                "Advisor installation requires a repo-workspace checkout at "
                "<workspace>/worktrees/<name> with a shared .git-store."
            )
        self.external = self.workspace / "external"
        self.target = self.external / "opencode-advisor"
        self.previous = self.external / ".opencode-advisor.previous"

    def check_replaceable(self, directory: Path) -> None:
        """Never overwrite source edits, staged changes, or local-only commits."""
        if directory.is_symlink() or not (directory / ".git").is_dir():
            raise ValueError(f"Refusing to replace a non-checkout advisor path: {directory}")
        state_path = directory / STATE_FILE
        head = git(directory, "rev-parse", "HEAD")
        if state_path.exists():
            state = json.loads(state_path.read_text())
            if (
                state.get("revision") != head
                or state.get("tree") != git(directory, "write-tree")
                or state.get("repository") != git(directory, "remote", "get-url", "origin")
            ):
                raise ValueError(f"Advisor checkout has local history or index changes: {directory}")
            dirty = subprocess.run(
                ["git", "-C", str(directory), "diff", "--quiet", "--no-ext-diff"],
                timeout=180,
            ).returncode
            untracked = git(directory, "ls-files", "--others", "--exclude-standard")
            if dirty or untracked:
                raise ValueError(f"Advisor checkout has local edits; save them as patches first: {directory}")
        elif (
            head != self.source.revision
            or git(directory, "remote", "get-url", "origin") != self.source.repository
            or git(directory, "status", "--porcelain", "--untracked-files=all")
        ):
            raise ValueError(f"Existing advisor must be a clean checkout of the pinned source: {directory}")
        if git(directory, "rev-list", "--all", "--not", head):
            raise ValueError(f"Advisor checkout contains additional commits or stashes: {directory}")

    def recover_publication(self) -> None:
        if self.previous.exists() or self.previous.is_symlink():
            self.check_replaceable(self.previous)
            if not self.target.exists() and not self.target.is_symlink():
                self.previous.rename(self.target)
            else:
                self.check_replaceable(self.target)
                shutil.rmtree(self.previous)

    def build(self, directory: Path) -> None:
        git(directory, "init", "--quiet")
        git(directory, "remote", "add", "origin", self.source.repository)
        git(directory, "fetch", "--quiet", "--depth", "1", "origin", self.source.revision)
        git(directory, "checkout", "--quiet", "--detach", "FETCH_HEAD")
        if git(directory, "rev-parse", "HEAD") != self.source.revision:
            raise ValueError("Downloaded advisor revision does not match the pinned commit.")
        for patch in self.source.patches:
            print(f"Applying advisor patch: {patch.name}", flush=True)
            git(directory, "apply", "--index", "--whitespace=error", str(patch))

        # Upstream commits dist/. Remove it in staging so stale outputs cannot survive.
        dist = directory / "dist"
        if dist.is_symlink() or dist.is_file():
            dist.unlink()
        elif dist.is_dir():
            shutil.rmtree(dist)
        for arguments in (
            ["npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund"],
            ["npm", "run", "build"],
        ):
            subprocess.run(arguments, cwd=directory, check=True, timeout=600)
        entry = directory / "dist/index.js"
        if not entry.is_file() or not entry.resolve().is_relative_to(directory.resolve()):
            raise ValueError("Advisor build did not produce a contained dist/index.js.")

        git(directory, "add", "--all")
        state = {
            "repository": self.source.repository,
            "revision": self.source.revision,
            "tree": git(directory, "write-tree"),
            "patches": [patch.name for patch in self.source.patches],
        }
        with (directory / ".git/info/exclude").open("a") as excluded:
            excluded.write(f"\n/{STATE_FILE}\n")
        (directory / STATE_FILE).write_text(json.dumps(state, indent=2) + "\n")

    def publish(self, directory: Path) -> None:
        had_previous = self.target.exists()
        if had_previous:
            # Check again after the build in case someone edited the active checkout.
            self.check_replaceable(self.target)
            self.target.rename(self.previous)
        try:
            directory.rename(self.target)
        except BaseException:
            if had_previous:
                self.previous.rename(self.target)
            raise
        if had_previous:
            shutil.rmtree(self.previous)

    def prepare(self) -> Path:
        for executable in ("git", "npm"):
            if shutil.which(executable) is None:
                raise ValueError(f"{executable} is required to prepare the advisor plugin.")
        self.external.mkdir(parents=True, exist_ok=True)
        # Serialize builds and recovery for this checkout, including concurrent installs.
        with (self.external / ".opencode-advisor.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.recover_publication()
            if self.target.exists() or self.target.is_symlink():
                self.check_replaceable(self.target)
            with tempfile.TemporaryDirectory(
                prefix=".opencode-advisor-stage-", dir=self.external,
            ) as temporary:
                directory = Path(temporary) / "source"
                directory.mkdir()
                self.build(directory)
                self.publish(directory)
        print(f"Prepared advisor {self.source.revision} at {self.target}", flush=True)
        return self.target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    arguments = parser.parse_args()
    try:
        AdvisorInstaller(arguments.root).prepare()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"Advisor preparation failed: {error}", file=sys.stderr)
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            print(error.stderr, file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
