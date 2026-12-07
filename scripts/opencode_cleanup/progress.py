"""Terminal progress bars and readable redirected progress output."""

from __future__ import annotations

import sys
import time
from threading import Event, Thread
from types import TracebackType
from typing import Self, TextIO

from tqdm import tqdm


class PhaseProgress:
    """Report elapsed time during work whose completion percentage is unknown."""

    def __init__(
        self,
        label: str,
        *,
        enabled: bool = True,
        interval: float = 5.0,
        stream: TextIO | None = None,
    ) -> None:
        if interval <= 0:
            raise ValueError("progress interval must be positive")
        self.label = label
        self.enabled = enabled
        self.interval = interval
        self.stream = stream
        self._stop = Event()
        self._thread: Thread | None = None
        self._bar: tqdm | None = None
        self._started = 0.0

    def __enter__(self) -> Self:
        if not self.enabled:
            return self
        self._started = time.monotonic()
        self.console = sys.stdout
        output = sys.stderr if self.stream is None else self.stream
        self.interactive = output.isatty()
        print(f"{self.label}: started", file=self.console, flush=True)
        self._bar = tqdm(
            total=None,
            desc=self.label,
            bar_format="{desc} | elapsed {elapsed}",
            file=output,
            disable=not self.interactive,
            dynamic_ncols=True,
            leave=False,
        )
        self._thread = Thread(target=self._heartbeat, daemon=True)
        self._thread.start()
        return self

    def _heartbeat(self) -> None:
        while not self._stop.wait(self.interval):
            if self.interactive:
                if self._bar is not None:
                    self._bar.refresh()
            else:
                elapsed = time.monotonic() - self._started
                print(
                    f"{self.label}: still running ({elapsed:.1f}s elapsed)",
                    file=self.console,
                    flush=True,
                )

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if not self.enabled:
            return
        self._stop.set()
        if self._thread is not None:
            self._thread.join()
        if self._bar is not None:
            self._bar.close()
        elapsed = time.monotonic() - self._started
        status = "complete" if exc_type is None else "failed"
        if exc_type is not None and issubclass(exc_type, KeyboardInterrupt):
            status = "interrupted"
        print(f"{self.label}: {status} ({elapsed:.1f}s)", file=self.console, flush=True)


class DeletionProgress:
    """Advance only after a deletion batch commits successfully."""

    def __init__(
        self, label: str, total: int, unit: str, stream: TextIO | None = None
    ) -> None:
        self.label = label
        self.total = total
        self.unit = unit
        self.deleted = 0
        output = sys.stderr if stream is None else stream
        self.interactive = output.isatty()
        self.bar = tqdm(
            total=total,
            desc=label,
            unit=unit,
            file=output,
            disable=not self.interactive,
            dynamic_ncols=True,
        )
        if not self.interactive:
            self.report()

    def report(self) -> None:
        percent = self.deleted * 100 // self.total if self.total else 100
        print(
            f"{self.label}: deleted {self.deleted}/{self.total} {self.unit} "
            f"({percent}%); {self.total - self.deleted} remaining",
            flush=True,
        )

    def update(self, deleted: int) -> None:
        self.deleted += deleted
        self.bar.update(deleted)
        if not self.interactive:
            self.report()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.bar.close()
