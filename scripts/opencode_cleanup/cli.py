"""Argument parsing and orchestration for the cleanup command."""

from __future__ import annotations

import argparse
import os
import re
import signal
import sqlite3
import sys
import time
from contextlib import ExitStack, closing
from pathlib import Path
from types import FrameType

from .database import (
    CleanupError,
    compact_database,
    connect_database,
    ensure_closed,
    has_table,
)
from .progress import PhaseProgress
from .retention import CleanupOptions, HistoryCleanup


def positive_integer(value: str) -> int:
    if not re.fullmatch(r"[0-9]+", value) or int(value) < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    number = int(value)
    if number > 2**63 - 1:
        raise argparse.ArgumentTypeError("is too large for SQLite")
    return number


def percentage(value: str) -> int:
    number = positive_integer(value)
    if number > 100:
        raise argparse.ArgumentTypeError("must be from 1 to 100")
    return number


def session_id(value: str) -> str:
    if not re.fullmatch(r"ses_[A-Za-z0-9_]+", value):
        raise argparse.ArgumentTypeError(f"invalid session ID: {value}")
    return value


def parse_arguments(argv: list[str] | None = None) -> CleanupOptions:
    parser = argparse.ArgumentParser(
        description="Clean OpenCode history. Defaults to a dry run deleting sessions inactive for 30 days.",
        allow_abbrev=False,
    )
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--days",
        type=positive_integer,
        metavar="N",
        help="delete whole sessions not updated for N days (default: 30)",
    )
    modes.add_argument(
        "--trim-days",
        type=positive_integer,
        metavar="N",
        help="trim messages created more than N days ago, preserving sessions",
    )
    modes.add_argument(
        "--keep-percent",
        type=percentage,
        metavar="N",
        help="keep newest N%% per session, rounded up, or newest 10 messages, whichever is greater",
    )
    parser.add_argument(
        "--batch-size",
        type=positive_integer,
        metavar="N",
        help="records per transaction (defaults: 1000 messages or 10 sessions)",
    )
    parser.add_argument(
        "--session",
        type=session_id,
        action="append",
        default=[],
        metavar="ID",
        help="target this exact session; repeat for multiple sessions",
    )
    parser.add_argument(
        "--keep-session",
        type=session_id,
        action="append",
        default=[],
        metavar="ID",
        help="protect this session; takes precedence over --session; repeatable",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        dest="list_candidates",
        help="list affected sessions",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="apply cleanup and compact databases; OpenCode must be closed",
    )
    args = parser.parse_args(argv)
    days = args.trim_days if args.trim_days is not None else args.days or 30
    if days > (2**63 - 1) // 86_400_000:
        parser.error("day count is too large for SQLite timestamps")
    return CleanupOptions(
        days=args.days or 30,
        trim_days=args.trim_days,
        keep_percent=args.keep_percent,
        batch_size=args.batch_size
        or (
            1000 if args.trim_days is not None or args.keep_percent is not None else 10
        ),
        session_ids=tuple(dict.fromkeys(args.session)),
        keep_session_ids=tuple(dict.fromkeys(args.keep_session)),
        execute=args.execute,
        list_candidates=args.list_candidates,
    )


def database_paths() -> list[tuple[Path, str]]:
    data_dir = Path(
        os.environ.get("OPENCODE_DATA_DIR", "~/.local/share/opencode")
    ).expanduser()
    candidates = (
        (
            Path(os.environ.get("OPENCODE_DB", str(data_dir / "opencode.db"))),
            "main database",
        ),
        (
            Path(
                os.environ.get("OPENCODE_LOCAL_DB", str(data_dir / "opencode-local.db"))
            ),
            "local database",
        ),
    )
    paths: list[tuple[Path, str]] = []
    for candidate, label in candidates:
        path = candidate.expanduser().resolve()
        if path.is_file() and not any(path.samefile(existing) for existing, _ in paths):
            paths.append((path, label))
    return paths


def run_cleanup(options: CleanupOptions) -> None:
    paths = database_paths()
    if options.execute:
        for path, _ in paths:
            ensure_closed(path)
    cutoff = (int(time.time()) - (options.trim_days or options.days) * 86_400) * 1000
    if not options.execute:
        print("Dry run only. Pass --execute to apply cleanup.", flush=True)
    with ExitStack() as stack:
        cleanups: list[tuple[HistoryCleanup, str]] = []
        for path, label in paths:
            connection = stack.enter_context(
                closing(connect_database(path, writable=options.execute))
            )
            if has_table(connection, "session"):
                cleanup = HistoryCleanup(connection, options, cutoff)
                try:
                    cleanup.preflight()
                except CleanupError as error:
                    raise CleanupError(f"{path}: {error}") from error
                cleanups.append((cleanup, label))
        # All databases pass preflight before either database is modified.
        for cleanup, label in cleanups:
            if options.trims_messages:
                cleanup.trim_messages(label)
            else:
                cleanup.delete_sessions(
                    label, delete_sync_sequences=label == "main database"
                )
        # Closing SQLite also releases potentially large temporary snapshots.
        with PhaseProgress(
            "Closing cleanup database connections", enabled=options.execute
        ):
            stack.close()
    if options.execute:
        for path, _ in paths:
            compact_database(path)
        print(
            "Cleanup finished: all database validation and compaction complete.",
            flush=True,
        )


class Terminated(KeyboardInterrupt):
    """Let SIGTERM unwind transactions and compaction recovery."""


def handle_termination(signum: int, frame: FrameType | None) -> None:
    raise Terminated()


def main(argv: list[str] | None = None) -> int:
    options = parse_arguments(argv)
    previous_handler = signal.signal(signal.SIGTERM, handle_termination)
    try:
        run_cleanup(options)
    except Terminated:
        print(
            "Cleanup terminated; unfinished transactions were rolled back.",
            file=sys.stderr,
        )
        return 143
    except KeyboardInterrupt:
        print(
            "Cleanup interrupted; unfinished transactions were rolled back.",
            file=sys.stderr,
        )
        return 130
    except (CleanupError, sqlite3.Error, OSError) as error:
        print(f"cleanup-sessions: {error}", file=sys.stderr)
        return 1
    finally:
        signal.signal(signal.SIGTERM, previous_handler)
    return 0
