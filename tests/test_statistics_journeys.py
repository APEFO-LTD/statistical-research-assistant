"""D55: the packaged-program journeys of the statistics, on the harness.

The journeys' own code (`tools/windows_gui_e2e.py`) runs on the stand-in window
(`harness_gui`): each text they wait for and each control they press are there,
and the project, the Word file and the reproducibility bundle hold the numbers
that the driver calculates itself or that R did. A Linux harness is no Windows
test: that is the journeys in CI. Synthetic data only.
"""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests", ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from harness_gui import HarnessGui, run_journey  # noqa: E402


class StatisticsJourneyTests(unittest.TestCase):
    def walk(self, name: str):
        with tempfile.TemporaryDirectory() as folder:
            gui = HarnessGui(Path(folder))
            try:
                work = Path(folder) / "work"
                work.mkdir()
                journey = run_journey(name, gui, work)
            finally:
                gui.ws.close()
        self.assertEqual([s["step"] for s in journey.steps if not s["ok"]], [])
        return journey.facts

    def test_one_sample_and_a_changed_share(self):
        facts = self.walk("essential-methods")
        self.assertEqual((facts["calculated_here"]["gained"], facts["calculated_here"]["lost"]), (37, 8))
        self.assertEqual(sorted(facts["r_code"]), ["mcnemar", "one_sample"])

    def test_a_sample_is_planned_and_the_decision_kept(self):
        facts = self.walk("sample-plan")
        self.assertEqual((facts["calculated_here"]["each"], facts["calculated_here"]["recruit"]), (64, 76))
        self.assertEqual(facts["record"]["decision"]["people"], 160)

    def test_the_models_with_categories(self):
        facts = self.walk("category-models")
        self.assertEqual(facts["f"], ["3.39", "7.83", "1.93"])
        self.assertEqual(facts["odds_ratios"], ["1.16", "0.82", "1.16", "1.08"])
        self.assertEqual(facts["letters"], [10.0, 10.0], "the figure on a logarithmic axis too")


if __name__ == "__main__":
    unittest.main()
