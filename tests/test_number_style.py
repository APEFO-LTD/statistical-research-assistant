"""D34: a report with a decimal comma (``p = 0,013``), as Latvian and Russian write.

* The rule itself (``number_style``): the notations the guides of Latvian
  universities print, what is not a number, the researcher's names.
* Every method of the program: each text, table cell and estimate says the
  same numbers in both notations, read by a reader that shares nothing with
  the rule; each figure drawn again is the same picture, and with a comma no
  point is left in it.
* The report: text, tables, figures and appendix together; the researcher's
  words untouched; the choice kept with the project; a project opened again.

Synthetic data only.
"""

from __future__ import annotations

import asyncio
from dataclasses import replace
from functools import lru_cache
from hashlib import sha256
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest import mock
import warnings
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("MPLBACKEND", "Agg")

from docx import Document  # noqa: E402
import flet as ft  # noqa: E402

import analysis_runs  # noqa: E402
import figure_numbers  # noqa: E402
import figure_page  # noqa: E402
from handbook_values import ENGAGEMENT, STRESS, study  # noqa: E402
from number_style import COMMA, POINT, PROGRAM, NumberStyle, usual  # noqa: E402
import research_report as rr  # noqa: E402
from response_sets import Answer, ResponseSet  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_methods import (  # noqa: E402
    METHODS, default_options, required_confirmations, run_method,
)
from workspace_state import ReportSettings, ResearchSession  # noqa: E402
from workspace_text import T  # noqa: E402

comma = NumberStyle(COMMA)
SCALES = ["exam_1", "exam_2", "stress", "engagement"]
LEVELS = {**{name: "scale" for name in (*SCALES, "age", "sleep_hours", "study_hours")},
          **{name: "ordinal" for name in STRESS + ENGAGEMENT},
          **{name: "nominal" for name in ("faculty", "course_format", "works",
                                          "passed_first_try")}}
PATH = {"x": "study_hours", "y": "exam_2"}
EQUAL_FACULTIES = '{"kind": "equal", "codes": ["Business", "Engineering", "Social sciences"]}'
QUICK = {"resamples": "1000"}
# One job for each method, and the variants whose texts differ.
REFERENCES = '{"faculty": "Business", "course_format": "on site"}'
JOBS = (
    ("descriptive", {"variable": "exam_1"}, {}), ("descriptive", {"variable": "faculty"}, {}),
    ("explore", {"variable": "exam_2", "group": "faculty"}, {}),
    ("alpha", {"items": STRESS}, {}), ("omega", {"items": STRESS}, {}),
    ("item_diagnostics", {"items": ENGAGEMENT}, {"ci": "0"}),
    ("factor", {"items": STRESS + ENGAGEMENT}, {"count": "2", "rotation": "oblimin"}),
    ("correlation", {"x": "stress", "y": "exam_2"}, {"method": "pearson"}),
    ("correlation", {"x": "stress_1", "y": "exam_2"}, {"method": "spearman"}),
    ("matrix", {"items": SCALES}, {}), ("descriptives_many", {"variables": SCALES}, {}),
    ("correlation_table", {"items": SCALES}, {}),
    ("chi", {"a": "works", "b": "passed_first_try"}, {}),
    ("groups", {"outcome": "exam_2", "group": "course_format"}, {"method": "welch"}),
    ("groups", {"outcome": "exam_2", "group": "course_format"}, {"method": "mannwhitney"}),
    ("omnibus", {"outcome": "exam_2", "group": "faculty"}, {"method": "welch"}),
    ("omnibus", {"outcome": "exam_2", "group": "faculty"}, {"method": "kruskal"}),
    ("paired", {"before": "exam_1", "after": "exam_2"}, {"method": "paired_t"}),
    ("repeated", {"measures": ["exam_1", "exam_2", "study_hours"]}, {"method": "rm_anova"}),
    ("regression", {"outcome": "exam_2", "predictors": ["study_hours", "stress"]}, {}),
    ("logistic", {"outcome": "passed_first_try", "predictors": ["study_hours", "stress"]}, {}),
    ("ancova", {"outcome": "exam_2", "group": "faculty", "covariates": ["exam_1"]}, {}),
    ("batch_correlation", {"x": "stress", "ys": ["exam_1", "exam_2"]}, {}),
    ("batch_groups", {"group": "faculty", "outcomes": ["exam_1", "exam_2"]}, {}),
    ("batch_groups", {"group": "course_format", "outcomes": ["exam_1", "exam_2"]},
     {"two_group_method": "welch"}),
    ("linear_model", {"outcome": "exam_2", "predictors": ["study_hours"],
                      "factors": ["faculty"]}, {}),
    ("mediation", {**PATH, "mediators": ["stress", "engagement"]}, QUICK),
    ("moderation", {**PATH, "w": "stress"}, {}),
    ("conditional_process", {**PATH, "mediators": ["engagement"], "w": "stress"},
     {"method": "7", **QUICK}),
    # Two 0/1 columns read as the answers to one question (docs D42).
    ("multiple_response", {"items": ["works", "passed_first_try"]}, {"set": ResponseSet(
        "applies", "What applies to you?", columns=("works", "passed_first_try"),
        answers=(Answer("1", "I work", "works"), Answer("2", "I passed", "passed_first_try")),
    ).to_json()}),
    ("multiple_response", {"items": ["works", "passed_first_try"], "group": "faculty"},
     {"set": ResponseSet(
         "applies", "What applies to you?", columns=("works", "passed_first_try"),
         answers=(Answer("1", "I work", "works"), Answer("2", "I passed", "passed_first_try")),
     ).to_json()}),
    # The essential methods of docs D55, and what they added to two others.
    ("multiple_response", {"items": ["works", "passed_first_try"], "group": "faculty"},
     {"set": ResponseSet(
         "applies", "What applies to you?", columns=("works", "passed_first_try"),
         answers=(Answer("1", "I work", "works"), Answer("2", "I passed", "passed_first_try")),
     ).to_json(), "compare": "asymptotic"}),
    ("correlation_table", {"items": SCALES}, {"missing": "listwise"}),
    ("one_sample", {"variable": "exam_2"}, {"method": "t", "reference": "57.5"}),
    ("one_sample", {"variable": "exam_2"},
     {"method": "wilcoxon", "reference": "57.5", "alternative": "greater"}),
    ("one_sample", {"variable": "stress_1"}, {"method": "sign", "reference": "3"}),
    ("one_proportion", {"variable": "works"}, {"category": "1", "reference": "37.5"}),
    ("goodness_of_fit", {"variable": "faculty"}, {"expected": EQUAL_FACULTIES}),
    ("two_proportions", {"outcome": "passed_first_try", "group": "course_format"},
     {"category": "1"}),
    ("mcnemar", {"before": "works", "after": "passed_first_try"},
     {"category": "1", "test": "corrected"}),
    # docs D55C: the models with categories, in every situation of a comparison.
    ("logistic_model", {"outcome": "passed_first_try", "predictors": ["study_hours"],
                        "factors": ["faculty", "course_format"]},
     {"event": "1", "references": REFERENCES, "compare": "faculty", "weights": "equal"}),
    ("logistic_model", {"outcome": "passed_first_try", "predictors": ["study_hours", "sleep_hours"],
                        "factors": ["faculty"], "product_a": "faculty", "product_b": "study_hours"},
     {"event": "0", "references": REFERENCES, "compare": "faculty", "adjust": "none"}),
    ("logistic_model", {"outcome": "passed_first_try", "predictors": ["study_hours", "sleep_hours"],
                        "product_a": "sleep_hours", "product_b": "study_hours"},
     {"event": "1", "center": "yes"}),
    ("factorial", {"outcome": "exam_2", "a": "faculty", "b": "course_format"},
     {"squares": "III", "compare": "marginal", "focus": "faculty", "weights": "proportional"}),
    ("factorial", {"outcome": "exam_2", "a": "faculty", "b": "course_format"},
     {"squares": "II", "compare": "simple", "focus": "course_format", "adjust": "bh"}),
    ("partial_correlation", {"x": "exam_2", "ys": ["stress"], "controls": ["study_hours"]},
     {"method": "pearson"}),
    ("partial_correlation", {"x": "exam_2", "ys": ["stress", "engagement"],
                             "controls": ["study_hours", "age"]}, {"method": "spearman"}),
)


def prepare(session, frame=None):
    session.set_dataset(study() if frame is None else frame, "study.csv")
    for name, level in LEVELS.items():
        session.confirm_level(name, level)
    return session


def calculate(session, key, roles, options):
    """(run, all options, confirmations), as the interface runs a method."""
    chosen = {**default_options(METHODS[key]), **options}
    confirms = {c.key: True for c in required_confirmations(METHODS[key], chosen)}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return run_method(key, session, roles, chosen, confirms), chosen, confirms


def strings(run):
    """Every text of a run that a report can hold."""
    evidence = run.evidence()
    yield from (run.report, run.summary, run.interpretation, run.descriptives, run.guide,
                *run.warnings, *evidence.assumptions)
    for table in run.tables:
        yield from (table.title, *table.columns, *(str(v) for row in table.rows for v in row))
    for row in evidence.rows:
        yield from (row.parameter, row.estimate, row.ci, row.p, row.p_adjusted)


# The engine names the milestone of a report in its heading; it is not a number.
MILESTONE = re.compile(r"Stage \d+\.\d+")
A_POINT = re.compile(r"(?<![A-Za-z_\d.])\d*\.\d")


def read_point(text: str) -> list[float]:
    """The numbers of a text of the engine, in order."""
    found = re.findall(r"\d[\d,]*(?:\.\d+)?|\.\d+", MILESTONE.sub("", text))
    return [float(number.replace(",", "")) for number in found]


def read_comma(text: str) -> list[float]:
    """The same for a text with decimal commas."""
    found = re.findall(r"\d+(?:,\d+)?", MILESTONE.sub("", text).replace("\u00a0", ""))
    return [float(number.replace(",", ".")) for number in found]


class NotationTests(unittest.TestCase):
    def check(self, *pairs):
        for before, after in pairs:
            with self.subTest(before):
                self.assertEqual(comma(before), after)

    def test_as_the_guides_of_latvian_universities_print_it(self):
        # RSU, bachelor's and master's guides in psychology (docs/ACADEMIC_REQUIREMENTS.md).
        self.check(("r = .47, p < .001", "r = 0,47, p < 0,001"),
                   ("(M = 21.1, SD = 2.6), t(50) = 2.05, p = .05",
                    "(M = 21,1, SD = 2,6), t(50) = 2,05, p = 0,05"),
                   ("χ²(4, N = 90) = 10.51, p = .03", "χ²(4, N = 90) = 10,51, p = 0,03"),
                   ("F(2, 152) = 8.96, p < .01", "F(2, 152) = 8,96, p < 0,01"),
                   ("r = −.34, p < .01", "r = −0,34, p < 0,01"),
                   ("χ²(78) = 5558.07", "χ²(78) = 5558,07"))

    def test_numbers_that_stand_side_by_side_get_a_semicolon(self):
        self.check(("95% CI [0.87, 7.39]", "95% CI [0,87; 7,39]"),
                   ("95% CI [-.31, -.01], p = .041", "95% CI [-0,31; -0,01], p = 0,041"),
                   ("F(2, 101.68) = 3.08", "F(2; 101,68) = 3,08"),
                   ("1.80, 278.73", "1,80; 278,73"), ("[.45, ∞]", "[0,45; ∞]"),
                   ("means 3.20, 4.50, 2.10.", "means 3,20; 4,50; 2,10."),
                   # A percentage or a letter after the comma: nothing to confuse.
                   ("α = .83, 95% CI [.79, .87], N = 157",
                    "α = 0,83, 95% CI [0,79; 0,87], N = 157"),
                   ("2, 150", "2, 150"), ("[1, 5]", "[1, 5]"))

    def test_other_shapes_the_engine_writes(self):
        self.check((".10–.29 small", "0,10–0,29 small"), ("7.9%", "7,9%"),
                   ("+0.029 | -.054", "+0,029 | -0,054"), ("-2.43e-04", "-2,43e-04"),
                   ("1.5 × IQR.", "1,5 × IQR."), ("O = 30\nE = 32.1", "O = 30\nE = 32,1"),
                   ("W 16., 50. un 84. procentiles", "W 16., 50. un 84. procentiles"),
                   ("seed 20261103", "seed 20261103"), ("156/160", "156/160"))

    def test_the_english_thousands_comma_does_not_turn_into_a_decimal_one(self):
        self.check(("1,999 resamples", "1999 resamples"),
                   ("10,000 and 1,234,567.8", "10\u00a0000 and 1\u00a0234\u00a0567,8"),
                   ("N = 12345", "N = 12345"))

    def test_what_only_looks_like_a_number_is_left(self):
        for text in ("numpy 2.5.4", "22.12.2026", "2026-12-22 06:43", "study_2.5.csv", "2.5.csv",
                     "Q1.5", "item_3.2b", "(Stage 36.3)", "https://apefo.ltd/v1.2",
                     "10.1037/0033-2909.112.1.155", "sha 613f20b7f57c", "Hayes, 2022", "", "—"):
            with self.subTest(text):
                self.assertEqual(comma(text), text)

    def test_the_researchers_names_stay(self):
        style = comma.naming("dose 1.5 mg", {"group": ["pH 7.4", "0.5"]}, None)
        self.assertEqual(style("dose 1.5 mg: 3.2; pH 7.4: .5"), "dose 1.5 mg: 3,2; pH 7.4: 0,5")
        self.assertEqual(style("overdose 1.5 mg"), "overdose 1,5 mg", "a whole name only")
        self.assertEqual(style("dose 1.5\nmg, 2.5"), "dose 1.5\nmg, 2,5", "wrapped in a figure")
        self.assertEqual(style("0.5 | 0.55"), "0,5 | 0,55", "a label that is a number is one")

    def test_the_programs_notation_changes_nothing(self):
        text = "p = .013, 95% CI [0.87, 7.39], 1,999 resamples"
        self.assertIs(PROGRAM(text), text)
        self.assertIs(NumberStyle(POINT, ("a",))(text), text)
        self.assertIsNone(comma(None))
        self.assertEqual([usual(language) for language in ("en", "lv", "ru")],
                         [POINT, COMMA, COMMA])


@lru_cache(maxsize=1)
def every_run():
    """(name, run) of every method; also what ``test_result_language`` reads."""
    runs = []
    for language in ("en", "lv", "ru"):
        session = prepare(ResearchSession())
        session.language = language
        for key, roles, options in JOBS:
            # Only these write their texts in the interface's language.
            if language != "en" and key not in ("moderation", "batch_groups"):
                continue
            run = calculate(session, key, roles, options)[0]
            runs.append((f"{key} {options} {language}", run))
            if key == "omnibus" and language == "en":
                runs.append((f"posthoc {options}", analysis_runs.run_posthoc(run)))
    return tuple(runs)


class EveryMethodTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = every_run()

    def test_every_method_is_here(self):
        self.assertEqual({key for key, _, _ in JOBS}, set(METHODS))

    def test_every_text_says_the_same_numbers_and_no_point_is_left(self):
        read = decimals = 0
        for name, run in self.runs:
            for text in strings(run):
                written = comma(text)
                self.assertEqual(read_point(text), read_comma(written), (name, text[:300]))
                left = A_POINT.search(MILESTONE.sub("", written))
                self.assertIsNone(left, (name, left and written[:300]))
                read += len(read_point(text))
                decimals += len(A_POINT.findall(text))
        self.assertGreater(read, 5000, "the texts were really read")
        self.assertGreater(decimals, 3000)

    def test_a_figure_drawn_again_is_the_same_picture(self):
        for name, run in self.runs:
            with self.subTest(name):
                self.assertEqual(run.draw is None, run.png is None)
                if run.png is not None:
                    self.assertEqual(run.draw(), run.png)

    def test_a_figure_with_a_comma_has_no_point_and_the_same_axes(self):
        from matplotlib.text import Text

        seen, rewrite = [], figure_numbers.rewrite

        def look(figure, style):
            limits = [(axes.get_xlim(), axes.get_ylim()) for axes in figure.axes]
            rewrite(figure, style)
            figure.canvas.draw()                    # the tick labels are made here
            self.assertEqual([(axes.get_xlim(), axes.get_ylim()) for axes in figure.axes], limits)
            seen.append([text.get_text() for text in figure.findobj(Text)])

        commas = 0
        with mock.patch.object(figure_numbers, "rewrite", look):
            for name, run in self.runs:
                if run.png is None:
                    continue
                seen.clear()
                with figure_numbers.written(comma):
                    png = run.draw()
                self.assertEqual(len(seen), 1, name)
                self.assertEqual([t for t in seen[0] if A_POINT.search(t)], [], name)
                found = [t for t in seen[0] if re.search(r"\d,\d", t)]
                self.assertEqual(png != run.png, bool(found), (name, found))
                commas += len(found)
        self.assertGreater(commas, 200)
        self.assertEqual(self.runs[0][1].draw(), self.runs[0][1].png, "and back again")


def document_texts(path) -> list[str]:
    document = Document(path)
    return [p.text for p in document.paragraphs] + [
        cell.text for table in document.tables for row in table.rows for cell in row.cells]


def pictures(path) -> list[bytes]:
    with zipfile.ZipFile(path) as package:
        return [package.read(name) for name in sorted(package.namelist())
                if name.startswith("word/media/")]


REPORT_JOBS = [job for job in JOBS if job[0] in (
    "item_diagnostics", "chi", "moderation", "batch_correlation")] + [
    ("groups", {"outcome": "exam_2", "group": "course_format"}, {"method": "welch"})]
QUESTION = "Vai 2.5 stundas ir par maz?"
NOTE = "Starpība 4.13 ir liela; sk. 2.1. sadaļu."
TITLE = "Pētījums 1.5"


class ReportCase(unittest.TestCase):
    def workspace(self, language="lv", root=None, jobs=REPORT_JOBS, project=TITLE):
        ws = Workspace(language=language, root=root)
        self.addCleanup(ws.close)
        if project:
            ws.app.projects.create(project)
            ws.app.projects.set_research_question(QUESTION)
        session = prepare(ws.app.session)
        for key, roles, options in jobs:
            run, chosen, confirms = calculate(session, key, roles, options)
            entry = session.add_result(run, method=key, roles=roles, options=chosen,
                                       confirms=confirms)
            session.toggle_report(entry.id)
        if jobs:
            session.set_note(session.results[-1].id, NOTE)
        ws.app.navigate("reports")
        return ws

    def word(self, ws):
        ws.click("reports-export-docx")
        return ws.saved[-1]


class ReportTests(ReportCase):
    def test_a_latvian_report_has_a_decimal_comma_everywhere(self):
        ws = self.workspace()
        self.assertEqual(ws.find("reports-numbers", ft.Dropdown).value, COMMA)
        path = self.word(ws)
        written, drawn = document_texts(path), pictures(path)
        ws.choose("reports-numbers", POINT)
        path = self.word(ws)
        plain, saved = document_texts(path), pictures(path)

        note, two = (rr.text("lv", key) for key in ("numbers_decimals_comma", "numbers_decimals"))
        self.assertIn(f"{note} {two}", written, "the appendix names the notation")
        self.assertIn(two, plain, "and, with a point, the decimals only (D40)")
        self.assertEqual(len(written), len(plain))
        own = 0
        for new, old in zip(written, plain):
            if any(words in old for words in (QUESTION, NOTE, TITLE, "numpy ")):
                self.assertEqual(new, old, "the researcher's words, and versions")
                own += 1
                continue
            self.assertEqual(read_comma(new), read_point(old), old[:300])
            self.assertIsNone(A_POINT.search(MILESTONE.sub("", new)), new[:300])
        self.assertEqual(own, 5, "title, notice, question, note, software")
        text = "\n".join(written)
        for part in ("t(153,72) = 2,50, p = 0,013", "95% TI [0,87; 7,39]", "zem .70"):
            self.assertEqual(part in text, part != "zem .70", part)
        self.assertEqual(len(drawn), len(saved))
        self.assertEqual([entry.run.png for entry in ws.app.session.report_entries()],
                         [entry.run.draw() for entry in ws.app.session.report_entries()],
                         "the results keep their own figures")
        self.assertTrue(any(new != old for new, old in zip(drawn, saved)))
        self.assertNotIn(rr.text("lv", "figure_point"), text, "every figure was drawn again")

    def test_the_preview_is_what_the_text_file_holds(self):
        ws = self.workspace()
        ws.click("reports-export")
        saved = ws.saved[-1].read_text(encoding="utf-8")
        self.assertEqual(ws.find("reports-preview-text").value, saved)
        self.assertIn("p = 0,013", saved)
        ws.type("reports-study-title", "Darbs 2.5")
        self.assertIn("Darbs 2.5\n=========", ws.find("reports-preview-text").value)
        self.assertIn("p = 0,013", ws.find("reports-preview-text").value)
        ws.choose("reports-numbers", POINT)
        self.assertIn("p = .013", ws.find("reports-preview-text").value)

    def test_the_language_decides_until_the_researcher_does(self):
        ws = self.workspace(jobs=REPORT_JOBS[-1:])
        session = ws.app.session

        def shown():
            return ws.find("reports-numbers", ft.Dropdown).value

        ws.choose("reports-language", "en")
        self.assertEqual((shown(), session.report.numbers), (POINT, None))
        ws.choose("reports-numbers", COMMA)
        self.assertEqual((shown(), session.report.numbers), (COMMA, COMMA))
        ws.choose("reports-language", "ru")
        self.assertEqual((shown(), session.report.numbers), (COMMA, COMMA))
        ws.choose("reports-numbers", COMMA)
        self.assertIsNone(session.report.numbers, "what is usual is not kept as a choice")
        ws.choose("reports-language", "en")
        self.assertEqual(shown(), POINT)
        self.assertEqual([o.key for o in ws.find("reports-numbers", ft.Dropdown).options],
                         [POINT, COMMA])

    def test_the_choice_is_kept_with_the_project(self):
        with TemporaryDirectory() as folder:
            ws = self.workspace("en", Path(folder), REPORT_JOBS[-1:])
            project = ws.app.projects.info().id
            self.assertNotIn("numbers", ws.app.projects.project.report_settings())
            ws.choose("reports-numbers", COMMA)
            self.assertEqual(ws.app.projects.project.report_settings()["numbers"], COMMA)
            ws.close()
            again = Workspace(language="en", root=Path(folder))
            self.addCleanup(again.close)
            again.app.projects.open(project)
            again.app.navigate("reports")
            self.assertEqual(again.find("reports-numbers", ft.Dropdown).value, COMMA)

    def test_settings_of_an_older_or_newer_version(self):
        self.assertEqual(ReportSettings(title="A").to_dict(),
                         {"title": "A", "sections_off": [], "language": None})
        self.assertIsNone(ReportSettings.from_dict({"title": "A"}).numbers)
        self.assertIsNone(ReportSettings.from_dict({"numbers": "apostrophe"}).numbers)
        kept = ReportSettings(numbers=COMMA)
        self.assertEqual(ReportSettings.from_dict(kept.to_dict()), kept)

    def test_an_english_report_is_what_it_was(self):
        ws = self.workspace("en")
        inputs = ws.app.pages["reports"].report_inputs()
        self.assertFalse(inputs.numbers.changes)
        self.assertIs(rr.as_written(inputs), inputs)
        entries = ws.app.session.report_entries()
        saved = [entry.run.png for entry in entries]
        self.assertTrue([info.figure for info in inputs.results] == saved)
        asyncio.run(ws.app.pages["reports"].write_figures(inputs))
        # D39: they are drawn for the page, with the words and the numbers they
        # always had (``rewrite`` is not called), and the saved ones stay.
        with mock.patch.object(figure_numbers, "rewrite", side_effect=AssertionError):
            asyncio.run(ws.app.pages["reports"].write_figures(inputs))
        for info, entry in zip(inputs.results, entries):
            self.assertEqual(figure_page.size_of(info.figure)[0], figure_page.WIDTH)
            self.assertFalse(info.figure_kept)
        self.assertTrue([entry.run.png for entry in entries] == saved)
        notes = [item.note for item in rr.plan_report(inputs).section("figures").items]
        self.assertEqual(notes, [figure_page.note_of(info.figure) for info in inputs.results])
        self.assertTrue(any(note.startswith("Note. ") for note in notes), "in English")

    def test_the_bundle_has_the_same_word_report_and_exact_results(self):
        ws = self.workspace(jobs=REPORT_JOBS[-1:])
        ws.click("export-save-reports")
        with zipfile.ZipFile(ws.saved[-1]) as bundle:
            names = bundle.namelist()
            word = next(name for name in names if name.endswith(".docx"))
            with TemporaryDirectory() as folder:
                text = "\n".join(document_texts(bundle.extract(word, folder)))
            manifest = bundle.read("manifest.json").decode("utf-8")
            figure = bundle.read(next(name for name in names if name.startswith("figures/")))
        self.assertIn("t(153,72) = 2,50, p = 0,013", text)
        self.assertIn("2.49957862", manifest, "what a program reads keeps the point")
        self.assertEqual(figure, ws.app.session.results[0].run.png)


class HypothesisTests(unittest.TestCase):
    """The rows of a hypothesis: α, estimates, warnings and checks follow the
    notation; reasons and names are the researcher's."""

    def plan(self, numbers):
        result = rr.EvidenceResult(
            "ρ: stress", "study.csv", "c" * 64, "batch_correlation", {"method": "spearman"},
            "Spearman’s ρ", 2, "holm", estimates=(
                ("ρ: stress – dose 1.5 mg", "-0.33", "[-0.57, -0.07]", "= .011",
                 ("holm", "= .022")),),
            warnings=("Very unequal group sizes: 1.8 times.",), n="55")
        evidence = rr.HypothesisEvidence(1, alpha=0.01, results=(result,), plan_version=2, records=(
            {"id": "r", "kind": "deviation", "at": "2026-01-02T03:04:00+00:00", "plan_version": 2,
             "reason": "Vadītājs ieteica 0.01.", "results_in_project": 1,
             "detail": {"what": "alpha", "from": 0.05, "to": 0.01}},))
        report = rr.plan_report(rr.ReportInputs(
            language="lv", numbers=numbers, evidence={"h": evidence},
            hypotheses=[{"id": "h", "text": "Vairāk nekā 2.5 stundas", "priority": "primary"}]))
        return "\n".join(item.text + "\n" + "\n".join(" | ".join(row) for row in item.rows)
                         for item in report.section("hypotheses").items)

    def test_only_the_engines_numbers_follow(self):
        text = self.plan(comma.naming("dose 1.5 mg"))
        for part in ("α = 0,01", "0,05", "dose 1.5 mg = -0,33", "[-0,57; -0,07]", "0,011", "0,022",
                     "1,8 times", "Vairāk nekā 2.5 stundas", "Vadītājs ieteica 0.01."):
            self.assertIn(part, text)
        plain = self.plan(PROGRAM)
        for part in ("α = 0.01", "0.05", "dose 1.5 mg = -0.33", "[-0.57, -0.07]", ".011", ".022"):
            self.assertIn(part, plain)

    def test_the_reports_own_threshold_is_written_like_the_rest(self):
        info = rr.ResultInfo(1, "Skala", "alpha", "Cronbach’s α = .62", rows=(
            type(calculate(prepare(ResearchSession()), "alpha", {"items": STRESS}, {})[0]
                 .evidence().rows[0])("Cronbach’s α", ".62"),), dataset_sha="a" * 64)
        for numbers, value, limit in ((comma, "0,62", "0,70"), (PROGRAM, ".62", ".70")):
            for language in ("en", "lv", "ru"):
                plan = rr.plan_report(rr.ReportInputs(language=language, numbers=numbers,
                                                      results=[replace(info)]))
                warning = next(i.text for i in plan.section("reliability").items
                               if i.kind == "warning")
                self.assertIn(value, warning)
                self.assertIn(limit, warning)
                self.assertIn(limit, plan.section("limitations").items[0].text)


class FigureTests(ReportCase):
    def test_a_project_opened_again_draws_its_figures_with_a_comma(self):
        with TemporaryDirectory() as folder:
            ws = self.workspace(root=Path(folder))
            project = ws.app.projects.info().id
            first = ws.app.pages["reports"].report_inputs()
            asyncio.run(ws.app.pages["reports"].write_figures(first))
            ws.close()
            again = Workspace(language="en", root=Path(folder))     # another interface language
            self.addCleanup(again.close)
            again.app.projects.open(project)
            again.app.navigate("reports")
            again.choose("reports-language", "lv")      # D35: its words are in the figures too
            entries = again.app.session.report_entries()
            self.assertEqual({entry.run.draw for entry in entries}, {None})
            inputs = again.app.pages["reports"].report_inputs()
            asyncio.run(again.app.pages["reports"].write_figures(inputs))
            self.assertEqual([sha256(info.figure).hexdigest() for info in inputs.results],
                             [sha256(info.figure).hexdigest() for info in first.results])
            self.assertFalse(any(info.figure_kept for info in inputs.results))
            self.assertEqual([entry.stale_reasons for entry in entries], [()] * len(entries))

    def test_a_figure_that_cannot_be_drawn_again_is_kept_and_says_so(self):
        ws = self.workspace(jobs=REPORT_JOBS[-1:])
        entry = ws.app.session.results[0]
        entry.run = replace(entry.run, draw=None)
        page = ws.app.pages["reports"]
        for cause in (mock.patch.object(ws.app.projects, "recalculation", return_value=None),
                      mock.patch("project_session.recalculate", return_value=None),
                      mock.patch("project_session.recalculate",
                                 return_value=replace(entry.run, report="Another report."))):
            with cause:
                inputs = page.report_inputs()
                asyncio.run(page.write_figures(inputs))
            self.assertEqual(inputs.results[0].figure, entry.run.png)
            note = rr.plan_report(inputs).section("figures").items[0].note
            self.assertEqual(note, rr.text("lv", "figure_point"))
            self.assertEqual(entry.stale_reasons, (), "nothing is reported on the result")

    def test_a_chart_of_chart_studio_keeps_the_researchers_words(self):
        ws = self.workspace(jobs=[("correlation", {"x": "stress", "y": "exam_2"},
                                   {"method": "pearson"})])
        entry = ws.app.session.results[0]
        state = ws.app.pages["charts"].state(entry)
        spec = replace(state.view, title="Doza 1.5 mg", x_label="Stress (0.5–5.0)")
        state.views[state.active] = spec
        state.report = state.active
        plain, title, note = state.report_figure()
        seen, rewrite = [], figure_numbers.rewrite

        def look(figure, style):
            from matplotlib.text import Text

            rewrite(figure, style)
            figure.canvas.draw()
            seen.extend(text.get_text() for text in figure.findobj(Text))

        with mock.patch.object(figure_numbers, "rewrite", look):
            drawn, new_title, new_note = state.report_figure(comma)
        self.assertEqual((title, new_title), ("Doza 1.5 mg", "Doza 1.5 mg"))
        self.assertIn("Stress (0.5–5.0)", seen)
        self.assertEqual([t for t in seen if A_POINT.search(t) and t != "Stress (0.5–5.0)"], [])
        self.assertNotEqual(drawn, plain)
        self.assertEqual(read_point(note), read_comma(new_note))
        self.assertEqual(state.report_figure()[0], plain, "the chart itself is as it was")
        info = rr.result_info(entry, numbers=comma)
        self.assertEqual((info.figure, info.figure_title, info.figure_note),
                         (drawn, new_title, new_note))


class TextTests(unittest.TestCase):
    def test_the_choice_shows_the_two_notations_in_three_languages(self):
        for value in T["reports.numbers.point"]:
            self.assertIn(".013", value)
            self.assertNotIn("0,013", value)
        for value in T["reports.numbers.comma"]:
            self.assertIn("0,013", value)
        for language in ("en", "lv", "ru"):
            for key in ("numbers_comma", "figure_point"):
                self.assertTrue(rr.text(language, key))


if __name__ == "__main__":
    unittest.main()
