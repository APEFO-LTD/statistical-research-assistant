"""A collection: a published version that participants get as a file, and the
answers that come back as files (docs D56B).

What belongs to a collection and not to the questionnaire is here: which
version it asks, the public key, the pages that were made of it, and how each
response came. It stands in the database of the questionnaire, in tables of
its own, so it travels with a project's backup, and a program from before
reads the questionnaire and the responses as ever. **The private key is never
here** (``survey_keys``).

The definition of a collection never changes (``sayviq-collection``, version 2,
docs/QUESTIONNAIRE_AS_A_FILE.md; one of version 1 stays one). What happens to it later is its ``state``.

**A collection stands only under the version that its participants answered**
(:func:`belongs`): the same questionnaire, the same version, the same words.
The same words alone are not enough: a later version or an independent study
can have them too. What the copy of a key can do here is worked out first and
said (:func:`recovery`); it is done in one step or not at all
(:func:`recover`).

**The database and the store of keys of the operating system are two places**,
and no step can change both at once. The key is written while the database is
still open and can go back; when anything fails, the store gets back what it
had. What remains: a program that is killed, or a computer that loses its
power, between the two can leave a key in the store without its collection.
It opens nothing by itself, and opening the copy again completes the step.
Other windows of the program wait meanwhile (:func:`alone`, docs D56B.2).
"""

from __future__ import annotations

from contextlib import closing, contextmanager
from dataclasses import dataclass, field
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import uuid

import one_window
import same_look
import survey_history as history
import survey_keys as keys
from survey_storage import SurveyDefinition, _database, create_survey, fingerprint, get_survey, list_surveys

FORMAT, VERSION = "sayviq-collection", 2
# Since version 2 a response says in which form the questions were shown and
# what the participant was told (docs D57, D56C). A collection of version 1 can
# have pages out there that do not know this, so it takes both; one of version
# 2 has none, and takes nothing that says less.
# Format 1 protected the key and the identifier of the collection; since
# format 2 everything that stands in the file is protected (docs D56B.1).
COPY_FORMAT, COPY_VERSION, COPY_PROTECTED = "sayviq-key", 2, 2
COPY_SUFFIX = ".key.json"
COPY_MOST = 100_000                              # bytes; a copy has about 2,000
WAIT = 10                                        # seconds for a database that another window uses
ALONE_WAIT = one_window.WAIT                     # seconds for a window that does one of the steps below
HALF = ".restoring-"                             # begins the name of a folder in which a version is put back
_ID, _SHA = re.compile(r"[0-9a-f]{32}"), re.compile(r"[0-9a-f]{64}")
_DAY = re.compile(r"\d{4}-\d\d-\d\d")


class CollectionError(ValueError):
    """``qcol.error.<reason>``."""

    def __init__(self, reason: str, **values):
        super().__init__(reason)
        self.reason, self.values = reason, values


@contextmanager
def alone():
    """One window at a time looks at what is here and changes it."""
    try:
        with one_window.alone(ALONE_WAIT):
            yield
    except one_window.Busy as error:
        raise CollectionError("busy") from error


@dataclass(frozen=True)
class Collection:
    id: str
    survey_id: str
    identity: str                                # of the questionnaire, the same in all versions
    version: int
    fingerprint: str                             # of the version's content
    public_key: str
    created_on: str                              # a day
    format: int = VERSION                        # of its definition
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
    def copy_protected(self) -> bool:
        """A copy that protects all it says was opened here. The trial build of
        D56B saved copies that protect the key only, and noted no format."""
        return not self.state.get("unprotected") and self.state.get("copy_format", 1) >= COPY_PROTECTED

    @property
    def pages(self) -> list[dict]:
        """The files for participants that were made of it."""
        return list(self.state.get("pages") or ())

    def bound(self, version: int = 2) -> bytes:
        """What a sealed response of this version of the format is bound to."""
        return keys.info(self.id, self.fingerprint, version)

    @property
    def takes(self) -> tuple[int, ...]:
        """The versions of ``sayviq-response`` that can come from its pages."""
        return (1, 2) if self.format == 1 else (2,)

    def definition(self) -> dict:
        return {"format": FORMAT, "format_version": self.format, "id": self.id,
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
            "created_on": data["created_on"], "format": data["format_version"]}


# ------------------------------------------------------------------- storing
def _open(root: str | Path, survey_id: str) -> sqlite3.Connection:
    path = _database(Path(root).expanduser().resolve(), survey_id)
    if not path.is_file():
        raise FileNotFoundError("Survey not found on this device.")
    return sqlite3.connect(path, timeout=WAIT)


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
        history.begin(db)
        _write(db, made)
        history.add(db, "key", collection=made.id)
    return made


def create(root: str | Path, survey: SurveyDefinition) -> tuple[Collection, object]:
    """A collection of a published version, with a key pair of its own. The
    private key is given back and kept nowhere by this function. A version
    with answers that nobody can tell apart is not given out (docs D56B.2)."""
    for pair in same_look.in_questions(survey.questions):
        raise CollectionError("alike", number=pair.index + 1, first=pair.first, second=pair.second,
                              label=same_look.look(pair.texts[0])[:60])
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


def questionnaire_of(survey: SurveyDefinition) -> dict:
    """What names a published version on every computer. The number of its
    file here (``survey_id``) is no part of it."""
    return {"identity": survey.family, "version": survey.version, "fingerprint": content_fingerprint(survey)}


def belongs(collection: Collection, survey: SurveyDefinition) -> bool:
    """Whether the participants of this collection answered this version. The
    same words under another number, or of another questionnaire, are not it."""
    return collection.questionnaire == questionnaire_of(survey)


def find(root: str | Path, identifier: str, at: str = "") -> tuple[SurveyDefinition, Collection] | None:
    """The collection with this identifier, of any questionnaire here; one
    that stands in its right place first, and there the one of ``at``."""
    places = [(survey, collection) for survey in list_surveys(root)
              for collection in of_survey(root, survey.survey_id) if collection.id == identifier]
    return max(places, key=lambda place: (belongs(place[1], place[0]), place[0].survey_id == at), default=None)


def _change(root: str | Path, collection: Collection, how, *told) -> Collection:
    """``how`` makes the new state from the one that stands in the database
    now: another window can have changed it since ``collection`` was read.
    ``told``: (kind, detail) for the history."""
    with closing(_open(root, collection.survey_id)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT state FROM collections WHERE id = ?", (collection.id,)).fetchone()
        if row is None:
            raise CollectionError("gone")
        state = how(json.loads(row[0]))
        history.begin(db)
        db.execute("UPDATE collections SET state = ? WHERE id = ?",
                   (json.dumps(state, ensure_ascii=False), collection.id))
        for kind, detail in told:
            history.add(db, kind, collection=collection.id, **detail)
    return Collection(**{**collection.__dict__, "state": state})


def note(root: str | Path, collection: Collection, **changes) -> Collection:
    """Write into the state of a collection what happened."""
    told = [(kind, {}) for part, kind in (("copy_saved_on", "copy_saved"), ("copy_checked_on", "copy_opened")) if changes.get(part)]
    return _change(root, collection, lambda state: {**state, **changes}, *told)


def note_page(root: str | Path, collection: Collection, page: str, **about) -> Collection:
    """A file for participants was made: its SHA-256 tells later whether a
    file is the one that this program wrote."""
    made = {"on": date.today().isoformat(), "sha256": hashlib.sha256(page.encode("utf-8")).hexdigest(), **about}
    return _change(root, collection, lambda state: {**state, "pages": [
        *(one for one in state.get("pages") or [] if one.get("sha256") != made["sha256"]), made]},
        ("page", {name: value for name, value in made.items() if name != "on"}))


def discard(root: str | Path, collection: Collection) -> None:
    """Take back a collection that nobody got a file of. Of one that came
    from another computer that cannot be known."""
    with alone():
        here = next((one for one in of_survey(root, collection.survey_id) if one.id == collection.id), None)
        if here is None:
            return                              # another window took it back
        if here.pages or here.state.get("attached_on") or count(root, here):
            raise CollectionError("in_use")
        with closing(_open(root, here.survey_id)) as db, db:
            history.begin(db)
            db.execute("DELETE FROM collections WHERE id = ?", (here.id,))
            history.add(db, "discarded", collection=here.id)
        keys.forget(here.id, here.public_key)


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
def copy_name(title: str, version: int, *, again: bool = False) -> str:
    """``again``: another copy. It gets the day in its name, so that it does
    not take the place of the one that is known to open."""
    name = re.sub(r"[^\w\-]+", "_", title, flags=re.UNICODE).strip("_")[:60] or "questionnaire"
    return f"{name}_v{version}{f'_{date.today().isoformat()}' if again else ''}{COPY_SUFFIX}"


def copy_data(collection: Collection, key, password: str, title: str, program: str = "") -> dict:
    """The file with the copy: what it belongs to, readable, and the private
    key, locked by the password together with all of that."""
    about = {"format": COPY_FORMAT, "format_version": COPY_VERSION, "made_with": program,
             "title": title, "collection": collection.definition()}
    return {**about, "key": keys.lock(key, password, collection.id, about)}


def write_copy(path: str | Path, data: dict) -> Path:
    path = Path(path)
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex[:8]}.tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(temporary, path)
    return path


@dataclass(frozen=True)
class KeyCopy:
    """A copy as it stands in its file. What it says is believed only after
    :meth:`open`, and of a copy of format 1 not all of it."""

    title: str
    parts: dict                                  # of the collection's definition
    locked: str
    about: dict                                  # all that stands beside the key

    @property
    def version(self) -> int:
        return self.about["format_version"]

    @property
    def protected(self) -> bool:
        """Whether the password protects what the file says of the key. In
        format 1 it protects the key and the identifier only: which
        questionnaire, version and content it names can have been changed."""
        return self.version >= COPY_PROTECTED

    def open(self, password: str):
        """The private key. What stands beside it has to be what was locked
        with it, and it is tried on the public key of the collection."""
        inside = keys.unlock(self.locked, password)
        if inside.collection != self.parts["id"] or inside.about != (self.about if self.protected else {}) \
                or keys.public_text(inside.key) != self.parts["public_key"]:
            raise keys.KeyProblem("changed")
        if not keys.fits(inside.key, self.parts["public_key"]):
            raise keys.KeyProblem("other_key")
        return inside.key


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
        version = data.get("format_version")
        if type(version) is not int or version < 1:
            raise keys.KeyProblem("copy")
        if version > COPY_VERSION:
            raise keys.KeyProblem("newer")
        return KeyCopy(str(data.get("title", ""))[:120], _defined(data.get("collection")), data["key"],
                       {name: value for name, value in data.items() if name != "key"})
    except keys.KeyProblem:
        raise
    except ValueError as error:
        raise keys.KeyProblem("copy") from error


# ----------------------------------------------------- what an opened copy can do here
@dataclass(frozen=True)
class Recovery:
    """What was found with an opened copy. Nothing has been done yet.

    ``known``: the collection is here, and the key is its key. ``attach``: the
    version that it belongs to is here. ``restore``: that version is not here,
    but its words are, and it can be put back beside what is here."""

    copy: KeyCopy
    key: object
    survey: SurveyDefinition                     # the version it goes to; for ``restore`` the one with the words
    action: str
    asks: tuple[str, ...] = ()                   # what the researcher has to agree to: restore, unprotected


def recovery(root: str | Path, survey: SurveyDefinition, copy: KeyCopy, password: str) -> Recovery:
    """What the copy can do on the page of ``survey``; a
    :class:`survey_keys.KeyProblem` or a :class:`CollectionError` when
    nothing. Changes nothing."""
    return _worked_out(root, survey, copy, copy.open(password))


def _worked_out(root, survey: SurveyDefinition, copy: KeyCopy, key) -> Recovery:
    parts, found = copy.parts, find(root, copy.parts["id"], survey.survey_id)
    if found is not None:
        # What this computer knows of a collection is the measure, not the file.
        here, known = found
        if parts["public_key"] != known.public_key or not keys.fits(key, known.public_key):
            raise keys.KeyProblem("other_key")
        if parts != _defined(known.definition()):
            raise keys.KeyProblem("conflict")
        if belongs(known, here):
            if here.survey_id != survey.survey_id:
                raise CollectionError("elsewhere", title=here.title, version=here.version)
            return Recovery(copy, key, survey, "known")
    other = keys.kept(parts["id"])
    if other is not None and keys.public_text(other) != parts["public_key"]:
        # Nothing here says that this key is wrong: a collection in another
        # data folder of the same person can work with it.
        raise keys.KeyProblem("other_key_here")
    wanted = {name: parts[name] for name in ("identity", "version", "fingerprint")}
    asks = () if copy.protected else ("unprotected",)
    if questionnaire_of(survey) == wanted:
        return Recovery(copy, key, survey, "attach", asks)
    same_number = [one for one in list_surveys(root)
                   if (one.family, one.version) == (parts["identity"], parts["version"])]
    if right := next((one for one in same_number if questionnaire_of(one) == wanted), None):
        raise CollectionError("its_version", title=right.title, version=right.version)
    if content_fingerprint(survey) != parts["fingerprint"]:
        raise CollectionError("other_content")
    if same_number:
        raise CollectionError("number_taken", version=parts["version"])
    return Recovery(copy, key, survey, "restore", ("restore", *asks))


def recover(root: str | Path, found: Recovery, agreed=()) -> Collection:
    """Do what :func:`recovery` found, in one step. When anything goes wrong
    the questionnaires, the responses and the store of keys are as before.
    ``agreed``: what the researcher said yes to."""
    with alone():
        _clear(root)
        # Everything is worked out again here, where no other window writes:
        # since the finding one can have taken in the same collection, with
        # this key or with another (docs D56B.2).
        plan = _worked_out(root, get_survey(root, found.survey.survey_id), found.copy, found.key)
        if set(plan.asks) - set(agreed):
            raise CollectionError("not_agreed")
        with keys.as_before(plan.copy.parts["id"]) as usable:
            return (_put_back if plan.action == "restore" else _put_in)(root, plan, usable)


def _clear(root) -> None:
    """What a recovery that was killed left half made. Nobody works on it: the
    others wait."""
    for left in Path(root).expanduser().resolve().glob(f"{HALF}*"):
        shutil.rmtree(left, ignore_errors=True)


def _opened_state(plan: Recovery) -> dict:
    """What is known of a collection after one of its copies was opened."""
    today = date.today().isoformat()
    state = {"copy_checked_on": today, "copy_format": plan.copy.version}
    if plan.action != "known":
        # That there may be files out there is not known here; they are not undone.
        state |= {"copy_saved_on": today, "attached_on": today}
        if not plan.copy.protected:
            state["unprotected"] = True
    return state


def _put_in(root, plan: Recovery, usable: bool) -> Collection:
    """Into the database of a version that is here. ``usable``: the store of
    keys can be read, and written to."""
    parts, survey_id = plan.copy.parts, plan.survey.survey_id
    with closing(_open(root, survey_id)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        tables(db)
        row = db.execute("SELECT state, definition FROM collections WHERE id = ?", (parts["id"],)).fetchone()
        if row and (stands := _defined(json.loads(row[1]))) != parts:
            # Written after the look, by a program that does not wait for others.
            raise keys.KeyProblem("other_key" if stands["public_key"] != parts["public_key"] else "conflict")
        before = json.loads(row[0]) if row else {}
        state = {**before, **_opened_state(plan)}
        state["copy_format"] = max(state["copy_format"], before.get("copy_format", 1))     # the best that was opened
        state.pop("copy_waits", None)
        if plan.copy.protected:
            state.pop("unprotected", None)
        made = Collection(survey_id=survey_id, state=state, **parts)
        history.begin(db)
        _write(db, made)
        history.add(db, "copy_opened" if plan.action == "known" else "attached", collection=made.id)
        if usable:
            keys.secure(made.id, plan.key, made.public_key)
    return made


def _put_back(root, plan: Recovery, usable: bool) -> Collection:
    """The version that participants answered, beside what is here, with its
    collection. It is made in a folder of its own and appears at the end."""
    root, parts, words = Path(root).expanduser().resolve(), plan.copy.parts, plan.survey
    about = {"family": parts["identity"], "version": parts["version"],
             "restored": {"on": date.today().isoformat(), "collection": parts["id"], "words_of": {
                 "identity": words.family, "version": words.version}},
             **{name: words.about[name] for name in ("language", *(("source",) if words.family == parts["identity"]
                                                                   else ())) if words.about.get(name)}}
    folder = root / f"{HALF}{uuid.uuid4().hex}"
    try:
        survey = create_survey(folder, words.title, words.description, list(words.questions), about=about)
        made = Collection(survey_id=survey.survey_id, state=_opened_state(plan), **parts)
        if not belongs(made, survey):
            raise CollectionError("other_content")
        with closing(_open(folder, survey.survey_id)) as db, db:
            tables(db)
            history.begin(db)
            _write(db, made)
            history.add(db, "restored", collection=made.id)
        if usable:
            keys.secure(made.id, plan.key, made.public_key)
        os.replace(_database(folder, survey.survey_id), _database(root, survey.survey_id))
        return made
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def _write(db: sqlite3.Connection, collection: Collection) -> None:
    """A new one, or what is known of one now: its place in the row of
    collections and its definition stay."""
    db.execute("INSERT INTO collections VALUES (?, ?, ?) ON CONFLICT (id) DO UPDATE SET state = excluded.state",
               (collection.id, json.dumps(collection.definition()), json.dumps(collection.state, ensure_ascii=False)))
