"""Exercise Python cleanup ownership, terminal progress, and recovery boundaries."""

from __future__ import annotations

import errno
import io
import json
import os
import pty
import select
import sqlite3
import stat
import subprocess
import tempfile
import termios
import time
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from threading import Event
from unittest.mock import patch

from opencode_cleanup import database
from opencode_cleanup.cli import database_paths, parse_arguments, run_cleanup
from opencode_cleanup.progress import DeletionProgress, PhaseProgress
from opencode_cleanup.retention import CleanupOptions, HistoryCleanup


def create_history(path: Path, count: int = 21) -> None:
    with closing(sqlite3.connect(path)) as connection:
        connection.executescript("""
            PRAGMA journal_mode=WAL;
            PRAGMA foreign_keys=ON;
            CREATE TABLE session (id TEXT PRIMARY KEY,parent_id TEXT,time_updated INTEGER,title TEXT,directory TEXT,revert TEXT);
            CREATE TABLE message (id TEXT PRIMARY KEY,session_id TEXT REFERENCES session(id) ON DELETE CASCADE,time_created INTEGER,time_updated INTEGER,data TEXT);
            CREATE TABLE part (id TEXT PRIMARY KEY,message_id TEXT REFERENCES message(id) ON DELETE CASCADE,session_id TEXT,data TEXT);
            CREATE TABLE event_sequence (aggregate_id TEXT PRIMARY KEY,seq INTEGER);
            CREATE TABLE event (id TEXT PRIMARY KEY,aggregate_id TEXT REFERENCES event_sequence(aggregate_id) ON DELETE CASCADE,type TEXT,data TEXT);
            CREATE INDEX message_session_time_idx ON message(session_id,time_created,id);
            CREATE INDEX part_message_idx ON part(message_id,id);
            CREATE INDEX event_aggregate_idx ON event(aggregate_id,id);
            INSERT INTO session VALUES ('ses_example',NULL,0,'Example','/fixture',NULL);
            INSERT INTO event_sequence VALUES ('ses_example',100000);
        """)
        for number in range(1, count + 1):
            message_id = f"msg_{number:05}"
            connection.execute(
                "INSERT INTO message VALUES (?,'ses_example',?,?, '{}')",
                (message_id, number, number),
            )
            connection.execute(
                "INSERT INTO part VALUES (?,?,'ses_example',?)",
                (f"prt_{number}", message_id, json.dumps({"text": "x" * 1024})),
            )
            connection.execute(
                "INSERT INTO event VALUES (?,'ses_example','message.updated.1',?)",
                (f"evt_{number}", json.dumps({"info": {"id": message_id}})),
            )
        connection.commit()


class Terminal(io.StringIO):
    def isatty(self) -> bool:
        return True


class HeartbeatOutput(io.StringIO):
    def __init__(self) -> None:
        super().__init__()
        self.heartbeat = Event()

    def write(self, text: str) -> int:
        written = super().write(text)
        if "still running" in text:
            self.heartbeat.set()
        return written


class ProgressTests(unittest.TestCase):
    def test_unknown_duration_phase_reports_while_work_is_still_running(self) -> None:
        console = HeartbeatOutput()
        with (
            redirect_stdout(console),
            PhaseProgress("SQLite VACUUM", interval=0.01, stream=io.StringIO()),
        ):
            self.assertTrue(console.heartbeat.wait(timeout=2), "no live phase update")
            self.assertIn("started", console.getvalue())
            self.assertIn("still running", console.getvalue())
            self.assertNotIn(": complete", console.getvalue())
        text = console.getvalue()
        self.assertIn("SQLite VACUUM: complete", text)
        self.assertNotIn("%", text)

    def test_unknown_duration_terminal_phase_shows_elapsed_time_without_percent(
        self,
    ) -> None:
        terminal = Terminal()
        console = io.StringIO()
        with (
            redirect_stdout(console),
            PhaseProgress("Validating copy", stream=terminal),
        ):
            pass
        self.assertIn("elapsed", terminal.getvalue())
        self.assertNotIn("%", terminal.getvalue())
        self.assertIn("Validating copy: complete", console.getvalue())

    def test_failed_or_interrupted_phase_is_not_reported_as_complete(self) -> None:
        for error, status in (
            (database.CleanupError("fixture failure"), "failed"),
            (KeyboardInterrupt(), "interrupted"),
        ):
            with self.subTest(status=status):
                console = io.StringIO()
                with (
                    self.assertRaises(type(error)),
                    redirect_stdout(console),
                    PhaseProgress("Validating copy", stream=io.StringIO()),
                ):
                    raise error
                self.assertIn(f"Validating copy: {status}", console.getvalue())
                self.assertNotIn("Validating copy: complete", console.getvalue())

    def test_tqdm_renders_a_real_terminal_progress_bar(self) -> None:
        terminal = Terminal()
        console = io.StringIO()
        with (
            redirect_stdout(console),
            DeletionProgress("fixture", 5, "messages", terminal) as progress,
        ):
            progress.update(2)
            progress.update(3)
        self.assertIn("100%", terminal.getvalue())
        self.assertIn("5/5", terminal.getvalue())
        self.assertIn("messages", terminal.getvalue())
        self.assertEqual(console.getvalue(), "")

    def test_partial_progress_is_not_reported_as_complete(self) -> None:
        terminal = Terminal()
        with (
            self.assertRaises(database.CleanupError),
            DeletionProgress("fixture", 5, "messages", terminal) as progress,
        ):
            progress.update(2)
            raise database.CleanupError("fixture failure")
        self.assertIn("2/5", terminal.getvalue())
        self.assertNotIn("100%", terminal.getvalue())


class HistoryTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="python-cleanup-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.path = self.root / "history's.db"

    def test_cli_displays_tqdm_in_a_terminal_and_cleans_the_fixture(self) -> None:
        create_history(self.path)
        master, slave = pty.openpty()
        termios.tcsetwinsize(slave, (24, 100))
        process: subprocess.Popen[bytes] | None = None
        chunks: list[bytes] = []
        try:
            process = subprocess.Popen(
                [
                    str(Path(__file__).parent / "cleanup-sessions"),
                    "--keep-percent",
                    "5",
                    "--execute",
                ],
                cwd=self.root,
                env={
                    **os.environ,
                    "OPENCODE_DB": str(self.path),
                    "OPENCODE_LOCAL_DB": str(self.root / "absent.db"),
                },
                stdin=subprocess.DEVNULL,
                stdout=slave,
                stderr=slave,
            )
            os.close(slave)
            slave = -1
            deadline = time.monotonic() + 30
            while True:
                timeout = deadline - time.monotonic()
                if timeout <= 0 or not select.select([master], [], [], timeout)[0]:
                    self.fail("terminal cleanup timed out")
                try:
                    chunk = os.read(master, 65536)
                except OSError as error:
                    if error.errno != errno.EIO:
                        raise
                    break
                if not chunk:
                    break
                chunks.append(chunk)
            returncode = process.wait(timeout=5)
        finally:
            if slave != -1:
                os.close(slave)
            os.close(master)
            if process is not None and process.poll() is None:
                process.kill()
                process.wait(timeout=5)
        output = b"".join(chunks).decode()
        self.assertEqual(returncode, 0, output)
        self.assertIn("100%", output)
        self.assertIn("11/11", output)
        self.assertIn("messages", output)
        with closing(sqlite3.connect(self.path)) as connection:
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM message").fetchone()[0], 10
            )

    def test_large_history_uses_exact_retention_and_leaves_no_snapshot_tables(
        self,
    ) -> None:
        create_history(self.path, 4000)
        options = CleanupOptions(keep_percent=5, batch_size=173, execute=True)
        output = io.StringIO()
        with closing(database.connect_database(self.path, writable=True)) as connection:
            with redirect_stdout(output):
                HistoryCleanup(connection, options, cutoff=0).trim_messages("fixture")
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM message").fetchone()[0], 200
            )
            self.assertEqual(
                connection.execute("SELECT MIN(time_created) FROM message").fetchone()[
                    0
                ],
                3801,
            )
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM part").fetchone()[0], 200
            )
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM event").fetchone()[0], 200
            )
            self.assertEqual(
                connection.execute("SELECT seq FROM event_sequence").fetchone()[0],
                100000,
            )
            self.assertIsNone(connection.execute("PRAGMA foreign_key_check").fetchone())
            self.assertIsNone(
                connection.execute(
                    "SELECT name FROM sqlite_master WHERE name LIKE 'cleanup_%'"
                ).fetchone()
            )
        text = output.getvalue()
        self.assertLess(
            text.index("message deletion complete"),
            text.index("checking foreign-key references: started"),
        )
        self.assertLess(
            text.index("checking foreign-key references: complete"),
            text.index("checkpointing write-ahead log: started"),
        )
        self.assertIn("compaction still pending", text)

    def test_checkpoint_consumes_raw_sqlite_status(self) -> None:
        create_history(self.path)
        output = io.StringIO()
        with (
            closing(database.connect_database(self.path, writable=True)) as connection,
            redirect_stdout(output),
        ):
            database.checkpoint(connection)
        self.assertEqual(output.getvalue(), "")

    def test_transaction_rolls_back_when_interrupted(self) -> None:
        create_history(self.path)
        with closing(database.connect_database(self.path, writable=True)) as connection:
            with self.assertRaises(KeyboardInterrupt), database.transaction(connection):
                connection.execute("DELETE FROM message")
                raise KeyboardInterrupt()
            self.assertFalse(connection.in_transaction)
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM message").fetchone()[0], 21
            )
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM part").fetchone()[0], 21
            )

    def test_dry_run_uses_read_only_database_and_preserves_file(self) -> None:
        create_history(self.path)
        before = self.path.read_bytes()
        self.path.chmod(0o444)
        environment = {
            "OPENCODE_DB": str(self.path),
            "OPENCODE_LOCAL_DB": str(self.root / "absent.db"),
        }
        try:
            with patch.dict(os.environ, environment), redirect_stdout(io.StringIO()):
                run_cleanup(parse_arguments(["--keep-percent", "5", "--list"]))
            self.assertEqual(self.path.read_bytes(), before)
            with (
                closing(
                    database.connect_database(self.path, writable=False)
                ) as connection,
                self.assertRaises(sqlite3.OperationalError),
            ):
                connection.execute("DELETE FROM message")
        finally:
            self.path.chmod(0o600)

    def test_same_database_via_symlink_is_selected_once(self) -> None:
        create_history(self.path)
        alias = self.root / "alias.db"
        alias.symlink_to(self.path)
        with patch.dict(
            os.environ, {"OPENCODE_DB": str(self.path), "OPENCODE_LOCAL_DB": str(alias)}
        ):
            self.assertEqual(database_paths(), [(self.path, "main database")])

    def test_all_databases_pass_preflight_before_any_deletion(self) -> None:
        create_history(self.path)
        local = self.root / "local.db"
        create_history(local)
        with closing(sqlite3.connect(local)) as connection:
            connection.execute(
                "INSERT INTO session VALUES ('ses_child','ses_example',9223372036854775807,'Child','/fixture',NULL)"
            )
            connection.commit()
        environment = {"OPENCODE_DB": str(self.path), "OPENCODE_LOCAL_DB": str(local)}
        with (
            patch.dict(os.environ, environment),
            patch("opencode_cleanup.cli.ensure_closed"),
            self.assertRaisesRegex(database.CleanupError, "child sessions"),
        ):
            run_cleanup(parse_arguments(["--execute"]))
        with closing(sqlite3.connect(self.path)) as connection:
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM session").fetchone()[0], 1
            )
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM message").fetchone()[0], 21
            )

    def test_open_database_blocks_execution(self) -> None:
        create_history(self.path)
        with closing(sqlite3.connect(self.path)) as connection:
            connection.execute("SELECT * FROM session").fetchall()
            with self.assertRaisesRegex(database.CleanupError, "still has"):
                database.ensure_closed(self.path)

    def test_compaction_preserves_data_permissions_and_removes_staging(self) -> None:
        create_history(self.path)
        self.path.chmod(0o640)
        output = io.StringIO()
        with redirect_stdout(output):
            database.compact_database(self.path)
        text = output.getvalue()
        phases = (
            "checkpointing before compaction",
            "compacting database (SQLite VACUUM)",
            "validating compacted copy (integrity and references)",
            "installing compacted database",
            "verifying installed database (integrity and references)",
            "removing temporary compaction files",
        )
        starts = [text.index(f"{phase}: started") for phase in phases]
        self.assertEqual(starts, sorted(starts))
        self.assertLess(
            text.index("removing temporary compaction files: complete"),
            text.index("Compaction complete:"),
        )
        self.assertNotRegex(text, r"(?m)^\d+\|\d+\|\d+\s*$")
        database.validate_database(self.path)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o640)
        self.assertEqual(
            sorted(path.name for path in self.root.iterdir()), [self.path.name]
        )
        with closing(sqlite3.connect(self.path)) as connection:
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM message").fetchone()[0], 21
            )

    def test_failed_replacement_validation_restores_original_database(self) -> None:
        create_history(self.path)
        before = self.path.read_bytes()
        original_validation = database.validate_database

        def validate(path: Path) -> None:
            if path == self.path:
                raise database.CleanupError("fixture replacement failure")
            original_validation(path)

        with (
            patch.object(database, "validate_database", side_effect=validate),
            redirect_stdout(io.StringIO()),
            self.assertRaisesRegex(database.CleanupError, "replacement failure"),
        ):
            database.compact_database(self.path)
        self.assertEqual(self.path.read_bytes(), before)
        original_validation(self.path)
        self.assertFalse(list(self.root.glob("*.compact-*")))
        self.assertFalse(list(self.root.glob("*.before-compaction-*")))

    def test_interrupted_swap_restores_original_database(self) -> None:
        create_history(self.path)
        before = self.path.read_bytes()
        original_replace = os.replace

        def replace(source: Path, destination: Path) -> None:
            if ".compact-" in source.name:
                raise KeyboardInterrupt()
            original_replace(source, destination)

        with (
            patch.object(database.os, "replace", side_effect=replace),
            redirect_stdout(io.StringIO()),
            self.assertRaises(KeyboardInterrupt),
        ):
            database.compact_database(self.path)
        self.assertEqual(self.path.read_bytes(), before)
        database.validate_database(self.path)
        self.assertFalse(list(self.root.glob("*.compact-*")))
        self.assertFalse(list(self.root.glob("*.before-compaction-*")))


if __name__ == "__main__":
    unittest.main()
