"""Databases that come from somebody else, inside a project package (docs D64).

SQLite does what the definitions in a file say. A trigger runs as soon as the
program writes to the table beside it, a view can stand in the place of a
table, and a definition without an end makes an old version fall over. The
program knows every definition of this kind that it makes itself, word for
word; what is not among them is named and never run. Another ordinary table
may be there, for example from a newer version: nobody asks for it.
"""

from __future__ import annotations

from contextlib import closing
from functools import cache
from pathlib import Path
import re
import sqlite3
import tempfile

# The longest definition that the program makes has some 700 characters.
LONGEST, DEEPEST = 10_000, 60


def _plain(definition: str | None) -> str:
    return " ".join(str(definition or "").split())


def _acts(kind: str, definition: str) -> bool:
    """Whether it does something, and is not only a place for data."""
    return kind in ("view", "trigger") or re.match(r"(?i)create\s+virtual\b", definition) is not None


@cache
def known(what: str) -> tuple[re.Pattern, ...]:
    """The definitions of this kind that the program itself makes, for a
    "project", a "library" or a "survey", as SQLite keeps them."""
    if what == "library":
        import research_library as rl

        views = (f"CREATE VIEW chunk_search AS SELECT id, document_id, {text} AS text FROM chunks" for text in
                 ("text", "replace(replace(text, 'ё', 'е'), 'Ё', 'Е')"))
        index = re.escape(rl.Library.index_definition("TOKENIZER")).replace("TOKENIZER", "[a-z0-9_ ]{1,80}")
        return (*(re.compile(re.escape(view)) for view in views), re.compile(index))
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        if what == "project":
            import project_store as ps

            for version in sorted(ps.MIGRATIONS):
                ps.MIGRATIONS[version](db)
        elif what == "survey":
            import survey_history

            survey_history.begin(db)
        else:
            raise ValueError(what)
        return tuple(re.compile(re.escape(_plain(row["sql"]))) for row in db.execute("SELECT type, sql FROM sqlite_master")
                     if _acts(row["type"], _plain(row["sql"])))


def unknown_definitions(path: Path, what: str) -> list[str]:
    """What acts in this database and is not of the program: "trigger x".
    Raises ``sqlite3.DatabaseError`` for a file that cannot be read."""
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, LONGEST)
        db.setlimit(sqlite3.SQLITE_LIMIT_EXPR_DEPTH, DEEPEST)
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA cell_size_check=ON")
        try:
            rows = db.execute("SELECT type, name, sql FROM sqlite_master").fetchall()
        except sqlite3.DatabaseError as error:      # too long or too deep for the limits above, or not to be understood
            if isinstance(error, sqlite3.DataError) or "malformed database schema" in str(error):
                return ["a definition that cannot be read"]
            raise
        found = [f"{kind} {str(name)[:60]}" for kind, name, sql in rows
                 if _acts(kind, _plain(sql)) and not any(one.fullmatch(_plain(sql)) for one in known(what))]
        if not found:
            says = db.execute("PRAGMA quick_check(1)").fetchone()[0]
            if says != "ok":
                raise sqlite3.DatabaseError(str(says)[:200])
        return found


def unknown_in(data: bytes, what: str) -> list[str]:
    """The same for a database that is not a file yet."""
    with tempfile.TemporaryDirectory(prefix="sra-look-", ignore_cleanup_errors=True) as folder:
        path = Path(folder) / "looked-at.sqlite3"
        path.write_bytes(data)
        return unknown_definitions(path, what)
