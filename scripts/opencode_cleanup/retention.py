"""Retention rules and snapshot-based, transactional history deletion."""

from __future__ import annotations

import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass

from .database import (
    CleanupError,
    check_foreign_keys,
    checkpoint,
    has_table,
    transaction,
)
from .progress import DeletionProgress, PhaseProgress


@dataclass(frozen=True)
class CleanupOptions:
    days: int = 30
    trim_days: int | None = None
    keep_percent: int | None = None
    batch_size: int = 10
    session_ids: tuple[str, ...] = ()
    keep_session_ids: tuple[str, ...] = ()
    execute: bool = False
    list_candidates: bool = False

    @property
    def trims_messages(self) -> bool:
        return self.trim_days is not None or self.keep_percent is not None

    def session_filter(self, alias: str = "session") -> tuple[str, list[str]]:
        clauses = ["1=1"]
        parameters: list[str] = []
        for ids, operator in (
            (self.session_ids, "IN"),
            (self.keep_session_ids, "NOT IN"),
        ):
            if ids:
                placeholders = ",".join("?" for _ in ids)
                clauses.append(f"{alias}.id {operator} ({placeholders})")
                parameters.extend(ids)
        return " AND ".join(clauses), parameters


def print_table(headers: Sequence[str], rows: Sequence[sqlite3.Row]) -> None:
    if rows:
        print("\t".join(headers), flush=True)
        for row in rows:
            print(
                "\t".join("" if value is None else str(value) for value in row),
                flush=True,
            )


class HistoryCleanup:
    """Keep all batching and candidate state in one owned SQLite connection."""

    def __init__(
        self, connection: sqlite3.Connection, options: CleanupOptions, cutoff: int
    ) -> None:
        self.connection = connection
        self.options = options
        self.cutoff = cutoff

    def selected_sessions(self) -> tuple[str, list[str | int]]:
        clause, parameters = self.options.session_filter()
        return f"session.time_updated < ? AND {clause}", [self.cutoff, *parameters]

    def preflight(self) -> None:
        if self.options.trims_messages:
            if not has_table(self.connection, "message"):
                raise CleanupError("database has no message table")
            return
        clause, parameters = self.selected_sessions()
        child = self.connection.execute(
            f"""WITH eligible AS (SELECT id FROM session WHERE {clause})
            SELECT child.id FROM session child JOIN eligible ON child.parent_id=eligible.id
            WHERE child.id NOT IN (SELECT id FROM eligible) LIMIT 1""",
            parameters,
        ).fetchone()
        if child is not None:
            raise CleanupError(
                f"old sessions have newer or excluded child sessions ({child[0]})"
            )

    def delete_sessions(self, label: str, *, delete_sync_sequences: bool) -> None:
        clause, parameters = self.selected_sessions()
        self.connection.execute(
            "CREATE TEMP TABLE cleanup_sessions (id TEXT PRIMARY KEY)"
        )
        self.connection.execute(
            f"INSERT INTO cleanup_sessions SELECT id FROM session WHERE {clause} ORDER BY time_updated,id",
            parameters,
        )
        total = self.connection.execute(
            "SELECT COUNT(*) FROM cleanup_sessions"
        ).fetchone()[0]
        print(
            f"{label}: {total} sessions older than {self.options.days} days", flush=True
        )
        if self.options.list_candidates:
            rows = self.connection.execute("""
                SELECT session.id, datetime(time_updated/1000,'unixepoch','localtime'), title, directory
                FROM session JOIN cleanup_sessions USING(id) ORDER BY time_updated,session.id
            """).fetchall()
            print_table(("id", "updated", "title", "directory"), rows)
        if not self.options.execute or not total:
            return
        self.connection.execute(
            "CREATE TEMP TABLE cleanup_session_batch (id TEXT PRIMARY KEY)"
        )
        with DeletionProgress(label, total, "sessions") as progress:
            while progress.deleted < total:
                with transaction(self.connection):
                    self.connection.execute("DELETE FROM cleanup_session_batch")
                    self.connection.execute(
                        "INSERT INTO cleanup_session_batch SELECT id FROM cleanup_sessions ORDER BY rowid LIMIT ?",
                        (self.options.batch_size,),
                    )
                    count = self.connection.execute(
                        "SELECT COUNT(*) FROM cleanup_session_batch"
                    ).fetchone()[0]
                    if delete_sync_sequences and has_table(
                        self.connection, "event_sequence"
                    ):
                        self.connection.execute(
                            "DELETE FROM event_sequence WHERE aggregate_id IN (SELECT id FROM cleanup_session_batch)"
                        )
                    self.connection.execute(
                        "DELETE FROM session WHERE id IN (SELECT id FROM cleanup_session_batch)"
                    )
                    remaining = self.connection.execute(
                        "SELECT COUNT(*) FROM session JOIN cleanup_session_batch USING(id)"
                    ).fetchone()[0]
                    if not count or remaining:
                        raise CleanupError(f"{label} session deletion made no progress")
                    self.connection.execute(
                        "DELETE FROM cleanup_sessions WHERE id IN (SELECT id FROM cleanup_session_batch)"
                    )
                progress.update(count)
        self.finish_cleanup(label)

    def finish_cleanup(self, label: str) -> None:
        with PhaseProgress(f"{label}: checking foreign-key references"):
            check_foreign_keys(self.connection)
        with PhaseProgress(f"{label}: checkpointing write-ahead log"):
            checkpoint(self.connection)
        print(
            f"{label}: deletion and checks complete; compaction still pending",
            flush=True,
        )

    def trim_messages(self, label: str) -> None:
        self.connection.executescript("""
            CREATE TEMP TABLE cleanup_pending (id TEXT PRIMARY KEY, session_id TEXT NOT NULL);
            CREATE TEMP TABLE cleanup_message_ids (id TEXT PRIMARY KEY, session_id TEXT NOT NULL);
            CREATE TEMP TABLE cleanup_event_ids (
                message_id TEXT, event_id TEXT, PRIMARY KEY(message_id,event_id));
        """)
        clause, parameters = self.options.session_filter()
        if self.options.keep_percent is None:
            with PhaseProgress(
                f"{label}: selecting messages to trim", enabled=self.options.execute
            ):
                self.connection.execute(
                    f"""INSERT INTO cleanup_pending SELECT id,session_id FROM message
                    WHERE time_created < ? AND session_id IN (SELECT id FROM session WHERE {clause})
                    ORDER BY time_created,id""",
                    [self.cutoff, *parameters],
                )
            self.trim_snapshot(
                label, f"messages created more than {self.options.trim_days} days ago"
            )
        else:
            with PhaseProgress(
                f"{label}: counting session messages", enabled=self.options.execute
            ):
                rows = self.connection.execute(
                    f"""SELECT session.id,COUNT(message.id) FROM session
                    LEFT JOIN message ON message.session_id=session.id
                    WHERE session.id IN (SELECT id FROM session WHERE {clause})
                    GROUP BY session.id ORDER BY session.id""",
                    parameters,
                ).fetchall()
            if not rows:
                print(f"{label}: no matching sessions", flush=True)
            for session_id, total in rows:
                keep = min(
                    total, max(10, (total * self.options.keep_percent + 99) // 100)
                )
                with PhaseProgress(
                    f"{label} / {session_id}: selecting messages to trim",
                    enabled=self.options.execute and total > keep,
                ):
                    self.connection.execute("DELETE FROM cleanup_pending")
                    self.connection.execute(
                        """INSERT INTO cleanup_pending
                        SELECT id,session_id FROM (
                            SELECT id,session_id,time_created FROM message WHERE session_id=?
                            ORDER BY time_created DESC,id DESC LIMIT -1 OFFSET ?
                        ) ORDER BY time_created,id""",
                        (session_id, keep),
                    )
                description = f"messages to trim (keep newest {keep} of {total}; {self.options.keep_percent}%, minimum 10)"
                self.trim_snapshot(f"{label} / {session_id}", description)
        if self.options.execute:
            self.finish_cleanup(label)

    def index_event_references(self) -> bool:
        self.connection.execute("DELETE FROM cleanup_event_ids")
        if not has_table(self.connection, "event"):
            return False
        # Parse event payloads once, then use the message-keyed index per batch.
        self.connection.executescript("""
            CREATE TEMP TABLE cleanup_event_refs AS SELECT id,aggregate_id,
                json_extract(data,'$.info.id') AS info_id,
                json_extract(data,'$.part.messageID') AS part_message_id,
                json_extract(data,'$.messageID') AS removed_message_id
            FROM event WHERE aggregate_id IN (SELECT DISTINCT session_id FROM cleanup_pending);
            INSERT OR IGNORE INTO cleanup_event_ids
                SELECT refs.info_id,refs.id FROM cleanup_event_refs refs JOIN cleanup_pending pending
                  ON pending.id=refs.info_id AND pending.session_id=refs.aggregate_id
                UNION ALL
                SELECT refs.part_message_id,refs.id FROM cleanup_event_refs refs JOIN cleanup_pending pending
                  ON pending.id=refs.part_message_id AND pending.session_id=refs.aggregate_id
                UNION ALL
                SELECT refs.removed_message_id,refs.id FROM cleanup_event_refs refs JOIN cleanup_pending pending
                  ON pending.id=refs.removed_message_id AND pending.session_id=refs.aggregate_id;
            DROP TABLE cleanup_event_refs;
        """)
        return True

    def trim_snapshot(self, label: str, description: str) -> None:
        total = self.connection.execute(
            "SELECT COUNT(*) FROM cleanup_pending"
        ).fetchone()[0]
        print(f"{label}: {total} {description}", flush=True)
        if self.options.list_candidates:
            rows = self.connection.execute("""
                SELECT session.id,session.title,session.directory,COUNT(*),
                  datetime(MIN(message.time_created)/1000,'unixepoch','localtime'),
                  datetime(MAX(message.time_created)/1000,'unixepoch','localtime')
                FROM message JOIN cleanup_pending ON message.id=cleanup_pending.id
                JOIN session ON session.id=message.session_id
                GROUP BY session.id ORDER BY MIN(message.time_created)
            """).fetchall()
            print_table(
                (
                    "id",
                    "title",
                    "directory",
                    "messages_to_trim",
                    "oldest_message",
                    "newest_message_to_trim",
                ),
                rows,
            )
        if not self.options.execute or not total:
            return
        with PhaseProgress(f"{label}: indexing sync-event references"):
            has_events = self.index_event_references()
        with DeletionProgress(label, total, "messages") as progress:
            while progress.deleted < total:
                with transaction(self.connection):
                    self.connection.execute("DELETE FROM cleanup_message_ids")
                    self.connection.execute(
                        "INSERT INTO cleanup_message_ids SELECT id,session_id FROM cleanup_pending ORDER BY rowid LIMIT ?",
                        (self.options.batch_size,),
                    )
                    expected = self.connection.execute(
                        "SELECT COUNT(*) FROM cleanup_message_ids"
                    ).fetchone()[0]
                    if has_events:
                        self.connection.execute("""DELETE FROM event WHERE id IN (
                            SELECT refs.event_id FROM cleanup_message_ids batch
                            CROSS JOIN cleanup_event_ids refs WHERE refs.message_id=batch.id)
                        """)
                    self.connection.execute("""UPDATE session SET revert=NULL
                        WHERE id IN (SELECT session_id FROM cleanup_message_ids)
                        AND json_extract(revert,'$.messageID') IN (SELECT id FROM cleanup_message_ids)
                    """)
                    deleted = self.connection.execute(
                        "DELETE FROM message WHERE id IN (SELECT id FROM cleanup_message_ids)"
                    ).rowcount
                    if not expected or deleted != expected:
                        raise CleanupError(
                            f"{label} trimming did not delete its expected batch"
                        )
                    self.connection.execute(
                        "DELETE FROM cleanup_pending WHERE id IN (SELECT id FROM cleanup_message_ids)"
                    )
                progress.update(deleted)
        print(f"{label}: message deletion complete", flush=True)
