"""Responses that come back as files (docs D56B): read, opened, checked by the
rules of the program, reported, and taken together or not at all.

A file is somebody else's data. Anybody who has the page can seal, so a
sealed response is no more trusted than any other file. Each is measured,
parsed and compared with the collection and the published version, and its
answers go through the same rules as those given on this computer
(``survey_rules.clean_answers``). **Nothing is put right, left out or read in
another way:** a response is stored as it was sent, or refused with the
reason. No file is changed, moved or deleted.

    report = examine(root, survey, files)       # nothing is stored yet
    take(root, survey, report)                  # all that are new, in one step

The identifier of a response is made by the page. The same response a second
time is recognised by it and counted once.
"""

from __future__ import annotations

from collections import Counter
from contextlib import closing
from dataclasses import dataclass, field
from datetime import date, timedelta
import json
from pathlib import Path
import re
from typing import Callable, Iterable

import survey_collection as sc
import survey_forms
import survey_history as history
import survey_keys as keys
from survey_rules import AnswerError, clean_answers
from survey_storage import SurveyDefinition

FORMAT, VERSION = "sayviq-response", 2
MOST_BYTES = 3_000_000           # 200 answers of 2,000 characters fit in
_FILE = re.compile(r"sayviq-response\.(\d{1,4})\.([0-9a-f]{32})\.([A-Za-z0-9_-]+)")
_ID = re.compile(r"[0-9a-f]{32}")
_SHA = re.compile(r"[0-9a-f]{64}")
_BEFORE = {"format", "format_version", "collection", "questionnaire", "response_id", "completed_on", "page", "answers"}
# What stands in a response, by the version of its format. Since version 2 it
# names the form and the information that were shown, and what was chosen.
PARTS = {1: _BEFORE, 2: _BEFORE | {"form", "information", "choices"}}


class Refused(ValueError):
    """``qcol.refused.<reason>``."""

    def __init__(self, reason: str, **values):
        super().__init__(reason)
        self.reason, self.values = reason, values


@dataclass
class Item:
    """One file and what became of it. ``state``: ``new``, ``known`` (stored
    here already), ``twice`` (a second time among these files) or
    ``refused`` with its reason."""

    name: str
    state: str = "refused"
    reason: str = ""
    values: dict = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)      # ``qcol.warning.<name>``
    collection: str = ""
    response_id: str = ""
    day: str = ""
    page: int = 0
    form: str = ""                                         # fingerprints (survey_forms); "" on a page of D56B
    information: str = ""
    choices: dict = field(default_factory=dict)            # {id: True, False or None: nothing was chosen}
    answers: dict | None = None                            # as they are stored


@dataclass
class Report:
    items: list[Item] = field(default_factory=list)

    def of(self, state: str) -> list[Item]:
        return [item for item in self.items if item.state == state]

    @property
    def new(self) -> list[Item]:
        return self.of("new")

    @property
    def refused(self) -> list[Item]:
        return self.of("refused")

    def numbers(self) -> dict:
        """For the record of imports: no name of a file and no identifier."""
        states = Counter(item.state for item in self.items)
        return {"received": len(self.items), "taken": states["new"], "known": states["known"],
                "twice": states["twice"], "refused": dict(Counter(i.reason for i in self.refused))}

    def by_collection(self, known: set[str]) -> dict[str, "Report"]:
        """The files of each collection; "" for those of none that is here."""
        parts: dict[str, Report] = {}
        for item in self.items:
            parts.setdefault(item.collection if item.collection in known else "", Report()).items.append(item)
        return parts


# ------------------------------------------------------------ one file, opened
def _content(source: bytes | str | Path) -> str:
    """The text of a response file, without the spaces and line ends that a
    mail or a message can bring into it."""
    if isinstance(source, bytes):
        raw = source
    else:
        path = Path(source)
        try:
            if path.is_file() and path.stat().st_size > MOST_BYTES:
                raise Refused("too_large", most=MOST_BYTES // 1_000_000)
            raw = path.read_bytes()
        except OSError as error:
            raise Refused("unreadable", error=error.strerror or type(error).__name__) from error
    if not raw.strip():
        raise Refused("empty")
    if len(raw) > MOST_BYTES:
        raise Refused("too_large", most=MOST_BYTES // 1_000_000)
    if raw.startswith((b"PK\x03\x04", b"Rar!", b"7z\xbc\xaf")):
        raise Refused("archive")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Refused("other") from None
    if "sayviq-collection" in text and "<html" in text[:2_000].lower():
        raise Refused("page")                              # the questionnaire came back, not the answers
    return "".join(text.split())


def envelope(source: bytes | str | Path) -> tuple[int, str, bytes]:
    """(the version of its format, the collection it names, the sealed message)."""
    text = _content(source)
    match = _FILE.fullmatch(text)
    if match is None:
        raise Refused("damaged" if text.startswith("sayviq-response.") else "other")
    version, collection, sealed = match.groups()
    if int(version) not in PARTS:
        raise Refused("newer" if int(version) > VERSION else "damaged")
    try:
        return int(version), collection, keys.from_text(sealed)
    except ValueError:
        raise Refused("damaged") from None


def read(message: bytes, survey: SurveyDefinition, collection: sc.Collection, version: int = VERSION,
         known: dict[str, dict] | None = None) -> Item:
    """The response in an opened message, checked: an :class:`Item` that is
    ``new``, or :class:`Refused`. ``version``: what its envelope says;
    ``known``: the forms and the texts of information that were given out
    here, by kind and fingerprint."""
    try:
        data = sc.strict_json(message)
    except ValueError:
        raise Refused("inside", part="JSON") from None
    if data.get("format") != FORMAT:
        raise Refused("inside", part="format")
    if data.get("format_version") != version or type(data.get("format_version")) is not int:
        raise Refused("inside", part="format_version")
    if unknown := set(data) ^ PARTS[version]:
        raise Refused("inside", part=str(min(unknown))[:40])
    if data["collection"] != collection.id:
        raise Refused("inside", part="collection")
    if data["questionnaire"] != collection.questionnaire:
        raise Refused("version", version=_named_version(data["questionnaire"]))
    if not isinstance(data["response_id"], str) or not _ID.fullmatch(data["response_id"]):
        raise Refused("inside", part="response_id")
    if not sc.is_day(data["completed_on"]):
        raise Refused("inside", part="completed_on")
    if type(data["page"]) is not int or not 1 <= data["page"] <= 9_999:
        raise Refused("inside", part="page")
    if not isinstance(data["answers"], dict):
        raise Refused("inside", part="answers")
    try:
        answers = clean_answers(survey.questions, data["answers"], exact=True)
    except AnswerError as error:
        raise Refused(f"answer.{error.reason}", question=error.question[:64]) from None
    except (ValueError, OverflowError):
        raise Refused("inside", part="answers") from None
    shown = _shown(data, known or {"form": {}, "information": {}}) if version > 1 else {"warnings": []}
    return Item("", "new", collection=collection.id, response_id=data["response_id"], day=data["completed_on"],
                page=data["page"], answers=answers,
                **{**shown, "warnings": [*_warnings(data["completed_on"], collection), *shown["warnings"]]})


def _shown(data: dict, known: dict[str, dict]) -> dict:
    """The form, the information and the choices that a response names. One
    that is not known here can come from a page that was made on another
    computer: that is said, and the answers are taken."""
    form, information, choices = data["form"], data["information"], data["choices"]
    if not isinstance(form, str) or not _SHA.fullmatch(form):
        raise Refused("inside", part="form")
    if not isinstance(information, str) or not _SHA.fullmatch(information):
        raise Refused("inside", part="information")
    if not isinstance(choices, dict) or len(choices) > 50 or any(
            not re.fullmatch(r"[a-z][a-z0-9_]{0,23}", name) or value not in (True, False, None) or type(value) is int
            for name, value in choices.items()):
        raise Refused("inside", part="choices")
    text = known["information"].get(information)
    if text is not None and [one["id"] for one in text["choices"]] != list(choices):
        raise Refused("inside", part="choices")
    if form in known["form"] and known["form"][form]["information"] != information:
        raise Refused("inside", part="information")
    return {"form": form, "information": information, "choices": choices,
            "warnings": [f"{kind}_unknown" for kind, name in (("form", form), ("information", information)) if name not in known[kind]]}


def _named_version(asked) -> str:
    version = asked.get("version") if isinstance(asked, dict) else None
    return str(version) if type(version) is int else "?"


def _warnings(day: str, collection: sc.Collection) -> list[str]:
    """What is odd and no reason to refuse: the clock of a device can be
    wrong. One day of difference is another part of the world."""
    given, made = date.fromisoformat(day), date.fromisoformat(collection.created_on)
    if given > date.today() + timedelta(days=1):
        return ["day_after"]
    return ["day_before"] if given < made - timedelta(days=1) else []


# --------------------------------------------------------------- many files
def examine(root: str | Path, survey: SurveyDefinition, files: Iterable[tuple[str, bytes | str | Path]], *,
            key_of: Callable[[str], object] = keys.kept,
            told: Callable[[int], None] | None = None) -> Report:
    """What the files hold, one by one. Nothing is stored. ``files``: (name,
    content or path); ``key_of``: the private key of a collection or None;
    ``told``: how many were read so far."""
    own, misplaced = {}, {}
    for collection in sc.of_survey(root, survey.survey_id):
        (own if sc.belongs(collection, survey) else misplaced)[collection.id] = collection
    known = {kind: {one.fingerprint: one.content for one in survey_forms.kept(root, survey.survey_id, kind)}
             for kind in ("form", "information")}
    opened: dict[str, object] = {}
    elsewhere: dict[str, Refused] = {}
    report = Report()
    for number, (name, source) in enumerate(files, 1):
        item = Item(str(name)[:200])
        try:
            version, named, sealed = envelope(source)
            item.collection = named
            if named in misplaced:
                raise Refused("misplaced", version=misplaced[named].version)
            if named not in own:
                if named not in elsewhere:
                    elsewhere[named] = _of_another(root, survey, named)
                raise elsewhere[named]
            if version not in own[named].takes:
                raise Refused("older_page")
            if named not in opened:
                key = key_of(named)
                # A key that does not fit is as good as none: the file is not to blame.
                fits = key is not None and keys.public_text(key) == own[named].public_key
                opened[named] = key if fits else None
            if opened[named] is None:
                raise Refused("no_key")
            try:
                message = keys.open_sealed(opened[named], own[named].bound(version), sealed)
            except keys.NotOpened:
                raise Refused("sealed") from None
            found = read(message, survey, own[named], version, known)
            found.name, item = item.name, found
        except Refused as refused:
            item.reason, item.values = refused.reason, refused.values
        report.items.append(item)
        if told is not None:
            told(number)
    with closing(sc._open(root, survey.survey_id)) as db:
        _taken_back(report, db)
    _compare(report, _stored(root, survey.survey_id))
    return report


def _taken_back(report: Report, db) -> None:
    """A response that was taken back, or whose time was over, does not come
    in again (docs D56C, section 4)."""
    from survey_withdrawal import Marks

    marks = Marks(db)
    for item in report.new:
        if (mark := marks.of(item.response_id)) is not None:
            item.state, item.reason, item.values, item.answers = "refused", mark[2], {"day": mark[1]}, None


def _of_another(root, survey: SurveyDefinition, identifier: str) -> Refused:
    """Answers to another version, to another questionnaire, or to one that
    this computer does not have."""
    found = sc.find(root, identifier)
    if found is None:
        return Refused("unknown_collection")
    other, _ = found
    if other.family == survey.family:
        return Refused("other_version", version=other.version)
    return Refused("other_questionnaire", title=other.title, version=other.version)


def _stored(root, survey_id: str) -> dict[str, dict]:
    with closing(sc._open(root, survey_id)) as db:
        return {name: json.loads(answers) for name, answers in
                db.execute("SELECT response_id, answers_json FROM responses")}


def _compare(report: Report, stored: dict[str, dict]) -> None:
    """The same response again is counted once. The same identifier with
    other answers is a contradiction that the program does not settle: none
    of them is taken."""
    by_name: dict[str, list[Item]] = {}
    for item in report.new:
        by_name.setdefault(item.response_id, []).append(item)
    for name, items in by_name.items():
        here = stored.get(name)
        if any(item.answers != items[0].answers for item in items) or \
                here is not None and here != items[0].answers:
            for item in items:
                item.state, item.reason, item.answers = "refused", "conflict", None
            continue
        for place, item in enumerate(items):
            if here is not None:
                item.state = "known"
            elif place:
                item.state = "twice"


def take(root: str | Path, survey: SurveyDefinition, report: Report) -> dict:
    """Store every response of the report that is new: all of them, or none
    when anything goes wrong. What another window stored in the meantime is
    not stored again. Gives the numbers of the import."""
    today = date.today().isoformat()
    with closing(sc._open(root, survey.survey_id)) as db, db:
        sc.tables(db)
        db.commit()
        db.execute("BEGIN IMMEDIATE")
        known = {collection.id: collection for collection in sc.of_survey(root, survey.survey_id)
                 if sc.belongs(collection, survey)}
        if any(item.collection not in known for item in report.new):
            raise sc.CollectionError("gone")
        here = {name: json.loads(answers) for name, answers in
                db.execute("SELECT response_id, answers_json FROM responses")}
        _taken_back(report, db)
        _compare(report, here)
        # In the order of their random names: the order in which the files
        # came says nothing about who sent them.
        for item in sorted(report.new, key=lambda item: item.response_id):
            db.execute("INSERT INTO responses VALUES (?, ?, ?)",
                       (item.response_id, item.day, json.dumps(item.answers, ensure_ascii=False)))
            db.execute("INSERT INTO origins VALUES (?, ?)", (item.response_id, json.dumps({
                "came": "file", "collection": item.collection, "day": item.day, "imported_on": today,
                "page": item.page, "questionnaire": known[item.collection].questionnaire,
                **({"form": item.form, "information": item.information, "choices": item.choices} if item.form else {})})))
        history.begin(db)
        for collection, part in sorted(report.by_collection(set(known)).items()):
            db.execute("INSERT INTO imports (collection, report) VALUES (?, ?)",
                       (collection, json.dumps({"on": today, **part.numbers()})))
            history.add(db, "imported", collection=collection, **part.numbers())
    return report.numbers()
