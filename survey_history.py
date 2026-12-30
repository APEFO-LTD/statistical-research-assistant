"""What was done with a questionnaire and its answers: a list for the
researcher (docs D56C, section 6).

It stands in the database of the questionnaire and is only added to: a key was
made, its copy saved or opened, a file for participants made, answers taken,
taken back, exported or deleted, the time of keeping changed. It holds days
and numbers; **no answer, no name of a person or of a file, and not who did
it:** the program has no accounts.

**It helps to remember and proves nothing.** It is a file on the researcher's
own computer, and whoever can change the file can change the list. The two
triggers keep this program from changing it, nobody else.

Until D56B these things were kept in three places; what they hold is taken
over when the list begins (:func:`begin`), with the days that are known.
"""

from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass
from datetime import date
import json
from pathlib import Path
import sqlite3

# qcare.history.<kind> has the words for each.
KINDS = ("key", "copy_saved", "copy_opened", "attached", "restored", "discarded", "page", "imported", "withdrawn", "longer", "exported", "deleted",
         "found_again")


@dataclass(frozen=True)
class Entry:
    day: str
    kind: str
    detail: dict


def _there(db: sqlite3.Connection, table: str) -> bool:
    return db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)).fetchone() is not None


def begin(db: sqlite3.Connection) -> None:
    """The list, with what was kept elsewhere until now. Call it before the
    change that is to be noted: what stands in the tables then happened before."""
    if _there(db, "history"):
        return
    earlier = _earlier(db)
    db.execute("CREATE TABLE history (id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT NOT NULL, kind TEXT NOT NULL, detail TEXT NOT NULL)")
    for one in earlier:
        db.execute("INSERT INTO history (day, kind, detail) VALUES (?, ?, ?)", (one.day, one.kind, json.dumps(one.detail, ensure_ascii=False)))
    for action in ("UPDATE", "DELETE"):
        db.execute(f"CREATE TRIGGER history_no_{action.lower()} BEFORE {action} ON history BEGIN SELECT RAISE(ABORT, 'the history is only added to'); END")


def add(db: sqlite3.Connection, kind: str, **detail) -> None:
    """Note what happens now, in the transaction in which it happens."""
    if kind not in KINDS:
        raise ValueError(kind)
    begin(db)
    db.execute("INSERT INTO history (day, kind, detail) VALUES (?, ?, ?)", (date.today().isoformat(), kind, json.dumps(detail, ensure_ascii=False)))


def _earlier(db: sqlite3.Connection) -> list[Entry]:
    """What the tables of D56B tell: the state of each collection, its pages
    and the imports."""
    found = []
    if _there(db, "collections"):
        for definition, state in db.execute("SELECT definition, state FROM collections ORDER BY rowid"):
            try:
                made, state = json.loads(definition), json.loads(state)
                name = {"collection": str(made["id"])}
                found.append(Entry(str(made["created_on"]), "key", name))
            except (KeyError, TypeError, ValueError):
                continue
            for part, kind in (("copy_saved_on", "copy_saved"), ("copy_checked_on", "copy_opened"), ("attached_on", "attached")):
                if state.get(part):
                    found.append(Entry(str(state[part]), kind, name))
            found += [Entry(str(page.get("on", "")), "page", {**name, **{key: value for key, value in page.items() if key != "on"}}) for page in state.get("pages") or ()]
    if _there(db, "imports"):
        for collection, report in db.execute("SELECT collection, report FROM imports ORDER BY id"):
            numbers = json.loads(report)
            found.append(Entry(str(numbers.pop("on", "")), "imported", {"collection": collection, **numbers}))
    return sorted(found, key=lambda one: one.day)


def listed(root: str | Path, survey_id: str) -> list[Entry]:
    """The list, the first thing first. Nothing is written by looking."""
    from survey_collection import _open

    with closing(_open(root, survey_id)) as db:
        if not _there(db, "history"):
            return _earlier(db)
        return [Entry(day, kind, json.loads(detail)) for day, kind, detail in db.execute("SELECT day, kind, detail FROM history ORDER BY id")]


def note(root: str | Path, survey_id: str, kind: str, **detail) -> None:
    """:func:`add` for something that changes nothing else in the database."""
    from survey_collection import _open

    with closing(_open(root, survey_id)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        add(db, kind, **detail)


__all__ = ["Entry", "KINDS", "add", "begin", "listed", "note"]
