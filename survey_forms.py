"""The forms in which a published questionnaire was given out, and what
participants were told (docs D57 S1, D56C C1).

A published version never changes. Around it stand things that a researcher may
change later, each with a number and a fingerprint of its own:

* the **information** for participants (``survey_information``);
* the **form** (``sayviq-form``, version 1): how the questions are shown
  (``questionnaire_presentation``), the look (``questionnaire_theme``), the
  words of the welcome and of the end, the language of the buttons, how the
  file is given back, and the version of the page.

Both are kept as they were on the day when a file for participants was made. A
changed one is the next number; none is written over and none is deleted while
answers name it. A response names both by their fingerprints, so it can be said
later what a person saw.

They stand in the database of the questionnaire, in tables that a program from
before does not look at, and travel with the backup of a project. What the
researcher is still choosing is kept there too (:func:`settings`).
"""

from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass
from datetime import date
import hashlib
import json
from pathlib import Path
import sqlite3

import questionnaire_presentation as qp
import questionnaire_theme as qt
import survey_information as si

FORMAT, VERSION = "sayviq-form", 1
WELCOME = {"heading": 120, "text": 2000, "begin": 40}     # characters at most
END = {"heading": 120, "text": 2000}
_KINDS = {"form": "forms", "information": "information"}


@dataclass(frozen=True)
class Kept:
    """One form or one text of information, as it was given out."""

    number: int
    fingerprint: str
    content: dict
    made_on: str


def fingerprint(content: dict) -> str:
    text = json.dumps(content, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def words(data, limits: dict[str, int]) -> dict[str, str]:
    """The researcher's words for the welcome or the end; empty ones are left out."""
    if not isinstance(data, dict) or set(data) - set(limits) or not all(isinstance(text, str) for text in data.values()):
        raise qp.PresentationError("words")
    made = {name: si._plain(data.get(name, "")) for name in limits}
    for name, most in limits.items():
        if len(made[name]) > most:
            raise qp.PresentationError("words_long", name=name, most=most)
    return {name: text for name, text in made.items() if text}


def make(*, page: int, language: str, asks_in: str = "", returns: str = "", presentation: dict | None = None, theme: dict | None = None,
         welcome: dict | None = None, end: dict | None = None, information: str = "") -> dict:
    """A form. ``information``: the fingerprint of the text that it shows."""
    return {"format": FORMAT, "format_version": VERSION, "page": page, "language": language, "asks_in": asks_in, "returns": returns.strip(),
            "presentation": presentation or qp.checked({"way": qp.BEFORE}), "theme": theme or qt.built_in(),
            "welcome": words(welcome or {}, WELCOME), "end": words(end or {}, END), "information": information}


# ------------------------------------------------------------------- storing
def tables(db: sqlite3.Connection) -> None:
    for name in _KINDS.values():
        db.execute(f"CREATE TABLE IF NOT EXISTS {name} (number INTEGER PRIMARY KEY, fingerprint TEXT UNIQUE NOT NULL, "
                   "content TEXT NOT NULL, made_on TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT NOT NULL)")


def _open(root: str | Path, survey_id: str):
    from survey_collection import _open as opened

    return opened(root, survey_id)


def keep(root: str | Path, survey_id: str, kind: str, content: dict) -> Kept:
    """Keep a form or an information. The same content has the number that it
    had before."""
    table, name, today = _KINDS[kind], fingerprint(content), date.today().isoformat()
    with closing(_open(root, survey_id)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        tables(db)
        db.execute(f"INSERT OR IGNORE INTO {table} (number, fingerprint, content, made_on) "
                   f"VALUES ((SELECT COALESCE(MAX(number), 0) + 1 FROM {table}), ?, ?, ?)", (name, json.dumps(content, ensure_ascii=False), today))
        number, made_on = db.execute(f"SELECT number, made_on FROM {table} WHERE fingerprint = ?", (name,)).fetchone()
    return Kept(number, name, content, made_on)


def kept(root: str | Path, survey_id: str, kind: str) -> list[Kept]:
    """All that were given out, the first one first."""
    from survey_collection import _rows

    try:
        with closing(_open(root, survey_id)) as db:
            return [Kept(number, name, json.loads(content), on) for number, name, content, on in
                    _rows(db, f"SELECT number, fingerprint, content, made_on FROM {_KINDS[kind]} ORDER BY number")]
    except FileNotFoundError:
        return []


def settings(root: str | Path, survey_id: str) -> dict:
    """What the researcher has chosen for the next file: ``presentation``,
    ``theme``, ``welcome``, ``end``, ``information``; and ``longer``, a later end
    of the time of keeping (``survey_keeping``). What cannot be read is left out."""
    from survey_collection import _rows
    from survey_keeping import checked_longer

    checks = {"longer": checked_longer, "presentation": qp.checked, "theme": qt.checked, "welcome": lambda one: words(one, WELCOME), "end": lambda one: words(one, END),
              "information": si.checked}
    found = {}
    try:
        with closing(_open(root, survey_id)) as db:
            rows = _rows(db, "SELECT name, value FROM settings")
    except FileNotFoundError:
        return {}
    for name, value in rows:
        try:
            found[name] = checks[name](json.loads(value))
        except (KeyError, ValueError):
            continue
    return found


def choose(root: str | Path, survey_id: str, **values) -> None:
    """Keep what is chosen now; None takes it away."""
    with closing(_open(root, survey_id)) as db, db:
        tables(db)
        for name, value in values.items():
            if value is None:
                db.execute("DELETE FROM settings WHERE name = ?", (name,))
            else:
                db.execute("INSERT INTO settings VALUES (?, ?) ON CONFLICT (name) DO UPDATE SET value = excluded.value",
                           (name, json.dumps(value, ensure_ascii=False)))


__all__ = ["END", "FORMAT", "Kept", "VERSION", "WELCOME", "choose", "fingerprint", "keep", "kept", "make", "settings", "tables", "words"]
