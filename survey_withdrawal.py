"""Taking an answer back, and the end of a study (docs D56C, sections 4 to 8).

A participant sends the code of the receipt. The researcher types it in, sees
what would happen, and says yes; the answers themselves are not shown.

    found = find(root, projects, survey, "3F2A-…")    # nothing is changed
    done = withdraw(root, projects, found)            # one step

**What goes:** the response and how it came, in the database of the
questionnaire; its row in every version of every table of every project here,
in the bin too; pictures and chart values that were made with it, and the
copies of databases that the program keeps for itself. **What stays:** a mark
without answers (a salted hash of the code, the number of the row, the day,
the kind), so that the same file is not taken in again, and the results, marked.

**Done or not begun.** Many files cannot change at one moment. Everything that
can go wrong is tried first; then the answers leave the questionnaire and, in
the same step, a list of what is still to do comes in. From there it only goes
on: when the program is stopped, it finishes at its next start
(:func:`finish`), before anything is shown.

**What it cannot reach** is said and not hidden: files that were exported,
sent or published, backups of projects, copies of the system or a cloud, the
encrypted files that came, and what a disk keeps of a file that was deleted.
"""

from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass, field
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import secrets
import shutil
import sqlite3
from typing import Iterable

import project_rows as pr
import project_store as ps
import survey_collection as sc
import survey_forms
import survey_history as history
import survey_keys as keys
from survey_storage import SurveyDefinition, _database, _numbered, get_survey, list_surveys, number_column, numbers, responses_dataframe

SIGNS = 16                              # of the identifier; they are the code that a participant has
KINDS = ("withdrawn", "time_over")      # taken back; the time of keeping was over
OPEN = "unfinished-withdrawal"          # a file with this name says that a list of work can be open
_GROUPS = re.compile(r"(?<![0-9A-Za-z-])[0-9A-Fa-f]{4}(?:[-‐‑‒–— ]?[0-9A-Fa-f]{4}){3}(?![0-9A-Za-z-])")


class WithdrawalError(ValueError):
    """``qcare.error.<reason>``. Nothing was changed."""

    def __init__(self, reason: str, **values):
        super().__init__(reason)
        self.reason, self.values = reason, values


@dataclass(frozen=True)
class Found:
    """What one step would do. ``responses``: the identifiers, for the program."""

    survey: SurveyDefinition
    kind: str
    responses: tuple[str, ...] = field(repr=False)
    numbers: tuple[int, ...] = ()
    of: int = 0                                         # responses in the questionnaire
    day: str = ""                                       # of one response: when it was given
    came: str = ""                                      # "file" or "here"
    since: str = ""                                     # the day on which it came in; files written before it do not hold it
    until: str | None = None                            # the last day for taking back that this person was told
    projects: tuple[pr.Affected, ...] = ()
    bin: tuple[pr.Affected, ...] = ()
    exported: tuple[history.Entry, ...] = ()            # files with rows, and reports, that were written since the list exists
    copies: tuple[str, ...] = ()                        # days on which a copy of the key was saved


@dataclass(frozen=True)
class Done:
    responses: int
    rows: int = 0
    projects: int = 0
    results: int = 0
    dropped: int = 0
    left: tuple[tuple[str, str], ...] = ()              # (project, what went wrong): the program goes on at its next start


# ----------------------------------------------------------------- the code
def code_of(text: str) -> str:
    """The code as somebody sends it: small or large letters, with or without
    lines, alone or in the middle of a mail or of the whole receipt."""
    text = str(text or "")
    found = {re.sub(r"[^0-9a-f]", "", one.lower()) for one in _GROUPS.findall(text)}
    if len(found) > 1:
        raise WithdrawalError("several_codes")
    if found:
        return found.pop()
    # Alone and written by hand: an O is a zero here, and an l a one.
    alone = re.sub(r"[\s\-‐‑‒–—.:]", "", text).lower().translate(str.maketrans("oil", "011"))
    if re.fullmatch(r"[0-9a-f]{1,40}", alone):
        if len(alone) == SIGNS:
            return alone
        raise WithdrawalError("code_length", count=len(alone), signs=SIGNS)
    raise WithdrawalError("no_code", signs=SIGNS)


def shown(code: str) -> str:
    """The code as it stands on the receipt."""
    return "-".join(re.findall(".{4}", code[:SIGNS].upper()))


# ----------------------------------------------------------------- the marks
def _tables(db: sqlite3.Connection) -> str:
    """The marks and their salt; the salt is made once for a questionnaire."""
    db.execute("CREATE TABLE IF NOT EXISTS withdrawn (mark TEXT PRIMARY KEY, number INTEGER, day TEXT NOT NULL, kind TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS open_work (id INTEGER PRIMARY KEY, work TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS salt (id INTEGER PRIMARY KEY CHECK (id = 1), salt TEXT NOT NULL)")
    db.execute("INSERT OR IGNORE INTO salt VALUES (1, ?)", (secrets.token_hex(16),))
    return db.execute("SELECT salt FROM salt").fetchone()[0]


def _mark(salt: str, code: str) -> str:
    return hashlib.sha256(f"{salt} {code[:SIGNS]}".encode("ascii")).hexdigest()


def _marks(db: sqlite3.Connection) -> tuple[str, dict[str, tuple[int, str, str]]]:
    """(the salt, {mark: (number, day, kind)})."""
    salt = sc._rows(db, "SELECT salt FROM salt")
    return (salt[0][0] if salt else ""), {mark: tuple(rest) for mark, *rest in sc._rows(db, "SELECT mark, number, day, kind FROM withdrawn")}


class Marks:
    """The responses of a questionnaire that are gone, for whoever has the
    identifier of one."""

    def __init__(self, db: sqlite3.Connection):
        self.salt, self.known = _marks(db)

    def of(self, response_id: str) -> tuple[int, str, str] | None:
        return self.known.get(_mark(self.salt, response_id)) if self.known else None


def gone(root: str | Path, survey_id: str) -> dict[str, int]:
    """{kind: how many} for the numbers of the study."""
    try:
        with closing(sc._open(root, survey_id)) as db:
            return dict(sc._rows(db, "SELECT kind, COUNT(*) FROM withdrawn GROUP BY kind"))
    except FileNotFoundError:
        return {}


# ---------------------------------------------------------------- looking
def find(root: str | Path, projects: str | Path, survey: SurveyDefinition, text: str) -> Found:
    """The response with this code and what taking it back would do."""
    code = code_of(text)
    with closing(sc._open(root, survey.survey_id)) as db:
        rows = db.execute("SELECT response_id, submitted_at FROM responses WHERE substr(response_id, 1, ?) = ?", (SIGNS, code)).fetchall()
        before = Marks(db).of(code)
    if not rows:
        if before is not None:
            raise WithdrawalError("already", day=before[1], number=before[0])
        for other in list_surveys(root):
            if other.survey_id != survey.survey_id and _has(root, other.survey_id, code):
                raise WithdrawalError("elsewhere", title=other.title, version=other.version)
        raise WithdrawalError("unknown", code=shown(code))
    if len(rows) > 1:
        raise WithdrawalError("several_responses")
    (response_id, day), origin = rows[0], sc.origins(root, survey.survey_id).get(rows[0][0], {})
    told = {one.fingerprint: one.content for one in survey_forms.kept(root, survey.survey_id, "information")}.get(origin.get("information"))
    return _found(root, projects, survey, [response_id], "withdrawn", day=str(day)[:10], came="file" if origin else "here", since=str(origin.get("imported_on") or day)[:10],
                  until=told["withdraw_until"] if told else None)


def everything(root: str | Path, projects: str | Path, survey: SurveyDefinition) -> Found:
    """All responses of a published version, and what their end would do."""
    with closing(sc._open(root, survey.survey_id)) as db:
        names = [name for name, in db.execute("SELECT response_id FROM responses")]
    return _found(root, projects, survey, names, "time_over")


def _has(root, survey_id: str, code: str) -> bool:
    with closing(sc._open(root, survey_id)) as db:
        return bool(db.execute("SELECT 1 FROM responses WHERE substr(response_id, 1, ?) = ?", (SIGNS, code)).fetchone()) or Marks(db).of(code) is not None


def _found(root, projects, survey: SurveyDefinition, responses: list[str], kind: str, *, since: str = "", **more) -> Found:
    wanted = _gone(root, survey, responses)
    here = [one for folder in _folders(projects) if (one := pr.look(folder, wanted)) is not None]
    thrown = [one for folder in _bin(projects) if (one := pr.look(folder, wanted)) is not None]
    with closing(sc._open(root, survey.survey_id)) as db:
        of = db.execute("SELECT COUNT(*) FROM responses").fetchone()[0]
    entries = history.listed(root, survey.survey_id)
    return Found(survey, kind, tuple(responses), tuple(sorted(row["number"] for row in wanted.rows.values())), of, projects=tuple(here), bin=tuple(thrown),
                 since=since, exported=tuple(one for one in entries if one.kind == "exported" and one.day >= since), copies=tuple(one.day for one in entries if one.kind == "copy_saved"), **more)


def _gone(root, survey: SurveyDefinition, responses: Iterable[str]) -> pr.Gone:
    wanted, frame = set(responses), responses_dataframe(root, survey.survey_id)
    number, open_ = str(frame.columns[0]), [q["key"] for q in survey.questions if q["kind"] in ("short_text", "long_text")]
    with closing(sc._open(root, survey.survey_id)) as db, db:
        names = {at: name for name, at in _numbered(db).items()}
    rows, words, others = {}, set(), set()
    for row in frame.to_dict("records"):
        name = names[int(row[number])]
        said = {str(row[key]).strip() for key in open_ if isinstance(row[key], str) and row[key].strip()}
        if name in wanted:
            rows[name] = {**row, "number": int(row[number])}
            words |= said
        else:
            others |= said
    return pr.Gone(survey.survey_id, number, tuple(q["key"] for q in survey.questions), rows, frozenset(words - others))


def _folders(projects: str | Path) -> list[Path]:
    projects = Path(projects)
    return sorted(path.parent for path in projects.glob(f"*/{ps.DB_NAME}") if not path.parent.name.startswith(".")) if projects.is_dir() else []


def _bin(projects: str | Path) -> list[Path]:
    folder = Path(projects) / ps.TRASH
    return sorted(path.parent for path in folder.glob(f"*/{ps.DB_NAME}")) if folder.is_dir() else []


def _spare(projects: str | Path) -> list[Path]:
    """Copies of project databases that the program made for itself."""
    folder = Path(projects) / ps.BACKUPS
    return sorted(folder.rglob("*.sqlite3")) if folder.is_dir() else []


# ------------------------------------------------------------------- doing
def withdraw(root: str | Path, projects: str | Path, found: Found) -> Done:
    """Take back what was found, in one step. :class:`WithdrawalError` when
    it cannot be done now; then nothing was changed."""
    root, projects = Path(root), Path(projects)
    with sc.alone():
        _finish(root, projects)
        now = _found(root, projects, found.survey, _still(root, found), found.kind)      # another window can have changed something
        if not now.responses and found.kind == "withdrawn":
            raise WithdrawalError("already", day=date.today().isoformat(), number=found.numbers[0])
        held = _hold(now)
        try:
            _try(root, projects, now)
            _begin(root, projects, now)
            return _go_on(root, projects, now.survey.survey_id, now)
        finally:
            for folder in held:
                ps._release_lock(folder)


def _still(root, found: Found) -> list[str]:
    with closing(sc._open(root, found.survey.survey_id)) as db:
        here = {name for name, in db.execute("SELECT response_id FROM responses")}
    return [name for name in found.responses if name in here] if found.kind == "withdrawn" else sorted(here)


def _hold(found: Found) -> list[Path]:
    """No other window works on these projects meanwhile."""
    held = []
    for one in found.projects:
        try:
            ps._acquire_lock(one.folder)
        except ps.ProjectLocked:
            for folder in held:
                ps._release_lock(folder)
            raise WithdrawalError("project_open", title=one.title) from None
        held.append(one.folder)
    return held


def _try(root: Path, projects: Path, found: Found) -> None:
    """Everything that would stop the work later, before anything is changed."""
    databases = [_database(root, found.survey.survey_id), *(one.folder / ps.DB_NAME for one in (*found.projects, *found.bin))]
    needed = sum(3 * path.stat().st_size for path in databases if path.is_file()) + 5_000_000
    for one in (*found.projects, *found.bin):
        needed += sum(path.stat().st_size for path in (one.folder / "datasets").glob("*") if path.stem.split(".")[0] in one.tables)
    if shutil.disk_usage(root).free < needed:
        raise WithdrawalError("no_space", megabytes=needed // 1_000_000)
    for path in databases:
        try:
            with closing(sqlite3.connect(path, timeout=sc.WAIT)) as db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("CREATE TABLE tried (x)")            # a file that cannot be written says so here
                db.execute("ROLLBACK")
        except sqlite3.Error as error:
            raise WithdrawalError("not_writable", error=error) from error
    for one in (*found.projects, *found.bin):
        probe = one.folder / "datasets" / f".tried-{secrets.token_hex(4)}"
        try:
            probe.parent.mkdir(exist_ok=True)
            probe.write_bytes(b"x")
            probe.unlink()
        except OSError as error:
            raise WithdrawalError("not_writable", error=error.strerror or error) from error


def _begin(root: Path, projects: Path, found: Found) -> None:
    """The answers leave the questionnaire, and the list of what is still to
    do comes in: one transaction."""
    today = date.today().isoformat()
    work = {"kind": found.kind, "day": today, "folders": [
        {"folder": one.folder.relative_to(projects).as_posix(), "title": one.title, **one.work()} for one in (*found.projects, *found.bin)]}
    (root / OPEN).write_text(today, encoding="utf-8")
    with closing(sc._open(root, found.survey.survey_id)) as db:
        db.execute("PRAGMA secure_delete=ON")
        db.execute("BEGIN IMMEDIATE")
        with db:
            history.begin(db)
            sc.tables(db)
            salt, numbers = _tables(db), _numbered(db)
            for name in found.responses:
                db.execute("INSERT OR IGNORE INTO withdrawn VALUES (?, ?, ?, ?)", (_mark(salt, name), numbers.get(name), today, found.kind))
                db.execute("DELETE FROM responses WHERE response_id = ?", (name,))
                db.execute("DELETE FROM origins WHERE response_id = ?", (name,))
                db.execute("UPDATE numbers SET response_id = NULL WHERE response_id = ?", (name,))
            told = {"projects": len(found.projects) + len(found.bin), "results": sum(len(one.results) + len(one.quoting) for one in (*found.projects, *found.bin))}
            if found.kind == "withdrawn":
                history.add(db, "withdrawn", number=found.numbers[0], **told)
            else:
                history.add(db, "deleted", responses=len(found.responses), copies=sorted(set(found.copies)), **told)
            db.execute("INSERT INTO open_work (work) VALUES (?)", (json.dumps(work, ensure_ascii=False),))


def _go_on(root: Path, projects: Path, survey_id: str, found: Found | None = None) -> Done:
    """Do what is on the list, and strike it out. What is done already is
    left alone; what goes wrong stays on the list."""
    with closing(sc._open(root, survey_id)) as db:
        lists = [(number, json.loads(work)) for number, work in sc._rows(db, "SELECT id, work FROM open_work ORDER BY id")]
    totals, left, known = {"rows": 0, "results": 0, "dropped": 0}, [], {}
    touched = 0
    for number, work in lists:
        waits = []
        for one in work["folders"]:
            folder = projects / one["folder"]
            if not (folder / ps.DB_NAME).is_file():
                continue                                    # the bin was emptied, or the project moved to it
            try:
                counts = pr.rewrite(folder / ps.DB_NAME, {**one, "kind": work["kind"], "day": work["day"]}, folder=folder, known=known)
            except (OSError, sqlite3.Error, ps.ProjectError, ValueError) as error:
                waits.append(one)
                left.append((one["title"], str(getattr(error, "strerror", None) or error)))
                continue
            touched += 1
            for name in totals:
                totals[name] += counts[name]
        tables = {sha256: rows for one in work["folders"] for sha256, rows in one["tables"].items()}
        for path in _spare(projects) if tables else ():
            try:
                pr.rewrite(path, {"tables": tables, "drop": [run for one in work["folders"] for run in one["drop"]], "kind": work["kind"], "day": work["day"]}, known=known)
            except (OSError, sqlite3.Error) as error:
                left.append((path.name, str(error)))
                waits = waits or [{"folder": "", "title": path.name, "tables": tables, "drop": []}]
        with closing(sc._open(root, survey_id)) as db, db:
            if waits:
                db.execute("UPDATE open_work SET work = ? WHERE id = ?", (json.dumps({**work, "folders": waits}, ensure_ascii=False), number))
            else:
                db.execute("DELETE FROM open_work WHERE id = ?", (number,))
    with closing(sc._open(root, survey_id)) as db:
        db.execute("PRAGMA secure_delete=ON")
        db.execute("VACUUM")
    _tell(root)
    return Done(len(found.responses) if found else 0, totals["rows"], touched, totals["results"], totals["dropped"], tuple(left))


def finish(root: str | Path, projects: str | Path) -> list[tuple[str, str]]:
    """At the start of the program: go on with what was stopped. Gives what
    still could not be done."""
    root = Path(root)
    if not (root / OPEN).is_file():
        return []
    with sc.alone():
        return _finish(root, Path(projects))


def _finish(root: Path, projects: Path) -> list[tuple[str, str]]:
    if not (root / OPEN).is_file():
        return []
    left = []
    for survey in list_surveys(root):
        if _waits(root, survey.survey_id):
            left += _go_on(root, projects, survey.survey_id).left
    _tell(root)
    return left


def _waits(root: Path, survey_id: str) -> bool:
    with closing(sc._open(root, survey_id)) as db:
        return bool(sc._rows(db, "SELECT 1 FROM open_work LIMIT 1"))


def _tell(root: Path) -> None:
    """The mark that something is still to do belongs to all questionnaires:
    it goes when nothing waits in any of them."""
    if not any(_waits(root, survey.survey_id) for survey in list_surveys(root)):
        (root / OPEN).unlink(missing_ok=True)


def end(root: str | Path, survey: SurveyDefinition) -> None:
    """The last thing of a study whose answers are gone: its keys. Encrypted
    files that are still somewhere cannot be opened after this, unless
    somebody has a copy of the key."""
    today = date.today().isoformat()
    for collection in sc.of_survey(root, survey.survey_id):
        keys.forget(collection.id, collection.public_key)
        sc.note(root, collection, ended_on=today)


# ------------------------------------------------ what comes back from a backup
def tidy(root: str | Path, projects: str | Path, folder: str | Path) -> int:
    """When a project is opened: rows that were taken back while it was
    somewhere else go, and identifiers in its tables become numbers. Gives how
    many rows went."""
    count = catch_up(root, projects, folder)
    with closing(ps._connect(Path(folder) / ps.DB_NAME, read_only=True)) as db:
        surveys = {row["survey_id"] for row in db.execute("SELECT survey_id FROM datasets") if row["survey_id"]}
    for survey_id in surveys:
        try:
            survey = get_survey(root, survey_id)
        except (OSError, ValueError, sqlite3.Error):
            continue                                        # its codes are nowhere else: they stay in the project, and leave no export
        pr.number_codes(Path(folder), survey_id, number_column(survey), numbers(root, survey_id))
    return count


def catch_up(root: str | Path, projects: str | Path, folder: str | Path) -> int:
    """A project that was restored from a backup can hold rows that were taken
    back since. They are known by their numbers, if the other rows show that
    the numbers are those of the questionnaire here. Gives how many rows went."""
    root, folder, count = Path(root), Path(folder), 0
    with closing(ps._connect(folder / ps.DB_NAME, read_only=True)) as db:
        datasets = db.execute("SELECT * FROM datasets").fetchall()
    for survey_id in {row["survey_id"] for row in datasets if row["survey_id"]}:
        try:
            survey = get_survey(root, survey_id)
        except (OSError, ValueError, sqlite3.Error):
            continue
        with closing(sc._open(root, survey_id)) as db:
            marks = Marks(db)
        if not marks.known:
            continue
        tables = _returned(root, folder, survey, marks, pr._tied(datasets, survey_id))
        for kind in KINDS:
            work = {sha256: rows for (sha256, one), rows in tables.items() if one == kind}
            if work:
                counts = pr.rewrite(folder / ps.DB_NAME, {"tables": work, "kind": kind, "day": date.today().isoformat()}, folder=folder)
                count += counts["rows"]
        if tables:
            history.note(root, survey_id, "found_again", rows=count)
    return count


def _returned(root, folder: Path, survey: SurveyDefinition, marks: Marks, tied: set[str]) -> dict[tuple[str, str], list[int]]:
    here = responses_dataframe(root, survey.survey_id)
    number, names = str(here.columns[0]), [q["key"] for q in survey.questions]
    stored = {int(row[number]): [pr._plain(row[name]) for name in names] for row in here.to_dict("records")}
    by_number, found = {one[0]: one[2] for one in marks.known.values()}, {}
    with closing(ps._connect(folder / ps.DB_NAME, read_only=True)) as db:
        versions = db.execute("SELECT DISTINCT dataset_id, sha256, stored_path FROM dataset_versions WHERE stored_path IS NOT NULL").fetchall()
    for version in versions:
        path = folder / version["stored_path"]
        if version["dataset_id"] not in tied or not path.is_file():
            continue
        frame = ps._load_frame(path)
        if pr.IDENTIFIER in frame.columns:
            for at, value in enumerate(frame[pr.IDENTIFIER]):
                if isinstance(value, str) and (one := marks.of(value)) is not None:
                    found.setdefault((version["sha256"], one[2]), []).append(at)
        elif number in frame.columns and set(names) <= set(frame.columns):
            numbers = [pr._plain(value) for value in frame[number]]
            rows = list(zip(*(frame[name] for name in names)))
            if any(one in stored and stored[one] != [pr._plain(value) for value in rows[at]] for at, one in enumerate(numbers)):
                continue                                    # numbered on another computer
            for at, one in enumerate(numbers):
                if one in by_number and one not in stored:
                    found.setdefault((version["sha256"], by_number[one]), []).append(at)
    return found


__all__ = ["Done", "Found", "KINDS", "Marks", "WithdrawalError", "catch_up", "code_of", "end", "everything", "find", "finish", "gone", "shown", "tidy", "withdraw"]
