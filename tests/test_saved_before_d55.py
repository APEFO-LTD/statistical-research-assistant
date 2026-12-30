"""Results saved before docs D55 (intervals of effect sizes, means beside
correlations): opening a project never changes them; a new calculation has the
new numbers. The older words are those of ``AnalysisRun.as_before``; that they
are the words of the version before D55 was checked with that version itself
(docs/STATISTICAL_EXPANSION.md)."""

from __future__ import annotations

import asyncio
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

from analysis_runs import run_posthoc  # noqa: E402
from project_session import ProjectBinding, as_saved  # noqa: E402
from test_number_style import calculate, prepare  # noqa: E402
from workspace_methods import METHODS  # noqa: E402
from workspace_state import ResearchSession  # noqa: E402

GROUPS = {"group": "course_format", "outcome": "exam_2"}
THREE = {"group": "faculty", "outcome": "exam_2"}
PAIR = {"before": "exam_1", "after": "exam_2"}
MANY = {"group": "course_format", "outcomes": ["exam_1", "exam_2"]}
CORRELATED = {"items": ["exam_1", "exam_2", "sleep_hours"]}
# (method, roles, options, what a new calculation tells in addition)
CHANGED = [
    ("groups", GROUPS, {"method": "welch"}, "Hedges’ g (pooled SD) = 0.40, 95% CI ["),
    ("groups", GROUPS, {"method": "mannwhitney"}, "Rank-biserial r = .22, 95% CI ["),
    ("paired", PAIR, {"method": "paired_t"}, "Cohen’s dz = 0.12, 95% CI ["),
    ("paired", PAIR, {"method": "wilcoxon"}, "rank-biserial r = .13, 95% CI ["),
    ("omnibus", THREE, {"method": "anova"}, "Descriptive η² = .04, 95% CI ["),
    ("omnibus", THREE, {"method": "welch"}, "η² has no interval here"),
    ("omnibus", THREE, {"method": "kruskal"}, "The rank-based effect size has no interval here"),
    ("chi", {"a": "works", "b": "passed_first_try"}, {}, "Cramér’s V = .05, 95% CI ["),
    ("correlation_table", CORRELATED, {}, "Descriptive statistics of the variables"),
    ("batch_groups", MANY, {"two_group_method": "welch"}, "| Size | Individual 95% CI"),
]


def words(run) -> tuple:
    """Everything of a run that a page or a report shows."""
    return (run.report, run.summary, run.interpretation, run.descriptives, run.guide,
            tuple(run.warnings), tuple((t.title, t.columns, t.rows) for t in run.tables))


class SavedBeforeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        warnings.simplefilter("ignore")
        session = prepare(ResearchSession())
        cls.runs = [(key, roles, *calculate(session, key, roles, options), new)
                    for key, roles, options, new in CHANGED]

    def binding(self, folder) -> ProjectBinding:
        binding = ProjectBinding(ResearchSession(), Path(folder))
        self.addCleanup(binding.close, clear=False)
        return binding

    def test_only_a_new_calculation_has_the_new_numbers(self):
        for key, _, run, options, _, new in self.runs:
            with self.subTest(key, method=options.get("method")):
                self.assertIn(new, run.report)
                self.assertNotIn(new, run.as_before().report)
                self.assertIsNone(run.as_before().as_before(), "there is one older form")

    def test_an_opened_project_has_the_words_it_was_saved_with(self):
        with TemporaryDirectory() as folder:
            first = self.binding(folder)
            first.create("Before D55")
            prepare(first.session)
            saved = []
            for key, roles, run, options, confirms, _ in self.runs:
                old = run.as_before()
                first.session.add_result(old, [c.label for c in METHODS[key].confirmations],
                                         method=key, roles=dict(roles), options=options,
                                         confirms=confirms)
                saved.append(words(old))
            project = first.project.id
            first.close(clear=False)
            again = self.binding(folder)
            again.open(project)
            entries = again.session.results
            self.assertEqual([words(entry.run) for entry in entries], saved)
            asyncio.run(again.verify_restored())
            for entry, before in zip(entries, saved):
                with self.subTest(entry.method, method=entry.options.get("method")):
                    self.assertTrue(asyncio.run(again.ensure_result(entry)))
                    self.assertTrue(asyncio.run(again.writable(entry)))
                    self.assertEqual(entry.stale_reasons, ())
                    self.assertEqual(words(entry.run), before)
                    # With other decimals it still tells what it told, no more.
                    three = entry.run.with_decimals(3)
                    self.assertEqual(len(three.report.split("\n")), len(before[0].split("\n")))
                    self.assertEqual(words(entry.run.with_decimals(3).with_decimals(None)), before)

    def test_a_result_of_this_version_opens_as_this_version_wrote_it(self):
        for key, _, run, options, _, _ in self.runs:
            with self.subTest(key, method=options.get("method")):
                self.assertEqual(words(as_saved(run, run)), words(run))
                self.assertEqual(words(as_saved(run.as_before(), run)), words(run.as_before()))

    def test_the_pairs_after_an_older_result_stay_older(self):
        omnibus = next(run for key, _, run, options, *_ in self.runs
                       if options.get("method") == "anova")
        new = run_posthoc(omnibus)
        self.assertIn("95% CI [", new.report.split("Post")[0])
        self.assertNotIn(omnibus.result.effect_note, new.as_before().report)
        self.assertNotIn(omnibus.result.effect_note, run_posthoc(omnibus.as_before()).report)


if __name__ == "__main__":
    unittest.main()
