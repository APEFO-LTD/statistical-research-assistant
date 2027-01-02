"""SAI Phase 3 (hybrid desktop UX): a result is read in views (summary,
tables, checks, report text, provenance) instead of one long column (D12),
and so is the Data page (variables, scales, preview, prepare, export; D14).
The project page asks for the research question once: the plan's Q1 is the
project's question, and the study's description is one folded section (D15).
A long list of verified estimates is folded in Tables, above the method's
own tables (D16).

Nothing is removed: every section is still built, one view is shown at a
time, the unconfirmed checks and cautions are named next to the views on
every other view, and what the researcher acts on (interpretation, AI
drafts, exports) stays below the result views; the dataset's summary and
next step stay above the Data views. Fictional data only; drives the real
controls through the test harness."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import flet as ft  # noqa: E402

from workspace_harness import Workspace  # noqa: E402
from workspace_text import T  # noqa: E402

VIEWS = ("summary", "tables", "checks", "report", "provenance")
INSIDE = {"summary": ("result-summary", "result-figure", "result-estimates"),
          "tables": ("result-table",), "checks": ("result-checks",),
          "report": ("result-report-section", "result-report"),
          "provenance": ("result-provenance",)}
BELOW = ("result-interpretation-section", "ai-panel", "result-exports")
RESULT_LAZY_VIEWS = ("tables",)     # D24: built only while shown


def run_groups(ws: Workspace, outcome: str = "stress_q1"):
    ws.app.session.confirm_level(outcome, "ordinal")
    ws.app.session.confirm_level("group", "nominal")
    return ws.run(ws.app.pages["analyze"]._execute(
        "groups", {"outcome": outcome, "group": "group"}, {}, {"independent": True}))


class ResultViewTests(unittest.TestCase):
    def workspace(self, language: str = "en") -> Workspace:
        ws = Workspace(language=language)
        self.addCleanup(ws.close)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        return ws

    def panel(self, ws: Workspace, name: str):
        return ws.find(f"result-view-{name}-panel", ft.Column)

    def shown(self, ws: Workspace) -> list[str]:
        return [name for name in VIEWS if self.panel(ws, name).visible]

    def inside(self, ws: Workspace, name: str) -> set:
        return {getattr(c, "data", None) for c in ws.controls(self.panel(ws, name))}

    def test_a_new_result_opens_at_its_summary_with_every_view_offered(self):
        ws = self.workspace()
        run_groups(ws)
        self.assertEqual(ws.app.route, "results")
        self.assertEqual(self.shown(ws), ["summary"])
        buttons = [c for c in ws.controls(ws.find("result-view")) if isinstance(c, ft.Button)]
        self.assertEqual([b.data for b in buttons], [f"result-view-{name}" for name in VIEWS])
        self.assertEqual([b.content for b in buttons],
                         [T["results.answer"][0], "Tables", "Checks", "Report text",
                          "Provenance"])

    def test_one_view_at_a_time_and_nothing_is_removed(self):
        """Every section is in its view whenever that view is shown. SAI
        Phase 6 (D24): the Tables view, which grows with the result, is
        built only while shown; the others stay on the page, hidden."""
        ws = self.workspace()
        run_groups(ws)
        for name in VIEWS:
            ws.segment("result-view", f"result-view-{name}")
            self.assertEqual(self.shown(ws), [name])
            for data in INSIDE[name]:
                self.assertIn(data, self.inside(ws, name), (name, data))
            for other in VIEWS:
                if other == name:
                    continue
                if other in RESULT_LAZY_VIEWS:
                    self.assertEqual(self.inside(ws, other), {f"result-view-{other}-panel"},
                                     (name, other))
                else:
                    for data in INSIDE[other]:
                        self.assertIn(data, self.inside(ws, other), (name, other, data))

    def test_the_report_view_holds_the_whole_report_text_selectable(self):
        ws = self.workspace()
        entry = run_groups(ws)
        ws.segment("result-view", "result-view-report")
        report = ws.find("result-report", ft.Text)
        self.assertEqual(report.value, entry.run.report)
        self.assertTrue(report.selectable)

    def test_interpretation_ai_and_exports_stay_below_every_view(self):
        ws = self.workspace()
        run_groups(ws)
        for name in VIEWS:
            ws.segment("result-view", f"result-view-{name}")
            detail = ws.find(f"result-detail-{ws.app.session.selected_result}", ft.Column)
            order = [getattr(c, "data", None) for c in ws.controls(detail)]
            in_views = set().union(*(self.inside(ws, v) for v in VIEWS))
            for data in BELOW:
                self.assertIn(data, order)
                self.assertNotIn(data, in_views)
                self.assertLess(order.index("result-view-provenance-panel"), order.index(data))

    def test_unconfirmed_checks_are_named_on_the_other_views_and_lead_to_them(self):
        ws = self.workspace()
        entry = run_groups(ws)
        evidence = entry.run.evidence()
        open_checks = [a for a in evidence.assumptions if a not in entry.reviewed]
        self.assertTrue(open_checks, "the fixture has checks to confirm")
        chip = ws.find("result-view-unreviewed")
        self.assertTrue(any(isinstance(c, ft.Text) and c.value == T["results.unreviewed"][0]
                            .format(count=len(open_checks)) for c in ws.controls(chip)))
        if evidence.warnings:
            self.assertTrue(ws.find("result-view-cautions"))
        ws.click("result-view-unreviewed")
        self.assertEqual(self.shown(ws), ["checks"])
        with self.assertRaises(AssertionError):   # in the checks view, the card says it
            ws.find("result-view-unreviewed")
        for index in range(len(evidence.assumptions)):
            ws.check(f"review-{index}", True)
        ws.segment("result-view", "result-view-summary")
        with self.assertRaises(AssertionError):   # all confirmed: nothing to name
            ws.find("result-view-unreviewed")

    def test_ticking_a_check_keeps_the_checks_view(self):
        ws = self.workspace()
        entry = run_groups(ws)
        ws.segment("result-view", "result-view-checks")
        ws.check("review-0", True)
        self.assertEqual(self.shown(ws), ["checks"])
        self.assertIn(entry.run.evidence().assumptions[0], entry.reviewed)

    def test_the_view_is_kept_between_results_shown_before_a_new_one_opens_at_its_summary(self):
        ws = self.workspace()
        first = run_groups(ws, "stress_q1")
        ws.segment("result-view", "result-view-tables")
        second = run_groups(ws, "stress_q2")
        self.assertNotEqual(first.id, second.id)
        self.assertEqual(self.shown(ws), ["summary"])      # a new result: its summary
        ws.segment("result-view", "result-view-provenance")
        ws.click(f"result-{first.id}")                      # shown before: the view is kept
        self.assertEqual(ws.app.session.selected_result, first.id)
        self.assertEqual(self.shown(ws), ["provenance"])
        ws.click(f"result-{second.id}")
        self.assertEqual(self.shown(ws), ["provenance"])

    def test_another_project_starts_at_the_summary(self):
        ws = self.workspace()
        run_groups(ws)
        ws.segment("result-view", "result-view-checks")
        page = ws.app.pages["results"]
        page.reset()
        self.assertEqual(page.view, "summary")

    def test_the_view_labels_are_translated(self):
        for language, index in (("lv", 1), ("ru", 2)):
            with self.subTest(language=language):
                ws = self.workspace(language)
                run_groups(ws)
                labels = [c.content for c in ws.controls(ws.find("result-view"))
                          if isinstance(c, ft.Button)]
                self.assertEqual(labels, [T[key][index] for key in (
                    "results.answer", "results.view.tables", "results.view.checks",
                    "results.view.report", "results.view.provenance")])


def data_order(ws: Workspace, names) -> list[str]:
    """The given data names in the order they appear on screen."""
    seen = []
    for control in ws.controls():
        data = getattr(control, "data", None)
        if data in names and data not in seen:
            seen.append(data)
    return seen


class HomeAndDataTests(unittest.TestCase):
    def workspace(self) -> Workspace:
        ws = Workspace()
        self.addCleanup(ws.close)
        return ws

    def test_home_leads_with_the_research_projects(self):
        ws = self.workspace()
        ws.app.navigate("home")
        order = data_order(ws, ["home-projects", "home-start", "home-open-data", "home-build",
                                "home-import", "home-sample", "home-recent", "home-privacy"])
        self.assertEqual(order, ["home-projects", "home-start", "home-open-data", "home-build",
                                 "home-import", "home-sample", "home-recent", "home-privacy"])
        self.assertEqual(ws.find("home-start", ft.Text).value, "Other ways to start")

    def open_buttons(self, ws: Workspace) -> list:
        return [c for c in ws.controls() if isinstance(c, ft.Button)
                and c.content == T["data.open"][0]]

    def test_an_empty_data_page_has_one_open_entry(self):
        ws = self.workspace()
        ws.app.navigate("data")
        self.assertTrue(ws.find("data-empty"))
        buttons = self.open_buttons(ws)
        self.assertEqual(len(buttons), 1)
        self.assertEqual(buttons[0].data, "data-open")
        self.assertIs(buttons[0].action, ws.app.open_data_action)
        self.assertIn(buttons[0], ws.controls(ws.find("data-empty")))
        self.assertTrue(ws.find("data-sample"))       # sample data: another action, kept

    def test_with_data_the_header_offers_another_file(self):
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_scale.csv"))
        ws.app.navigate("data")
        buttons = self.open_buttons(ws)
        self.assertEqual([b.data for b in buttons], ["data-open"])
        with self.assertRaises(AssertionError):
            ws.find("data-empty")


DATA_VIEWS = ("variables", "scales", "preview", "prepare", "export")
DATA_INSIDE = {"variables": ("data-accept-confirm", "data-accept", "data-dictionary"),
               "scales": ("scales-card", "scales-add", "groups-card"),
               "preview": ("data-preview", "data-import-options", "data-reimport"),
               "prepare": ("data-preparation", "data-prepare"),
               "export": ("export-data", "export-format-data", "export-save-data")}
LAZY_VIEWS = ("variables", "preview")     # D21: built only while shown


class DataViewTests(unittest.TestCase):
    """SAI Phase 3 (D14): the Data page is read in views. The dataset's
    summary and the next step stay above them; nothing is removed."""

    def workspace(self, language: str = "en") -> Workspace:
        ws = Workspace(language=language)
        self.addCleanup(ws.close)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        ws.app.navigate("data")
        return ws

    def panel(self, ws: Workspace, name: str):
        return ws.find(f"data-view-{name}-panel", ft.Column)

    def shown(self, ws: Workspace) -> list[str]:
        return [name for name in DATA_VIEWS if self.panel(ws, name).visible]

    def inside(self, ws: Workspace, name: str) -> set:
        return {getattr(c, "data", None) for c in ws.controls(self.panel(ws, name))}

    def labels(self, ws: Workspace) -> list[tuple[str, str]]:
        return [(c.data, c.content) for c in ws.controls(ws.find("data-view"))
                if isinstance(c, ft.Button)]

    def test_a_dataset_opens_at_its_variables_with_every_view_offered(self):
        ws = self.workspace()
        self.assertEqual(self.shown(ws), ["variables"])
        self.assertEqual(self.labels(ws), [
            ("data-view-variables", "Variables"), ("data-view-scales", "Scales"),
            ("data-view-answers", "Several answers"),                       # D42
            ("data-view-preview", "Preview"), ("data-view-prepare", "Prepare"),
            ("data-view-export", "Export")])

    def test_one_view_at_a_time_and_nothing_is_removed(self):
        """Every part is in its view whenever that view is shown. SAI
        Phase 6 (D21): the two views that grow with the data (the dictionary
        and the preview) are built only while shown; the others stay on the
        page, hidden (Prepare hosts the preparation tools, Issue #80)."""
        ws = self.workspace()
        for name in DATA_VIEWS:
            ws.segment("data-view", f"data-view-{name}")
            self.assertEqual(self.shown(ws), [name])
            self.assertTrue(set(DATA_INSIDE[name]) <= self.inside(ws, name), name)
            for other in DATA_VIEWS:
                if other == name:
                    continue
                if other in LAZY_VIEWS:
                    self.assertEqual(self.inside(ws, other), {f"data-view-{other}-panel"}, other)
                else:
                    self.assertTrue(set(DATA_INSIDE[other]) <= self.inside(ws, other), other)

    def test_the_summary_and_the_next_step_stay_above_every_view(self):
        ws = self.workspace()
        ws.segment("data-view", "data-view-export")
        order = data_order(ws, ["data-open", "data-source-name", "data-next", "data-view",
                                *(f"data-view-{name}-panel" for name in DATA_VIEWS),
                                "data-sample"])
        self.assertEqual(order[:4], ["data-open", "data-source-name", "data-next", "data-view"])
        self.assertEqual(order[-1], "data-sample")
        for name in DATA_VIEWS:
            self.assertNotIn("data-next", self.inside(ws, name))

    def test_a_new_version_keeps_the_view_and_another_dataset_opens_at_variables(self):
        ws = self.workspace()
        ws.segment("data-view", "data-view-scales")
        session = ws.app.session
        frame = session.df.copy()
        frame["stress_total"] = frame[["stress_q1", "stress_q2"]].sum(axis=1)
        session.add_derived_column(frame, "stress_total", "scale",
                                   {"kind": "test", "params": {}, "output_columns": ["stress_total"]})
        ws.app.render()
        self.assertEqual(self.shown(ws), ["scales"], "a score of the same dataset")
        ws.run(ws.app.load_sample("sample_three_groups.csv"))
        ws.app.navigate("data")
        self.assertEqual(self.shown(ws), ["variables"], "another dataset")

    def test_what_the_cards_said_is_gone_with_the_dataset(self):
        """Seen in the recording of the Windows journey *several-answers*:
        another file was open, and the page still said what had been counted
        in the one before (that card: `test_answers_journey`)."""
        from test_stage368_acceptance import create_project_in_ui

        ws = Workspace()
        self.addCleanup(ws.close)
        cards = ["scales-message", "groups-feedback", "export-feedback-data"]

        def said() -> list[str]:
            return [name for name in cards if ws.find_all(name)]

        def work():
            """A scale scored, groups made from the score, the table saved."""
            ws.run(ws.app.load_sample("sample_scale.csv"))
            ws.click("scales-add")
            ws.type("scales-name", "STRESS")
            ws.type("scales-items:search", "stress")
            ws.click("scales-items:select-shown")
            ws.segment("scales-method", "sum")
            ws.type("scales-min", "4")
            ws.click("scales-score-all")
            ws.click("scales-levels")
            ws.choose("groups-source", "STRESS")
            ws.click("groups-create")
            ws.click("export-save-data")
            self.assertEqual(said(), cards, "new columns, but the same dataset")

        create_project_in_ui(ws, "Fictional study A")
        work()
        ws.run(ws.app.load_sample("sample_customers.csv"))
        self.assertEqual(said(), [], "another file")
        create_project_in_ui(ws, "Fictional study B")
        work()
        create_project_in_ui(ws, "Fictional study C")
        ws.run(ws.app.load_sample("sample_scale.csv"))
        self.assertEqual(said(), [], "another project with a file of the same name")

    def test_the_levels_to_confirm_lead_to_the_variables_view(self):
        ws = self.workspace()
        self.assertTrue(ws.app.session.pending_levels())
        ws.segment("data-view", "data-view-export")
        ws.click("context-pending")
        self.assertEqual((ws.app.route, self.shown(ws)), ("data", ["variables"]))
        ws.segment("data-view", "data-view-preview")
        ws.app.navigate("analyze")
        ws.click("journey-variables")             # the journey strip's Variables step
        self.assertEqual((ws.app.route, self.shown(ws)), ("data", ["variables"]))
        ws.segment("data-view", "data-view-preview")
        ws.app.navigate("home")
        ws.app.navigate("data")                   # the page keeps the view chosen
        self.assertEqual(self.shown(ws), ["preview"])

    def test_the_next_step_leads_to_the_variables_from_another_view(self):
        # A score made in Prepare needs its level confirmed: the next step,
        # above every view, offers the Variables view in one click.
        ws = self.workspace("lv")
        self.assertTrue(ws.app.session.pending_levels())
        self.assertEqual(ws.find_all("data-next-levels"), [], "already at the variables")
        for name in ("scales", "preview", "prepare", "export"):
            ws.segment("data-view", f"data-view-{name}")
            button = ws.find("data-next-levels", ft.Button)
            self.assertEqual(button.content, "Pārskatīt mainīgos")
            self.assertIn(button, ws.controls(ws.find("data-next")))
            ws.click("data-next-levels")
            self.assertEqual(self.shown(ws), ["variables"])
            self.assertEqual(ws.find_all("data-next-levels"), [])
        ws.check("data-accept-confirm")          # the suggestions, accepted in the Variables view
        ws.click("data-accept")
        self.assertFalse(ws.app.session.pending_levels())
        ws.segment("data-view", "data-view-export")
        self.assertEqual(ws.find_all("data-next-levels"), [], "nothing left to confirm")
        self.assertIn(ws.find("data-next-analyze", ft.Button), ws.controls(ws.find("data-next")))

    def test_the_preparation_tools_stay_hosted_when_the_view_changes(self):
        # Issue #80: the classic preparation panel is a hosted control,
        # changed in place; switching views must neither rebuild nor freeze it.
        ws = self.workspace()
        ws.segment("data-view", "data-view-prepare")
        ws.click("data-prepare")
        page = ws.app.pages["data"]
        panel = page._preparation[0]
        self.assertIn(panel, page.hosted_now)
        epoch = ws.app._page_epoch
        for name in ("export", "variables", "prepare"):
            ws.segment("data-view", f"data-view-{name}")
            self.assertIs(page._preparation[0], panel)
            self.assertIn(panel, page.hosted_now)
            self.assertIn(panel, ws.controls(self.panel(ws, "prepare")))
        self.assertEqual(ws.app._page_epoch, epoch, "the hosted panel was added once")
        ws.app.update_hosted(panel)               # its own changes are still sent

    def test_export_and_the_scales_are_one_click_and_one_screen_away(self):
        # The 98-variable master fixture: the former single column put Export
        # ≈ 7,400 px down (tools/ux_metrics.Layout estimate).
        import tempfile
        import warnings

        sys.path.insert(0, str(ROOT / "tools"))
        import ux_metrics as um
        import windows_gui_e2e as e2e

        warnings.simplefilter("ignore")
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        ws = Workspace()
        self.addCleanup(ws.close)
        self.assertTrue(ws.run(ws.app.load_path(str(e2e.master_fixture(Path(folder.name))))))
        ws.app.navigate("data")

        def top(data):
            layout = um.Layout(ws.app.page_control.controls[0], ws.app.content_width,
                               ws.page.width)
            return layout.boxes[id(ws.find(data))][1]

        for view, data in (("export", "export-data"), ("scales", "scales-add")):
            ws.segment("data-view", f"data-view-{view}")
            self.assertLess(top(data), 800, f"{data} on the first screen")

    def test_the_view_labels_are_translated(self):
        for language, labels in (("lv", ["Mainīgie", "Skalas", "Vairākas atbildes",
                                         "Priekšskatījums", "Sagatavošana", "Eksports"]),
                                 ("ru", ["Переменные", "Шкалы", "Несколько ответов",
                                         "Предпросмотр", "Подготовка", "Экспорт"])):
            with self.subTest(language=language):
                ws = self.workspace(language)
                self.assertEqual([label for _, label in self.labels(ws)], labels)


QUESTION = "Is shorter sleep related to higher stress? (fictional)"
PLAN_KEYS = ("objectives", "design", "population", "ethics", "preregistration")


class ProjectQuestionTests(unittest.TestCase):
    """D15: the Question card, *Objectives and research questions* and Q1
    asked for the same sentence three times."""

    def workspace(self, language: str = "en") -> Workspace:
        ws = Workspace(language=language)
        self.addCleanup(ws.close)
        ws.app.projects.create("Fictional question study")
        ws.app.navigate("project")
        return ws

    def reopen(self, ws: Workspace) -> None:
        ws.app.pages["project"].plan.draft = None         # the page opens the project anew
        ws.app.navigate("project")

    def leave(self, ws: Workspace, data: str = "plan-q0-text") -> None:
        ws.dispatch(ws.find(data).on_blur, None)          # the harness types without a blur

    def test_a_new_project_asks_for_the_question_once_as_q1(self):
        ws = self.workspace()
        self.assertFalse(ws.find_all("project-question-card"), "no separate Question card")
        field = ws.find("plan-q0-text", ft.TextField)
        self.assertEqual(field.label, T["plan.q.text"][0].format(n=1))
        self.assertEqual(field.hint_text, T["project.question_hint"][0])
        self.assertEqual(ws.find("plan-q0-auto").value, T["plan.q.from_project"][0])
        labels = [c.label for c in ws.controls(ws.find("project-dashboard"))
                  if isinstance(c, ft.TextField) and isinstance(c.label, str)]
        self.assertEqual([label for label in labels if "question" in label.lower()],
                         [field.label], "one field asks for a research question")
        self.assertEqual(ws.find("plan-objectives").label, "Objectives")

    def test_q1_is_kept_in_the_project_when_the_field_is_left(self):
        ws = self.workspace()
        ws.type("plan-q0-text", QUESTION)
        self.assertEqual(ws.app.projects.research_question(), "", "typing alone writes nothing")
        self.leave(ws)
        self.assertEqual(ws.app.projects.research_question(), QUESTION)
        self.assertTrue(ws.app.journey_status()["question"])
        self.assertEqual(ws.find("plan-q0-linked").value, T["plan.q.linked"][0])
        self.assertFalse(ws.find_all("project-question-card"))
        ws.type("plan-q0-text", QUESTION + " Revised.")
        self.leave(ws)
        self.assertEqual(ws.app.projects.research_question(), QUESTION + " Revised.")
        self.assertFalse(ws.app.projects.project.plan(), "the plan is saved by Save plan version")
        self.reopen(ws)
        self.assertEqual(ws.find("plan-q0-text").value, QUESTION + " Revised.")
        self.assertFalse(ws.find_all("project-question-card"))

    def test_a_saved_q1_that_says_the_projects_question_is_that_question(self):
        ws = self.workspace()
        ws.app.projects.set_research_question(QUESTION)
        ws.app.projects.project.save_plan({"questions": [
            {"id": "0123456789ab", "type": "relate", "text": QUESTION}], "hypotheses": []})
        self.reopen(ws)
        self.assertFalse(ws.find_all("project-question-card"))
        self.assertEqual(ws.find("plan-q0-linked").value, T["plan.q.linked"][0])
        self.assertIsNotNone(ws.find("plan-q0-text").on_blur)

    def test_a_different_project_question_keeps_its_card(self):
        # Nothing is merged or overwritten: a project's question that Q1
        # does not say stays in its own card, as before.
        ws = self.workspace()
        ws.app.projects.set_research_question("Does sleep relate to stress? (fictional)")
        ws.app.projects.project.save_plan({"questions": [
            {"id": "0123456789ab", "type": "relate", "text": QUESTION}], "hypotheses": []})
        self.reopen(ws)
        self.assertEqual(ws.find("project-question").value,
                         "Does sleep relate to stress? (fictional)")
        self.assertEqual(ws.find("plan-q0-text").value, QUESTION)
        self.assertFalse(ws.find_all("plan-q0-linked") + ws.find_all("plan-q0-auto"))
        self.assertIsNone(ws.find("plan-q0-text").on_blur)
        ws.click("plan-save")
        self.assertEqual(ws.app.projects.research_question(),
                         "Does sleep relate to stress? (fictional)", "not written through")

    def test_removing_q1_brings_the_card_back_and_a_new_q1_takes_the_question(self):
        ws = self.workspace()
        ws.type("plan-q0-text", QUESTION)
        self.leave(ws)
        ws.click("plan-q0-remove")
        self.assertEqual(ws.find("project-question").value, QUESTION,
                         "still the project's question")
        ws.click("plan-add-question")
        self.assertEqual(ws.find("plan-q0-text").value, QUESTION, "the new Q1 starts from it")
        self.assertFalse(ws.find_all("project-question-card"), "and is that question")

    def test_the_study_details_are_one_folded_section_before_the_questions(self):
        ws = self.workspace()
        details = ws.find("plan-details", ft.ExpansionTile)
        self.assertFalse(details.expanded, "closed while nothing is written")
        self.assertEqual(ws.find("plan-details-written").value, "0 of 5 written")
        inside = {getattr(c, "data", None) for c in ws.controls(details)}
        self.assertTrue({f"plan-{key}" for key in PLAN_KEYS} <= inside)
        order = [getattr(c, "data", None) for c in ws.controls(ws.find("project-plan"))]
        self.assertLess(order.index("plan-details"), order.index("plan-q0-text"))
        ws.type("plan-objectives", "Fictional aims")
        ws.type("plan-design", "Cross-sectional (fictional)")
        ws.click("plan-save")
        saved = ws.app.projects.project.plan()["plan"]
        self.assertEqual((saved["objectives"], saved["design"]),
                         ("Fictional aims", "Cross-sectional (fictional)"))
        self.assertEqual(ws.find("plan-details-written").value, "2 of 5 written")
        self.reopen(ws)
        self.assertTrue(ws.find("plan-details", ft.ExpansionTile).expanded,
                        "open on a project where some of it is written")

    def test_the_texts_are_translated(self):
        ws = self.workspace("lv")
        self.assertEqual(ws.find("plan-q0-auto").value, T["plan.q.from_project"][1])
        self.assertEqual(ws.find("plan-objectives").label, "Mērķi")
        title = ws.find("plan-details", ft.ExpansionTile).title
        self.assertEqual(title.value, "Pētījuma apraksts")
        self.assertEqual(ws.find("plan-details-written").value, "Aizpildīti lauki: 0 no 5")


def run_item_diagnostics(ws: Workspace):
    """A 10-item synthetic scale: 145 verified estimates and a 10-row item table."""
    import warnings

    import stage36_fixtures as fx
    from workspace_methods import METHODS, default_options, required_confirmations, run_method

    assert ws.run(ws.app.load_path(str(fx.fixture(fx.ITEMS_CSV))))
    session = ws.app.session
    for name in fx.ITEMS:
        session.confirm_level(name, "ordinal")
    spec = METHODS["item_diagnostics"]
    chosen = {**default_options(spec), "ci": "0"}
    needed = list(required_confirmations(spec, chosen))
    confirms = {c.key: True for c in needed}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        run = run_method("item_diagnostics", session, {"items": list(fx.ITEMS)}, chosen, confirms)
    entry = session.add_result(run, [c.label for c in needed], method="item_diagnostics",
                               roles={"items": list(fx.ITEMS)}, options=chosen,
                               confirms=confirms)
    ws.app.navigate("results")
    ws.segment("result-view", "result-view-tables")
    return entry


class LongEstimatesTests(unittest.TestCase):
    """D16: the verified estimates of a scale (14 per item) came before its
    item table, which was found only after scrolling past them."""

    def workspace(self) -> Workspace:
        ws = Workspace()
        self.addCleanup(ws.close)
        return ws

    def test_a_scales_verified_estimates_are_folded_above_its_item_table(self):
        ws = self.workspace()
        entry = run_item_diagnostics(ws)
        rows = entry.run.evidence().rows
        self.assertGreater(len(rows), 30)
        fold = ws.find("result-estimates-folded", ft.ExpansionTile)
        self.assertFalse(fold.expanded, "folded")
        self.assertEqual(ws.find("result-estimates-count").value, f"{len(rows)} rows")
        # SAI Phase 6 (D26): the rows are built when the fold opens, as a
        # person (and the Windows journey) opens it to read them.
        ws.expand("result-estimates-folded")
        fold = ws.find("result-estimates-folded", ft.ExpansionTile)
        inside = [c for c in ws.controls(fold) if isinstance(c, ft.DataTable)]
        self.assertEqual([len(t.rows) for t in inside], [len(rows)], "nothing removed")
        card = ws.find("result-table")
        tables = [c for c in ws.controls(card) if isinstance(c, ft.DataTable)]
        self.assertEqual([len(t.rows) for t in tables], [len(rows), len(entry.run.tables[0].rows)],
                         "the item table follows, outside the fold")
        texts = [c.value for c in ws.controls(card) if isinstance(c, ft.Text)]
        self.assertLess(texts.index("Table 1"), texts.index("Table 2"), "numbers unchanged")
        ws.app.render()
        self.assertTrue(ws.find("result-estimates-folded", ft.ExpansionTile).expanded,
                        "opened, it stays open")

    def test_a_short_list_of_verified_estimates_stays_open(self):
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_scale.csv"))
        entry = run_groups(ws)
        ws.segment("result-view", "result-view-tables")
        self.assertLessEqual(len(entry.run.evidence().rows), 30)
        self.assertFalse(ws.find_all("result-estimates-folded"))
        self.assertEqual(len([c for c in ws.controls(ws.find("result-table"))
                              if isinstance(c, ft.DataTable)]), 1 + len(entry.run.tables))


class _Rect:
    def __init__(self, left, top, right, bottom):
        self.left, self.top, self.right, self.bottom = left, top, right, bottom

    def width(self):
        return self.right - self.left

    def height(self):
        return self.bottom - self.top


class _Element:
    """A UI Automation element as the Windows driver reads it. ``moves``:
    its reported position follows the page's scroll (False: a row of an
    open fold, as UI Automation reported it in the CI run of 3a7aade)."""

    def __init__(self, name, box, moves=True):
        self.name, self.box, self.moves = name, list(box), moves

    @property
    def element_info(self):
        from types import SimpleNamespace

        return SimpleNamespace(name=self.name, control_type="Text",
                               rectangle=_Rect(*self.box))


class _Tree:
    """The page of the CI run of 3a7aade as the driver saw it: the open fold
    of verified estimates, its rows where they were when it opened, and the
    item table below it moving with the page; one wheel notch is 100 px."""

    def __init__(self, rows_move=False):
        self.items = [_Element("Table 1\nScale quality: α, ω and item diagnostics: "
                               "verified estimates\n145 rows", (706, 181, 1770, 253))]
        moves = rows_move

        def fold_row(top, *cells):
            self.items.append(_Element("", (706, top, 1213, top + 56), moves))
            for left, right, text in zip((706, 1003, 1078, 1175), (1004, 1079, 1176, 1213),
                                         cells):
                self.items.append(_Element(text, (left, top, right, top + 56), moves))

        self.items += [_Element(text, (left, 253, right, 293), moves) for left, right, text in
                       ((706, 1004, "Parameter"), (1003, 1079, "Estimate"),
                        (1078, 1176, "95% CI"), (1175, 1213, "p"))]
        fold_row(2645, "α if deleted: ZEP04", "0.72", "—", "—")
        fold_row(2701, "Δα if deleted: ZEP04", "0.15", "—", "—")
        # The item table, 6,045 px further down the page than the label
        # is reported: after the page scrolled that far, level with it.
        for left, right, text in ((705, 768, "ZEP04"), (767, 821, "2.94"), (820, 875, "1.01"),
                                  (953, 1120, "-.56"), (1119, 1213, ".72")):
            self.items.append(_Element(text, (left, 2633, right, 2690)))

    def elements(self):
        return self.items

    def query(self, name=None, **_):
        return [e for e in self.items if e.name == name]

    def content_box(self):
        return 250, 110, 1910, 990

    def footer_top(self):
        return 920

    def wheel(self, clicks, at=None):
        for element in self.items:
            if element.moves:
                element.box[1] += 100 * clicks
                element.box[3] += 100 * clicks

    def find(self, name):
        return self.query(name)[0]


class FoldDriverTests(unittest.TestCase):
    """D16 in the Windows journeys: UI Automation kept reporting the rows of
    the open fold where they were when it opened, and the driver read the
    row of α if deleted: ZEP04 with the cells of the item table's ZEP04 row
    ('2.94', its mean). The row is read in the tree's order; the fold's
    header places the row for the screenshot."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "tools"))
        import windows_gui_e2e

        cls.e2e = windows_gui_e2e

    def test_a_row_is_read_with_its_own_cells(self):
        tree, label = _Tree(), "α if deleted: ZEP04"
        mixed = [text for _, text in self.e2e.row_cells(tree, tree.find(label))]
        self.assertEqual(mixed[:3], ["ZEP04", label, "2.94"], "the CI run's reading")
        self.assertEqual(self.e2e.cell_after(tree, label, timeout=0),
                         ("0.72", [label, "0.72", "—", "—"]))

    def test_a_merged_row_is_read_by_its_lines(self):
        tree = _Tree()
        tree.items.insert(1, _Element("Cronbach’s α\n0.57\n[0.47, 0.65]\n—", (706, 293, 1213, 349)))
        self.assertEqual(self.e2e.cell_after(tree, "Cronbach’s α", timeout=0),
                         ("0.57", ["Cronbach’s α", "0.57", "[0.47, 0.65]", "—"]))
        self.assertEqual(self.e2e.cell_after(tree, "McDonald’s ω total", timeout=0), (None, []))

    def test_the_header_places_a_row_of_the_open_fold(self):
        for rows_move in (False, True):
            with self.subTest(rows_move=rows_move):
                tree = _Tree(rows_move)
                header = tree.items[0]
                box = self.e2e.fold_row_into_view(tree, header, tree.find("Parameter"),
                                                  tree.find("α if deleted: ZEP04"))
                self.assertIsNotNone(box)
                left, top, right, bottom = box
                self.assertEqual((left, right, bottom - top), (706, 1004, 56))
                self.assertEqual(top, header.box[3] + 2645 - 253, "where it is shown")
                self.assertTrue(110 + 40 <= top and bottom + 20 <= 920, "on screen")


class ScenarioTests(unittest.TestCase):
    def test_the_results_checks_scenario_shows_the_checks_view(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import workspace_scenarios

        self.assertIn("results-checks", workspace_scenarios.SCENARIOS)
        ws = Workspace()
        self.addCleanup(ws.close)
        ws.run(workspace_scenarios.apply(ws.app, "results-checks"))
        self.assertEqual(ws.app.route, "results")
        self.assertTrue(ws.find("result-view-checks-panel", ft.Column).visible)
        self.assertFalse(ws.find("result-view-summary-panel", ft.Column).visible)
        boxes = [c for c in ws.controls(ws.find("result-view-checks-panel"))
                 if isinstance(c, ft.Checkbox)]
        self.assertTrue(boxes and not boxes[0].value, "the web check ticks the first box")


if __name__ == "__main__":
    unittest.main()
