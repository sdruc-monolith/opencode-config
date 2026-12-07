"""SQLite connection ownership, transactions, validation, and safe file replacement."""

from __future__ import annotations

import os
import shutil
import sqlite3
import stat
import subprocess
import tempfile
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

from .progress import PhaseProgress


class CleanupError(Exception):
    """A cleanup precondition or invariant was not satisfied."""


def connect_database(path: Path, *, writable: bool) -> sqlite3.Connection:
    mode = "rw" if writable else "ro"
    connection = sqlite3.connect(
        f"{path.resolve().as_uri()}?mode={mode}",
        uri=True,
        timeout=30,
        isolation_level=None,
    )
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys=ON")
    return connection


@contextmanager
def transaction(connection: sqlite3.Connection) -> Iterator[None]:
    connection.execute("BEGIN IMMEDIATE")
    try:
        yield
        connection.commit()
    except BaseException:
        connection.rollback()
        raise


def has_table(connection: sqlite3.Connection, name: str) -> bool:
    return (
        connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
            (name,),
        ).fetchone()
        is not None
    )


def ensure_closed(path: Path) -> None:
    if shutil.which("lsof") is None:
        raise CleanupError("lsof is required to check that OpenCode is closed")
    result = subprocess.run(
        ["lsof", "-nP", str(path), f"{path}-wal", f"{path}-shm"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0:
        raise CleanupError(
            f"OpenCode still has {path} open; close all OpenCode sessions and rerun"
        )
    if result.returncode != 1:
        raise CleanupError(
            f"could not check open handles for {path}: {result.stderr.strip()}"
        )


def check_foreign_keys(connection: sqlite3.Connection) -> None:
    if connection.execute("PRAGMA foreign_key_check").fetchone() is not None:
        raise CleanupError("foreign-key violations found after cleanup")


def validate_database(path: Path) -> None:
    with closing(connect_database(path, writable=False)) as connection:
        results = [row[0] for row in connection.execute("PRAGMA quick_check")]
        if results != ["ok"]:
            raise CleanupError(f"database validation failed for {path}: {results}")
        check_foreign_keys(connection)


def checkpoint(connection: sqlite3.Connection) -> None:
    result = connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
    if result is not None and result[0] != 0:
        raise CleanupError(
            "write-ahead log checkpoint is busy; close other database users"
        )


def temporary_path(path: Path, suffix: str) -> Path:
    descriptor, name = tempfile.mkstemp(
        prefix=f"{path.name}.{suffix}-", dir=path.parent
    )
    os.close(descriptor)
    return Path(name)


def compact_database(path: Path) -> None:
    """Validate the compacted copy and restore the original on a failed swap."""
    with PhaseProgress(f"{path.name}: checking open database handles"):
        ensure_closed(path)
    compact = temporary_path(path, "compact")
    backup: Path | None = None
    original_moved = False
    try:
        print(f"Compacting database: {path} (SQLite VACUUM)", flush=True)
        with closing(connect_database(path, writable=True)) as connection:
            with PhaseProgress(f"{path.name}: checkpointing before compaction"):
                checkpoint(connection)
            with PhaseProgress(f"{path.name}: compacting database (SQLite VACUUM)"):
                connection.execute("VACUUM INTO ?", (str(compact),))
        with PhaseProgress(
            f"{path.name}: validating compacted copy (integrity and references)"
        ):
            validate_database(compact)
        with PhaseProgress(f"{path.name}: installing compacted database"):
            compact.chmod(stat.S_IMODE(path.stat().st_mode))
            ensure_closed(path)
            backup = temporary_path(path, "before-compaction")
            os.replace(path, backup)
            original_moved = True
            for suffix in ("-wal", "-shm"):
                Path(f"{path}{suffix}").unlink(missing_ok=True)
            os.replace(compact, path)
        with PhaseProgress(
            f"{path.name}: verifying installed database (integrity and references)"
        ):
            validate_database(path)
    except BaseException:
        if original_moved and backup is not None:
            try:
                os.replace(backup, path)
                original_moved = False
            except OSError as restore_error:
                raise CleanupError(
                    f"restore failed; original database retained at {backup}"
                ) from restore_error
        raise
    else:
        original_moved = False
    finally:
        with PhaseProgress(f"{path.name}: removing temporary compaction files"):
            compact.unlink(missing_ok=True)
            if backup is not None and not original_moved:
                backup.unlink(missing_ok=True)
    print(f"Compaction complete: {path}", flush=True)
