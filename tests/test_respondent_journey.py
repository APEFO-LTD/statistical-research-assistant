"""A thousand invented people answer on the page's side of the way, and the
result is the one of the same answers given in the program (docs D56B): the
same table, codebook, sets, exported file, scale scores and analyses, down to
the last character.

The files are written by ``respondent/seal.mjs``, the code of the page itself.
Other people, and more of them:

    SRA_PEOPLE=5000 SRA_SEED=7 python -m unittest tests.test_respondent_journey
"""

from __future__ import annotations

import json
import os
import random
import shutil
import sys
import tempfile
import unittest
import warnings
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / "tests"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
os.environ.setdefault("MPLBACKEND", "Agg")

import pandas as pd  # noqa: E402

import respondent_cases as cases  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_responses as sr  # noqa: E402
import survey_storage as ss  # noqa: E402
from test_survey_keys import page  # noqa: E402

PEOPLE = int(os.environ.get("SRA_PEOPLE", 1_000))
SEED = int(os.environ.get("SRA_SEED", 1_000))


def alike(r: random.Random, given: dict) -> dict:
    """One thing stands behind the answers to the items, the mood and how sure
    somebody is, so that the methods have something to find."""
    behind = r.gauss(3, 1)
    for name, sign, most in (("calm_1", 1, 5), ("calm_2", 1, 5), ("calm_3", -1, 5), ("mood", 1, 5), ("sure", 1, 7)):
        if type(given.get(name)) is int:             # "I do not know" stays
            value = min(most, max(1, round(behind * most / 5 + r.gauss(0, .8))))
            given[name] = value if sign > 0 else most + 1 - value
    if type(given.get("hours")) in (int, float):
        given["hours"] = r.randint(1, 80) / 2
        given.pop("tired", None)                     # asked for more than 20 hours only
    return given


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class ThousandPeopleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        warnings.simplefilter("ignore")
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root, r = Path(folder.name), random.Random(SEED)
        questions = cases.every_kind()
        cls.typed = ss.create_survey(cls.root, "An invented survey", "Invented answers only.", questions)
        cls.filed = ss.create_survey(cls.root, "An invented survey", "Invented answers only.", questions)
        cls.collection, key = sc.create(cls.root, cls.filed)
        people = {cases.identifier(r): alike(r, cases.person(r, questions)) for _ in range(PEOPLE)}
        study = {"collection": cls.collection.id, "questionnaire": cls.collection.questionnaire,
                 "key": cls.collection.public_key, "page": 2, "form": "f" * 64, "information": "e" * 64, "choices": {}}
        files = page(files=[{"study": study, "answers": given, "identifier": name}
                            for name, given in people.items()])["files"]
        r.shuffle(files)
        cls.report = sr.examine(cls.root, cls.filed, [(f"{n}.txt", file.encode()) for n, file in enumerate(files)],
                                key_of=lambda _: key)
        cls.numbers = sr.take(cls.root, cls.filed, cls.report)
        cls.sizes = {len(file) for file in files}
        for name in sorted(people):                 # the order in which an import stores them
            ss.submit_response(cls.root, cls.typed.survey_id, cases.typed(questions, people[name]))
        cls.people = people
        cls.here = ss.response_table(cls.root, cls.typed.survey_id)
        cls.back = ss.response_table(cls.root, cls.filed.survey_id)

    def test_everybody_arrived_once(self):
        self.assertEqual(self.numbers, {"received": PEOPLE, "taken": PEOPLE, "known": 0, "twice": 0, "refused": {}})
        self.assertEqual(list(ss.numbers(self.root, self.filed.survey_id)), sorted(self.people))
        self.assertEqual(list(self.back.frame["response_number"]), list(range(1, PEOPLE + 1)))
        days = {origin["day"] for origin in sc.origins(self.root, self.filed.survey_id).values()}
        self.assertEqual(days, {date.today().isoformat()})

    def test_the_length_of_a_file_says_less(self):
        """Filled up to steps of 2 KB: short answers have one length."""
        self.assertEqual(len(self.sizes), 1)

    def test_a_length_still_shows_a_long_text(self):
        """The steps make a length coarser. They do not take it away, and no
        text may say so (docs D56B.1)."""
        study = {"collection": self.collection.id, "questionnaire": self.collection.questionnaire,
                 "key": self.collection.public_key, "page": 2, "form": "f" * 64, "information": "e" * 64, "choices": {}}
        key = next(q["key"] for q in cases.every_kind() if q["kind"] == "long_text")
        short, long_ = page(files=[{"study": study, "answers": {"consent": True, key: "ā" * letters},
                                    "identifier": "1" * 32} for letters in (1, 2000)])["files"]
        self.assertEqual({len(short)}, self.sizes)
        self.assertGreater(len(long_), len(short) + 5000)

    def test_the_same_table(self):
        pd.testing.assert_frame_equal(self.here.frame, self.back.frame)
        self.assertEqual(self.here.metadata, self.back.metadata)
        self.assertEqual([s.to_dict() for s in self.here.response_sets], [s.to_dict() for s in self.back.response_sets])
        self.assertGreater(self.back.frame["calm_1__missing_reason"].notna().sum(), 0)
        self.assertGreater(self.back.frame["hours"].isna().sum(), 0)

    def test_what_somebody_gave_is_what_stands_in_the_table(self):
        """Held against the answers themselves, not against another table:
        every value, every empty cell and the reason for it."""
        by_number = {row["response_number"]: row for row in self.back.frame.to_dict("records")}
        rows = {name: by_number[number] for name, number in ss.numbers(self.root, self.filed.survey_id).items()}
        sources, seen = self.back.response_sets[0], {"values": 0, "empty": 0, "reasons": 0}
        for name, given in self.people.items():
            row = rows[name]
            for q in cases.every_kind():
                key, value = q["key"], given.get(q["key"])
                reason = row.get(f"{key}__missing_reason")
                if isinstance(value, str) and value in q.get("missing_options", {}):
                    self.assertTrue(pd.isna(row[key]), key)
                    self.assertEqual(reason, value, key)
                    seen["reasons"] += 1
                    continue
                self.assertTrue(reason is None or pd.isna(reason), key)
                if value is None:
                    self.assertTrue(pd.isna(row[key]), key)
                    seen["empty"] += 1
                    continue
                if q["kind"] == "multiple_choice":
                    marked = [option for option, column in zip(q["options"], sources.columns, strict=True)
                              if row[column] == 1]
                    self.assertEqual(marked, value, key)
                elif q["kind"] in cases.RATING | {"number", "consent"}:
                    self.assertEqual(float(row[key]), float(value), key)
                else:
                    self.assertEqual(row[key], value, key)
                seen["values"] += 1
        self.assertEqual(sum(seen.values()), PEOPLE * 13)
        self.assertGreater(min(seen.values()), PEOPLE // 5)

    def test_the_same_codebook_and_exported_file(self):
        books = [ss.survey_codebook(self.root, s.survey_id) for s in (self.typed, self.filed)]
        for book in books:
            book.pop("survey_id")
        self.assertEqual(*books)
        lines = []
        for survey in (self.typed, self.filed):
            written = ss.save_survey_csv(self.root, survey.survey_id, self.root / f"{survey.survey_id}.csv")
            lines.append([line.split(",", 1)[-1] for line in written.read_text(encoding="utf-8-sig").splitlines()])
        self.assertEqual(*lines)

    def scored(self, table):
        from scale_register import ScaleDefinition, score_all

        return score_all(table.frame, [ScaleDefinition(
            "calm", items=("calm_1", "calm_2", "calm_3"), reverse=("calm_3",), low=1, high=5, method="mean",
            min_answered=2)])

    def test_the_same_scale_scores(self):
        here, back = self.scored(self.here), self.scored(self.back)
        pd.testing.assert_series_equal(here.frame["calm"], back.frame["calm"])
        self.assertEqual(here.messages, back.messages)
        self.assertTrue(((back.frame["calm_3"] + back.frame["calm_3_reverse"]).dropna() == 6).all())

    def test_the_same_results_of_every_method(self):
        from workspace_methods import ANSWERS_SET, METHODS, default_options
        from workspace_state import ResearchSession

        calm, several = ["calm_1", "calm_2", "calm_3_reverse"], ["calm", "sure", "mood"]
        path = {"x": "calm", "mediators": ["mood"], "y": "sure"}
        ways = {
            "descriptive": ({"variable": "hours"}, {}), "explore": ({"variable": "sure", "group": "works"}, {}),
            "descriptives_many": ({"variables": [*several, "hours"]}, {}),
            "alpha": ({"items": calm}, {}), "omega": ({"items": calm}, {}), "item_diagnostics": ({"items": calm}, {}),
            "factor": ({"items": calm}, {}), "matrix": ({"items": several}, {}),
            "correlation": ({"x": "calm", "y": "sure"}, {}), "correlation_table": ({"items": several}, {}),
            "batch_correlation": ({"x": "calm", "ys": ["sure", "mood"]}, {}),
            "partial_correlation": ({"x": "calm", "ys": ["sure"], "controls": ["mood"]}, {"method": "pearson"}),
            "one_sample": ({"variable": "sure"}, {"method": "t", "reference": "4"}),
            "one_proportion": ({"variable": "works"}, {"category": "Yes", "reference": "50"}),
            "goodness_of_fit": ({"variable": "programme"}, {"expected": json.dumps({"kind": "equal", "codes": [
                "Business", "Engineering", "Mākslas", "Something else"]})}),
            "chi": ({"a": "programme", "b": "works"}, {}),
            "two_proportions": ({"outcome": "sources_1", "group": "works"}, {"category": "1"}),
            "groups": ({"outcome": "calm", "group": "works"}, {}),
            "batch_groups": ({"group": "works", "outcomes": ["calm", "sure"]}, {}),
            "omnibus": ({"outcome": "calm", "group": "programme"}, {}),
            "paired": ({"before": "calm_1", "after": "calm_2"}, {}),
            "repeated": ({"measures": ["calm_1", "calm_2", "calm_3"]}, {}),
            "mcnemar": ({"before": "sources_1", "after": "sources_2"}, {"category": "1"}),
            "regression": ({"outcome": "sure", "predictors": ["calm", "mood"]}, {}),
            "linear_model": ({"outcome": "sure", "predictors": ["calm"], "factors": ["programme"]}, {}),
            "ancova": ({"outcome": "sure", "group": "works", "covariates": ["calm"]}, {}),
            "factorial": ({"outcome": "sure", "a": "programme", "b": "works"}, {"squares": "III"}),
            "logistic": ({"outcome": "sources_1", "predictors": ["calm", "sure"]}, {}),
            "logistic_model": ({"outcome": "works", "predictors": ["calm"], "factors": ["programme"]},
                               {"event": "Yes", "references": json.dumps({"programme": "Business"})}),
            "mediation": (path, {"resamples": "1000"}), "moderation": ({"x": "calm", "w": "mood", "y": "sure"}, {}),
            "conditional_process": ({**path, "w": "sources_1"}, {"method": "7", "resamples": "1000"}),
            "multiple_response": ({"items": list(self.here.response_sets[0].columns), "group": "works"},
                                  {"compare": "asymptotic"})}
        self.assertEqual(set(ways), set(METHODS), "a method that no answers were held against")

        def results(survey, table):
            session = ResearchSession()
            session.set_dataset(self.scored(table).frame.drop(columns="response_number"), "responses", origin="survey",
                                survey_id=survey.survey_id)
            session.set_metadata(table.metadata)
            for info in list(session.variables.values()):
                session.confirm_level(info.name, "scale" if info.name in (*several, "hours") else
                                      "ordinal" if info.name.startswith("calm_") else "nominal")
            for method, (roles, more) in ways.items():
                spec = METHODS[method]
                if method == "multiple_response":
                    more = {**more, ANSWERS_SET: table.response_sets[0].to_json()}
                self.assertLessEqual(set(roles), {role.key for role in spec.roles}, method)
                run = spec.runner(session.df, roles, {**default_options(spec), **more},
                                  {c.key: True for c in spec.confirmations}, session)
                yield method, run.report, run.tables, run.summary

        here, back = list(results(self.typed, self.here)), list(results(self.filed, self.back))
        for one, other in zip(here, back, strict=True):
            self.assertEqual(one, other, one[0])
            self.assertTrue(one[1].strip(), one[0])


if __name__ == "__main__":
    unittest.main()
