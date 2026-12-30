"""The care of the answers in the program itself (docs D56C, C2 to C5): a
researcher takes a response back, keeps answers longer, ends a study, counts
small groups and reads what was done. Invented answers only.
"""

from __future__ import annotations

import asyncio
from datetime import date, timedelta
import json
from pathlib import Path
import random
import sys
from types import SimpleNamespace
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

import flet as ft  # noqa: E402

import analysis_runs as runs  # noqa: E402
from care_text import TEXTS  # noqa: E402
import respondent_cases as cases  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_forms as sf  # noqa: E402
import survey_history as history  # noqa: E402
import survey_information as si  # noqa: E402
import survey_responses as sr  # noqa: E402
import survey_storage as store  # noqa: E402
import survey_withdrawal as sw  # noqa: E402
from test_given_out import Page  # noqa: E402

WORDS = "I polish the bells of an invented tower"
AGREE = dict(zip("12345", ("no", "rather no", "so-so", "rather yes", "yes")))
QUESTIONS = [{"key": "town", "kind": "single_choice", "prompt": "Where do you live?", "options": ["Rīga", "Cēsis"]},
             {"key": "age", "kind": "number", "prompt": "How old are you?"}, {"key": "calm", "kind": "rating_scale", "prompt": "I am calm.", "value_labels": AGREE},
             {"key": "work", "kind": "short_text", "prompt": "What do you do?"}]


class Care(Page):
    """A study with 12 answers that came as files; the first person leaves."""

    until = "9998-12-31"

    def setUp(self):
        super().setUp()
        root = self.app.survey_root
        self.survey = store.create_survey(root, "Invented calm", "", QUESTIONS)
        self.collection, self.key = sc.create(root, self.survey)
        sc.note(root, self.collection, copy_saved_on="2026-12-01", copy_checked_on="2026-12-01")
        self.view.opened_keys[self.collection.id] = self.key
        self.information = sf.keep(root, self.survey.survey_id, "information", si.checked({**cases.INFORMATION, "kept_until": self.until, "withdraw_until": "2020-01-01", "choices": []}))
        self.names = [cases.identifier(self.r) for _ in range(12)]
        self.files = [cases.response_text(self.collection, {"town": "Rīga" if n % 2 else "Cēsis", "age": 91 if n == 0 else 20 + n % 3, "calm": 1 + n % 5, "work": WORDS if n == 0 else "Work"},
                                          name, day=date.today().isoformat(), information=self.information.fingerprint, choices={}).encode() for n, name in enumerate(self.names)]
        report = sr.examine(root, self.survey, [(f"{n}.txt", one) for n, one in enumerate(self.files)], key_of=lambda _: self.key)
        self.assertEqual(sr.take(root, self.survey, report)["taken"], 12)
        self.number = store.numbers(root, self.survey.survey_id)[self.names[0]]

    def visit(self) -> None:
        self.app.navigate("questionnaires")
        self.view.visit(self.survey)

    def with_project(self) -> None:
        """A project that analyses the answers, with a result in its report."""
        self.app.projects.create("Invented thesis")
        self.app.pages["questionnaires"]._analyze(self.survey)
        session = self.app.session
        session.confirm_level("town", "nominal")
        session.confirm_level("age", "scale")
        run = runs.run_groups(session.df, "town", "age", "welch", "scale", True, True)
        entry = session.add_result(run, method="groups", roles={"group": "town", "outcome": "age"}, options={"method": "welch"}, confirms={"independent": True})
        session.toggle_report(entry.id)

    def code(self, text: str = "") -> None:
        self.click("qcare-back")
        self.type("qcare-code", text or sw.shown(self.names[0]))
        self.click("qcare-code-look")

    def take_back(self) -> None:
        self.code()
        self.click("qcare-do")

    def search(self, *texts: str) -> list[str]:
        return [path.name for path in self.app.survey_root.parent.rglob("*") if path.is_file() and any(
            form in path.read_bytes() for text in texts for form in (text.encode(), json.dumps(text)[1:-1].encode()))]


class TakenBackTests(Care):
    def test_from_the_code_to_a_marked_result(self):
        self.with_project()
        self.visit()
        self.code("My code is " + sw.shown(self.names[0]) + ", thank you")
        self.assertIn(f"Response no. {self.number}, given on {date.today()}", self.words("qcare-found"))
        self.assertIn("until 2020-01-01. That day is over", self.words("qcare-until"))
        self.assertIn("project “Invented thesis”: the rows in “Responses: Invented calm”", self.words("qcare-goes"))
        self.assertIn("results that were calculated with it: 1", self.words("qcare-stays"))
        self.assertIn("the file that came to you", self.words("qcare-yours"))
        shown = " ".join(str(c.value) for c in self.w.controls() if isinstance(c, ft.Text) and c.value)
        self.assertNotIn(WORDS, shown, "the answers are not shown")
        self.assertEqual(store.response_count(self.app.survey_root, self.survey.survey_id), 12)
        self.click("qcare-do")
        self.assertIn(f"Response no. {self.number} is deleted. Rows taken out of projects: 1. Results marked: 1.", self.words("qcol-said-care"))
        self.assertTrue(self.app.projects.active, "the project is open again")
        self.assertEqual(len(self.app.session.df), 11)
        self.assertEqual(self.search(WORDS, self.names[0]), [])
        entry, = self.app.session.results
        self.assertEqual(entry.stale_reasons, ("withdrawn 1 of 12 responses",))
        self.app.navigate("results")
        self.assertIn("1 of its 12 responses were taken back later", self.words("result-stale"))

    def test_a_marked_result_enters_no_new_report_in_silence(self):
        self.with_project()
        self.visit()
        self.take_back()
        self.app.navigate("reports")
        self.assertTrue(self.there("reports-stale"))
        self.assertTrue(self.w.find("reports-export-docx").disabled)
        self.assertEqual(len(self.app.session.report_order), 1, "it is still in the report, and waits for a yes")

    def test_calculated_anew_beside_the_old_one(self):
        self.with_project()
        self.visit()
        self.take_back()
        self.app.navigate("results")
        self.click("result-recalculate")               # the form of this analysis, with what was chosen for it
        self.assertEqual(self.app.route, "analyze")
        for box in self.w.find_all("form-confirm-"):
            self.w.check(box.data)
        self.click("form-run")
        old, new = sorted(self.app.session.results, key=lambda entry: entry.id)
        self.assertEqual((old.stale_reasons, new.stale_reasons), (("withdrawn 1 of 12 responses",), ()))
        self.assertNotEqual(old.run.report, new.run.report)

    def test_without_a_project_the_table_on_screen_follows(self):
        self.app.pages["questionnaires"]._analyze(self.survey)
        session = self.app.session
        session.add_result(runs.run_descriptive(session.df, "age", "scale"), method="descriptive", roles={"variable": "age"})
        self.visit()
        self.take_back()
        self.assertEqual(len(session.df), 11)
        self.assertEqual((session.results[0].stale_reasons, session.results[0].run.png), (("withdrawn 1 of 12 responses",), None))

    def test_a_wrong_code_says_what_is_wrong_and_the_dialog_stays(self):
        self.visit()
        for text, said in (("hello", "There is no code in this text"), ("3F2A-90BC", "This code has 8 signs"), (sw.shown("0" * 16), "no response with the code 0000-0000-0000-0000")):
            self.code(text)
            self.assertIn(said, self.words("qcare-code-problem"))
            self.click("qcare-code-cancel")
        self.take_back()
        self.code()
        self.assertIn("already deleted", self.words("qcare-code-problem"))

    def test_the_file_is_refused_with_its_reason(self):
        self.visit()
        self.take_back()
        asyncio.run(self.view.files_picked([SimpleNamespace(name="again.txt", path=None, bytes=self.files[0])]))
        self.assertIn(f"this response was taken back on {date.today()}", self.words("qcol-refused"))

    def test_another_window_has_the_project_open(self):
        """Nothing is changed, and it is said."""
        import project_store as ps

        self.with_project()
        project = self.app.projects.project.id
        self.app.projects.close()
        lock = self.app.project_root / project / ps.LOCK_NAME
        import os
        import socket

        lock.write_text(json.dumps({"pid": os.getppid(), "host": socket.gethostname(), "since": "today"}), encoding="utf-8")
        self.visit()
        self.take_back()
        self.assertIn("“Invented thesis” is open in another window", self.words("qcol-said-care"))
        self.assertEqual(store.response_count(self.app.survey_root, self.survey.survey_id), 12)


class ExportTests(Care):
    """No file that leaves the program holds the code of a participant."""

    def test_no_export_of_any_kind(self):
        self.with_project()
        card = self.app.pages["data"].export
        for name in ("csv", "xlsx", "sav", "bundle"):
            card._choose(name)
            asyncio.run(card._export())
        self.visit()
        self.click("qcol-export")
        self.app.navigate("reports")
        self.click("reports-export-docx")
        self.assertGreaterEqual(len(self.w.saved), 6)
        folders = {path.parent for path in self.w.saved}
        looked = 0
        for folder in folders:
            for path in folder.rglob("*"):
                if not path.is_file() or path.suffix == ".sqlite3":
                    continue
                parts = [path.read_bytes()]
                if zipfile.is_zipfile(path):
                    with zipfile.ZipFile(path) as archive:
                        parts += [archive.read(name) for name in archive.namelist()]
                        inner = [one for one in parts[1:] if one.startswith(b"PK\x03\x04")]
                    for one in inner:
                        import io

                        with zipfile.ZipFile(io.BytesIO(one)) as archive:
                            parts += [archive.read(name) for name in archive.namelist()]
                for name in self.names:
                    for form in (name, name[:16], sw.shown(name)):
                        self.assertFalse(any(form.encode() in part or form.encode("utf-16-le") in part for part in parts), path)
                looked += len(parts)
        self.assertGreater(looked, 40)
        kinds = {entry.detail["what"] for entry in history.listed(self.app.survey_root, self.survey.survey_id) if entry.kind == "exported"}
        self.assertEqual(kinds, {"csv", "xlsx", "sav", "bundle", "responses"})
        # The next person who leaves is told of these files.
        self.visit()
        self.code()
        yours = self.words("qcare-yours")
        for what in ("Excel file", "CSV file", "SPSS file", "The table of responses", "a report with such results", f"the row with number {self.number}"):
            self.assertIn(what, yours)

    def test_a_table_of_the_trial_build_gets_numbers_when_its_project_opens(self):
        import project_store as ps

        frame = store.response_table(self.app.survey_root, self.survey.survey_id).frame
        by_number = {number: name for name, number in store.numbers(self.app.survey_root, self.survey.survey_id).items()}
        old = frame.assign(response_number=[by_number[number] for number in frame["response_number"]]).rename(columns={"response_number": "response_id"})
        with (shop := ps.ProjectStore(self.app.project_root)).open(shop.create("From before").id) as project:
            dataset = project.add_frame(old, "Responses", origin="survey", survey_id=self.survey.survey_id)
            project.save_levels(dataset.id, {"age": ("scale", "data")})
            run = project.record_run(runs.run_descriptive(old, "age", "scale"), method="descriptive", dataset_id=dataset.id, roles={"variable": "age"}, options={}, confirms={},
                                     levels={"age": "scale"})
            name = project.id
        self.app.projects.open(name)
        self.assertEqual(list(self.app.session.df["response_number"]), list(frame["response_number"]))
        entry, = self.app.session.results
        self.assertEqual((entry.stale_reasons, entry.run.report), ((), run.report), "the result is what it was")
        from project_session import recalculate

        self.assertEqual(recalculate(self.app.projects.recalculation(entry)).report, run.report, "and can be checked again")
        self.assertEqual([path.name for path in (self.app.project_root / name).rglob("*") if path.is_file() and self.names[3].encode() in path.read_bytes()], [])

    def test_a_table_whose_questionnaire_is_not_here(self):
        from project_rows import without_codes
        import pandas as pd

        frame = pd.DataFrame({"response_id": self.names, "age": range(12)})
        self.assertEqual(list(without_codes(frame).columns), ["row_number", "age"])
        self.assertEqual(list(without_codes(frame)["row_number"]), list(range(1, 13)))
        other = pd.DataFrame({"response_id": ["R_1", "R_2"]})
        self.assertIs(without_codes(other), other, "a column of another program stays")


class TimeTests(Care):
    until = (date.today() + timedelta(days=9)).isoformat()

    def test_it_reminds_on_the_first_page_and_deletes_nothing(self):
        self.app.navigate("home")
        self.assertIn(f"“Invented calm”: the answers are kept until {self.until}, 9 days are left.", self.words("home-due-0"))
        self.click("home-due-0-open")
        self.assertIn("9 days are left. After that they have to be deleted.", self.words("qcare-time"))
        self.assertEqual(store.response_count(self.app.survey_root, self.survey.survey_id), 12)

    def test_longer_with_a_reason(self):
        self.visit()
        self.click("qcare-longer")
        self.type("qcare-longer-until", self.until)
        self.click("qcare-longer-save")
        self.assertIn("later than the one that counts now", self.words("qcare-longer-problem"))
        self.type("qcare-longer-until", "9998-01-01")
        self.click("qcare-longer-save")
        self.assertIn("Write the reason", self.words("qcare-longer-problem"))
        self.type("qcare-longer-reason", "The journal asks for five more years.")
        self.click("qcare-longer-save")
        self.assertIn("Reason: The journal asks for five more years.", self.words("qcare-time"))
        self.assertIn("the answers are kept until 9998-01-01: The journal asks", self.words("qcare-history"))
        self.app.navigate("home")
        self.assertFalse(self.there("home-due-0"))

    def test_the_end_of_a_study(self):
        import survey_keys as keys

        keys.keep(self.collection.id, self.key)
        self.with_project()
        self.visit()
        self.click("qcare-end")
        self.assertIn("all responses of this version: 12", self.words("qcare-goes"))
        self.assertIn("the copies of the key that you saved: 2026-12-01", self.words("qcare-yours").replace(str(date.today()), "2026-12-01"))
        self.assertTrue(self.w.find("qcare-do").disabled)
        self.w.check("qcare-end-yes")
        self.click("qcare-do")
        self.assertIn("Deleted: responses 12, rows in projects 12. Results that stay, marked: 1.", self.words("qcol-said-care"))
        self.assertIn("were deleted on", self.words("qcare-ended"))
        self.assertEqual(self.search(WORDS, *self.names), [])
        self.assertIsNone(keys.kept(self.collection.id))
        self.assertFalse(self.app.session.has_data)
        self.assertEqual(self.app.session.results[0].stale_reasons, ("deleted 12 of 12 responses",))
        self.assertIn("all answers were deleted: 12", self.words("qcare-history"))
        self.app.navigate("home")
        self.assertFalse(self.there("home-due-0"))


class SmallAndFormsTests(Care):
    def test_small_groups(self):
        self.visit()
        self.w.expand("qcare-small")
        self.assertFalse(self.there("qcare-small-found"))
        self.assertFalse(self.there("qcare-small-calm") and self.there("qcare-small-work") is False)
        self.click("qcare-small-town")
        self.assertIn("shared by at least 5 people", self.words("qcare-small-found"))
        self.click("qcare-small-age")
        said = self.words("qcare-small-found")
        self.assertIn("12 of 12 people are in groups of fewer than 5; 2 are alone", said)
        self.assertIn("Without “How old are you?”: 0", said)
        self.type("qcare-small-least", "2")
        self.assertIn("2 of 12 people are in groups of fewer than 2", self.words("qcare-small-found"))

    def test_in_which_form_the_questions_were_shown(self):
        root, survey = self.app.survey_root, self.survey
        self.visit()
        self.assertIn("a form that is not known here: 12", self.words("qcare-forms"))
        self.assertFalse(self.there("qcare-forms-several"))
        store.submit_response(root, survey.survey_id, {"town": "Rīga", "age": 30, "calm": 2, "work": "Work"})
        self.app.render()
        self.assertIn("on this computer: 1", self.words("qcare-forms"))
        self.assertIn("That the forms measure the same is not known", self.words("qcare-forms-several"))

    def test_nothing_to_care_for_yet(self):
        fresh = store.create_survey(self.app.survey_root, "Nobody answered", "", QUESTIONS)
        self.app.navigate("questionnaires")
        self.view.visit(fresh)
        self.assertIn("There are no responses yet", self.words("qcare-step"))
        self.assertFalse(self.there("qcare-back"))


class ReportTests(Care):
    """What a Word report says about how the answers came (docs D57 S6, D56C)."""

    def told(self, language: str = "en"):
        from survey_provenance import came

        return came(self.app.survey_root, self.survey.survey_id, language)

    def shown_in(self, *forms: dict) -> None:
        """Answers that name forms that were made here."""
        import questionnaire_presentation as qp

        root = self.app.survey_root
        for given in forms:
            form = sf.keep(root, self.survey.survey_id, "form", sf.make(page=2, language="en", presentation=qp.checked(given, QUESTIONS), information=self.information.fingerprint))
            for _ in range(3):
                file = cases.response_text(self.collection, {"town": "Rīga", "age": 40, "calm": 3, "work": "Work"}, cases.identifier(self.r), day=date.today().isoformat(),
                                           form=form.fingerprint, information=self.information.fingerprint, choices={}).encode()
                self.assertEqual(sr.take(root, self.survey, sr.examine(root, self.survey, [("a", file)], key_of=lambda _: self.key))["taken"], 1)

    def test_every_form_is_named_with_its_number_and_day(self):
        self.shown_in({"way": "section"}, {"way": "single", "auto_advance": True, "limits": {"ways": ["classic"], "source": "Invented manual, p. 3", "opened": True}})
        told = self.told()
        self.assertEqual(told.told[0], "Questionnaire “Invented calm”, version 1: 18 responses; 18 came as files from the page for participants, 0 were given on the researcher's computer.")
        self.assertIn(f"form 1, by section, theme SAYVIQ Default, made on {date.today()}: 3; form 2, one question at a time, theme SAYVIQ Default, made on {date.today()}: 3; a form made on another computer: 12", told.told[1])
        self.assertEqual(told.limits, ("“Invented calm”: the questions were shown in more than one form. Whether the forms measure the same was not examined here.",
                                       "“Invented calm”: form 2 goes beyond the rules of the instrument (Invented manual, p. 3): the way of showing. The researcher allowed it."))

    def test_the_report_names_what_was_taken_back(self):
        self.with_project()
        self.visit()
        self.take_back()
        reports = self.app.pages["reports"]
        for language, said in (("en", "responses that participants took back: 1."), ("lv", "dalībnieku atsauktās atbildes: 1."), ("ru", "ответов, отозванных участниками: 1.")):
            self.app.navigate("reports")
            self.w.choose("reports-language", language)
            inputs = reports.report_inputs()
            import research_report as rr

            text = str(rr.plan_report(inputs))
            self.assertIn(said, text)
            self.assertIn("Invented calm", text)

    def test_a_report_without_such_answers_says_nothing_of_it(self):
        self.app.projects.create("Another thesis")
        session = self.app.session
        import pandas as pd

        session.set_dataset(pd.DataFrame({"a": [1.0, 2, 3, 4, 5]}), "Own table")
        entry = session.add_result(runs.run_descriptive(session.df, "a", "scale"), method="descriptive", roles={"variable": "a"})
        session.toggle_report(entry.id)
        self.assertEqual(self.app.pages["reports"].report_inputs().came, [])


class LeastTests(Page):
    """Before publishing, what asks for much is named; nothing is forbidden."""

    def test_the_reasons_go_with_the_version(self):
        builder = self.app.pages["questionnaires"]
        builder.load_draft([{"key": "name", "kind": "short_text", "prompt": "Your full name"}, {"key": "born", "kind": "date", "prompt": "Date of birth"},
                            {"key": "calm", "kind": "rating_scale", "prompt": "I am calm.", "value_labels": AGREE}, {"key": "more", "kind": "long_text", "prompt": "Anything else?"}],
                           title="Asks for much", description="")
        self.app.render()
        self.click("q-publish")
        said = self.words("q-least")
        for part in ("1. Your full name — a name", "2. Date of birth — the day of birth", "A year, or a group of ages, is often enough.", "4. an open answer", "Only known words are looked for"):
            self.assertIn(part, said)
        self.assertNotIn("I am calm", said)
        self.type("q-least-born", "To compare with the invented register.")
        self.type("q-least-name", "x")
        self.type("q-least-name", "")
        self.click("q-publish-confirm")
        survey = next(one for one in store.list_surveys(self.app.survey_root) if one.title == "Asks for much")
        self.assertEqual(survey.about["needed"], {"born": "To compare with the invented register."})
        self.assertEqual(survey.about["fingerprint"], store.fingerprint(survey.title, survey.description, list(survey.questions)), "no part of the questionnaire")

    def test_an_ordinary_questionnaire_is_only_confirmed(self):
        builder = self.app.pages["questionnaires"]
        builder.load_draft([QUESTIONS[2]], title="Asks for little", description="")
        self.app.render()
        self.click("q-publish")
        self.assertFalse(self.there("q-least"))


class LatvianTests(Care):
    language = "lv"

    def test_nothing_is_left_in_english(self):
        self.with_project()
        self.visit()
        for name in ("qcare-small", "qcare-history"):
            self.w.expand(name)
        shown = " ".join(str(c.value) for c in self.w.controls() if isinstance(c, ft.Text) and c.value)
        self.code()
        shown += " ".join(str(c.value) for c in self.w.controls() if isinstance(c, ft.Text) and c.value)
        self.assertIn("Tiks dzēsts", shown)
        for key, (english, latvian, _) in TEXTS.items():
            if english != latvian and "{" not in english and len(english) > 12:
                self.assertNotIn(english, shown, key)


assert random and history


if __name__ == "__main__":
    unittest.main()
