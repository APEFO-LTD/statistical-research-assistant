"""Carries the invented questionnaires through the program, on every road, and
compares each cell with what the oracle of ``forms`` says.

* typed: every person's answers go through the form of the program;
* files: the page's own JavaScript decides what is asked, takes the answers
  and seals them, and the program opens and checks the files;
* the exported CSV with its codebook is read again.

The two sides are never compared with each other alone: both could be wrong
in the same way.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import time
import warnings

from validation_lab import forms, program  # noqa: F401 - program puts the folders of the program on the path

HERE = Path(__file__).resolve().parent
MOST_SCORED = 30
PEOPLE, FEW = 24, 10                    # few where a questionnaire has very many questions
DAY = "2026-12-30"


def _people(form: forms.Form) -> list[dict]:
    return forms.people(form, FEW if len(form.questions) > 100 else PEOPLE)


def _identifier(form: forms.Form, place: int) -> str:
    import hashlib

    return hashlib.sha256(f"{form.id} {place}".encode()).hexdigest()[:32]


def _cells(frame, order: list | None = None) -> dict:
    """``{column: [cell]}`` as plain values: a float, a text or None."""
    import pandas as pd

    if order is not None:
        frame = frame.set_index(frame.columns[0]).loc[order].reset_index()
    out = {}
    for name in frame.columns:
        out[name] = [None if pd.isna(v) else (v if isinstance(v, str) else float(v)) for v in frame[name]]
    out.pop(frame.columns[0])               # the number of the response: no question
    return out


def _differences(road: str, found: dict, wanted: dict, *, read_again: bool = False) -> list:
    """``read_again``: a file has no types: a number may come as a text, and an
    empty text is an empty cell."""
    wrong = []
    if list(found) != list(wanted):
        wrong.append((f"{road}: the columns", list(wanted)[:12], list(found)[:12]))
    for name in wanted:
        for person, (value, there) in enumerate(zip(wanted[name], found.get(name) or [None] * len(wanted[name]))):
            if read_again and isinstance(value, float) and isinstance(there, str):
                try:
                    there = float(there)
                except ValueError:
                    pass
            if value != there:
                wrong.append((f"{road}: {name}, person {person + 1}", value, there))
    return wrong


def _go(form: forms.Form) -> dict:
    """Everything but the files; those come from one run of node for all."""
    warnings.simplefilter("ignore")
    import response_sets as rs
    from data_loader import load_dataset_with_report
    from scale_register import ScaleDefinition, score_all
    import survey_storage as ss

    started, people, wrong, compared, limits = time.perf_counter(), _people(form), [], 0, []
    wanted = forms.expected(form, people)
    with TemporaryDirectory() as folder:
        root = Path(folder)
        survey = ss.create_survey(root, f"An invented form: {form.id}", "Invented.", list(form.questions))
        for person, given in enumerate(people):
            mine, asked = {q["key"] for q in form.questions if forms.seen(q, given)}, ss.questions_asked(list(survey.questions), given)
            if mine != asked:                       # an empty cell does not tell "not asked" from "no answer"
                wrong.append((f"what the program asked person {person + 1}", sorted(mine), sorted(asked)))
            compared += len(form.questions)
            ss.submit_response(root, survey.survey_id, given)
        table = ss.response_table(root, survey.survey_id)
        found = _cells(table.frame)
        wrong += _differences("typed", found, wanted)
        compared += sum(map(len, wanted.values()))

        written, _ = ss.export_survey_responses(root, survey.survey_id, root / "answers.csv")
        again, report = load_dataset_with_report(written)
        wrong += _differences("exported and read again", _cells(again), wanted, read_again=True)
        compared += sum(map(len, wanted.values()))

        # What the table says of its columns.
        for q in form.questions:
            about = table.metadata[q["key"]]
            if about["label"] != q["prompt"] or about["value_labels"] != dict(sorted((q.get("value_labels") or {}).items(), key=lambda x: int(x[0]))):
                wrong.append((f"labels of {q['key']}", q["prompt"], about))
            compared += 1
        # Questions with several answers: who counts as what, from the oracle's own cells.
        several = [q for q in form.questions if q["kind"] == "multiple_choice"]
        for q, made in zip(several, table.response_sets):
            tally, none = rs.tally(table.frame, made), q.get("none_option")
            asked = [forms.seen(q, given) for given in people]
            chosen = [given.get(q["key"]) for given in people]
            counts = tuple(sum(option in (c or ()) for c in chosen) for option in q["options"] if option != none)
            mine = (counts, sum(not a for a in asked), sum(a and c is None for a, c in zip(asked, chosen)), sum(c == [none] for c in chosen) if none else 0)
            if mine != (tally.counts, tally.not_asked, tally.no_answer, tally.nothing) or not made.holds or rs.problems(made, table.frame):
                wrong.append((f"count of {q['key']}", mine, (tally.counts, tally.not_asked, tally.no_answer, tally.nothing)))
            compared += len(counts) + 3
        # Scores of the scales, a turned item turned round.
        for name, (items, turned, low, high, means) in forms.expected_scores(form, people).items():
            if len(items) < 2:
                continue
            if len(items) > MOST_SCORED:            # a documented limit: it has to be said, not calculated
                try:
                    score_all(table.frame, [ScaleDefinition(f"{name}_score", tuple(items), tuple(turned), low, high, "mean", 1)])
                    wrong.append((f"mean of {name}", "a refusal", "a score"))
                except ValueError:
                    limits.append(f"{len(items)} items: a score takes at most {MOST_SCORED}")
                continue
            for method, least in (("mean", 1), ("sum", len(items))):
                scored = score_all(table.frame, [ScaleDefinition(f"{name}_score", tuple(items), tuple(turned), low, high, method, least)]).frame[f"{name}_score"]
                for person, (value, mine) in enumerate(zip(scored, means)):
                    complete = all(isinstance(people[person].get(i), int) for i in items)
                    right = mine if method == "mean" else (mine * len(items) if complete else None)
                    there = None if value != value else float(value)
                    if (right is None) != (there is None) or right is not None and abs(right - there) > 1e-9:
                        wrong.append((f"{method} of {name}, person {person + 1}", right, there))
                    compared += 1
    return {"id": form.id, "compared": compared, "wrong": wrong[:12], "seconds": round(time.perf_counter() - started, 3), "limits": "; ".join(limits)}


def _files(wanted: list) -> dict:
    """``{form: (wrong, compared, seconds)}`` for the road of the encrypted files."""
    node = shutil.which("node")
    if not node:
        return {form.id: ([("node is not installed", None, None)], 0, 0.0) for form in wanted}
    with TemporaryDirectory() as folder:
        root, told, studies = Path(folder), [], {}
        import survey_collection as sc
        import survey_storage as ss

        for number, form in enumerate(wanted):
            home = root / str(number)
            survey = ss.create_survey(home, f"An invented form: {form.id}", "Invented.", list(form.questions))
            collection, key = sc.create(home, survey)
            people = _people(form)
            names = [_identifier(form, k) for k in range(len(people))]
            studies[form.id] = home, survey, collection, key, people, names
            told.append({"questions": list(survey.questions), "day": DAY, "study": {
                "collection": collection.id, "questionnaire": collection.questionnaire, "key": collection.public_key, "page": 2,
                "form": "f" * 64, "information": "e" * 64, "choices": {}},
                "people": [{"identifier": name, "answers": given} for name, given in zip(names, people)]})
        (root / "told.json").write_text(json.dumps({"forms": told}), encoding="utf-8")
        subprocess.run([node, str(HERE / "page.mjs"), str(root / "told.json"), str(root / "back.json")], check=True)
        out = {}
        for form, back in zip(wanted, json.loads((root / "back.json").read_text(encoding="utf-8"))):
            out[form.id] = _taken(form, back, *studies[form.id])
        return out


def _taken(form, back, home, survey, collection, key, people, names):
    import survey_responses as sr
    import survey_storage as ss

    started, wrong = time.perf_counter(), [(f"the page refused {line}", None, None) for line in back["refused"]]
    for person, (given, asked) in enumerate(zip(people, back["asked"])):
        mine = [q["key"] for q in form.questions if forms.seen(q, given)]
        if mine != asked:
            wrong.append((f"what the page asked person {person + 1}", mine, asked))
    files = [(f"{k}.txt", text.encode()) for k, text in enumerate(back["files"]) if text]
    report = sr.examine(home, survey, files, key_of=lambda _: key)
    for item in report.refused:
        wrong.append((f"file {item.name}", "taken", item.reason))
    if not wrong:
        sr.take(home, survey, report)
        wanted = forms.expected(form, people)
        table = ss.response_table(home, survey.survey_id)
        known = ss.numbers(home, survey.survey_id)
        wrong += _differences("from files", _cells(table.frame, [known[name] for name in names]), wanted)
        again = sr.examine(home, survey, files, key_of=lambda _: key)
        if len(again.new) or len(again.of("known")) != len(files):
            wrong.append(("the same files again", len(files), again.numbers()))
        return wrong, sum(map(len, wanted.values())) + len(files), time.perf_counter() - started
    return wrong, 0, time.perf_counter() - started


def _wrong_one(job) -> dict:
    """A definition that has to be refused: by the check, by the storage and
    in a file, each for the same reason, and nothing is stored."""
    import questionnaire_file as qf
    import questionnaire_logic as ql
    import survey_storage as ss

    name, questions, reason, title, description = (*job, *("An invented study", "")[len(job) - 3:])
    started, wrong = time.perf_counter(), []
    named = {p.key for p in ql.problems(questions, title, description)}
    if reason not in named:
        wrong.append(("the check", reason, sorted(named)))
    with TemporaryDirectory() as folder:
        try:
            ss.create_survey(folder, title, description, questions)
            wrong.append(("the storage", "a refusal", "it was published"))
        except ValueError:
            pass
        if ss.list_surveys(folder) or list(Path(folder).glob("*.sqlite3")):
            wrong.append(("the storage", "nothing", "a questionnaire is there"))
        try:
            data = qf.contents(title, description, questions)
            read = qf.read(qf.write(Path(folder) / "one.questionnaire.json", data))
            if not read.problems() and not read.left_out:
                wrong.append(("the file", reason, "no problem"))
        except (qf.QuestionnaireFileError, KeyError):
            pass                        # it is not even read
    return {"id": f"invalid/{name}", "compared": 3, "wrong": wrong, "seconds": round(time.perf_counter() - started, 3), "said": reason}


def records(suite: str = "regression", only: str = "") -> list[dict]:
    from validation_lab.laboratory import AGREES, REFUSED, WORKERS

    wanted = [form for form in forms.forms() if form.id.startswith(only)]
    invalid = [job for job in forms.wrong_definitions() if f"invalid/{job[0]}".startswith(only)]
    if suite == "smoke":
        wanted, invalid = [f for k, f in enumerate(wanted) if k % 4 == 0 and len(f.questions) < 100], invalid[::4]
    with ProcessPoolExecutor(WORKERS) as pool:
        first, files, refused = pool.map(_go, wanted), pool.submit(_files, wanted), pool.map(_wrong_one, invalid)
        first, files, refused = list(first), files.result(), list(refused)
    common = {"method": "", "options": {}, "roles": {}, "tolerance": "every cell exactly; scores to 1e-9", "limits": "", "metrics": {}, "fewest_digits": None,
              "broken": "", "warnings": []}
    out = []
    for form, one in zip(wanted, first):
        wrong, compared, seconds = files[form.id]
        wrong = [*one["wrong"], *wrong]
        scales = sorted({q["scale_id"] for q in form.questions if q.get("scale_id")})
        out.append({**common, "id": f"form/{form.id}", "kind": "questionnaire", "design": form.family, "why": form.why, "said": "",
                    "questionnaire": {"questions": len(form.questions), "pages": max(q.get("page", 1) for q in form.questions), "kinds": sorted({q["kind"] for q in form.questions}),
                                      "conditions": sum(bool(q.get("condition")) for q in form.questions), "scales": len(scales), "language": form.language},
                    "data": {"generator": "forms.people", "told": {}, "seed": 0, "people": len(_people(form))}, "configuration": form.structure(),
                    "expected": {"outcome": "result", "says": []}, "reference": ["the oracle in tools/validation_lab/forms.py"],
                    "classification": "not as expected" if wrong else AGREES, "compared": one["compared"] + compared, "wrong": wrong[:12], "limits": one["limits"],
                    "seconds": round(one["seconds"] + seconds, 3)})
    for (name, questions, reason, *_), one in zip(invalid, refused):
        out.append({**common, "id": one["id"], "kind": "invalid questionnaire", "design": "a definition that has to be refused", "why": "", "said": reason,
                    "questionnaire": {"questions": len(questions)}, "data": {"generator": "", "told": {}, "seed": 0, "people": 0},
                    "configuration": name, "expected": {"outcome": "refusal", "says": [reason]}, "reference": ["the documented limits of a questionnaire"],
                    "classification": "not as expected" if one["wrong"] else REFUSED, "compared": 0, "wrong": one["wrong"], "seconds": one["seconds"]})
    return out
