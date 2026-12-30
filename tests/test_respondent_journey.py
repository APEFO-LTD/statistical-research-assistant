"""A thousand invented people answer on the page's side of the way, and the
result is the one of the same answers given in the program (docs D56B): the
same table, codebook, sets, exported file, scale scores and analyses, down to
the last character.

The files are written by ``respondent/seal.mjs``, the code of the page itself.
"""

from __future__ import annotations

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


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class ThousandPeopleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        warnings.simplefilter("ignore")
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root, r = Path(folder.name), random.Random(1000)
        questions = cases.every_kind()
        cls.typed = ss.create_survey(cls.root, "An invented survey", "Invented answers only.", questions)
        cls.filed = ss.create_survey(cls.root, "An invented survey", "Invented answers only.", questions)
        cls.collection, key = sc.create(cls.root, cls.filed)
        people = {cases.identifier(r): cases.person(r, questions) for _ in range(PEOPLE)}
        study = {"collection": cls.collection.id, "questionnaire": cls.collection.questionnaire,
                 "key": cls.collection.public_key, "page": 1}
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
        self.assertEqual(list(self.back.frame["response_id"]), sorted(self.people))
        days = {origin["day"] for origin in sc.origins(self.root, self.filed.survey_id).values()}
        self.assertEqual(days, {date.today().isoformat()})

    def test_the_length_of_a_file_says_less(self):
        """Filled up to steps of 2 KB: short answers have one length."""
        self.assertEqual(len(self.sizes), 1)

    def test_a_length_still_shows_a_long_text(self):
        """The steps make a length coarser. They do not take it away, and no
        text may say so (docs D56B.1)."""
        study = {"collection": self.collection.id, "questionnaire": self.collection.questionnaire,
                 "key": self.collection.public_key, "page": 1}
        key = next(q["key"] for q in cases.every_kind() if q["kind"] == "long_text")
        short, long_ = page(files=[{"study": study, "answers": {"consent": True, key: "ā" * letters},
                                    "identifier": "1" * 32} for letters in (1, 2000)])["files"]
        self.assertEqual({len(short)}, self.sizes)
        self.assertGreater(len(long_), len(short) + 5000)

    def test_the_same_table(self):
        pd.testing.assert_frame_equal(self.here.frame.drop(columns="response_id"),
                                      self.back.frame.drop(columns="response_id"))
        self.assertEqual(self.here.metadata, self.back.metadata)
        self.assertEqual([s.to_dict() for s in self.here.response_sets], [s.to_dict() for s in self.back.response_sets])
        self.assertGreater(self.back.frame["calm_1__missing_reason"].notna().sum(), 0)
        self.assertGreater(self.back.frame["hours"].isna().sum(), 0)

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

    def test_the_same_results(self):
        from workspace_methods import ANSWERS_SET, METHODS, default_options
        from workspace_state import ResearchSession

        def results(survey, table):
            session = ResearchSession()
            frame = self.scored(table).frame.drop(columns="response_id")
            session.set_dataset(frame, "responses", origin="survey", survey_id=survey.survey_id)
            session.set_metadata(table.metadata)
            for info in list(session.variables.values()):
                session.confirm_level(info.name, "scale" if info.name in ("calm", "hours", "sure") else
                                      "ordinal" if info.name.startswith(("calm_", "mood")) else "nominal")
            sources = table.response_sets[0]
            for method, roles, more in (
                    ("descriptive", {"variable": "hours"}, {}), ("alpha", {"items": ["calm_1", "calm_2", "calm_3_reverse"]}, {}),
                    ("correlation", {"x": "calm", "y": "sure"}, {}),
                    ("groups", {"outcome": "calm", "group": "works"}, {}),
                    ("chi", {"a": "programme", "b": "works"}, {}),
                    ("factorial", {"outcome": "sure", "a": "programme", "b": "works"},
                     {"squares": "III"}),
                    ("multiple_response", {"items": list(sources.columns)}, {ANSWERS_SET: sources.to_json()})):
                spec = METHODS[method]
                names = {role.key for role in spec.roles}
                self.assertLessEqual(set(roles), names, f"{method} has {sorted(names)}")
                confirms = {c.key: True for c in spec.confirmations}
                run = spec.runner(session.df, roles, {**default_options(spec), **more}, confirms, session)
                yield method, run.report, run.tables, run.summary

        here, back = list(results(self.typed, self.here)), list(results(self.filed, self.back))
        for one, other in zip(here, back, strict=True):
            self.assertEqual(one, other, one[0])
            self.assertTrue(one[1].strip(), one[0])


if __name__ == "__main__":
    unittest.main()
