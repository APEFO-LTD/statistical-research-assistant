"""Questions with several answers, from the questionnaire or a file to the
report (docs D42), in the program itself (synthetic data only).

* the questionnaire: "None of these" excludes the other answers; its responses
  become a table with a column for each answer, and the question needs no
  second definition;
* a file: the columns are offered as one question, the researcher confirms it;
* the form of the analysis, the stored result, the Word report, the exports.
"""

from __future__ import annotations

from dataclasses import replace
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
os.environ.setdefault("MPLBACKEND", "Agg")

from docx import Document  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from data_loader import load_dataset_with_report  # noqa: E402
import response_sets as rs  # noqa: E402
import survey_storage as store  # noqa: E402
from survey_ui import _template_questions  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
import workspace_text as wt  # noqa: E402

STUDENTS = _template_questions("students")
RESPONSES = (           # (sources, works, reasons); None: the question was skipped
    (["University library", "AI assistant"], "Yes", ["To pay for living"]),
    (["None of these"], "No", None),
    ([], "Yes", ["To pay for living", "To make contacts"]),
    (["AI assistant"], "Yes", []),
    (["Course materials", "AI assistant"], "No", None),
    (["University library"], "Yes", ["To gain experience"]),
)


def answered(root, questions=STUDENTS, responses=RESPONSES):
    """A published questionnaire with these responses."""
    survey = store.create_survey(root, "Fictional student survey", "Synthetic", questions)
    for sources, works, reasons in responses:
        store.submit_response(root, survey.survey_id, {
            "consent": True, "programme": "Sociology", "sources": sources, "works": works,
            "work_reasons": reasons})
    return survey


class Case(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter("ignore")
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)


class QuestionnaireTests(Case):
    """What the questionnaire says about such a question, and its responses."""

    def question(self, **change):
        return {"key": "uses", "prompt": "What do you use?", "kind": "multiple_choice",
                "options": ["Shop", "Web", "None of these"], **change}

    def test_none_of_these_is_one_of_the_options_and_excludes_the_others(self):
        questions = store.validate_questions([self.question(none_option="None of these")])
        self.assertEqual(questions[0]["none_option"], "None of these")
        self.assertEqual(store._clean_answer(questions[0], ["None of these"]), ["None of these"])
        with self.assertRaisesRegex(ValueError, "excludes the other answers"):
            store._clean_answer(questions[0], ["Shop", "None of these"])
        with self.assertRaisesRegex(ValueError, "one of the options"):
            store.validate_questions([self.question(none_option="Nothing")])
        with self.assertRaisesRegex(ValueError, "Only a question with several answers"):
            store.validate_questions([self.question(kind="single_choice",
                                                    none_option="None of these")])

    def test_a_questionnaire_without_it_is_what_it_was(self):
        """The stored definition has no new field, and an old one still opens."""
        question = store.validate_questions([self.question()])[0]
        self.assertNotIn("none_option", question)
        self.assertEqual(store._clean_answer(question, ["Shop", "None of these"]),
                         ["Shop", "None of these"], "nobody said that it excludes the others")

    def test_ticking_an_answer_unticks_what_it_excludes(self):
        question = self.question(none_option="None of these")
        for chosen, option, value, after in (
                ([], "Web", True, ["Web"]), (["Web"], "Shop", True, ["Shop", "Web"]),
                (["Shop", "Web"], "None of these", True, ["None of these"]),
                (["None of these"], "Shop", True, ["Shop"]),
                (["Shop", "Web"], "Shop", False, ["Web"]), (["Web"], "Web", False, [])):
            self.assertEqual(store.choose_answer(question, chosen, option, value), after)
        plain = self.question()
        self.assertEqual(store.choose_answer(plain, ["Shop"], "None of these", True),
                         ["Shop", "None of these"])

    def test_the_responses_have_a_column_for_each_answer(self):
        survey = answered(self.root)
        table = store.response_table(self.root, survey.survey_id)
        frame = table.frame
        self.assertEqual([c for c in frame if c.startswith("sources")],
                         ["sources", *(f"sources_{i}" for i in range(1, 7))])
        self.assertEqual(frame["sources_1"].fillna(-1).tolist(), [1, 0, -1, 0, 0, 1])
        self.assertEqual(frame["sources_6"].fillna(-1).tolist(), [0, 1, -1, 0, 0, 0])
        self.assertTrue(frame.loc[[1, 3, 4], "work_reasons_1"].isna().all(),
                        "not asked, or not answered: never 0")
        # The list of answers stays, as datasets made before have it.
        self.assertEqual(json.loads(frame.loc[0, "sources"]), ["University library", "AI assistant"])
        self.assertEqual(table.metadata["sources_5"]["label"], "AI assistant")
        self.assertEqual(table.metadata["sources_5"]["value_labels"],
                         {"1": "Selected", "0": "Not selected"})
        self.assertEqual(table.metadata["sources"]["label"], STUDENTS[2]["prompt"])

    def test_the_questionnaire_is_the_definition(self):
        survey = answered(self.root)
        table = store.response_table(self.root, survey.survey_id)
        sources, reasons = table.response_sets
        self.assertTrue(sources.holds and reasons.holds, "nothing to define a second time")
        self.assertEqual((sources.label, sources.none_label(), sources.asked),
                         (STUDENTS[2]["prompt"], "None of these", None))
        self.assertEqual(reasons.asked, {"column": "works", "operator": "equals", "value": "Yes"})
        found = rs.tally(table.frame, sources)
        self.assertEqual((found.counts, found.nothing, found.no_answer), ((2, 0, 0, 1, 3), 1, 1))
        found = rs.tally(table.frame, reasons)
        self.assertEqual((found.counts, found.not_asked, found.no_answer, found.answered),
                         ((2, 1, 1, 0), 2, 1, 3))

    def test_a_column_name_that_is_a_question_already_is_not_used(self):
        questions = [self.question(key="q"), {"key": "q_2", "prompt": "Another one",
                                              "kind": "number"}]
        survey = store.create_survey(self.root, "Fictional names", "", questions)
        store.submit_response(self.root, survey.survey_id, {"q": ["Web"], "q_2": 7})
        table = store.response_table(self.root, survey.survey_id)
        self.assertEqual(table.frame["q_2"].tolist(), [7])
        self.assertEqual(table.response_sets[0].columns, ("q_1", "q_2_2", "q_3"))
        self.assertEqual(table.frame["q_2_2"].tolist(), [1])

    def test_the_exported_responses_come_back_with_the_questions(self):
        survey = answered(self.root)
        written, codebook = store.export_survey_responses(self.root, survey.survey_id,
                                                          self.root / "students.csv")
        self.assertIn(",1,0,0,0,1,0,", written.read_text(encoding="utf-8-sig"),
                      "codes, not 1.0")
        frame, report = load_dataset_with_report(written)
        self.assertEqual(report.metadata["work_reasons_2"]["label"], "To gain experience")
        own = store.response_table(self.root, survey.survey_id)
        self.assertEqual([d.to_json() for d in report.response_sets],
                         [d.to_json() for d in own.response_sets])
        for read, made in zip(report.response_sets, own.response_sets):
            self.assertFalse(read.holds)
            self.assertEqual(rs.tally(frame, read), rs.tally(own.frame, made))


class JourneyTests(Case):
    def workspace(self, language="en", width=1440):
        return Workspace(width, language=language)

    def answers_view(self, ws):
        ws.app.navigate("data")
        ws.segment("data-view", "data-view-answers")
        return ws.app.pages["data"].answers

    def confirm_all(self, ws):
        """Every question of the table, compared and confirmed on its card."""
        card = self.answers_view(ws)
        for index, definition in enumerate(card.definitions):
            ws.click(f"answers-edit-{index}")
            ws.check("answers-confirm")
            ws.click(f"answers-edit-{index}")
        self.assertTrue(all(d.holds for d in card.definitions))
        return card

    def report(self, ws):
        """The Word report with every result of the session."""
        for entry in ws.app.session.results:
            ws.app.session.toggle_report(entry.id)
        ws.app.navigate("reports")
        ws.click("reports-export-docx")
        document = Document(str(ws.saved[-1]))
        cells = [[cell.text for cell in row.cells] for table in document.tables
                 for row in table.rows]
        return "\n".join(p.text for p in document.paragraphs), cells

    def test_from_the_questionnaire_to_the_report(self):
        """The template, its preview, publishing, responses, the count and the
        report, in Latvian."""
        ws = self.workspace("lv")
        ws.app.projects.create("Izdomāts pētījums")
        ws.app.navigate("questionnaires")
        ws.choose("q-template", "students")
        ws.click("q-template-load")
        ws.click("q-item-2")
        self.assertEqual(ws.find("editor-none").value, "None of these")
        self.assertNotIn("None of these", ws.find("editor-options").value)
        # The preview behaves as the published form.
        ws.segment("q-mode", "preview")
        for option in ("AI assistant", "None of these"):
            ws.check(f"answer-sources-{option}")
        self.assertFalse(ws.find("answer-sources-AI assistant").value)
        ws.check("answer-sources-Course materials")
        self.assertFalse(ws.find("answer-sources-None of these").value)
        page = ws.app.pages["questionnaires"]
        page.title = "Izdomāta studentu aptauja"
        survey = page._publish()
        for sources, works, reasons in RESPONSES:
            store.submit_response(ws.app.survey_root, survey.survey_id, {
                "consent": True, "programme": "Sociology", "sources": sources, "works": works,
                "work_reasons": reasons})
        ws.app.render()
        ws.click(f"analyze-{survey.survey_id}")

        s = ws.app.session
        self.assertEqual([d.label for d in s.response_sets],
                         [STUDENTS[2]["prompt"], STUDENTS[4]["prompt"]])
        self.assertEqual(s.variables["sources_1"].value_label_map,
                         {"1": "Izvēlēta", "0": "Nav izvēlēta"})
        self.assertEqual(s.level("sources_1"), "nominal", "codes by definition")
        self.assertEqual(s.level("works"), "unknown", "the researcher confirms the others")
        self.answers_view(ws)
        ws.click("answers-count")
        self.assertEqual([entry.method for entry in s.results], ["multiple_response"] * 2)
        reasons = s.results[1]
        self.assertEqual(dict(reasons.run.tables[1].rows)["Not asked"], "2")
        self.assertEqual(reasons.roles["asked"], "works")

        text, cells = self.report(ws)
        self.assertIn(f"Atbildes uz jautājumu “{STUDENTS[2]['prompt']}”", text)
        self.assertIn(["Atbilde", "n", "% no atbildēm", "% no respondentiem", "Individuālais 95% TI"],
                      cells)
        self.assertIn(["Nekas nav izvēlēts", "1", "—", "20,0"], [row[:4] for row in cells])
        self.assertIn(["Nav jautāts", "2"], cells)
        # How many are in a base is said with the question, not among the
        # limitations, where nobody could tell which question it is about.
        body, limits = text.split("Ierobežojumi", 1)
        self.assertEqual(body.count("Procentu no respondentiem bāze: n = "), 2)
        self.assertNotIn("bāze: n = ", limits)
        self.assertIn("Vilsona intervāli", limits)
        # Saved with the project, and calculated again to the same result.
        project = ws.app.projects
        self.assertEqual(len(project.project.runs()), 2)
        self.assertTrue(all(entry.record_id for entry in s.results))

    def test_more_responses_keep_the_question_and_ask_for_a_new_count(self):
        ws = self.workspace()
        ws.app.projects.create("Fictional waves")
        survey = answered(ws.app.survey_root)
        ws.app.navigate("questionnaires")
        ws.click(f"analyze-{survey.survey_id}")
        card = self.answers_view(ws)
        ws.click("answers-count")
        store.submit_response(ws.app.survey_root, survey.survey_id, {
            "consent": True, "programme": "Sociology", "sources": ["Course materials"],
            "works": "No"})
        ws.app.navigate("questionnaires")
        ws.click(f"analyze-{survey.survey_id}")
        definitions = ws.app.session.response_sets
        self.assertEqual(len(definitions), 2, "not offered twice")
        self.assertTrue(all(d.holds for d in definitions))
        self.answers_view(ws)
        self.assertIsNone(card.latest_result(definitions[0]), "that count was of other data")
        ws.click("answers-count")
        self.assertEqual(ws.app.session.results[-2].run.result.quantity("respondents").value, 6)

    def test_two_questionnaires_with_the_same_keys_keep_their_own_answers(self):
        """Version 2 of a questionnaire is a new one: ``sources_1`` can be
        another answer there. In a project and without one."""
        reworded = [dict(q) for q in STUDENTS]
        reworded[2] = {**reworded[2], "options": [
            "Textbooks", "University library", "Open-access journals", "Course materials",
            "AI assistant", "None of these"]}
        answers = ([["University library"], "No", None],)
        for in_project in (False, True):
            with self.subTest(project=in_project):
                ws = self.workspace()
                if in_project:
                    ws.app.projects.create("Fictional versions")
                first = answered(ws.app.survey_root)
                second = answered(ws.app.survey_root, reworded, answers)
                for survey, label, count in ((first, "University library", 2),
                                             (second, "Textbooks", 0),
                                             (first, "University library", 2)):
                    ws.app.navigate("questionnaires")
                    ws.click(f"analyze-{survey.survey_id}")
                    if ws.page.dialog is not None:
                        ws.click("responses-use")
                    definition = ws.app.session.response_sets[0]
                    self.assertEqual(definition.answers[0].label, label)
                    self.assertTrue(definition.holds)
                    self.assertEqual(rs.tally(ws.app.session.df, definition).counts[0], count)
                    self.assertEqual(len(ws.app.session.response_sets), 2)

    def test_from_a_file_to_the_report(self):
        """The customers of an online form: columns that look like one question,
        and a column with several answers in one cell."""
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_customers.csv"))
        card = self.answers_view(ws)
        groups, cells = card.offers()
        self.assertEqual([len(d.columns) for d in groups], [5])
        uses = "Which of our services have you used?"
        self.assertEqual(cells, {uses: ","})

        ws.click(f"answers-suggest-{groups[0].columns[0]}")
        s = ws.app.session
        improve = s.response_sets[0]
        self.assertEqual((improve.label, improve.selected, improve.unselected),
                         ("What should we improve?", "Yes", ""))
        self.assertFalse(improve.holds)
        self.assertTrue(ws.find("answers-count").disabled, "nothing is confirmed yet")
        # An empty row of ticks: nothing to improve, or no answer? The
        # researcher knows that the question had to be answered.
        blank = int(s.df[list(improve.columns)].isna().all(axis=1).sum())
        self.assertIn(str(blank), ws.find("answers-rule-empty").label)
        ws.choose("answers-rule-empty", "none")
        ws.check("answers-confirm")
        self.assertTrue(s.response_sets[0].holds)
        self.assertEqual({s.level(c) for c in improve.columns}, {"nominal"})
        ws.click("answers-edit-0")

        ws.click(f"answers-split-{uses}")
        self.assertEqual(s.dataset_origin, "prepared")
        self.assertEqual(s.pending_transformations[-1]["kind"] if s.pending_transformations
                         else "split_answers", "split_answers")
        self.assertEqual([a.label for a in s.response_sets[1].answers][:2],
                         ["Customer service", "Delivery (courier, parcel locker)"])
        self.assertTrue(s.response_sets[0].holds, "the other question stays confirmed")
        ws.check("answers-confirm")
        ws.click("answers-count")
        wish = s.results[0].run.result
        self.assertEqual(wish.quantity("respondents").value, 150)
        self.assertEqual(wish.quantity("nothing").value, 100 * blank / 150)
        prices = int((s.df[improve.columns[0]] == "Yes").sum())
        self.assertAlmostEqual(wish.quantity("respondents:1").value, 100 * prices / 150)

        text, table_cells = self.report(ws)
        self.assertIn("Answers to “What should we improve?”", text)
        self.assertIn(["Prices", str(prices)], [row[:2] for row in table_cells])
        self.assertIn("People without any code were counted as having selected nothing.", text)

    def test_an_spss_file_with_a_filter_question(self):
        """Who was asked is not in an SPSS set: the researcher says it."""
        ws = self.workspace("ru")
        ws.run(ws.app.load_sample("sample_volunteering.sav"))
        card = self.answers_view(ws)
        ws.click("answers-edit-0")
        self.assertTrue(ws.find_all("answers-asked-many"), "most rows have no answer")
        ws.choose("answers-asked", "volunteered")
        self.assertTrue(ws.find("answers-confirm").disabled, "no code is chosen yet")
        ws.check("answers-asked-1")
        why = ws.app.session.response_sets[0]
        self.assertEqual(why.asked, {"column": "volunteered", "operator": "in", "value": ["1"]})
        _, count = card.facts(why)
        volunteers = int((ws.app.session.df["volunteered"] == 1).sum())
        self.assertEqual((count.asked, count.not_asked), (volunteers, 230 - volunteers))
        self.assertLess(count.no_answer, 10)
        ws.check("answers-confirm")
        ws.click("answers-count")
        result = ws.app.session.results[0]
        self.assertEqual(result.run.result.sample["n_total"], volunteers)
        self.assertEqual(result.run.result.quantity("responses").value, sum(count.counts))

    def test_the_form_of_the_analysis_offers_confirmed_questions(self):
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_students.csv"))
        ws.app.navigate("analyze")
        ws.segment("analyze-mode", "all")
        ws.click("method-multiple_response")
        self.assertTrue(ws.find_all("form-no-question"), "nothing is confirmed yet")
        self.assertTrue(ws.find("form-run").disabled)
        ws.click("form-define-question")
        self.assertEqual((ws.app.route, ws.app.pages["data"].view), ("data", "answers"))
        ws.click("answers-edit-1")
        ws.check("answers-confirm")
        ws.app.navigate("analyze")
        ws.choose("form-question", "0")
        self.assertTrue(ws.find("form-confirm-one_question").value, "confirmed on the Data page")
        ws.choose("form-option-base", "asked")
        ws.click("form-run")
        entry = ws.app.session.results[-1]
        result = entry.run.result
        self.assertEqual(result.quantity("respondents").value,
                         int((ws.app.session.df["works"] == "Yes").sum()))
        self.assertIn("everyone who was asked", result.warnings[0])
        # Repeat with changes: the same question, to be confirmed again.
        ws.app.navigate("results")
        ws.click(f"result-repeat-{entry.id}")
        self.assertEqual(ws.find("form-question").value, "0")
        self.assertEqual(ws.find("form-option-base").value, "asked")
        self.assertTrue(ws.find("form-run").disabled)
        # A question changed after the result: the result keeps its own.
        ws.app.session.set_response_sets([replace(d, empty="none").confirm()
                                          for d in ws.app.session.response_sets])
        ws.app.render()
        labels = [option.text for option in ws.find("form-question").options]
        self.assertEqual(labels[0], wt.t("en", "answers.as_in_result", label="Why do you work?"))
        self.assertEqual(len(labels), 3)

    def test_the_table_of_the_answers_is_read_first(self):
        """The list of single estimates, all of them in the tables, is folded."""
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_students.csv"))
        self.confirm_all(ws)
        ws.click("answers-count")
        ws.app.navigate("results")
        ws.app.pages["results"]._set_view("result-view-tables")
        shown = [getattr(c, "value", None) for c in ws.controls(ws.find("result-table"))]
        self.assertIn("% of responses", shown)
        self.assertNotIn("To pay for living, % of responses", shown)
        self.assertTrue(ws.find_all("result-estimates-folded"))

    def test_who_was_asked_is_not_a_variable_to_draw(self):
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_students.csv"))
        card = self.confirm_all(ws)
        ws.click("answers-count")
        self.assertEqual(len(ws.app.session.results), 2)
        for entry in ws.app.session.results:
            ws.app.session.selected_result = entry.id
            ws.app.navigate("results")
            self.assertEqual(ws.find_all("result-edit-chart"), [], entry.roles)
        self.assertEqual(len(card.definitions), 2)

    def test_typing_does_not_rebuild_the_page_and_a_change_ends_the_confirmation(self):
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_students.csv"))
        self.answers_view(ws)
        ws.click("answers-edit-0")
        ws.check("answers-confirm")
        renders = []
        render, ws.app.render = ws.app.render, lambda *a, **k: (renders.append(1),
                                                                render(*a, **k))[1]
        ws.type("answers-label", "Where did you look for literature?")
        self.assertEqual(renders, [], "the question's wording is not part of what was confirmed")
        self.assertTrue(ws.app.session.response_sets[0].holds)
        ws.type("answers-answer-1", "The library")
        self.assertEqual(len(renders), 1, "the state of the confirmation changed once")
        ws.type("answers-answer-1", "The library of the university")
        self.assertEqual(len(renders), 1)
        ws.app.render = render
        self.assertFalse(ws.app.session.response_sets[0].holds)
        ws.app.render()
        self.assertTrue(ws.find_all("answers-stale"))
        self.assertTrue(ws.find("answers-count").disabled)

    def test_the_same_questions_for_each_group(self):
        """A grouping variable with a confirmed level, on the card; changed, the
        questions wait to be counted again."""
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_students.csv"))
        self.confirm_all(ws)
        self.assertTrue(ws.find_all("answers-by-groups-hint"), "no level is confirmed yet")
        s, card = ws.app.session, ws.app.pages["data"].answers
        for name in ("programme", "works", "response_number"):
            s.confirm_level(name, "nominal", "test")
        ws.app.render()
        self.assertEqual([o.key for o in ws.find("answers-by-groups").options],
                         ["-", "programme", "works"], "140 identifiers are no groups")
        ws.click("answers-count")
        self.assertTrue(ws.find("answers-count").disabled)
        self.assertTrue(ws.find_all("answers-message"), "what was counted is said")
        ws.choose("answers-by-groups", "programme")
        self.assertFalse(ws.find("answers-count").disabled, "for the groups it was not counted yet")
        self.assertFalse(ws.find_all("answers-message"), "nothing says any more that it was")
        ws.click("answers-count")
        self.assertEqual([e.roles.get("group") for e in s.results],
                         [None, None, "programme", "programme"])
        self.assertEqual(s.results[2].run.result.inputs["groups"],
                         ["Business", "Education", "Psychology", "Sociology"])
        ws.choose("answers-by-groups", "works")
        ws.click("answers-count")
        self.assertEqual([e.roles.get("group") for e in s.results[4:]], ["works"],
                         "the second question was asked only of those who work: no groups")
        card_text, table_cells = self.report(ws)
        self.assertIn(["Respondents, n", "35", "32", "46", "20", "133"], table_cells)
        self.assertIn("differences between them were not tested", card_text)
        ws.run(ws.app.load_sample("sample_customers.csv"))
        self.answers_view(ws)
        self.assertEqual(card.group, "")

    def test_the_form_offers_groups_and_says_what_is_missing(self):
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_students.csv"))
        self.confirm_all(ws)
        s, page = ws.app.session, ws.app.pages["analyze"]
        ws.app.navigate("analyze")
        ws.segment("analyze-mode", "all")
        ws.click("method-multiple_response")
        ws.choose("form-question", "0")
        ws.choose("form-group", "programme")
        self.assertTrue(ws.find_all("form-level-programme"), "its level is not confirmed")
        ws.choose("form-level-programme", "nominal")
        ws.choose("form-question", "1")
        self.assertEqual(page.form_roles["group"], "programme", "another question, the same groups")
        ws.click("form-run")
        self.assertEqual(s.results[-1].roles["group"], "programme")
        s.confirm_level("response_number", "nominal", "test")
        from workspace_methods import METHODS, role_problems

        s.df["many"] = [str(i % 13) for i in range(len(s.df))]
        problems = role_problems(METHODS["multiple_response"],
                                 {**s.results[-1].roles, "group": "many"}, s)
        self.assertIn("answers.need.groups", [key for key, _ in problems])

    def test_a_message_is_about_the_dataset_it_was_made_for(self):
        """Seen in the recording of the Windows journey: another file was open,
        and the page still said what had been counted in the one before."""
        ws = self.workspace()
        ws.app.projects.create("Two files")
        ws.run(ws.app.load_sample("sample_students.csv"))
        students = ws.app.projects.dataset_id
        self.confirm_all(ws)
        ws.click("answers-count")
        self.assertTrue(ws.find_all("answers-message"))
        ws.run(ws.app.load_sample("sample_customers.csv"))
        card = self.answers_view(ws)
        self.assertEqual(ws.find_all("answers-message"), [])
        ws.click(ws.find_all("answers-split-")[0].data)
        self.assertTrue(ws.find_all("answers-message"), "new columns, but the same dataset")
        self.assertEqual(card.editing, 0)
        ws.choose("data-source", students)
        self.answers_view(ws)
        self.assertEqual((ws.find_all("answers-message"), card.editing), ([], None))

    def test_a_short_name_belongs_to_one_question(self):
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_students.csv"))
        self.confirm_all(ws)
        ws.click("answers-edit-1")
        ws.type("answers-name", "Sources")
        ws.app.render()
        for state in ("answers-state-0", "answers-state-1"):
            self.assertIn("Another question has the short name", ws.find(state).value)
        self.assertTrue(ws.find("answers-count").disabled)
        ws.type("answers-name", "work_reasons")
        ws.app.render()
        self.assertFalse(ws.find("answers-count").disabled)

    def test_one_question_that_cannot_be_counted_does_not_stop_the_others(self):
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_students.csv"))
        s = ws.app.session
        self.confirm_all(ws)
        sources, reasons = s.response_sets
        nobody = replace(sources, name="nobody", label="Nobody?", asked={
            "column": "programme", "operator": "equals", "value": "Law"}).confirm()
        s.set_response_sets([nobody, reasons])
        ws.app.render()
        ws.click("answers-count")
        self.assertEqual([entry.run.inputs["question"] for entry in s.results], [reasons.label])
        shown = " ".join(message for message, _ in ws.app.pages["data"].answers.messages)
        self.assertIn("Nobody?", shown)

    def test_the_question_of_a_result_in_every_language(self):
        """Its provenance and its name on the Reports page."""
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_students.csv"))
        self.confirm_all(ws)
        ws.click("answers-count")
        from research_workflow import task_title
        from workspace_answers import definition_rows

        entry = ws.app.session.results[1]
        # The question and its answers are names: no language changes them.
        from research_report import names_in

        names = str(names_in([entry]))
        for name in ("Why do you work?", "To pay for living", "To support my family"):
            self.assertIn(name, names)
        for language, title in (("en", "Answers: Why do you work?"),
                                ("lv", "Atbildes: Why do you work?"),
                                ("ru", "Ответы: Why do you work?")):
            self.assertEqual(task_title(language, entry.method, entry.roles, entry.options), title)
            ws.app.ui.language = language
            rows = dict(definition_rows(ws.app.ui, entry.options["set"]))
            self.assertIn("To pay for living (work_reasons_1)", " ".join(rows.values()))
            self.assertIn("works = Yes", rows.values())
            self.assertFalse(any("answers." in part for pair in rows.items() for part in pair))


    def test_the_workbook_has_what_is_needed_to_count_the_same_again(self):
        """The data, the definition and the counts of an exported workbook."""
        from openpyxl import load_workbook

        from export_bundle import codebook_for, export_results

        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_students.csv"))
        self.confirm_all(ws)
        ws.click("answers-count")
        s = ws.app.session
        path = self.root / "results.xlsx"
        export_results(path, s.results, codebook=codebook_for(s), df=s.df,
                       sections=("data", "codebook", "results", "provenance"))
        book = load_workbook(path, read_only=True)
        sheets = {sheet.title: [list(row) for row in sheet.iter_rows(values_only=True)]
                  for sheet in book}
        self.assertIn("Several answers", sheets)
        data = pd.DataFrame(sheets["Data"][1:], columns=sheets["Data"][0])
        rows = sheets["Provenance"]
        head = next(i for i, row in enumerate(rows) if row and row[0] == "Result")
        listed = [dict(zip(rows[head], row)) for row in rows[head + 1:] if row and row[0]]
        self.assertEqual(len(listed), 2)
        column = next(name for name in rows[head] if "ption" in str(name))
        for entry, row in zip(s.results, listed):
            options = json.loads(row[column])
            again = rs.analyze(data, rs.ResponseSet.from_json(options["set"]),
                               base=options["base"], order=options["order"])
            self.assertEqual([t.rows for t in again.tables],
                             [t.rows for t in entry.run.result.tables])
            np.testing.assert_allclose([q.value for q in again.quantities],
                                       [q.value for q in entry.run.result.quantities])


if __name__ == "__main__":
    unittest.main()
