"""One window at a time (docs D56B.2).

Some steps look at what is here and then change it: a collection is taken in
with its key, a version is put back or gets its number, a collection is taken
back. Two windows of the program, or two programs, that do this at once would
both act on what they saw before the other wrote. :func:`alone` lets them do
it one after the other.

The windows of one person share the store of keys of the operating system,
also when they work with different data folders. So the lock is one for the
person on this computer, and not for a folder. It is the lock of SQLite on a
file without content: the same on every system, for threads and for processes,
and the system gives it back when a program is stopped or killed.

It holds for the windows of this version. One of an earlier version does not
wait; what is written is checked against the database once more for that
reason (``survey_collection``).
"""

from __future__ import annotations

from contextlib import closing, contextmanager
import sqlite3
import threading

import app_paths

WAIT = 20.0                     # seconds; the steps themselves take a part of one
_held = threading.local()


class Busy(OSError):
    """Another window did not finish in time. Nothing was done."""


@contextmanager
def alone(wait: float | None = None):
    """What is done here is done by one window at a time. Within it the same
    thread may ask for it again."""
    if getattr(_held, "depth", 0):
        _held.depth += 1
        try:
            yield
        finally:
            _held.depth -= 1
        return
    with closing(sqlite3.connect(app_paths.person_folder() / "one-window.lock", isolation_level=None,
                                 timeout=WAIT if wait is None else wait)) as lock:
        try:
            lock.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as error:
            if getattr(error, "sqlite_errorcode", 0) & 0xFF not in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise
            raise Busy("Another window of the program is at work with the questionnaires.") from error
        _held.depth = 1
        try:
            yield
        finally:
            _held.depth = 0


__all__ = ["Busy", "WAIT", "alone"]
