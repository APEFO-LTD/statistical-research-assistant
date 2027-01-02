"""A questionnaire as a file, for another SAYVIQ (docs D46).

The file holds the definition and nothing else: what the questions are, what
they are for, and where they come from. Answers, datasets, projects, file
paths, names of people and documents stay where they are. The format is JSON
text, described in ``docs/QUESTIONNAIRE_EXCHANGE.md``.

What is read is somebody else's data. It is measured and checked field by
field before anything is made of it, it is never run, and what this version
cannot keep is named instead of being dropped in silence. It becomes a draft;
no published questionnaire and no answer is touched.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import uuid

import questionnaire_logic as logic
from survey_storage import ALLOWED_TYPES, SurveyDefinition, fingerprint, list_surveys, next_version, validate_questions

FORMAT, VERSION = "sayviq-questionnaire", 1
SUFFIX = ".questionnaire.json"
MOST_BYTES = 5_000_000
MOST_QUESTIONS = 1_000            # a longer list is not read at all; 200 can be published
MOST_TEXT = 20_000
RIGHTS = ("own", "permission", "personal")
SCORED = "reverse_scored"

# The fields of a question, as the program keeps them (docs, section 3).
FIELDS = {
    "key": str, "prompt": str, "kind": str, "required": bool, "options": list, "none_option": str,
    "section": str, "page": int, "page_title": str, "scale_id": str, "reverse_scored": bool,
    "min_label": str, "max_label": str, "value_labels": dict, "missing_options": dict,
    "condition": dict,
}
RULE = ("question", "operator", "value")
ABOUT = {"title": str, "instructions": str, "language": str, "identity": str, "version": int,
         "status": str, "published_at": str}
SOURCE = {"instrument": str, "document_sha256": str, "pages": list, "read": str, "ocr_language": str,
          "items": dict, "confirmed": list, "confirmed_at": str}
# What became of the items of the document (docs D53, item_counts).
COUNTS = {"read": int, "left_out": int, "added": int, "taken": int, "compared": int,
          "not_compared": int, "absent": int, "not_taken": int}
_SHA, _ID = re.compile(r"[0-9a-f]{64}"), re.compile(r"[0-9a-f]{32}")


class QuestionnaireFileError(ValueError):
    """The file cannot be read as a questionnaire; ``qfile.error.<key>``."""

    def __init__(self, key: str, **values):
        super().__init__(key)
        self.key, self.values = key, values


@dataclass
class Reading:
    """What a file says, checked."""

    title: str = ""
    description: str = ""
    questions: list[dict] = field(default_factory=list)
    language: str = ""
    identity: str = ""                  # the first version of the questionnaire
    version: int | None = None          # None: it was a draft
    published_at: str = ""
    source: dict = field(default_factory=dict)
    rights: dict = field(default_factory=dict)
    made_with: str = ""
    sha256: str = ""                    # of the file
    intact: bool | None = None          # its content is what was saved; None: it does not say
    # What this version does not keep: ("field", question or None, name),
    # ("question", its number in the file, its kind) or ("rule", question, "").
    left_out: list[tuple[str, int | None, str]] = field(default_factory=list)

    def problems(self) -> list[logic.Problem]:
        """What has to be corrected before it can be published."""
        return logic.problems(self.questions, self.title, self.description)


# ----------------------------------------------------------------- writing
def _canonical(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _seal(data: dict) -> str:
    """The fingerprint of everything else in the file. It shows that the
    content was changed or damaged; it does not prove who wrote it."""
    rest = {key: value for key, value in data.items() if key != "fingerprint"}
    return hashlib.sha256(_canonical(rest).encode("utf-8")).hexdigest()


def contents(title: str, description: str, questions: list[dict], *, about: dict | None = None,
             version: int | None = None, language: str = "", rights: str = "personal",
             note: str = "", program: str = "") -> dict:
    """The file's data. Only what is named here goes into it: ``about`` is
    what the program knows of the questionnaire, and holds more."""
    about = about or {}
    items = []
    for question in questions:
        # Left out where it says nothing: a file is also read by people.
        items.append({name: question[name] for name in FIELDS
                      if question.get(name) not in (None, "", [], {}, False)
                      or name in ("key", "prompt", "kind")})
    source = {name: value for name, value in {
        **{key: about.get("source", {}).get(key) for key in SOURCE if key != "document_sha256"},
        "document_sha256": about.get("source", {}).get("sha256")}.items() if value}
    data = {
        "format": FORMAT, "format_version": VERSION,
        "made_with": program,
        "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "questionnaire": {name: value for name, value in {
            "title": title.strip(), "instructions": description.strip(), "language": language,
            "identity": about.get("family", ""), "version": version,
            "status": "published" if version else "draft",
            "published_at": about.get("published_at", "") if version else ""}.items() if value},
        "rights": {"statement": rights, **({"note": note.strip()} if note.strip() else {})},
        **({"source": source} if source else {}),
        "questions": items,
    }
    data["fingerprint"] = _seal(data)
    return data


def of_survey(survey: SurveyDefinition, **more) -> dict:
    """A published version, also one from before versions were kept."""
    return contents(survey.title, survey.description, list(survey.questions),
                    about={**survey.about, "family": survey.family}, version=survey.version, **more)


def file_name(title: str, version: int | None = None) -> str:
    """A name for the file that Windows accepts."""
    name = re.sub(r"[^\w\-]+", "_", title, flags=re.UNICODE).strip("_")[:60] or "questionnaire"
    return f"{name}{f'_v{version}' if version else ''}{SUFFIX}"


def write(path: str | Path, data: dict) -> Path:
    path = Path(path)
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex[:8]}.tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(temporary, path)
    return path


# ----------------------------------------------------------------- reading
def _once(pairs):
    """A name that stands twice in one object could mean either value."""
    found = {}
    for name, value in pairs:
        if name in found:
            raise QuestionnaireFileError("twice", name=name[:60])
        found[name] = value
    return found


def _no_number(name):
    raise QuestionnaireFileError("json", detail=name)


def _parse(raw: bytes) -> dict:
    if len(raw) > MOST_BYTES:
        raise QuestionnaireFileError("size", most=MOST_BYTES // 1_000_000)
    try:
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_once,
                          parse_constant=_no_number)
    except QuestionnaireFileError:
        raise
    except UnicodeDecodeError as error:
        raise QuestionnaireFileError("json", detail="UTF-8") from error
    except (ValueError, RecursionError) as error:
        raise QuestionnaireFileError("json", detail=str(error)[:120]) from error
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        raise QuestionnaireFileError("other")
    version = data.get("format_version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise QuestionnaireFileError("version_unknown", version=str(version)[:20])
    if version > VERSION:
        raise QuestionnaireFileError("version_newer", version=version, known=VERSION,
                                     program=str(data.get("made_with", ""))[:60])
    return data


def _is(value, kind) -> bool:
    if kind in (int, float):
        return isinstance(value, int) and not isinstance(value, bool)
    if kind is str:
        return isinstance(value, str) and len(value) <= MOST_TEXT
    if kind is list:
        return isinstance(value, list) and len(value) <= 1_000 and \
            all(isinstance(x, (str, int)) and len(str(x)) <= MOST_TEXT for x in value)
    if kind is dict:
        return isinstance(value, dict) and len(value) <= 100 and all(
            isinstance(k, str) and len(k) <= 200 and len(str(v)) <= MOST_TEXT
            and isinstance(v, (str, int, float, bool)) and
            not (isinstance(v, float) and not math.isfinite(v)) for k, v in value.items())
    return isinstance(value, kind)


def _take(data, known: dict, left: list, place: int | None, part: str) -> dict:
    """The fields of ``data`` that are known and well formed; the names of the
    others go to ``left``. A known field of a wrong type stops the reading:
    the file is not what it says it is."""
    if not isinstance(data, dict):
        raise QuestionnaireFileError("shape", part=part)
    found = {}
    for name, value in data.items():
        if name not in known:
            left.append(("field", place, str(name)[:60]))
        elif value is None:
            continue
        elif not _is(value, known[name]):
            raise QuestionnaireFileError("shape", part=f"{part}: {name}")
        else:
            found[name] = value
    return found


def read(source: str | Path | bytes) -> Reading:
    """The questionnaire in a file, or a :class:`QuestionnaireFileError`."""
    if isinstance(source, bytes):
        raw = source
    else:
        path = Path(source)
        if path.stat().st_size > MOST_BYTES:
            raise QuestionnaireFileError("size", most=MOST_BYTES // 1_000_000)
        raw = path.read_bytes()
    data = _parse(raw)
    reading = Reading(sha256=hashlib.sha256(raw).hexdigest())
    left = reading.left_out
    known = {"format": str, "format_version": int, "made_with": str, "saved_at": str,
             "questionnaire": dict, "rights": dict, "source": object, "questions": object,
             "fingerprint": str}
    top = _take(data, known, left, None, "file")
    about = _take(top.get("questionnaire"), ABOUT, left, None, "questionnaire")
    reading.title, reading.description = about.get("title", ""), about.get("instructions", "")
    reading.language, reading.made_with = about.get("language", "")[:20], top.get("made_with", "")[:60]
    if _ID.fullmatch(about.get("identity", "")):
        reading.identity = about["identity"]
    if about.get("status") == "published" and about.get("version", 0) >= 1:
        reading.version, reading.published_at = about["version"], about.get("published_at", "")
    rights = _take(top.get("rights") or {}, {"statement": str, "note": str}, left, None, "rights")
    if rights.get("statement") in RIGHTS:
        reading.rights = {"statement": rights["statement"], "note": rights.get("note", "")[:1_000]}
    origin = _take(top.get("source") or {}, SOURCE, left, None, "source")
    if not _SHA.fullmatch(origin.get("document_sha256", "")):
        origin.pop("document_sha256", None)
    if "items" in origin:
        counts = _take(origin["items"], COUNTS, left, None, "source: items")
        origin["items"] = {name: count for name, count in counts.items() if count >= 0}
    reading.source = origin
    reading.questions = _questions(top.get("questions"), left)
    if "fingerprint" in top:
        reading.intact = top["fingerprint"] == _seal(data)
    return reading


def _questions(items, left: list) -> list[dict]:
    if not isinstance(items, list) or not items:
        raise QuestionnaireFileError("empty")
    if len(items) > MOST_QUESTIONS:
        raise QuestionnaireFileError("many", count=len(items), most=MOST_QUESTIONS)
    found: list[dict] = []
    for number, item in enumerate(items, 1):
        unknown: list = []
        question = _take(item, FIELDS, unknown, len(found), f"question {number}")
        if question.get("kind") not in ALLOWED_TYPES:
            left.append(("question", number, str(question.get("kind", ""))[:40]))
            continue                                        # it cannot be asked here
        rule = question.get("condition")
        if rule is not None:
            unknown += [("field", len(found), f"condition.{name[:50]}")
                        for name in rule if name not in RULE]
            question["condition"] = {name: rule[name] for name in RULE if name in rule}
            if len(question["condition"]) < len(RULE):
                unknown.append(("rule", len(found), ""))
                question["condition"] = {**dict.fromkeys(RULE, ""), **question["condition"]}
        if "options" in question:
            question["options"] = [str(x) for x in question["options"]]
        for name in ("value_labels", "missing_options"):
            if name in question:
                question[name] = {code: str(label) for code, label in question[name].items()}
        left += unknown
        found.append({"key": "", "prompt": "", **question})
    if not found:
        raise QuestionnaireFileError("nothing_known")
    return found


# ----------------------------------------------------- from a file to a draft
def scored(questions: list[dict]) -> bool:
    """Scores depend on what the file says: codes, reverse-scored items."""
    return any(q.get(SCORED) or q.get("scale_id") for q in questions)


def number(root: str | Path, title: str, description: str, questions: list[dict], about: dict) -> int:
    """The number of the version that a draft of a known questionnaire
    becomes. The file of a published version, published again without a change,
    is that version on every computer and keeps its number, unless the number
    is in use here (docs D56B.1). Everything else is a new version: it comes
    after those that are here and after the one of the file."""
    family, came = about.get("family", ""), about.get("imported", {})
    wanted = int(came.get("version") or 0)
    if wanted and came.get("intact") and came.get("content") == fingerprint(
            title.strip(), description.strip(), validate_questions(questions)) and not any(
            (one.family, one.version) == (family, wanted) for one in list_surveys(root)):
        return wanted
    return max(next_version(root, family), wanted + 1)


def standing(root: str | Path, reading: Reading) -> tuple[str, dict]:
    """What this computer has of the same questionnaire: ``new``, ``same``
    (this content is published here), ``other`` (this version number has other
    content here) or ``family`` (other versions only)."""
    own = [s for s in list_surveys(root) if reading.identity and s.family == reading.identity]
    if not own:
        return "new", {}
    values = {"versions": ", ".join(str(s.version) for s in sorted(own, key=lambda s: s.version)),
              "next": next_version(root, reading.identity) if reading.problems() else
              number(root, reading.title, reading.description, reading.questions, draft_about(reading))}
    if not reading.problems():
        mine = fingerprint(reading.title, reading.description, reading.questions)
        same = next((s for s in own
                     if fingerprint(s.title, s.description, list(s.questions)) == mine), None)
        if same is not None:
            return "same", {**values, "version": same.version}
    if reading.version and any(s.version == reading.version for s in own):
        return "other", {**values, "version": reading.version}
    return "family", values


def draft_about(reading: Reading) -> dict:
    """What the draft knows of the file. Nothing the sender confirmed counts
    as confirmed here: the researcher who will use it checks the wording and
    the codes, the scoring, and the right to use it."""
    source = dict(reading.source)
    if "document_sha256" in source:
        source["sha256"] = source.pop("document_sha256")
    sender = source.pop("confirmed", [])
    source.pop("confirmed_at", None)
    return {
        **({"family": reading.identity} if reading.identity else {}),
        **({"language": reading.language} if reading.language else {}),
        **({"source": source} if source else {}),
        "imported": {
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "file_sha256": reading.sha256, "version": reading.version,
            **({"content": fingerprint(reading.title, reading.description, validate_questions(reading.questions))}
               if reading.version and not reading.problems() else {}),
            "made_with": reading.made_with, "intact": reading.intact, "language": reading.language,
            "rights": reading.rights, "confirmed_by_sender": [str(x) for x in sender]},
        "to_confirm": ["version", *(["scoring"] if scored(reading.questions) else []), "rights"],
    }
