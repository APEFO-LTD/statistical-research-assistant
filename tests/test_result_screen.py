"""D36: a result on screen is in the language of the interface, as its report is.

* Every page that shows a result shows its texts, tables, estimates, checks and
  figure in Latvian or Russian, with the same numbers and names, and calls the
  result by one name.
* What the program keeps, compares, sends or gives to another program stays as
  the engine wrote it: the project, the checks marked as reviewed, the request
  to an AI provider, the results workbook.
* The text, the Word draft and the figure of one result are saved as the page
  shows them, and no caption of a chart is cut through a line.

Synthetic data only.
"""

from __future__ import annotations

import asyncio
from collections import Counter
from dataclasses import replace
from io import BytesIO
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("MPLBACKEND", "Agg")

from docx import Document  # noqa: E402
import flet as ft  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import apa_figures  # noqa: E402
import figure_numbers  # noqa: E402
import figure_page  # noqa: E402
import image_clipboard  # noqa: E402
from interpretation_docx import build_apa_docx  # noqa: E402
import report_tables as rt  # noqa: E402
import research_report as rr  # noqa: E402
from result_language import Wording  # noqa: E402
from test_number_style import (  # noqa: E402
    COMMA, JOBS, calculate, document_texts, every_run, prepare, read_comma, read_point,
)
from test_result_language import LANGUAGES, NAMES, english_in, latin_in, wording  # noqa: E402
from workspace_components import label_of  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
import workspace_methods as wm  # noqa: E402
from workspace_methods import METHODS, default_options, required_confirmations  # noqa: E402
from workspace_state import ResearchSession  # noqa: E402
from workspace_text import label as engine_label, t  # noqa: E402

NOTE = "My own words: the mean is 2.5 and the group is small."
# What a page says of the program, not of the result, and the titles of sources.
TECHNICAL = re.compile(r"analysis_runs · \w+|API|https?://\S+|\b(?:PNG|TXT|Word|study\.csv)\b")
SOURCE = ("Zinātniskais avots:", "Научный источник:")


def jobs():
    """(method, roles, options, run calculated in an English interface)."""
    runs = iter([run for name, run in every_run() if not name.endswith(LANGUAGES)])
    for key, roles, options in JOBS:
        chosen = {**default_options(METHODS[key]), **options}
        yield key, roles, chosen, next(runs)
        if key == "omnibus":
            yield "posthoc", roles, chosen, next(runs)


def add(session, key, roles, options, run):
    given = required_confirmations(METHODS["omnibus" if key == "posthoc" else key], options)
    return session.add_result(run, [c.label for c in given], method=key, roles=roles,
                              options=options, confirms={c.key: True for c in given})


def texts(ws, root=None):
    """Every text a page shows or a screen reader reads, but what a person typed."""
    for control in ws.controls(root):
        for name in ("value", "label", "tooltip", "semantics_label"):
            value = getattr(control, name, None)
            if isinstance(value, str) and not (
                    name == "value" and isinstance(control, (ft.TextField, ft.Dropdown))):
                yield from value.splitlines()
        for option in getattr(control, "options", None) or ():
            yield from (getattr(option, "text", None) or "").splitlines()


class ScreenCase(unittest.TestCase):
    def workspace(self, language="lv", only=(), root=None, project="", width=1440):
        """A workspace with the results of the methods ``only`` (all without it)."""
        ws = Workspace(width, language=language, root=root)
        self.addCleanup(ws.close)
        if project:
            ws.app.projects.create(project)
        session = prepare(ws.app.session)
        for key, roles, options, run in jobs():
            if not only or key in only:
                add(session, key, roles, options, run)
        return ws

    def show(self, ws, entry, view="summary", depth="student"):
        page = ws.app.pages["results"]
        page._viewed.add(entry.id)
        page.view, page.depth = view, depth
        page.opened.add(f"interpretation-{entry.id}")
        ws.app.session.selected_result = entry.id
        ws.app.navigate("results")
        return page

    def text(self, ws, data):
        return ws.find(data, ft.Text).value


class PageTests(ScreenCase):
    def test_no_result_leaves_english_on_the_page(self):
        """Every method in every view; Russian shows a single Latin word too."""
        for language, views in (("ru", None), ("lv", ("summary", "tables"))):
            ws, seen = self.workspace(language), 0
            for entry in ws.app.session.results:
                page = ws.app.pages["results"]
                for depth, view in [("professor", "summary")] + [
                        ("student", view) for view in views or page.VIEWS]:
                    self.show(ws, entry, view, depth)
                    for line in texts(ws, ws.find(f"result-detail-{entry.id}")):
                        if line.startswith(SOURCE):
                            continue
                        line, seen = TECHNICAL.sub(" ", line), seen + 1
                        self.assertIsNone(english_in(line), (entry.method, view, depth))
                        if language == "ru":
                            self.assertIsNone(latin_in(line), (entry.method, view, depth))
                self.assertEqual(list(ws.app.session.words(entry).unknown), [], entry.method)
            self.assertGreater(seen, 5000)

    def test_what_the_program_writes_beside_a_result(self):
        """The marker of prepared data, a hypothesis' α, a scale's coefficients
        and the column of p, which needs no equals sign (D35)."""
        import research_workflow as rw
        from workspace_hypotheses import hypothesis_line

        for language, marker in (("lv", "(sagatavota)"), ("ru", "(подготовленная)")):
            ws = self.workspace(language, ("groups", "batch_correlation"))
            session, entry = ws.app.session, ws.app.session.results[-1]
            session.source_name = "study.csv (prepared)"
            for item in session.results:
                item.dataset = session.source_name
                session.toggle_report(item.id)
            for place in ("home", "data", "results", "reports"):
                if place == "results":
                    self.show(ws, entry, "provenance")
                else:
                    ws.app.navigate(place)
                shown = "\n".join(texts(ws))
                self.assertIn(f"study.csv {marker}", shown, place)
                self.assertNotIn("prepared", shown, place)
            self.assertNotIn("(prepared)", session.combined_report(numbers=session.words(entry)))
            self.show(ws, entry, "tables")
            shown = "\n".join(texts(ws, ws.find("result-table")))
            self.assertRegex(shown, r"(?m)^0,\d{3}$")
            self.assertNotRegex(shown, r"(?m)^= ")
            line = hypothesis_line(ws.app.ui, 1, "primary", "two-sided", 0.05, session.number)
            self.assertTrue(line.endswith("α = 0,05"), line)
            check = rw.Check("H-ALPHA", "warning", "open", "check.alpha",
                             {"plan": 0.05, "analysis": 0.01})
            line = rw.check_message(check, language, session.number)
            self.assertIn("α = 0,05", line)
            self.assertIn("α = 0,01", line)
            self.assertEqual(session.number(".83"), "0,83")
        session = ResearchSession()
        self.assertEqual((session.number(".83"), session.number("0.05")), (".83", "0.05"))

    def test_the_numbers_on_the_page_are_the_engines(self):
        for language in LANGUAGES:
            ws = self.workspace(language, ("groups", "regression", "batch_groups", "mediation"))
            for entry in ws.app.session.results:
                self.show(ws, entry, "report")
                self.assertEqual(Counter(read_comma(self.text(ws, "result-report"))),
                                 Counter(read_point(entry.run.report)), entry.method)
                self.assertEqual(Counter(read_comma(self.text(ws, "result-answer"))),
                                 Counter(read_point(entry.run.interpretation or entry.run.summary)))
                rows = entry.run.evidence().rows[:6]
                shown = list(texts(ws, ws.find("result-estimates")))
                for row in rows:
                    for value in (row.estimate, row.ci, row.p, row.p_adjusted):
                        if value != "Not calculated":
                            self.assertTrue(any(ws.app.session.words(entry).cell(value) in text
                                                for text in shown), (entry.method, value))

    def test_an_english_page_shows_the_engines_own_text(self):
        ws = self.workspace("en", ("groups", "item_diagnostics", "batch_correlation", "moderation"))
        for entry in ws.app.session.results:
            run = entry.run
            self.show(ws, entry, "report")
            self.assertEqual(self.text(ws, "result-title"), run.title)
            self.assertEqual(self.text(ws, "result-report"), run.report)
            self.assertEqual(self.text(ws, "result-answer"), run.interpretation or run.summary)
            self.show(ws, entry, "tables")
            shown = set(texts(ws, ws.find("result-table")))
            for table in run.tables:
                self.assertLessEqual({table.title, *(c for c in table.columns if c != "Sig."),
                                      *(str(cell) for row in table.rows for cell in row)},
                                     shown | {""})
            self.assertEqual(ws.app.pages["results"].complete_report(entry).split("\n\n---\n")[0],
                             run.report)
            self.assertEqual(ws.page.tasks, [], "nothing is drawn again")

    def test_a_result_calculated_in_another_language_follows_the_page(self):
        """Batches and path models write their text in the language the program has."""
        english = calculate(prepare(ResearchSession()), *self.batch())[0]
        session = prepare(ResearchSession())
        session.language = "lv"
        run, options, _ = calculate(session, *self.batch())
        self.assertNotEqual(run.interpretation, english.interpretation)
        ws = self.workspace("en", ("chi",))
        entry = add(ws.app.session, self.batch()[0], self.batch()[1], options, run)
        self.show(ws, entry, "report")
        self.assertEqual(self.text(ws, "result-answer"), english.interpretation)
        self.assertEqual(self.text(ws, "result-report"), english.report)
        self.assertEqual(entry.run.interpretation, run.interpretation, "kept as it was written")

    @staticmethod
    def batch():
        return "batch_groups", {"group": "faculty", "outcomes": ["exam_1", "exam_2"]}, {}

    def test_the_page_says_what_the_report_will_say(self):
        ws = self.workspace("lv", ("groups", "omnibus", "posthoc", "batch_correlation"))
        session, reports = ws.app.session, ws.app.pages["reports"]
        for entry in session.results:
            session.toggle_report(entry.id)
        ws.app.navigate("reports")
        report = reports.report_text()
        plan = rr.plan_report(reports.report_inputs())
        tables = [item for section in plan.sections for item in section.items
                  if item.kind == "table"]
        for entry in session.results:
            self.show(ws, entry, "report")
            self.assertIn(self.text(ws, "result-report").strip(), report)
            self.assertIn(self.text(ws, "result-title"), report)
            words = session.words(entry)
            for table in entry.run.tables:
                title, columns, rows = words.table(table.title, table.columns, table.rows)
                kept = [rt.ReportTable(item.title, item.columns, item.rows) for item in tables
                        if item.title == title]
                if entry.method != "posthoc":
                    self.assertIn((columns, rows), [(t.columns, t.rows) for t in kept], title)
                    continue
                # D38: the text of the engine says more of the same pairs, and the
                # report has that table once: its differences, intervals and p.
                (written,) = [t for t in kept if rt._same(t, rt.ReportTable(title, columns, rows))]
                self.assertLessEqual(set(list(zip(*rows))[1:-1]),        # without *Significant*
                                     set(list(zip(*written.rows))[1:]), written.columns)

    def test_the_numbers_follow_the_report_when_it_is_in_the_same_language(self):
        ws = self.workspace("lv", ("groups",))
        session, entry = ws.app.session, ws.app.session.results[0]
        for settings, shown in ((dict(), "p = 0,013"), (dict(numbers="point"), "p = .013"),
                                (dict(language="lv", numbers="point"), "p = .013"),
                                # An English report writes its numbers its own way.
                                (dict(language="en"), "p = 0,013"),
                                (dict(language="ru", numbers="point"), "p = 0,013")):
            session.update_report(**{"language": None, "numbers": None, **settings})
            self.show(ws, entry, "report")
            self.assertIn(shown, self.text(ws, "result-report"), settings)
        ws.app.set_language("en")
        session.update_report(language=None, numbers="comma")
        self.show(ws, entry, "report")
        self.assertIn("p = 0,013", self.text(ws, "result-report"))
        self.assertIn("A two-sided Welch’s", self.text(ws, "result-report"))

    def test_a_result_has_one_name_on_every_page(self):
        ws = self.workspace("lv", ("groups", "batch_groups", "chi"), project="Fictional study")
        session = ws.app.session
        names = {entry.id: session.result_title(entry) for entry in session.results}
        self.assertEqual(names[1], "Hī kvadrāta neatkarības tests")
        for entry in session.results:
            session.toggle_report(entry.id)
            self.assertIsNone(english_in(names[entry.id]))
        found = {}
        for page in ("results", "reports", "project", "charts", "analyze"):
            ws.app.navigate(page)
            found[page] = "\n".join(texts(ws))
        ws.app.pages["analyze"].mode = "all"
        ws.app.navigate("analyze")
        found["recent"] = "\n".join(texts(ws))
        compact = self.workspace("lv", ("groups", "batch_groups", "chi"), width=700)
        compact.app.navigate("results")
        found["compact"] = "\n".join(texts(compact))
        from workspace_palette import CommandPalette

        commands = CommandPalette(ws.app).commands()
        found["palette"] = "\n".join(command.label for command in commands)
        self.assertEqual({c.words for c in commands if c.id.startswith("result-")},
                         {entry.run.title for entry in session.results}, "found in English too")
        # Analyze names the last result of each method, and only in All methods.
        newest = {entry.method: entry for entry in session.results}.values()
        for page, text in found.items():
            for entry in newest if page == "recent" else session.results:
                if page != "analyze":
                    self.assertIn(names[entry.id], text, page)
                self.assertNotIn(entry.run.title, text, page)

    def test_an_analysis_is_called_the_same_in_every_language(self):
        """The program names a task when it runs, in the language it has then."""
        from research_workflow import task_title
        from workspace_state import ResearchTask

        ws = self.workspace("en", ("batch_groups",))
        session = ws.app.session
        roles, options = session.results[0].roles, session.results[0].options
        named = {language: task_title(language, "batch_groups", roles, options)
                 for language in ("en", *LANGUAGES)}
        task = session.save_task(ResearchTask("t1", named["en"], "compare", {}, "batch_groups",
                                              dict(options)))
        session.results[0].task_id = "t1"
        for language in ("lv", "ru", "en"):
            ws.app.set_language(language)
            self.assertEqual(session.task_name(task), named[language])
            ws.app.navigate("analyze")
            self.assertTrue(ws.has_text(named[language]) or named[language] in "\n".join(texts(ws)))
        task.title = "My own name"
        self.assertEqual(session.task_name(task), "My own name")
        session.results.clear()
        task.title = named["en"]
        ws.app.set_language("lv")
        self.assertEqual(session.task_name(task), named["en"], "not known to be the program's")

    def test_the_provenance_names_everything_that_was_chosen(self):
        """docs D55: an event, a reference category and a typed value have no
        list of choices, and the page left them empty ("Reference categories = ;")."""
        chosen = ("one_sample", "one_proportion", "two_proportions", "goodness_of_fit", "mcnemar",
                  "partial_correlation", "logistic_model", "factorial", "correlation_table",
                  "multiple_response", "paired", "linear_model")
        ws = self.workspace("ru", chosen)
        seen = set()
        for entry in ws.app.session.results:
            self.show(ws, entry, "provenance")
            shown = next(text for text in texts(ws, ws.find("result-provenance"))
                         if text.startswith(engine_label("ru", METHODS[entry.method].title)))
            with self.subTest(entry.method):
                self.assertNotRegex(shown, r"[=:] *(;|$)")
                seen.add(entry.method)
                for name, code in wm.read_references((entry.options or {}).get("references")).items():
                    self.assertIn(f"{name} = {code}", shown)
                for key in ("event", "category", "squares"):
                    option = next((o for o in METHODS[entry.method].options if o.key == key), None)
                    if option and entry.options.get(key):
                        value = dict(option.choices).get(entry.options[key], entry.options[key])
                        self.assertIn(f"{engine_label('ru', option.label)} = {engine_label('ru', value)}", shown)
        self.assertEqual(seen, set(chosen))

    def test_a_category_of_the_data_is_no_word_of_the_program(self):
        event = next(o for o in METHODS["logistic_model"].options if o.key == "event")
        centre = next(o for o in METHODS["logistic_model"].options if o.key == "center")
        self.assertEqual(rr.option_value("lv", event, "Yes"), "Yes", "a category of the researcher's")
        self.assertEqual(rr.option_value("lv", centre, "yes"), "Jā")
        self.assertIn("= Yes", rr.calculation("lv", "logistic_model", {"event": "Yes"}))

    def test_methods_and_confirmations_are_in_the_language_of_the_page(self):
        ws = self.workspace("lv", ("paired",))
        entry = ws.app.session.results[0]
        self.show(ws, entry, "provenance")
        shown = "\n".join(texts(ws, ws.find("result-provenance")))
        self.assertIn(engine_label("lv", METHODS["paired"].title), shown)
        self.assertTrue(entry.confirmations)
        for given in entry.confirmations:
            self.assertIn(engine_label("lv", given), shown)
            self.assertNotIn(given, shown)
        page = ws.app.pages["analyze"]
        for language in LANGUAGES:
            ws.app.set_language(language)
            page.mode, page.method = "all", None
            ws.app.navigate("analyze")
            for key, spec in METHODS.items():
                for text in (spec.title, spec.summary):
                    self.assertNotEqual(engine_label(language, text), text, key)
                card = "\n".join(texts(ws, ws.find(f"method-{key}")))
                self.assertIn(engine_label(language, spec.title), card)
                self.assertIsNone(english_in(card), key)
        # A method is found by its English name too, as SPSS and textbooks call it.
        page.search = "wilcoxon"
        ws.app.navigate("analyze")
        ws.find("method-paired")
        page.search = "уилкоксон"
        ws.app.navigate("analyze")
        ws.find("method-paired")

    def test_the_batch_card_of_analyze(self):
        ws = self.workspace("lv", ("batch_correlation",))
        session, page = ws.app.session, ws.app.pages["analyze"]
        from workspace_state import ResearchTask

        entry = session.results[0]
        session.save_task(ResearchTask("t1", "x", "relate", {}, "batch_correlation",
                                       dict(entry.options)))
        entry.task_id = page.task_id = "t1"
        page.mode, page.goal = "guided", "relate"
        ws.app.navigate("analyze")
        shown = "\n".join(texts(ws, ws.find("task-result")))
        self.assertIsNone(english_in(shown))
        self.assertIn(session.result_title(entry), shown)
        self.assertIn("95% TI", shown)
        self.assertNotRegex(shown, r"(?<![\d.])\.\d")


class KeptTests(ScreenCase):
    """What another part of the program reads is not translated."""

    def test_a_check_is_kept_as_the_engine_names_it(self):
        ws = self.workspace("lv", ("groups",))
        session, entry = ws.app.session, ws.app.session.results[0]
        checks = entry.run.evidence().assumptions
        self.show(ws, entry, "checks")
        box = ws.find("review-0", ft.Checkbox)
        self.assertEqual(label_of(box), session.words(entry)(checks[0]))
        self.assertIsNone(english_in(label_of(box)))
        ws.check("review-0")
        self.assertEqual(entry.reviewed, frozenset({checks[0]}))
        for language, name in (("ru", session), ("en", session)):
            ws.app.set_language(language)
            self.show(ws, entry, "checks", "professor")
            self.assertTrue(ws.find("review-0", ft.Checkbox).value)
            self.assertFalse(ws.find("review-1", ft.Checkbox).value)
            unread = self.text(ws, "result-interpretation")
            self.assertNotIn(name.words(entry)(checks[0]), unread)
            self.assertIn(name.words(entry)(checks[1]), unread)

    def test_a_project_keeps_the_engines_text(self):
        with TemporaryDirectory() as folder:
            ws = self.workspace("lv", ("groups", "chi"), root=Path(folder), project="Fictional")
            entry = ws.app.session.results[-1]
            asyncio.run(ws.app.pages["results"].draw_figure(entry))
            self.assertIsNotNone(entry.drawn[1])
            self.show(ws, entry)
            project = ws.app.projects.project
            saved = [project.run(e.record_id) for e in ws.app.session.results]
            for record, kept in zip(saved, ws.app.session.results):
                self.assertEqual((record.title, record.report, record.summary),
                                 (kept.run.title, kept.run.report, kept.run.summary))
                self.assertEqual(project.figure(record), kept.run.png)

    def test_a_reopened_project_knows_its_groups_from_the_words_of_the_program(self):
        """"on site" holds a word the engine uses; a reopened project did not
        say that it is a group, and two lines of its result stayed in English."""
        with TemporaryDirectory() as folder:
            ws = self.workspace("en", ("groups", "omnibus", "chi"), root=Path(folder),
                                project="Fictional")
            project = ws.app.projects.info().id
            ws.app.session.toggle_report(next(
                e.id for e in ws.app.session.results if e.method == "groups"))
            groups = [e.provenance["groups"] for e in ws.app.session.results]
            self.assertIn("on site", str(groups))
            self.assertEqual([run.provenance.get("groups") for run in
                              ws.app.projects.project.runs()], groups)
            ws.app.projects.close()
            for language in LANGUAGES:
                again = Workspace(1440, language=language, root=Path(folder))
                self.addCleanup(again.close)
                again.app.projects.open(project)
                session = again.app.session
                for earlier in (False, True):              # saved by an earlier version
                    for entry in session.results:
                        self.assertTrue(entry.restored)
                        if earlier:
                            entry.wording = None
                            del entry.provenance["groups"]
                        self.show(again, entry, "report")
                        shown = self.text(again, "result-report")
                        for line in shown.splitlines():
                            self.assertIsNone(english_in(line), (entry.method, earlier))
                        self.assertEqual(list(session.words(entry).unknown), [])
                        self.assertEqual(entry.run.report.count("on site"), shown.count("on site"))
                    self.assertIn("on site", again.app.pages["reports"].wording().names)
                # Neither kept nor in the data: the sentence stays as it is.
                entry = next(e for e in session.results if e.method == "groups")
                entry.wording, entry.labels, session.df = None, (), None
                line = next(x for x in entry.run.report.splitlines() if "comparing on site" in x)
                self.assertIn("comparing on site and online yielded", session.words(entry)(line))
                self.assertEqual(list(session.words(entry).unknown), [line])

    def test_the_request_to_an_ai_provider_is_the_same_in_every_language(self):
        import ai_assist

        said = []
        for language in ("en", "lv"):
            ws = self.workspace(language, ("groups",))
            entry = ws.app.session.results[0]
            self.show(ws, entry, "tables")
            entry.created = None
            result = ai_assist.describe_result(
                entry, parts=ai_assist.TASK_SPECS["interpretation"].parts, reviewed=set(),
                results_in_session=1)
            said.append(str(result))
        self.assertEqual(said[0], said[1])

    def test_the_results_workbook_is_the_same_in_every_language(self):
        import export_bundle

        ws = self.workspace("lv", ("groups", "omnibus"))
        before = export_bundle.results_sheets(ws.app.session.results)
        for entry in ws.app.session.results:
            self.show(ws, entry, "tables")
        self.assertEqual(str(export_bundle.results_sheets(ws.app.session.results)), str(before))
        self.assertIn("Independent-group comparison", str(before))


class FigureTests(ScreenCase):
    def drawn(self, ws):
        """The pictures the page shows."""
        return [c.src for c in ws.controls(ws.find("result-figure")) if isinstance(c, ft.Image)]

    def pending(self, ws):
        return [(handler, args) for handler, args, _ in ws.page.tasks
                if getattr(handler, "__name__", "") == "_draw_and_show"]

    def test_a_new_result_comes_with_a_figure_in_the_language_of_the_page(self):
        ws = self.workspace("lv", ("chi",))
        page = ws.app.pages["analyze"]
        page.mode, page.method = "all", "groups"
        page.form_roles = {"outcome": "exam_2", "group": "course_format"}
        page.form_options = {**default_options(METHODS["groups"]), "method": "welch"}
        ws.app.navigate("analyze")
        for control in ws.find_all("form-confirm-"):
            ws.check(control.data)
        ws.click("form-run")
        entry = ws.app.session.results[-1]
        self.assertEqual((ws.app.route, entry.method), ("results", "groups"))
        words = ws.app.session.words(entry)
        with figure_numbers.written(words):
            wanted = entry.run.draw()
        self.assertEqual(self.drawn(ws), [apa_figures.screen_figure_png(wanted, "groups")])
        self.assertNotEqual(wanted, entry.run.png, "the project keeps the engine's figure")
        self.assertEqual(self.pending(ws), [])

    def test_a_figure_is_drawn_again_in_the_background(self):
        ws = self.workspace("lv", ("correlation",))
        entry = ws.app.session.results[0]
        self.show(ws, entry)
        kept = apa_figures.screen_figure_png(entry.run.png, "correlation")
        self.assertEqual(self.drawn(ws), [kept], "the saved one until it is ready")
        self.assertEqual(ws.find_all("result-figure-kept"), [])
        ws.app.render()
        (handler, args), = self.pending(ws)             # asked for once
        ws.page.tasks.clear()
        asyncio.run(handler(*args))
        new, = self.drawn(ws)
        self.assertNotEqual(new, kept)
        self.assertEqual(self.pending(ws), [])
        # Another language: drawn again; English: as the engine made it.
        ws.app.set_language("ru")
        (handler, args), = self.pending(ws)
        asyncio.run(handler(*args))
        self.assertNotIn(self.drawn(ws)[0], (new, kept))
        ws.app.set_language("en")
        self.assertEqual(self.drawn(ws), [kept])

    def test_a_result_of_a_project_opened_again(self):
        with TemporaryDirectory() as folder:
            ws = self.workspace("lv", ("groups",), root=Path(folder), project="Fictional")
            first = ws.app.session.results[0]
            asyncio.run(ws.app.pages["results"].draw_figure(first))
            project = ws.app.projects.info().id
            ws.close()
            again = Workspace(language="lv", root=Path(folder))
            self.addCleanup(again.close)
            again.app.projects.open(project)
            entry = again.app.session.results[0]
            self.assertIsNone(entry.run.draw)
            self.show(again, entry)
            (handler, args), = self.pending(again)
            asyncio.run(handler(*args))
            self.assertEqual(entry.drawn[1], first.drawn[1], "the same figure, word for word")
            self.assertEqual(entry.stale_reasons, ())
            self.assertEqual(self.text(again, "result-title"), "Divu neatkarīgu grupu salīdzinājums")

    def test_a_figure_that_cannot_be_drawn_again_says_so(self):
        ws = self.workspace("lv", ("groups",))
        entry = ws.app.session.results[0]
        entry.run = replace(entry.run, draw=None)
        self.show(ws, entry)
        (handler, args), = self.pending(ws)
        asyncio.run(handler(*args))
        self.assertEqual(self.text(ws, "result-figure-kept"), rr.text("lv", "figure_point"))
        self.assertEqual(self.drawn(ws), [apa_figures.screen_figure_png(entry.run.png, "groups")])
        ws.page.tasks.clear()
        ws.app.render()
        self.assertEqual(self.pending(ws), [], "tried once")
        _, writer = ws.app.pages["results"].export_payload(entry, "docx")
        path = writer(ws.root / "draft.docx")
        self.assertIn(rr.text("lv", "figure_point"), "\n".join(document_texts(path)))

    def test_what_is_copied_is_what_is_shown(self):
        for language in ("en", "lv"):
            ws = self.workspace(language, ("groups",))
            entry = ws.app.session.results[0]
            self.show(ws, entry)
            with mock.patch.object(image_clipboard, "copy_png", return_value=image_clipboard
                                   .ClipboardOutcome(True, "windows")) as copy:
                ws.click("result-copy-image")
            self.assertEqual([copy.call_args.args[0]], self.drawn(ws))
            self.assertEqual(entry.drawn is None, language == "en")

    def test_a_language_chosen_while_it_is_drawn(self):
        ws = self.workspace("lv", ("groups",))
        entry, page = ws.app.session.results[0], ws.app.pages["results"]
        redrawn = ws.app.projects.redrawn

        async def slow(*args):
            png = await redrawn(*args)
            ws.app.session.language = "ru"
            return png

        with mock.patch.object(ws.app.projects, "redrawn", slow):
            asyncio.run(page.draw_figure(entry))
        self.assertIsNone(entry.drawn, "a Latvian figure is not taken for a Russian one")


class DrawingTests(unittest.TestCase):
    """Figures are made in threads: a project checks its results while the page
    draws one again. matplotlib's settings belong to the whole program, and 8
    of 84 figures drawn two at once were not the ones drawn alone."""

    def test_one_figure_is_drawn_at_a_time(self):
        from concurrent.futures import ThreadPoolExecutor
        from time import sleep

        from matplotlib.figure import Figure

        save, inside, most = Figure.savefig, [], []

        def slowly(figure, *args, **options):
            inside.append(1)
            most.append(len(inside))
            sleep(0.05)
            try:
                return save(figure, *args, **options)
            finally:
                inside.pop()

        runs = {key: run for key, _, _, run in jobs()
                if key in ("item_diagnostics", "descriptive", "explore", "mediation")}
        self.assertEqual(len(runs), 4)
        alone = {key: run.draw() for key, run in runs.items()}
        with mock.patch.object(Figure, "savefig", slowly), ThreadPoolExecutor(4) as pool:
            drawn = {key: pool.submit(run.draw) for key, run in runs.items() for _ in range(2)}
            drawn = {key: made.result() for key, made in drawn.items()}
        self.assertEqual(set(most), {1})
        self.assertEqual(drawn, alone)

    def test_every_function_that_makes_a_figure_waits_for_the_others(self):
        import ast

        makes = {"savefig", "subplots", "figure", "Figure", "_png", "_build"}
        found = []
        for path in sorted(ROOT.glob("*.py")):
            if path.name in ("analysis_selftest.py", "figure_numbers.py"):
                continue                           # draws a page of text; is the guard itself
            source = path.read_text(encoding="utf-8")
            if "matplotlib" not in source:
                continue
            for node in ast.parse(source).body:
                if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
                    continue
                calls = {getattr(call.func, "attr", getattr(call.func, "id", ""))
                         for call in ast.walk(node) if isinstance(call, ast.Call)}
                if calls & makes:
                    guarded = "alone" in {getattr(d, "id", "") for d in node.decorator_list}
                    found.append((path.name, node.name, guarded))
        self.assertGreater(len(found), 20)
        self.assertEqual([item for item in found if not item[2]], [])


class FileTests(ScreenCase):
    @staticmethod
    def embedded():
        for key, _, _, run in jobs():
            if apa_figures.section_embeds_figure_header(key):
                yield key, run

    def test_a_caption_is_cut_between_its_lines(self):
        """The saved PNG had half a line of the chart's own note under the plot:
        a note has two to four lines, and the cut was at a fixed height. Above
        the plot the underscore of ``exam_2`` was left of the title."""
        import matplotlib

        count = 0
        for key, run in self.embedded():
            for language in ("en", *LANGUAGES):
                # The font of a researcher's computer.
                with matplotlib.rc_context({"font.family": "DejaVu Sans"}), figure_numbers.written(
                        wording(language, NAMES, notation="point" if language == "en" else COMMA)):
                    png = run.draw()
                image = Image.open(BytesIO(png)).convert("RGB")
                blank = apa_figures._blank(image)
                top = apa_figures.embedded_header_rows(image)
                bottom = apa_figures.embedded_note_row(image)
                self.assertTrue(all(blank[top:top + 9]), (key, language))
                self.assertTrue(all(blank[bottom - 4:bottom + 4]), (key, language))
                self.assertFalse(all(blank[bottom:]), "the note is below the cut")
                self.assertLess(image.height - bottom, image.height * .16, (key, language))
                size = Image.open(BytesIO(apa_figures.plot_only(png, key))).size
                self.assertEqual(size, (image.width, bottom - top))
                count += 1
        self.assertGreater(count, 40)

    def test_the_title_and_the_note_of_a_saved_figure_stay_on_the_page(self):
        """A line has 105 letters in English; a Russian one of 105 letters ran
        out of the picture at its right edge."""
        plot = np.full((300, 600, 3), 255, "uint8")
        plot[60:240, 60:540] = 120
        chart = BytesIO()
        Image.fromarray(plot).save(chart, "PNG")
        long = {"ru": "Скорректированные средние подписаны широкими буквами: ЖШЩЮМ. " * 6,
                "lv": "Koriģētie vidējie ar plašiem burtiem: MWMWMW, ģķļņšž. " * 6}
        for language in LANGUAGES:
            words = wording(language, NAMES, notation=COMMA)
            for note in [long[language], *(words(apa_figures.default_section_figure_note(key))
                                           for key in METHODS)]:
                png = apa_figures.make_apa7_export_png(
                    chart.getvalue(), long[language][:210], note=note[:480], words=words, dpi=150)
                ink = (np.asarray(Image.open(BytesIO(png)).convert("L")) < 200).any(axis=0)
                self.assertFalse(ink[int(len(ink) * .955):].any(), (language, note[:60]))
                self.assertFalse(ink[:int(len(ink) * .06)].any())

    def test_a_chart_without_a_caption_of_its_own_is_left_whole(self):
        for key, _, _, run in jobs():
            if key in ("item_diagnostics", "descriptive", "linear_model", "mediation"):
                self.assertEqual(apa_figures.screen_figure_png(run.png, key), run.png)
                # The item chart has a title, without a number: a document or a
                # file gives it another (D37, test_report_layout).
                if key != "item_diagnostics":
                    self.assertIs(apa_figures.plot_only(run.png, key), run.png, key)

    def test_the_exploration_of_a_variable_has_one_figure_number(self):
        """Its chart is "Figure 8", but its section is that of a chart without one."""
        ws = self.workspace("en", ("explore",))
        entry = ws.app.session.results[0]
        self.assertEqual(entry.run.section, "descriptive")
        self.show(ws, entry)
        shown = next(c.src for c in ws.controls(ws.find("result-figure"))
                     if isinstance(c, ft.Image))
        whole = Image.open(BytesIO(entry.run.png))
        self.assertLess(Image.open(BytesIO(shown)).height, whole.height * .95)
        _, writer = ws.app.pages["results"].export_payload(entry, "docx")
        document = Document(str(writer(ws.root / "draft.docx")))
        picture = document.inline_shapes[0]
        self.assertGreater(picture.width / picture.height, whole.width / whole.height * 1.1)

    def test_the_note_belongs_to_the_chart(self):
        note = apa_figures.default_section_figure_note
        self.assertEqual(note("alpha"), note("reliability"))
        self.assertEqual(note("posthoc"), note("omnibus"))
        self.assertIn("One-factor omega", note("omega"))
        self.assertEqual(note("item_diagnostics"), apa_figures.DEFAULT_NOTE,
                         "no error bars are drawn there")
        for language in LANGUAGES:
            words = wording(language)
            for text in (*apa_figures.SECTION_NOTES.values(), apa_figures.DEFAULT_NOTE):
                self.assertIsNone(english_in(words(text)))
            self.assertEqual(words.unknown, {})

    def saved(self, ws, kind):
        entry = ws.app.session.results[-1]
        self.show(ws, entry)
        ws.click(f"export-{kind}")
        return entry, ws.saved[-1]

    def test_the_text_of_one_result(self):
        ws = self.workspace("lv", ("groups",))
        entry, path = self.saved(ws, "txt")
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text, ws.app.pages["results"].complete_report(entry))
        report, notes = text.split("\n\n---\n")
        self.assertEqual(report, ws.app.session.words(entry)(entry.run.report))
        self.assertIsNone(english_in(report))
        self.assertIn("Manna–Vitnija U tests", report)
        self.assertIn("Koena d / Hedžesa g — ", notes)
        self.assertEqual(ws.find("export-copy").action.data, text, "and so is the copy")

    def test_the_figure_of_one_result(self):
        for language, number in (("en", "Figure 3"), ("lv", "3. attēls"), ("ru", "Рисунок 3")):
            ws = self.workspace(language, ("groups",))
            ws.app.pages["results"].figure_number = "3"
            entry, path = self.saved(ws, "png")
            image = Image.open(path)
            title = ws.app.session.result_title(entry)
            self.assertEqual(image.info["Title"], f"{number}: {title}")
            # The chart's own note (D39): it says what the boxes and whiskers are.
            with figure_page.for_page(figure_page.Page()):
                own = figure_page.note_of(entry.run.draw())
            self.assertIn("whiskers use the 1.5 × IQR convention", own)
            self.assertEqual(image.info["Description"], ws.app.session.words(entry)(own))
            gray = np.asarray(image.convert("L"))
            self.assertTrue((gray[:, -max(4, image.width // 100):] > 240).all(),
                            "no text runs off the picture")

    def test_the_word_draft_of_one_result(self):
        for language in LANGUAGES:
            ws = self.workspace(language, ("groups",))
            session, entry = ws.app.session, ws.app.session.results[-1]
            session.set_note(entry.id, NOTE)
            session.set_reviewed(entry.id, entry.run.evidence().assumptions[0], True)
            session.update_report(title="Study of exam 2.0")
            _, path = self.saved(ws, "docx")
            document = Document(str(path))
            words = session.words(entry)
            found = document_texts(path)
            own = {NOTE, "Study of exam 2.0"}
            self.assertLessEqual(own, set(found))
            for text in found:
                for line in text.splitlines():
                    if text not in own and "https://" not in line:
                        self.assertIsNone(english_in(line), line)
                        if language == "ru":
                            self.assertIsNone(latin_in(line), line)
            whole = "\n".join(found)
            for text in ("Table 1", "Figure 1", "Researcher interpretation",
                         f"Reviewed by researcher: {entry.run.evidence().assumptions[0]}",
                         f"Not reviewed: {entry.run.evidence().assumptions[1]}"):
                self.assertIn(words(text), whole)
            self.assertEqual(self.languages(document), {{"lv": "lv-LV", "ru": "ru-RU"}[language]})

    @staticmethod
    def languages(document):
        from docx.oxml.ns import qn

        return {mark.get(qn("w:val")) for mark in document.styles.element.iter(qn("w:lang"))}

    def test_the_english_draft_is_as_it_was(self):
        for key, _, _, run in jobs():
            if key not in ("groups", "chi", "omega"):
                continue
            evidence = run.evidence()
            plain = build_apa_docx(evidence, researcher_notes=NOTE)
            worded = build_apa_docx(evidence, researcher_notes=NOTE, words=Wording("en"))
            for document in (plain, worded):
                texts_ = [p.text for p in document.paragraphs]
                self.assertIn("Table 1", texts_)
                self.assertIn(f"Selected analysis: {evidence.method}.", texts_)
                self.assertIn("Note. N and individual estimates are taken from the completed "
                              "calculation object; 'Not calculated' means the quantity was not "
                              "provided. Confidence intervals refer only to their labeled "
                              "estimate, and a researcher's assumption review is not a model-fit "
                              "test.", texts_)
                self.assertEqual(document.tables[0].rows[0].cells[0].text, "Statistic")
                self.assertEqual(self.languages(document), {"en-US"})
            self.assertEqual([p.text for p in plain.paragraphs],
                             [p.text for p in worded.paragraphs])

    def test_a_report_tells_word_its_language(self):
        ws = self.workspace("lv", ("chi",))
        ws.app.session.toggle_report(1)
        ws.app.navigate("reports")
        for language, name in (("lv", "lv-LV"), ("ru", "ru-RU"), ("en", "en-US")):
            ws.app.session.update_report(language=language)
            ws.app.navigate("reports")
            ws.click("reports-export-docx")
            self.assertEqual(self.languages(Document(str(ws.saved[-1]))), {name})


class StudioTests(ScreenCase):
    def test_the_chart_studio_page(self):
        for language in LANGUAGES:
            ws = self.workspace(language, ("groups",))
            entry = ws.app.session.results[0]
            studio = ws.app.pages["charts"]
            studio.open_charts(entry.id)
            state = studio.state(entry)
            alt = ws.find("chart-alt", ft.Text).value
            self.assertIsNone(english_in(alt))
            warned = "\n".join(texts(ws, ws.find("chart-warnings")))
            self.assertIsNone(english_in(warned))
            png = studio.preview_png(entry, state)
            words = ws.app.session.words(entry)
            self.assertNotEqual(png, state.render("png", spec=replace(state.view, dpi=110)))
            self.assertEqual(png, state.render("png", spec=replace(state.view, dpi=110),
                                               words=words))
            ws.run(studio.save("svg"))
            svg = ws.saved[-1].read_text(encoding="utf-8")
            self.assertIn(f"<desc>{state.describe(0, words=words)}</desc>", svg)
            ws.app.set_language("en")
            self.assertEqual(studio.preview_png(entry, state),
                             state.render("png", spec=replace(state.view, dpi=110)))


class ReviewTests(ScreenCase):
    def test_a_supervisor_reads_the_results_in_their_own_language(self):
        ws = self.workspace("en", ("groups", "chi"), project="Fictional study")
        path = ws.root / "Fictional study.sra"
        ws.app.projects.export(ws.app.projects.info().id, path, None)
        reader = Workspace(language="lv")
        self.addCleanup(reader.close)
        page = reader.app.pages["review"]
        self.assertTrue(reader.run(page.open_files([SimpleNamespace(path=str(path),
                                                                    name=path.name)])))
        for run in page.package.runs:
            self.assertIn("exam_2" if run.title.startswith("Independent") else "works",
                          str(run.names))
            reader.expand(f"review-report-r{run.number}")
        shown = "\n".join(texts(reader))
        for text in ("Divu neatkarīgu grupu salīdzinājums", "Hī kvadrāta neatkarības tests",
                     "p = 0,013"):
            self.assertIn(text, shown)
        self.assertNotIn("Independent-group comparison", shown)
        for run in page.package.runs:
            for line in texts(reader, reader.find(f"review-report-r{run.number}")):
                self.assertIsNone(english_in(line))
        page.author = "Dr. Fictional"
        page.drafts[f"run:{page.package.runs[0].id}"] = "Norādiet efekta lielumu."
        self.assertTrue(reader.run(page.add("run", page.package.runs[0].id)))
        self.assertIn("Hī kvadrāta neatkarības tests", page.review.comments[0].label)
        self.assertIn("Chi-square independence", page.package.runs[0].title, "as the package has it")


class TextTests(unittest.TestCase):
    def test_the_words_of_the_page_itself(self):
        for language in LANGUAGES:
            self.assertIn("X", t(language, "results.verified", title="X"))
            self.assertIsNone(english_in(t(language, "results.verified", title="X")))

    def test_the_terms_of_the_method_notes_have_names(self):
        from statistical_guide import NAMES as TERMS_IN, SCREEN_TERMS, TERMS, method_guide_text

        self.assertLessEqual(set(TERMS_IN), set(TERMS))
        for screen in SCREEN_TERMS:
            for language in LANGUAGES:
                for line in method_guide_text(screen, language).splitlines():
                    if " — " in line:
                        self.assertIsNone(english_in(line), line)
                        if language == "ru":
                            self.assertIsNone(latin_in(line.replace("Q–Q", "")), line)
            self.assertIn(TERMS[SCREEN_TERMS[screen][0]].symbol, method_guide_text(screen, "en"))


if __name__ == "__main__":
    unittest.main()
