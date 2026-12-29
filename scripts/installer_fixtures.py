"""Network-free source and npm fixtures shared by installer integration tests."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]


def git(directory: Path, *arguments: str) -> str:
    result = subprocess.run(
        [
            "git", "-c", "user.name=Installer fixture",
            "-c", "user.email=installer@example.invalid",
            "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
            *arguments,
        ],
        cwd=directory, check=True, capture_output=True, text=True,
    )
    return result.stdout.strip()


def create_install_fixture(base: Path) -> tuple[Path, dict[str, str]]:
    """Copy this worktree's installer and give it a local upstream and fake npm."""
    base = base.resolve()
    source = base / "worktrees/main"
    source.mkdir(parents=True)
    (base / ".git-store").mkdir()
    for directory in ("skills", "commands", "codex/agents"):
        shutil.copytree(ROOT / directory, source / directory)
    for relative in (
        "install.sh", "opencode.base.jsonc", "codex/config.toml",
        "scripts/apply_layer.py", "scripts/merge_config.py", "scripts/prepare_advisor.py",
    ):
        original = ROOT / relative
        target = source / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(original, target)

    upstream = base / "upstream"
    (upstream / "src").mkdir(parents=True)
    (upstream / "src/index.js").write_text("export const message = 'upstream';\n")
    (upstream / ".gitignore").write_text("node_modules/\n")
    (upstream / "package.json").write_text(json.dumps({
        "name": "advisor-fixture", "version": "1.0.0", "type": "module",
        "scripts": {"build": "unused-fake-npm-build"},
    }))
    (upstream / "package-lock.json").write_text("{}\n")
    git(upstream, "init", "--quiet")
    git(upstream, "add", ".")
    git(upstream, "commit", "--quiet", "-m", "Fixture upstream")
    revision = git(upstream, "rev-parse", "HEAD")
    patches = source / "patches/opencode-advisor"
    patches.mkdir(parents=True)
    (patches / "source.json").write_text(json.dumps({
        "repository": str(upstream), "revision": revision, "patches": [],
    }))

    commands = base / "bin"
    commands.mkdir()
    npm = commands / "npm"
    npm.write_text(
        "#!/usr/bin/env python3\n"
        "import json, os, pathlib, sys\n"
        "with open(os.environ['FIXTURE_NPM_LOG'], 'a') as log:\n"
        "    log.write(json.dumps(sys.argv[1:]) + '\\n')\n"
        "if os.environ.get('FIXTURE_NPM_FAIL') == sys.argv[1]:\n"
        "    raise SystemExit(17)\n"
        "if sys.argv[1] == 'ci':\n"
        "    pathlib.Path('node_modules').mkdir(exist_ok=True)\n"
        "elif sys.argv[1:] == ['run', 'build']:\n"
        "    pathlib.Path('dist').mkdir(exist_ok=True)\n"
        "    pathlib.Path('dist/index.js').write_bytes(pathlib.Path('src/index.js').read_bytes())\n"
        "else:\n"
        "    raise SystemExit('Unexpected npm command')\n"
    )
    npm.chmod(0o755)
    return source, {
        **os.environ,
        "PATH": str(commands) + os.pathsep + os.environ["PATH"],
        "FIXTURE_NPM_LOG": str(base / "npm.jsonl"),
        "PYTHONDONTWRITEBYTECODE": "1",
        "GIT_TERMINAL_PROMPT": "0",
    }
