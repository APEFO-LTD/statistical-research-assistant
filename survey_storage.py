"""Local-first survey schemas, conditional answers, and SQLite responses.

Survey definitions are immutable after creation. Editing happens in the draft
editor, before saving; existing surveys/responses remain backwards compatible.
No networking or automatic upload is performed by this module.
"""

from contextlib import closing
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import uuid
from typing import Any

import pandas as pd

import same_look
# The rules have a module of their own (docs D56B): what a questionnaire may
# hold, which question is asked, what a valid answer is.
from survey_rules import (  # noqa: F401 - read from here by the rest of the program
    ALLOWED_TYPES, CONDITION_OPS, NAME_PATTERN, choose_answer, clean_answer, clean_answers,
    context_value, likert_choices, question_is_visible, questions_asked, validate_page_answers,
    validate_questions,
)

_clean_answer = clean_answer


@dataclass(frozen=True)
class SurveyDefinition:
    survey_id: str
    title: str
    description: str
    questions: tuple[dict[str, Any], ...]
    # Its version and where it comes from (docs D45); empty for a questionnaire
    # that was published before versions were kept.
    about: dict[str, Any] = field(default_factory=dict)

    @property
    def version(self) -> int:
        return int(self.about.get("version") or 1)

    @property
    def family(self) -> str:
        """The first version of the same questionnaire."""
        return str(self.about.get("family") or self.survey_id)


def section_blocks(questions: list[dict[str, Any]], page: int) -> list[list[dict[str, Any]]]:
    """Return ordered contiguous topic blocks on the selected page."""
    blocks: list[list[dict[str, Any]]] = []
    for question in questions:
        if question.get("page", 1) != page:
            continue
        if not blocks or (blocks[-1][0].get("section") or "General") != (
            question.get("section") or "General"
        ):
            blocks.append([])
        blocks[-1].append(question)
    return blocks


def reorder_sections(
    questions: list[dict[str, Any]], page: int, old: int, new: int
) -> list[dict[str, Any]]:
    """Move a complete topic block within a page without breaking conditions."""
    blocks = section_blocks(questions, page)
    if not (0 <= old < len(blocks) and 0 <= new < len(blocks)):
        raise ValueError("Section reorder position is invalid.")
    proposed = [[dict(q) for q in block] for block in blocks]
    proposed.insert(new, proposed.pop(old))
    new_page = [q for block in proposed for q in block]
    candidate = []
    inserted = False
    for q in questions:
        if q.get("page", 1) == page:
            if not inserted:
                candidate.extend(new_page)
                inserted = True
        else:
            candidate.append(dict(q))
    return validate_questions(candidate)


def reorder_questions(questions: list[dict[str, Any]], old: int, new: int) -> list[dict[str, Any]]:
    """Move a draft question safely, rejecting broken skip-logic or page order."""
    if not (0 <= old < len(questions) and 0 <= new < len(questions)):
        raise ValueError("Reorder position is outside the questionnaire.")
    candidate = [dict(q) for q in questions]
    candidate.insert(new, candidate.pop(old))
    return validate_questions(candidate)


def _database(root: Path, survey_id: str) -> Path:
    if not re.fullmatch(r"[0-9a-f]{32}", survey_id):
        raise ValueError("Invalid survey identifier.")
    return root / f"survey_{survey_id}.sqlite3"


def fingerprint(title: str, description: str, questions: list[dict[str, Any]]) -> str:
    """The same for the same content, whoever published it and when."""
    content = {"title": str(title).strip(), "description": str(description).strip(),
               "questions": validate_questions(list(questions))}
    text = json.dumps(content, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def next_version(root: str | Path, family: str) -> int:
    """The number of the version that would be published after the others."""
    return 1 + max((s.version for s in list_surveys(root) if s.family == family), default=0)


def validate_new(questions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The questions of a questionnaire that is to be published. Nobody can
    choose between two answers that look the same (``same_look``, D56B.2). A
    questionnaire that was published before this was asked is read as it is."""
    items = validate_questions(questions)
    for pair in same_look.in_questions(items):
        raise ValueError(f"Question {items[pair.index]['key']}: the answers {pair.first} and "
                         f"{pair.second} look the same to a reader: {pair.texts[0]!r}, {pair.texts[1]!r}.")
    return items


def create_survey(
    root: str | Path, title: str, description: str,
    questions: list[dict[str, Any]], *, about: dict[str, Any] | None = None,
) -> SurveyDefinition:
    """Publish a questionnaire on this computer. It never changes after this.
    ``about``: its ``family`` and ``version`` when it follows a published one,
    and what is known of its source. A version that is put back beside another
    (``restored``, survey_collection.recover) was published on a day that is
    not known here."""
    title = str(title).strip()
    description = str(description).strip()
    if not 3 <= len(title) <= 120 or len(description) > 2000:
        raise ValueError("Use a title of 3–120 and a description of up to 2,000 characters.")
    items = (validate_questions if (about or {}).get("restored") else validate_new)(questions)
    directory = Path(root).expanduser().resolve()
    directory.mkdir(parents=True, exist_ok=True)
    survey_id = uuid.uuid4().hex
    about = {"family": survey_id, "version": 1, **(about or {}),
             **({} if (about or {}).get("restored") else
                {"published_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}),
             "fingerprint": fingerprint(title, description, items)}
    definition = SurveyDefinition(survey_id, title, description, tuple(items), about)
    path = _database(directory, survey_id)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "CREATE TABLE survey (id TEXT PRIMARY KEY, title TEXT NOT NULL, "
            "description TEXT NOT NULL, questions_json TEXT NOT NULL)"
        )
        db.execute(
            "CREATE TABLE responses (response_id TEXT PRIMARY KEY, "
            "submitted_at TEXT NOT NULL, answers_json TEXT NOT NULL)"
        )
        db.execute(
            "INSERT INTO survey VALUES (?, ?, ?, ?)",
            (survey_id, title, description, json.dumps(items, ensure_ascii=False)),
        )
        # A table of its own: a program from before reads the others as ever.
        db.execute("CREATE TABLE about (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        db.executemany("INSERT INTO about VALUES (?, ?)",
                       [(key, json.dumps(value, ensure_ascii=False))
                        for key, value in about.items()])
    return definition


def get_survey(root: str | Path, survey_id: str) -> SurveyDefinition:
    path = _database(Path(root).expanduser().resolve(), survey_id)
    if not path.is_file():
        raise FileNotFoundError("Survey not found on this device.")
    with closing(sqlite3.connect(path)) as db:
        row = db.execute(
            "SELECT id, title, description, questions_json FROM survey"
        ).fetchone()
        try:
            about = {key: json.loads(value)
                     for key, value in db.execute("SELECT key, value FROM about")}
        except (sqlite3.OperationalError, ValueError):
            about = {}                      # published before versions were kept
    if not row or row[0] != survey_id:
        raise ValueError("Survey definition is missing or inconsistent.")
    return SurveyDefinition(
        row[0], row[1], row[2],
        tuple(validate_questions(json.loads(row[3]))), about,
    )


def list_surveys(root: str | Path) -> list[SurveyDefinition]:
    directory = Path(root).expanduser().resolve()
    if not directory.is_dir():
        return []
    results = []
    for path in sorted(directory.glob("survey_*.sqlite3")):
        survey_id = path.stem.removeprefix("survey_")
        try:
            results.append(get_survey(directory, survey_id))
        except (ValueError, sqlite3.DatabaseError, FileNotFoundError):
            continue
    return results


def submit_response(
    root: str | Path, survey_id: str, answers: dict[str, Any]
) -> str:
    """A response that was given on this computer. One that comes as a file
    is taken by ``survey_responses`` (docs D56B)."""
    cleaned = clean_answers(get_survey(root, survey_id).questions, answers)
    response_id = uuid.uuid4().hex
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    db_path = _database(Path(root).expanduser().resolve(), survey_id)
    with closing(sqlite3.connect(db_path, timeout=10)) as db, db:
        db.execute(
            "INSERT INTO responses VALUES (?, ?, ?)",
            (response_id, stamp, json.dumps(cleaned, ensure_ascii=False)),
        )
    return response_id


def response_count(root: str | Path, survey_id: str) -> int:
    db_path = _database(Path(root).expanduser().resolve(), survey_id)
    with closing(sqlite3.connect(db_path)) as db:
        return int(db.execute("SELECT COUNT(*) FROM responses").fetchone()[0])


def numbers(root: str | Path, survey_id: str) -> dict[str, int]:
    """{response: its number in this questionnaire}, in the order in which
    they were stored. **The number stands in tables and exports, the
    identifier never does** (docs D56C, C2): a participant can have its first
    signs on a receipt, and whoever saw that could find the row in a file that
    was published. Which number belongs to which stays in this database. A
    number that was given is never given again."""
    db_path = _database(Path(root).expanduser().resolve(), survey_id)
    with closing(sqlite3.connect(db_path, timeout=10)) as db, db:
        return _numbered(db)


def _numbered(db: sqlite3.Connection) -> dict[str, int]:
    db.execute("CREATE TABLE IF NOT EXISTS numbers (number INTEGER PRIMARY KEY AUTOINCREMENT, response_id TEXT UNIQUE)")
    db.execute("INSERT INTO numbers (response_id) SELECT response_id FROM responses "
               "WHERE response_id NOT IN (SELECT response_id FROM numbers WHERE response_id IS NOT NULL) ORDER BY rowid")
    return dict(db.execute("SELECT response_id, number FROM numbers WHERE response_id IS NOT NULL ORDER BY number"))


def number_column(definition: SurveyDefinition) -> str:
    """The name of the column with the numbers: one that no question has."""
    from response_sets import identifier

    return identifier("response_number", [q["key"] for q in definition.questions])


def responses_dataframe(root: str | Path, survey_id: str) -> pd.DataFrame:
    definition = get_survey(root, survey_id)
    db_path = _database(Path(root).expanduser().resolve(), survey_id)
    with closing(sqlite3.connect(db_path, timeout=10)) as db, db:
        known, data = _numbered(db), db.execute(
            "SELECT response_id, answers_json FROM responses"
        ).fetchall()
    first, rows = number_column(definition), []
    for number, encoded in sorted((known[name], encoded) for name, encoded in data):
        answers = json.loads(encoded)
        row = {
            first: number,
            **{q["key"]: answers.get(q["key"]) for q in definition.questions},
        }
        for q in definition.questions:
            if q.get("missing_options"):
                value = row[q["key"]]
                row[q["key"] + "__missing_reason"] = (
                    value if value in q["missing_options"] else None
                )
                if value in q["missing_options"]:
                    row[q["key"]] = None
        for question in definition.questions:
            if question["kind"] == "multiple_choice":
                value = row[question["key"]]
                row[question["key"]] = (
                    json.dumps(value, ensure_ascii=False)
                    if value is not None else None
                )
        rows.append(row)
    frame = pd.DataFrame(
        rows, columns=[
            first, *[q["key"] for q in definition.questions],
            *[q["key"] + "__missing_reason" for q in definition.questions
              if q.get("missing_options")],
        ]
    )
    for q in definition.questions:
        if q["kind"] in {"likert5", "likert7", "rating_scale", "number", "consent"}:
            frame[q["key"]] = pd.to_numeric(frame[q["key"]], errors="coerce")
    return frame


@dataclass(frozen=True)
class ResponseTable:
    """The responses as a table to analyse, with what the questionnaire says
    about its columns (docs D42)."""

    frame: pd.DataFrame
    metadata: dict[str, dict]       # {column: label, value labels, measurement level}
    response_sets: tuple            # ``response_sets.ResponseSet``, confirmed
    number_column: str = "response_number"      # which response a row is (:func:`numbers`)
    beside: tuple = ()              # the columns of choices and forms (:func:`_beside`)


def response_table(root: str | Path, survey_id: str, *, selected: str = "Selected",
                   unselected: str = "Not selected") -> ResponseTable:
    """:func:`responses_dataframe` and, for each question that allows several
    answers, a column for each answer: 1 selected, 0 not selected, empty when
    the person did not answer or was not asked. Answer 3 of ``media`` is always
    ``media_3``: a questionnaire does not change after it is published. The
    column ``media`` with the list of answers stays, for what was made with it.

    The questionnaire is the definition of these questions: which columns, what
    the codes mean, which answer is "None of these", and who was asked.

    After them stand what is known of the page that a person saw (docs D57,
    D56C): a column for each choice that the information offered, and, as soon
    as the questions were shown in more than one form, the number of the form."""
    from response_sets import answer_columns, identifier

    definition = get_survey(root, survey_id)
    frame, sets = responses_dataframe(root, survey_id), []
    for question in definition.questions:
        if question["kind"] != "multiple_choice":
            continue
        # An answer is found by its exact text in the version it was given to:
        # two that differ in a space are two (docs D56B.2).
        options, key = question["options"], question["key"]
        frame, made = answer_columns(
            frame, key, [_places(options, cell, key) for cell in frame[key]], options,
            label=question["prompt"])
        none, rule = question.get("none_option"), question["condition"]
        made = replace(
            made, source="questionnaire", name=identifier(made.name, [d.name for d in sets]),
            none_answer=str(options.index(none) + 1) if none else "",
            asked={"column": rule["question"], "operator": rule["operator"],
                   "value": rule["value"]} if rule else None)
        sets.append(made.confirm())
    from data_loader import codebook_metadata

    beside = _beside(root, survey_id, list(frame.columns))
    for one in beside:
        frame[one["name"]] = [one["values"].get(name) for name in numbers(root, survey_id)]
    book = _described(definition, sets, selected, unselected, beside)
    metadata = codebook_metadata(book)
    for entry in metadata.values():
        entry["source"] = "questionnaire"
    for question in definition.questions:           # words and dates have no level to suggest
        if question["kind"] in {"short_text", "long_text", "date"}:
            metadata[question["key"]]["measure"] = None
    return ResponseTable(frame, metadata, tuple(sets), str(frame.columns[0]), tuple(beside))


def _beside(root: str | Path, survey_id: str, taken: list[str]) -> list[dict]:
    """The columns that no question has: {name, label, level, value_labels,
    values: {response: value}}."""
    from response_sets import identifier
    import survey_collection
    import survey_forms

    came, found = survey_collection.origins(root, survey_id), []
    offered = {}                        # {choice: its words}, the last ones that were used
    for text in survey_forms.kept(root, survey_id, "information"):
        offered |= {one["id"]: one["content"] for one in text.content["choices"]}
    for name in dict.fromkeys(key for origin in came.values() for key in origin.get("choices") or {}):
        words = {True: "Yes", False: "No"}
        found.append({"name": identifier(f"choice_{name}", [*taken, *(one["name"] for one in found)]),
                      "label": offered.get(name, name), "level": "nominal", "value_labels": {},
                      "values": {response: words.get((origin.get("choices") or {}).get(name)) for response, origin in came.items()}})
    forms = {one.fingerprint: one for one in survey_forms.kept(root, survey_id, "form")}
    # 0: a page of D56B, which named none; -1: a page that was made on another computer.
    shown = {response: forms[origin["form"]].number if origin.get("form") in forms else -1 if origin.get("form") else 0
             for response, origin in came.items()}
    if len(set(shown.values())) > 1:
        says = {-1: "A form that is not known here", 0: "The page of D56B",
                **{one.number: f"Form {one.number}: {one.content['presentation']['way']}, {one.content['theme']['name']}" for one in forms.values()}}
        found.append({"name": identifier("form_shown", [*taken, *(one["name"] for one in found)]), "label": "Form in which the questions were shown",
                      "level": "nominal", "value_labels": {str(number): says[number] for number in sorted(set(shown.values()))}, "values": shown})
    return found


def _places(options: list[str], cell, key: str) -> set[int] | None:
    """The places of the answers in ``cell``, the list as it is stored."""
    if cell is None or not isinstance(cell, str):
        return None                         # no answer, or not asked
    given = json.loads(cell)
    unknown = [one for one in given if one not in options]
    if unknown:
        raise ValueError(f"A stored answer to {key} is not one of its options: {unknown[0]!r}")
    return {options.index(one) for one in given}


def joined_in(definition: SurveyDefinition, sets) -> list[str]:
    """The questions of this questionnaire whose answers a table counted
    together: until D56B.2 answers that differ in spaces only had one column.
    ``sets``: the definitions that the table came with."""
    counted = {d.label: len(d.answers) for d in sets if d.source == "questionnaire"}
    return [q["prompt"] for q in definition.questions if q["kind"] == "multiple_choice"
            and len({" ".join(option.split()) for option in q["options"]}) < len(q["options"])
            and counted.get(q["prompt"], len(q["options"])) < len(q["options"])]


def survey_codebook(root: str | Path, survey_id: str) -> dict[str, Any]:
    table = response_table(root, survey_id)
    return _described(get_survey(root, survey_id), table.response_sets, beside=table.beside)


def _described(definition: SurveyDefinition, sets, selected: str = "Selected",
               unselected: str = "Not selected", beside=()) -> dict[str, Any]:
    """The codebook of a questionnaire."""
    several = [q["key"] for q in definition.questions if q["kind"] == "multiple_choice"]
    columns = {key: {answer.column: answer.label for answer in made.answers}
               for key, made in zip(several, sets)}
    book = {
        "survey_id": definition.survey_id,
        "title": definition.title,
        "description": definition.description,
        number_column(definition): "Number of the response in this questionnaire; no code that a participant knows",
        "questions": [
            {**q, "measurement_level": (
                "ordinal" if q["kind"] in {"likert5", "likert7", "rating_scale"}
                else "quantitative" if q["kind"] == "number"
                else "nominal"
            ), "missing_reason_column": (
                q["key"] + "__missing_reason" if q.get("missing_options") else None
            ), **({"answer_columns": columns[q["key"]],
                   "answer_codes": {"1": selected, "0": unselected}}
                  if q["key"] in columns else {})}
            for q in definition.questions
        ],
        "scoring_note": (
            "Reverse-scored flags are METADATA ONLY. Raw responses have not "
            "been reversed, and scale totals have not been calculated."
        ),
    }
    pairs = same_look.in_questions(definition.questions)
    if pairs:                       # published before this was asked for (docs D56B.2)
        book["labels_that_look_the_same"] = [{
            "question": definition.questions[pair.index]["key"], "answers": [pair.first, pair.second],
            "labels": list(pair.texts), "reason": pair.reason,
            **({"columns": [list(columns[key])[place - 1] for place in (pair.first, pair.second)]}
               if (key := definition.questions[pair.index]["key"]) in columns else {})} for pair in pairs]
    if beside:                      # read by the program's importer as variables
        book["variables"] = [{name: one[name] for name in ("name", "label", "level", "value_labels")} for one in beside]
    if sets:                        # read by the program's importer (docs D42)
        book["response_sets"] = [{name: value for name, value in made.to_dict().items()
                                  if name != "confirmed"} for made in sets]
    return book


def save_survey_codebook(
    root: str | Path, survey_id: str, path: str | Path, *,
    data_file: str | Path | None = None,
) -> Path:
    """The codebook as JSON. ``data_file``: the CSV exported with it; the
    codebook then records that file's SHA-256 and formula protection, so the
    program's importer can give back the exact answers (csv_safety)."""
    import csv_safety

    destination = Path(path).expanduser().resolve()
    if destination.suffix.lower() != ".json" or not destination.parent.is_dir():
        raise ValueError("Choose an existing folder and a .json file.")
    book = survey_codebook(root, survey_id)
    if data_file is not None:
        book = {"format": csv_safety.CODEBOOK_FORMAT, **book,
                "data_file": csv_safety.data_file(Path(data_file).expanduser().resolve())}
    destination.write_text(
        json.dumps(book, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return destination



def save_survey_csv(root: str | Path, survey_id: str, path: str | Path) -> Path:
    destination = Path(path).expanduser().resolve()
    if destination.suffix.lower() != ".csv":
        raise ValueError("Export must be a .csv file.")
    if not destination.parent.is_dir():
        raise FileNotFoundError("The chosen folder does not exist.")
    frame = response_table(root, survey_id).frame
    if frame.empty:
        raise ValueError("There are no responses to export.")
    import csv_safety

    # A text answer that begins with = + - @ is written with a leading
    # apostrophe, so no spreadsheet runs it as a formula (csv_safety).
    frame, _ = csv_safety.protect_frame(frame)
    # A code is written as 1, not as 1.0, which a spreadsheet with a decimal
    # comma takes for a text (a column with empty cells is one of floats).
    for name in frame.select_dtypes("float"):
        if (frame[name].dropna() % 1 == 0).all():
            frame[name] = frame[name].astype("Int64")
    frame.to_csv(destination, index=False, encoding="utf-8-sig")
    return destination


def export_survey_responses(root: str | Path, survey_id: str,
                            path: str | Path) -> tuple[Path, Path]:
    """The questionnaire responses as CSV and, next to it, the codebook
    ``<name>_codebook.json`` that records the CSV's SHA-256 and formula
    protection, so the program's importer gives back the exact answers
    (csv_safety). Both interfaces (the classic Survey panel and the
    workspace's Questionnaires page) export with this one function."""
    import csv_safety

    written = save_survey_csv(root, survey_id, path)
    codebook = save_survey_codebook(root, survey_id, csv_safety.codebook_path(written),
                                    data_file=written)
    import survey_history

    survey_history.note(root, survey_id, "exported", what="responses", rows=response_count(root, survey_id),
                        sha256=hashlib.sha256(written.read_bytes()).hexdigest())
    return written, codebook
