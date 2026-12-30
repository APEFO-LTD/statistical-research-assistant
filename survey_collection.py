"""A collection: a published version that participants get as a file, and the
answers that come back as files (docs D56B).

What belongs to a collection and not to the questionnaire is here: which
version it asks, the public key, the pages that were made of it, and how each
response came. It stands in the database of the questionnaire, in tables of
its own, so it travels with a project's backup, and a program from before
reads the questionnaire and the responses as ever. **The private key is never
here** (``survey_keys``).

The definition of a collection never changes (``sayviq-collection``, version 1,
docs/REMOTE_COLLECTION.md). What happens to it later is its ``state``.
"""

from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass, field
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import uuid

import survey_keys as keys
from survey_storage import SurveyDefinition, _database, fingerprint, get_survey, list_surveys

FORMAT, VERSION = "sayviq-collection", 1
COPY_FORMAT, COPY_VERSION = "sayviq-key", 1
COPY_SUFFIX = ".key.json"
COPY_MOST = 100_000                              # bytes; a copy has about 1,500
_ID, _SHA = re.compile(r"[0-9a-f]{32}"), re.compile(r"[0-9a-f]{64}")
_DAY = re.compile(r"\d{4}-\d\d-\d\d")


class CollectionError(ValueError):
    """``qcol.error.<reason>``."""

    def __init__(self, reason: str, **values):
        super().__init__(reason)
        self.reason, self.values = reason, values


@dataclass(frozen=True)
class Collection:
    id: str
    survey_id: str
    identity: str                                # of the questionnaire, the same in all versions
    version: int
    fingerprint: str                             # of the version's content
    public_key: str
    created_on: str                              # a day
    state: dict = field(default_factory=dict)    # copy_saved_on, copy_checked_on, pages

    @property
    def questionnaire(self) -> dict:
        return {"identity": self.identity, "version": self.version, "fingerprint": self.fingerprint}

    @property
    def ready(self) -> bool:
        """The copy of its key was saved, read back and tried. Before that no
        file for participants is made: a lost key loses the answers."""
        return bool(self.state.get("copy_checked_on"))

    @property
    def pages(self) -> list[dict]:
        """The files for participants that were made of it."""
        return list(self.state.get("pages") or ())

    @property
    def bound(self) -> bytes:
        """What a sealed response is bound to."""
        return keys.info(self.id, self.fingerprint)

    def definition(self) -> dict:
        return {"format": FORMAT, "format_version": VERSION, "id": self.id,
                "questionnaire": self.questionnaire, "created_on": self.created_on,
                "public_key": self.public_key}


# ------------------------------------------------------------------- reading
def strict_json(raw: bytes) -> dict:
    """An object in JSON that says each thing once. ValueError otherwise."""
    def once(pairs):
        found = dict(pairs)
        if len(found) != len(pairs):
            raise ValueError("a name stands twice")
        return found

    def no_number(name):
        raise ValueError(f"{name} is no number")

    try:
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=once, parse_constant=no_number)
    except RecursionError as error:
        raise ValueError("too deep") from error
    if not isinstance(data, dict):
        raise ValueError("not an object")
    return data


def is_day(text) -> bool:
    if not isinstance(text, str) or not _DAY.fullmatch(text):
        return False
    try:
        return bool(date.fromisoformat(text))
    except ValueError:
        return False


def _defined(data) -> dict:
    """The parts of a definition, checked: a :class:`CollectionError` when it
    is not one that this program knows."""
    try:
        asks = data["questionnaire"]
        good = (data["format"] == FORMAT and type(data["format_version"]) is int
                and data["format_version"] >= 1 and _ID.fullmatch(data["id"])
                and _ID.fullmatch(asks["identity"]) and _SHA.fullmatch(asks["fingerprint"])
                and type(asks["version"]) is int and asks["version"] >= 1 and is_day(data["created_on"])
                and len(keys.from_text(data["public_key"])) == keys.PUBLIC_BYTES)
    except (KeyError, TypeError, ValueError) as error:
        raise CollectionError("definition") from error
    if not good:
        raise CollectionError("definition")
    if data["format_version"] > VERSION:
        raise CollectionError("newer")
    return {"id": data["id"], "identity": asks["identity"], "version": asks["version"],
            "fingerprint": asks["fingerprint"], "public_key": data["public_key"],
            "created_on": data["created_on"]}


# ------------------------------------------------------------------- storing
def _open(root: str | Path, survey_id: str) -> sqlite3.Connection:
    path = _database(Path(root).expanduser().resolve(), survey_id)
    if not path.is_file():
        raise FileNotFoundError("Survey not found on this device.")
    return sqlite3.connect(path, timeout=10)


def tables(db: sqlite3.Connection) -> None:
    db.execute("CREATE TABLE IF NOT EXISTS collections "
               "(id TEXT PRIMARY KEY, definition TEXT NOT NULL, state TEXT NOT NULL)")
    # How a response came. One that is not here was given on this computer.
    db.execute("CREATE TABLE IF NOT EXISTS origins (response_id TEXT PRIMARY KEY, origin TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS imports "
               "(id INTEGER PRIMARY KEY, collection TEXT NOT NULL, report TEXT NOT NULL)")


def _rows(db: sqlite3.Connection, query: str, *values) -> list[tuple]:
    """Nothing, when the questionnaire has had no collection yet."""
    try:
        return db.execute(query, values).fetchall()
    except sqlite3.OperationalError as error:
        if "no such table" in str(error):
            return []
        raise


def content_fingerprint(survey: SurveyDefinition) -> str:
    return fingerprint(survey.title, survey.description, list(survey.questions))


def _insert(root, survey_id: str, parts: dict, state: dict) -> Collection:
    made = Collection(survey_id=survey_id, state=state, **parts)
    with closing(_open(root, survey_id)) as db, db:
        tables(db)
        db.execute("INSERT INTO collections VALUES (?, ?, ?)",
                   (made.id, json.dumps(made.definition()), json.dumps(state, ensure_ascii=False)))
    return made


def create(root: str | Path, survey: SurveyDefinition) -> tuple[Collection, object]:
    """A collection of a published version, with a key pair of its own. The
    private key is given back and kept nowhere by this function."""
    key = keys.new_key()
    return _insert(root, survey.survey_id, {
        "id": uuid.uuid4().hex, "identity": survey.family, "version": survey.version,
        "fingerprint": content_fingerprint(survey), "public_key": keys.public_text(key),
        "created_on": date.today().isoformat()}, {}), key


def of_survey(root: str | Path, survey_id: str) -> list[Collection]:
    """The collections of a published version, the newest last."""
    try:
        with closing(_open(root, survey_id)) as db:
            rows = _rows(db, "SELECT definition, state FROM collections ORDER BY rowid")
    except FileNotFoundError:
        return []
    found = []
    for definition, state in rows:
        try:
            found.append(Collection(survey_id=survey_id, state=json.loads(state),
                                    **_defined(json.loads(definition))))
        except ValueError:
            continue
    return found


def find(root: str | Path, identifier: str) -> tuple[SurveyDefinition, Collection] | None:
    """The collection with this identifier, of any questionnaire here."""
    for survey in list_surveys(root):
        for collection in of_survey(root, survey.survey_id):
            if collection.id == identifier:
                return survey, collection
    return None


def note(root: str | Path, collection: Collection, **changes) -> Collection:
    """Write into the state of a collection what happened."""
    with closing(_open(root, collection.survey_id)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT state FROM collections WHERE id = ?", (collection.id,)).fetchone()
        if row is None:
            raise CollectionError("gone")
        state = {**json.loads(row[0]), **changes}
        db.execute("UPDATE collections SET state = ? WHERE id = ?",
                   (json.dumps(state, ensure_ascii=False), collection.id))
    return Collection(**{**collection.__dict__, "state": state})


def note_page(root: str | Path, collection: Collection, page: str, **about) -> Collection:
    """A file for participants was made: its SHA-256 tells later whether a
    file is the one that this program wrote."""
    made = {"on": date.today().isoformat(), "sha256": hashlib.sha256(page.encode("utf-8")).hexdigest(), **about}
    others = [one for one in collection.pages if one.get("sha256") != made["sha256"]]
    return note(root, collection, pages=[*others, made])


def discard(root: str | Path, collection: Collection) -> None:
    """Take back a collection that nobody got a file of."""
    if collection.pages or count(root, collection):
        raise CollectionError("in_use")
    with closing(_open(root, collection.survey_id)) as db, db:
        db.execute("DELETE FROM collections WHERE id = ?", (collection.id,))
    keys.forget(collection.id)


def count(root: str | Path, collection: Collection) -> int:
    """How many responses came as files of this collection."""
    return sum(origin.get("collection") == collection.id
               for origin in origins(root, collection.survey_id).values())


def origins(root: str | Path, survey_id: str) -> dict[str, dict]:
    """{response: how it came} for the responses that came as files: the
    collection, the day on the participant's device, the day of the import and
    the version of the page."""
    with closing(_open(root, survey_id)) as db:
        return {name: json.loads(origin)
                for name, origin in _rows(db, "SELECT response_id, origin FROM origins")}


def imports(root: str | Path, survey_id: str) -> list[dict]:
    """What each import brought, in numbers; no names of files."""
    with closing(_open(root, survey_id)) as db:
        return [{"collection": identifier, **json.loads(report)} for identifier, report in
                _rows(db, "SELECT collection, report FROM imports ORDER BY id")]


# --------------------------------------------------------- the copy of the key
def copy_name(title: str, version: int) -> str:
    name = re.sub(r"[^\w\-]+", "_", title, flags=re.UNICODE).strip("_")[:60] or "questionnaire"
    return f"{name}_v{version}{COPY_SUFFIX}"


def copy_data(collection: Collection, key, password: str, title: str, program: str = "") -> dict:
    """The file with the copy: what it belongs to, readable, and the private
    key, locked by the password."""
    return {"format": COPY_FORMAT, "format_version": COPY_VERSION, "made_with": program,
            "title": title, "collection": collection.definition(),
            "key": keys.lock(key, password, collection.id)}


def write_copy(path: str | Path, data: dict) -> Path:
    path = Path(path)
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex[:8]}.tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(temporary, path)
    return path


@dataclass(frozen=True)
class KeyCopy:
    title: str
    parts: dict                                  # of the collection's definition
    locked: str

    def open(self, password: str):
        """The private key. It is tried on the public key of the collection:
        a copy that would not open the answers is told now, not later."""
        key = keys.unlock(self.locked, password)
        if not keys.fits(key, self.parts["public_key"]):
            raise keys.KeyProblem("other")
        return key


def read_copy(source: str | Path | bytes) -> KeyCopy:
    """A copy of a key, or a :class:`survey_keys.KeyProblem`."""
    raw = source
    if not isinstance(source, bytes):
        path = Path(source)
        raw = path.read_bytes() if path.stat().st_size <= COPY_MOST else b""
    if not raw or len(raw) > COPY_MOST:
        raise keys.KeyProblem("copy")
    try:
        data = strict_json(raw)
        if data.get("format") != COPY_FORMAT or not isinstance(data.get("key"), str):
            raise keys.KeyProblem("copy")
        if type(data.get("format_version")) is not int or data["format_version"] != COPY_VERSION:
            raise keys.KeyProblem("newer")
        return KeyCopy(str(data.get("title", ""))[:120], _defined(data.get("collection")), data["key"])
    except keys.KeyProblem:
        raise
    except ValueError as error:
        raise keys.KeyProblem("copy") from error


def attach(root: str | Path, survey: SurveyDefinition, copy: KeyCopy) -> Collection:
    """The collection of an opened copy, on a computer that does not have it:
    after a loss, or beside a colleague. The published version here has to
    have the same content as the one that participants answered."""
    if copy.parts["fingerprint"] != content_fingerprint(survey):
        raise CollectionError("other_content")
    if found := find(root, copy.parts["id"]):
        if found[0].survey_id != survey.survey_id:       # the same questionnaire was published here twice
            raise CollectionError("elsewhere", title=found[0].title, version=found[0].version)
        return found[1]
    today = date.today().isoformat()
    # That there may be files out there is not known here; they are not undone.
    return _insert(root, survey.survey_id, dict(copy.parts),
                   {"copy_saved_on": today, "copy_checked_on": today, "attached_on": today})
