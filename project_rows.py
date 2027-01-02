"""Rows that leave the tables of a project (docs D56C, sections 4 and 8).

Somebody takes an answer back, or the time of a study is over: the rows have to
go from **every version of every table** that a project keeps, not only from
the one on screen, and from what the program drew with them.

    affected = look(folder, gone)          # what there is; nothing is changed
    rewrite(database, work, folder=...)    # do it; twice is as good as once

**Which row it is** is never guessed. A table belongs to a questionnaire when
it was made from its answers, or from a table that was. The row is known by
the identifier (projects of D56B) or by its number, and then the answers in it
have to be those of the response: the same questionnaire can have been answered
on two computers that number differently. A row that does not agree is left and
told (``unsure``).

**A result stays and is marked** with how many of its responses are gone. What
shows single persons goes: its picture, and the values its charts are drawn
from. A result that quotes words that only this person wrote is deleted.
"""

from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass, field
from datetime import date
import json
import math
from pathlib import Path
import re
import sqlite3

import pandas as pd

import project_store as ps

IDENTIFIER = "response_id"               # the column of D56B with the participant's identifier
SAMPLE_LIMITS = ("quantile", "equal_width")     # scale_groups: limits that are taken from all answers


@dataclass
class Gone:
    """Responses that have to go, and what names them in a table."""

    survey_id: str
    number: str                          # the name of the column with the numbers
    columns: tuple[str, ...]             # the questions
    rows: dict[str, dict]                # {response_id: {"number": n, question: value as it stands in a table}}
    words: frozenset[str] = frozenset()  # open answers that nobody else gave


@dataclass
class Table:
    """One stored version of a table (its content names it)."""

    sha256: str
    name: str                            # of the dataset
    rows: int
    positions: list[int]


@dataclass
class Affected:
    """What a project (or a copy of its database) holds of the responses."""

    folder: Path
    title: str
    tables: dict[str, Table] = field(default_factory=dict)
    datasets: dict[str, int] = field(default_factory=dict)          # {name: versions in which they stand}
    results: list[tuple[str, str, bool]] = field(default_factory=list)       # (id, title, in the report): stay, marked
    quoting: list[tuple[str, str]] = field(default_factory=list)    # (id, title): go
    groups: list[str] = field(default_factory=list)                 # variables whose limits were taken from all answers
    unsure: list[str] = field(default_factory=list)                 # names of tables in which the row cannot be told
    linked: list[str] = field(default_factory=list)                 # files of the researcher that a project only points at
    packages: list[tuple[str, str]] = field(default_factory=list)   # (day, name) of backups that were written
    reports: list[str] = field(default_factory=list)                # days on which a report with such a result was written
    notes: int = 0                                                  # notes of the researcher that quote such words

    @property
    def any(self) -> bool:
        return bool(self.tables or self.unsure or self.linked or self.quoting)

    def work(self) -> dict:
        return {"tables": {name: table.positions for name, table in self.tables.items()}, "drop": [one for one, _ in self.quoting]}


# ------------------------------------------------------------------- reading
def _plain(value):
    """A cell as it can be compared: a number, a text, or None for nothing."""
    if value is None or isinstance(value, float) and math.isnan(value):
        return None
    if isinstance(value, bool):
        return float(value)
    text = str(value)
    if not text.strip() or text in ("<NA>", "NaT", "nan"):
        return None
    try:
        number = float(text)
    except ValueError:
        return text
    return number if math.isfinite(number) else text


def _header(path: Path) -> list[str]:
    import csv

    with open(path, encoding="utf-8-sig", newline="") as stream:
        return next(csv.reader(stream), [])


def positions(frame, gone: Gone, tied: bool) -> tuple[list[int], bool]:
    """(the rows of these responses, whether something does not agree)."""
    names = [name for name in gone.columns if name in frame.columns]
    found, unsure = set(), False
    if IDENTIFIER in frame.columns:
        found = {at for at, value in enumerate(frame[IDENTIFIER]) if isinstance(value, str) and value in gone.rows}
    elif gone.number in frame.columns and names and (tied or len(names) == len(gone.columns)):
        by_number = {row["number"]: [_plain(row[name]) for name in names] for row in gone.rows.values()}
        cells = [list(frame[name]) for name in names]
        for at, number in enumerate(frame[gone.number]):
            row = by_number.get(_plain(number))
            if row is None:
                continue
            if row == [_plain(column[at]) for column in cells]:
                found.add(at)
            else:
                unsure = unsure or tied            # another table with the same columns is simply another one
    else:
        unsure = tied
    return sorted(found), unsure


def _tied(datasets: list[sqlite3.Row], survey_id: str) -> set[str]:
    """The datasets that were made from the answers, or from one that was."""
    tied = {row["id"] for row in datasets if row["survey_id"] == survey_id}
    while more := {row["id"] for row in datasets if row["parent_id"] in tied} - tied:
        tied |= more
    return tied


def look(folder: Path, gone: Gone, database: Path | None = None) -> Affected | None:
    """What a project holds of these responses; None when nothing."""
    folder = Path(folder)
    with closing(ps._connect(database or folder / ps.DB_NAME, read_only=True)) as db:
        datasets = db.execute("SELECT * FROM datasets").fetchall()
        tied = _tied(datasets, gone.survey_id)
        title = db.execute("SELECT title FROM project").fetchone()["title"]
        found = Affected(folder, title)
        versions = db.execute("SELECT * FROM dataset_versions ORDER BY id").fetchall()
        named = {row["id"]: row for row in datasets}
        looked: dict[tuple[str, bool], tuple[list[int], bool]] = {}
        for version in versions:
            row, sha256, stored = named.get(version["dataset_id"]), version["sha256"], version["stored_path"]
            if row is None:
                continue
            path = folder / stored if stored else None
            if path is None:
                if row["id"] in tied and row["name"] not in found.linked:
                    found.linked.append(row["name"])
                continue
            key = sha256, row["id"] in tied                 # the same table can stand there under two origins
            if key not in looked:
                looked[key] = _rows_in(path, gone, key[1])
            at, unsure = looked[key]
            if unsure and row["name"] not in found.unsure:
                found.unsure.append(row["name"])
            if at:
                found.tables.setdefault(sha256, Table(sha256, row["name"], int(version["rows"]), at))
                found.datasets[row["name"]] = found.datasets.get(row["name"], 0) + 1
        in_report = {row["run_id"] for row in db.execute("SELECT run_id FROM report_items")}
        for run in db.execute("SELECT * FROM runs ORDER BY created_at, rowid"):
            if run["dataset_sha256"] not in found.tables:
                continue
            if _quotes(run, gone.words):
                found.quoting.append((run["id"], run["title"]))
            else:
                found.results.append((run["id"], run["title"], run["id"] in in_report))
            found.notes += any(word in (run["note"] or "") for word in gone.words)
        concerned = {row["id"] for row in datasets if row["id"] in tied and row["name"] in found.datasets}
        for step in db.execute("SELECT * FROM transformations ORDER BY position"):
            if step["dataset_id"] in concerned and _from_all(json.loads(step["params"])):
                found.groups += [name for name in json.loads(step["output_columns"]) if name not in found.groups]
        if found.any:
            concerned = {one for one, *_ in (*found.results, *found.quoting)}
            for event in db.execute("SELECT at, kind, detail FROM events WHERE kind IN ('exported', ?) ORDER BY id", (ps.Project.REPORT_EXPORTED,)):
                detail, day = json.loads(event["detail"]), event["at"][:10]
                if event["kind"] == "exported":
                    found.packages.append((day, str(detail.get("file", ""))))
                elif concerned & set(detail.get("runs") or ()) and day not in found.reports:
                    found.reports.append(day)
    return found if found.any else None


def _rows_in(path: Path, gone: Gone, tied: bool) -> tuple[list[int], bool]:
    if not path.is_file():
        return [], False                                    # nothing is kept of this version
    if path.suffix.lower() == ".csv" and not tied:
        names = set(_header(path))
        if IDENTIFIER not in names and (gone.number not in names or not set(gone.columns) <= names):
            return [], False
    try:
        frame = ps._load_frame(path)
    except Exception:                                       # a table that nobody can read shows no row
        return [], tied
    return positions(frame, gone, tied)


def _from_all(params: dict) -> bool:
    return params.get("method") in SAMPLE_LIMITS or (params.get("rule") or {}).get("method") in SAMPLE_LIMITS


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, one in value.items():
            yield str(key)
            yield from _strings(one)
    elif isinstance(value, (list, tuple)):
        for one in value:
            yield from _strings(one)


def _quotes(run: sqlite3.Row, words) -> bool:
    """Whether a result shows words that only the responses that go had: as a
    cell or a label of its own, or, when they are long enough not to be met by
    chance, inside a text."""
    if not words:
        return False
    cells = set()
    for name in ("tables", "provenance", "options", "structured"):
        if name in run.keys() and run[name]:
            cells |= {one.strip() for one in _strings(json.loads(run[name]))}
    if words & cells:
        return True
    text = "\n".join(str(run[name] or "") for name in ("report", "summary", "interpretation", "descriptives", "title"))
    return any(len(word) >= 12 and word in text for word in words)


# ------------------------------------------------------------------- writing
def rewrite(database: Path, work: dict, *, folder: Path | None = None, known: dict | None = None) -> dict:
    """Take the rows out and mark what was calculated with them. ``work``:
    ``tables`` {sha256: rows}, ``drop`` [results], ``kind`` ``withdrawn`` or
    ``time_over``, ``day``. ``known``: {sha256: (new sha256, file, rows)} of
    tables that were written already, for a copy of a database without its
    files (``folder`` is None). What was done before is not done again."""
    known = {} if known is None else known
    if folder is not None:
        for sha256, rows in work["tables"].items():         # each folder has files of its own
            if (path := _stored(database, folder, sha256)) is not None:
                known[sha256] = _without(folder, path, rows)
    counts = {"rows": 0, "results": 0, "dropped": 0, "datasets": 0}
    pictures = []
    with closing(ps._connect(database)) as db:
        db.execute("PRAGMA secure_delete=ON")
        db.execute("BEGIN IMMEDIATE")
        try:
            has = {row["name"] for row in db.execute("PRAGMA table_info(runs)")}
            for run_id in work.get("drop") or ():
                counts["dropped"] += db.execute("DELETE FROM runs WHERE id = ?", (run_id,)).rowcount
                pictures.append(run_id)
            for sha256, rows in work["tables"].items():
                new = known.get(sha256)
                before = db.execute("SELECT MAX(rows) FROM dataset_versions WHERE sha256 = ?", (sha256,)).fetchone()[0]
                for run in db.execute("SELECT * FROM runs WHERE dataset_sha256 = ?", (sha256,)).fetchall():
                    _mark(db, run, sha256, new, rows, before or 0, work, "charts" in has)
                    counts["results"] += 1
                if new is not None and before is not None:
                    counts["rows"] += len(rows) * db.execute("SELECT COUNT(*) FROM datasets WHERE sha256 = ?", (sha256,)).fetchone()[0]
                    db.execute("UPDATE dataset_versions SET sha256 = ?, stored_path = ?, rows = ?, reason = reason || ? WHERE sha256 = ?",
                               (*new, f"; {len(rows)} {work['kind']} on {work['day']}", sha256))
                    db.execute("UPDATE datasets SET sha256 = ?, stored_path = ?, rows = ?, modified_at = ? WHERE sha256 = ? AND origin != 'link'",
                               (*new, ps.now(), sha256))
            counts["datasets"] = _remove_empty(db)
            if any(counts.values()):
                ps._log(db, "responses_gone", {"kind": work["kind"], **counts})
            pictures += [row["id"] for row in db.execute("SELECT id, provenance FROM runs WHERE figure IS NULL") if "withdrawn" in json.loads(row["provenance"])]
            kept = {row["stored_path"] for row in db.execute("SELECT stored_path FROM dataset_versions")}
            db.execute("COMMIT")
        except BaseException:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
        if folder is not None:
            for sha256 in work["tables"]:
                _unlink(folder, sha256, kept)
            for new in known.values():
                if not new[2]:
                    _unlink(folder, new[0], kept)
            for run_id in pictures:
                (folder / "figures" / f"{run_id}.png").unlink(missing_ok=True)
        # What was deleted leaves the file, and the log beside it.
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        db.execute("VACUUM")
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    return counts


def number_codes(folder: Path, survey_id: str, column: str, numbers: dict[str, int]) -> int:
    """Tables of D56B carry the identifiers of participants. They get the
    numbers of the responses in their place (docs D56C, C2), in every version,
    so that no export can carry a code. Nothing is calculated with this column:
    the results stay what they are. Gives how many tables were changed."""
    folder = Path(folder)
    with closing(ps._connect(folder / ps.DB_NAME, read_only=True)) as db:
        tied = _tied(db.execute("SELECT * FROM datasets").fetchall(), survey_id)
        versions = db.execute("SELECT DISTINCT dataset_id, sha256, stored_path FROM dataset_versions WHERE stored_path IS NOT NULL").fetchall()
    changed: dict[str, tuple[str, str, int]] = {}
    for version in versions:
        path = folder / version["stored_path"]
        if version["dataset_id"] not in tied or version["sha256"] in changed or path.suffix.lower() != ".csv" or not path.is_file() or IDENTIFIER not in _header(path):
            continue
        frame = ps._load_frame(path)
        given = [numbers.get(value) for value in frame[IDENTIFIER]]
        frame[IDENTIFIER] = pd.array(given, dtype="Int64" if None in given else "int64")
        changed[version["sha256"]] = _store(folder, frame.rename(columns={IDENTIFIER: column}))
    if not changed:
        return 0
    with closing(ps._connect(folder / ps.DB_NAME)) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            for sha256, new in changed.items():
                db.execute("UPDATE dataset_versions SET sha256 = ?, stored_path = ?, rows = ? WHERE sha256 = ?", (*new, sha256))
                db.execute("UPDATE datasets SET sha256 = ?, stored_path = ?, rows = ? WHERE sha256 = ? AND origin != 'link'", (*new, sha256))
                for run in db.execute("SELECT id, charts FROM runs WHERE dataset_sha256 = ?", (sha256,)).fetchall():
                    charts = json.loads(run["charts"]) if run["charts"] else None
                    if charts and charts.get("dataset_sha256") == sha256:
                        charts["dataset_sha256"] = new[0]
                    db.execute("UPDATE runs SET dataset_sha256 = ?, charts = ? WHERE id = ?", (new[0], json.dumps(charts, separators=(",", ":")) if charts else None, run["id"]))
            for dataset_id in tied:
                db.execute("UPDATE OR IGNORE variables SET name = ? WHERE dataset_id = ? AND name = ?", (column, dataset_id, IDENTIFIER))
            ps._log(db, "codes_numbered", {"tables": len(changed)})
            kept = {row["stored_path"] for row in db.execute("SELECT stored_path FROM dataset_versions")}
            db.execute("COMMIT")
        except BaseException:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
    for sha256 in changed:
        _unlink(folder, sha256, kept)
    return len(changed)


def without_codes(frame):
    """A table for a file that leaves the program: a column with identifiers
    of participants (a file that D56B exported, a project whose questionnaire
    is not on this computer) becomes the number of the row."""
    if IDENTIFIER not in frame.columns:
        return frame
    values = [value for value in frame[IDENTIFIER] if isinstance(value, str) and value]
    if not values or not all(re.fullmatch(r"[0-9a-f]{32}", value) for value in values):
        return frame
    frame = frame.copy()
    frame[IDENTIFIER] = range(1, len(frame) + 1)
    return frame.rename(columns={IDENTIFIER: "row_number" if "row_number" not in frame.columns else "row_number_of_response"})


def _stored(database: Path, folder: Path, sha256: str) -> Path | None:
    with closing(ps._connect(database)) as db:
        for row in db.execute("SELECT stored_path FROM dataset_versions WHERE sha256 = ? AND stored_path IS NOT NULL", (sha256,)):
            if (folder / row["stored_path"]).is_file():
                return folder / row["stored_path"]
    return None


def _without(folder: Path, path: Path, rows: list[int]) -> tuple[str, str, int]:
    """The table without these rows, stored under the name of its content."""
    frame = ps._load_frame(path)
    return _store(folder, frame.drop(index=frame.index[rows]).reset_index(drop=True))


def _store(folder: Path, kept) -> tuple[str, str, int]:
    data = kept.to_csv(index=False, lineterminator="\n").encode("utf-8")
    sha256 = ps.sha256_bytes(data)
    target = folder / "datasets" / f"{sha256}.csv"
    ps._atomic_write(target.with_name(f"{sha256}{ps.TABLE_SCHEMA_SUFFIX}"), json.dumps(ps.table_schema(kept), ensure_ascii=False).encode("utf-8"))
    ps._atomic_write(target, data)
    return sha256, f"datasets/{sha256}.csv", len(kept)


def _unlink(folder: Path, sha256: str, kept: set) -> None:
    for path in (folder / "datasets").glob(f"{sha256}.*"):
        table = path.name.removesuffix(ps.TABLE_SCHEMA_SUFFIX).removesuffix(".csv") + ".csv"     # the types stay beside their table
        if not {f"datasets/{path.name}", f"datasets/{table}", f"datasets/{sha256}.csv"} & kept:
            path.unlink(missing_ok=True)


def _remove_empty(db: sqlite3.Connection) -> int:
    """A dataset of which no version has a row left."""
    empty = [row["dataset_id"] for row in db.execute("SELECT dataset_id FROM dataset_versions GROUP BY dataset_id HAVING MAX(rows) = 0 AND MIN(reason LIKE '% on ____-__-__')")]
    for dataset_id in empty:
        db.execute("UPDATE datasets SET parent_id = NULL WHERE parent_id = ?", (dataset_id,))
        db.execute("UPDATE project SET active_dataset = NULL WHERE active_dataset = ?", (dataset_id,))
        db.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
    return len(empty)


def _mark(db: sqlite3.Connection, run: sqlite3.Row, sha256: str, new, rows: list[int], before: int, work: dict, has_charts: bool) -> None:
    provenance = json.loads(run["provenance"])
    mark = provenance.get("withdrawn") or {"withdrawn": 0, "time_over": 0, "of": provenance.get("rows") or before}
    mark[work["kind"]] = mark.get(work["kind"], 0) + len(rows)
    mark["on"] = work["day"]
    provenance["withdrawn"] = mark
    db.execute("UPDATE runs SET provenance = ?, dataset_sha256 = ?, figure = NULL WHERE id = ?",
               (json.dumps(provenance, default=str), new[0] if new else sha256, run["id"]))
    if has_charts and run["charts"]:
        charts = _charts_without(json.loads(run["charts"]), sha256, new, rows) if new and new[2] else None
        db.execute("UPDATE runs SET charts = ? WHERE id = ?", (json.dumps(charts, separators=(",", ":")) if charts else None, run["id"]))


def _charts_without(charts: dict, sha256: str, new, rows: list[int]) -> dict | None:
    """The stored values of the charts without these rows; None when they
    cannot be told apart, or when a view cannot be drawn without them."""
    from chart_views import ChartState

    try:
        source, gone = dict(charts["source"]), set(rows)
        if not source.get("values"):                        # coefficients, no single person
            return {**charts, "dataset_sha256": new[0]}
        if charts.get("dataset_sha256") != sha256 or source.get("rows", 0) <= max(gone):
            return None
        source["values"] = [[value for at, value in enumerate(column) if at not in gone] for column in source["values"]]
        source["rows"] = source["rows"] - len(gone)
        source["missing"] = [sum(value is None for value in column) for column in source["values"]]
        if source.get("group") is not None:
            source["group_values"] = [value for at, value in enumerate(source["group_values"]) if at not in gone]
            here = set(source["group_values"])
            source["group_levels"] = [level for level in source["group_levels"] if level in here]
            source["group_missing"] = None
        state = ChartState.from_dict({**charts, "source": source, "dataset_sha256": new[0]})
        for view in state.views:
            state.data(view)
        return state.to_dict()
    except (KeyError, TypeError, ValueError, IndexError):
        return None


def marked(provenance: dict) -> tuple[str, ...]:
    """Why a result has to be looked at again, as a project keeps reasons."""
    mark = provenance.get("withdrawn")
    if not mark:
        return ()
    return tuple(f"{name} {mark[kind]} of {mark.get('of') or 0} responses" for kind, name in (("withdrawn", "withdrawn"), ("time_over", "deleted")) if mark.get(kind))


__all__ = ["Affected", "Gone", "Table", "look", "marked", "number_codes", "positions", "rewrite", "without_codes"]
