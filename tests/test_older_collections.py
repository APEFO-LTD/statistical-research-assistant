"""A questionnaire that was given out by the program of D56B, in the program of
today (docs D57 S1): its database, its page, the copy of its key and the files
of answers that a browser saved from that page (``tests/fixtures/d56b``)."""

from __future__ import annotations

from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import respondent_cases as cases  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_forms as sf  # noqa: E402
import survey_responses as sr  # noqa: E402
import survey_storage as ss  # noqa: E402

THERE = ROOT / "tests" / "fixtures" / "d56b"
PASSWORD = "seven invented words"
GIVEN = {"consent": 1, "programme": "Something else", "other": "Datu zinātne", "works": "Yes", "hours": 25.5, "tired": "Long days",
         "sources": ["University library", "Open-access journals"], "calm_1": 4, "calm_2": "DK", "calm_3": 2, "examined": "2026-12-18", "sure": 6}


class OlderTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        shutil.copy(next(THERE.glob("survey_*.sqlite3")), self.root)
        self.survey, = ss.list_surveys(self.root)
        self.collection, = sc.of_survey(self.root, self.survey.survey_id)
        self.key = sc.read_copy(THERE / "copy.key.json").open(PASSWORD)
        self.files = [(name, (THERE / name).read_bytes()) for name in ("answers_1.txt", "answers_2.txt")]

    def examine(self, *files):
        return sr.examine(self.root, self.survey, files, key_of=lambda _: self.key)

    def test_the_collection_is_what_it_was(self):
        self.assertEqual((self.collection.format, self.collection.takes, self.collection.ready), (1, (1, 2), True))
        self.assertEqual(self.collection.definition()["format_version"], 1)
        self.assertTrue(sc.belongs(self.collection, self.survey))
        self.assertIn(self.collection.id, (THERE / "page.html").read_text(encoding="utf-8"))

    def test_the_files_from_the_page_of_then_are_taken(self):
        report = self.examine(*self.files)
        self.assertEqual([(item.state, item.reason, item.warnings, item.page, item.form) for item in report.items], [("new", "", [], 1, "")] * 2)
        self.assertEqual({k: v for k, v in report.items[0].answers.items() if v is not None}, GIVEN)
        sr.take(self.root, self.survey, report)
        table = ss.response_table(self.root, self.survey.survey_id)
        self.assertEqual((len(table.frame), table.beside), (2, ()))
        self.assertEqual(self.examine(*self.files).of("known"), self.examine(*self.files).items)

    def test_it_takes_answers_from_a_new_page_too(self):
        """The same collection gets another file for participants today."""
        told = sf.keep(self.root, self.survey.survey_id, "information", cases.INFORMATION)
        form = sf.keep(self.root, self.survey.survey_id, "form", sf.make(page=2, language="en", information=told.fingerprint))
        given = {**GIVEN, "consent": True}
        new = cases.response_text(self.collection, given, "a" * 32, form=form.fingerprint, information=told.fingerprint).encode()
        report = self.examine(*self.files, ("new", new))
        self.assertEqual([(item.reason, item.warnings) for item in report.items], [("", [])] * 3)
        sr.take(self.root, self.survey, report)
        table = ss.response_table(self.root, self.survey.survey_id)
        self.assertEqual(sorted(table.frame["form_shown"]), [0, 0, 1])
        self.assertEqual(table.metadata["form_shown"]["value_labels"]["0"], "The page of D56B")

    def test_a_new_collection_takes_nothing_that_says_less(self):
        """None of its pages is of D56B, so a file of that format was made by
        somebody who leaves out what was shown."""
        fresh, key = sc.create(self.root, self.survey)
        self.assertEqual((fresh.format, fresh.takes), (2, (2,)))
        old = cases.response_text(fresh, {**GIVEN, "consent": True}, "b" * 32, version=1).encode()
        item, = sr.examine(self.root, self.survey, [("old", old)], key_of=lambda _: key).items
        self.assertEqual((item.state, item.reason), ("refused", "older_page"))
        relabelled = old.replace(b"sayviq-response.1.", b"sayviq-response.2.")
        item, = sr.examine(self.root, self.survey, [("old", relabelled)], key_of=lambda _: key).items
        self.assertEqual((item.state, item.reason), ("refused", "sealed"), "the version is part of what a message is bound to")

    def test_the_copy_of_the_key_brings_the_collection_back(self):
        with tempfile.TemporaryDirectory() as folder:
            again = ss.create_survey(folder, self.survey.title, self.survey.description, list(self.survey.questions),
                                     about={"family": self.survey.family, "version": 1})
            found = sc.recovery(folder, again, sc.read_copy(THERE / "copy.key.json"), PASSWORD)
            self.assertEqual((found.action, found.asks), ("attach", ()))
            made = sc.recover(folder, found)
            self.assertEqual(made.definition(), self.collection.definition())


if __name__ == "__main__":
    unittest.main()
