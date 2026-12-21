"""SAI Phase 5: traceability (D18).

Each hypothesis on the Project page shows its trace to the report, one
line per research task that tests it: the variables its latest result
used (before a run, those chosen), the analysis, that result, and whether
the result is in the report. Each step opens what it names. Fictional
data only; drives the real controls through the test harness."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import flet as ft  # noqa: E402

from test_sai_phase3 import run_groups  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_text import T  # noqa: E402


def planned_workspace(test: unittest.TestCase, language: str = "en") -> tuple[Workspace, str]:
    """A project with one comparison question and its hypothesis H1."""
    ws = Workspace(language=language)
    test.addCleanup(ws.close)
    ws.app.projects.create("Fictional trace study")
    ws.run(ws.app.load_sample("sample_scale.csv"))
    ws.app.navigate("project")
    ws.click("plan-add-question")
    ws.type("plan-q0-text", "Do the groups differ in stress? (fictional)")
    ws.segment("plan-q0-type", "compare")
    ws.click("plan-q0-add-hypothesis")
    ws.type("plan-h0-text", "Group A reports more stress than group B (fictional).")
    ws.click("plan-save")
    hypothesis = ws.app.projects.project.plan()["plan"]["hypotheses"][0]["id"]
    return ws, hypothesis


def trace_texts(ws: Workspace, index: int = 0) -> list[str]:
    return [c.value for c in ws.controls(ws.find(f"hyp-1-trace-{index}"))
            if isinstance(c, ft.Text)]


class TraceTests(unittest.TestCase):
    def test_no_trace_before_an_analysis_tests_the_hypothesis(self):
        ws, _ = planned_workspace(self)
        ws.app.navigate("project")
        self.assertEqual(ws.find_all("hyp-1-trace-"), [])

    def test_the_trace_follows_the_hypothesis_to_the_report(self):
        ws, hypothesis = planned_workspace(self)
        ws.app.pages["analyze"].create_for_hypothesis(hypothesis)
        ws.app.navigate("project")
        self.assertEqual(trace_texts(ws), ["Variables not chosen", "Analysis: Analysis for H1",
                                           "Not run yet"])
        entry = run_groups(ws)
        ws.app.navigate("project")
        self.assertEqual(trace_texts(ws), ["Variables: stress_q1, group",
                                           "Analysis: Mann–Whitney U: stress_q1, group",
                                           f"Result {entry.id}", "Not in the report yet"])
        ws.app.session.toggle_report(entry.id)
        ws.app.navigate("project")
        self.assertEqual(trace_texts(ws)[-1], "In the report")
        self.assertTrue(any(isinstance(c, ft.Semantics) and c.label == "From H1 to the report"
                            for c in ws.controls()), "the trace is named for screen readers")

    def test_each_step_opens_what_it_names(self):
        ws, hypothesis = planned_workspace(self)
        analyze = ws.app.pages["analyze"]
        analyze.create_for_hypothesis(hypothesis)
        task = analyze.task_id
        entry = run_groups(ws)
        for step, route in (("variables", "data"), ("analysis", "analyze"),
                            ("result", "results"), ("report", "results")):
            ws.app.navigate("project")
            ws.click(f"hyp-1-trace-0-{step}")
            self.assertEqual(ws.app.route, route, step)
        self.assertEqual(ws.app.session.selected_result, entry.id)
        self.assertEqual(ws.app.pages["data"].view, "variables")
        self.assertEqual(analyze.task_id, task)
        ws.app.session.toggle_report(entry.id)
        ws.app.navigate("project")
        ws.click("hyp-1-trace-0-report")
        self.assertEqual(ws.app.route, "reports", "a result in the report opens the report")

    def test_the_trace_names_many_variables_briefly(self):
        ws, hypothesis = planned_workspace(self)
        ws.app.pages["analyze"].create_for_hypothesis(hypothesis)
        ws.app.navigate("project")
        panel = ws.app.pages["project"].hypotheses
        view = panel._views[0]
        from dataclasses import replace

        analysis = replace(view.analyses[0], selection={"outcomes": ["a", "b", "c", "d", "e"]})
        lines = panel._traces(replace(view, analyses=(analysis,)))
        texts = [c.value for c in ws.controls(lines[0]) if isinstance(c, ft.Text)]
        self.assertEqual(texts[0], "Variables: a, b, c and 2 more")

    def test_the_trace_is_translated(self):
        for language, index in (("lv", 1), ("ru", 2)):
            ws, hypothesis = planned_workspace(self, language)
            ws.app.pages["analyze"].create_for_hypothesis(hypothesis)
            run_groups(ws)
            ws.app.navigate("project")
            texts = trace_texts(ws)
            self.assertEqual(texts[-1], T["trace.not_in_report"][index])
            self.assertTrue(texts[0].startswith(T["trace.variables"][index].split("{")[0]))


if __name__ == "__main__":
    unittest.main()
