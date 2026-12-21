"""SAI Phase 3 (hybrid desktop UX): a result is read in views (summary,
tables, checks, report text, provenance) instead of one long column.

Nothing is removed: every section of a result is still built, one view is
shown at a time, the unconfirmed checks and cautions are named next to the
views on every other view, and what the researcher acts on (interpretation,
AI drafts, exports) stays below the views. Fictional data only; drives the
real controls through the test harness."""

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
        ws = self.workspace()
        run_groups(ws)
        for name in VIEWS:
            ws.segment("result-view", f"result-view-{name}")
            self.assertEqual(self.shown(ws), [name])
            for other in VIEWS:          # every section is still built, in its own view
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
