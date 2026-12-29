"""Partial correlations (docs D55), compared with R's ``ppcor``, with the
recursive formula and with the residuals of two regressions."""

from __future__ import annotations

import math
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import partial_correlation as pc  # noqa: E402
from reference_values import cases  # noqa: E402

STUDY = pd.read_csv(ROOT / "examples" / "handbook_study.csv")


def run(frame, x, others, controls, **more):
    return pc.analyze(frame, x, others, controls, assumptions_confirmed=True, controls_confirmed=True,
                      **more)


class ReferenceTests(unittest.TestCase):
    def test_r(self):
        for case in cases("partial"):
            result = run(STUDY, case["x"], [case["y"]], case["controls"], method=case["method"])
            key = f"{case['x']}~{case['y']}"
            q = result.quantity(key)
            with self.subTest(method=case["method"], controls=case["controls"]):
                self.assertAlmostEqual(q.value, case["r"], places=10)
                self.assertAlmostEqual(q.value, case["again"], places=10)
                self.assertAlmostEqual(q.p, case["p"], delta=1e-9 * max(1, case["p"]))
                self.assertEqual(result.quantity("n:" + key).value, case["n"])
                self.assertEqual(result.quantity("df:" + key).value,
                                 case["n"] - 2 - len(case["controls"]))
                self.assertAlmostEqual(result.quantity("zero:" + key).value, case["plain"], places=10)
                self.assertAlmostEqual(result.quantity("share:" + key).value, 100 * case["share_y"],
                                       places=8)
                if case["method"] == "pearson":
                    self.assertAlmostEqual(q.ci_low, case["low"], places=10)
                    self.assertAlmostEqual(q.ci_high, case["high"], places=10)


class DefinitionTests(unittest.TestCase):
    def setUp(self):
        chance = np.random.default_rng(560)
        z, w = chance.normal(size=(2, 90))
        self.frame = pd.DataFrame({
            "x": z + 0.5 * w + chance.normal(size=90), "y": z - w + chance.normal(size=90),
            "z": z, "w": w, "u": chance.exponential(size=90)})

    def test_the_recursive_formula(self):
        r = self.frame.corr()

        def held(a, b, others):
            if not others:
                return r.loc[a, b]
            *rest, last = others
            one, two, three = held(a, b, rest), held(a, last, rest), held(b, last, rest)
            return (one - two * three) / math.sqrt((1 - two ** 2) * (1 - three ** 2))

        for controls in (["z"], ["z", "w"], ["w", "u", "z"]):
            found = run(self.frame, "x", ["y"], controls).quantity("x~y").value
            self.assertAlmostEqual(found, held("x", "y", controls), places=10)

    def test_the_order_of_the_controls_and_their_units_do_not_matter(self):
        frame = self.frame.assign(z=1e6 * self.frame.z + 3e8, w=self.frame.w / 1e5)
        a = run(self.frame, "x", ["y"], ["z", "w", "u"]).quantity("x~y")
        b = run(frame, "x", ["y"], ["u", "w", "z"]).quantity("x~y")
        self.assertAlmostEqual(a.value, b.value, places=9)
        self.assertAlmostEqual(a.p, b.p, places=9)

    def test_partial_spearman_is_the_one_of_the_ranks_and_not_of_the_residuals(self):
        found = run(self.frame, "x", ["y"], ["z"], method="spearman").quantity("x~y")
        ranks = self.frame[["x", "y", "z"]].rank().to_numpy()
        inverse = np.linalg.inv(np.corrcoef(ranks, rowvar=False))
        self.assertAlmostEqual(found.value, -inverse[0, 1] / math.sqrt(inverse[0, 0] * inverse[1, 1]),
                               places=10)
        left = [pc.residuals(self.frame[v].to_numpy(), self.frame[["z"]].to_numpy()) for v in "xy"]
        self.assertGreater(abs(found.value - stats.spearmanr(*left).statistic), 1e-3)

    def test_the_bootstrap_ranks_every_resample_again(self):
        """The same resamples one after the other, with SciPy and without the
        inverse of a matrix."""
        from batch_correlation import _pair_seed

        frame = self.frame.head(40)
        rows = frame[["x", "y", "z"]].to_numpy()
        index = np.random.default_rng(_pair_seed(pc.SEED, "x", "y")).integers(0, 40, size=(pc.RESAMPLES, 40))
        values = []
        for one in index:
            r = stats.spearmanr(rows[one]).statistic
            values.append((r[0, 1] - r[0, 2] * r[1, 2])
                          / math.sqrt((1 - r[0, 2] ** 2) * (1 - r[1, 2] ** 2)))
        found = run(frame, "x", ["y"], ["z"], method="spearman").quantity("x~y")
        np.testing.assert_allclose((found.ci_low, found.ci_high), np.percentile(values, [2.5, 97.5]),
                                   atol=1e-10)
        again = run(frame, "x", ["y"], ["z"], method="spearman").quantity("x~y")
        self.assertEqual((found.ci_low, found.ci_high), (again.ci_low, again.ci_high))

    def test_several_pairs_are_one_family(self):
        result = run(STUDY, "exam_2", ["exam_1", "sleep_hours", "stress_1"], ["study_hours"])
        raw = [q.p_unadjusted for q in result.quantities]
        order = np.argsort(raw)
        wanted, highest = [0.0] * 3, 0.0
        for place, at in enumerate(order):                      # Holm by hand
            highest = max(highest, min(1.0, raw[at] * (3 - place)))
            wanted[at] = highest
        np.testing.assert_allclose([q.p_adjusted for q in result.quantities], wanted)
        self.assertEqual(result.tables[0].columns[-2:], ("p (unadjusted)", "p (Holm)"))
        self.assertTrue(any("different numbers of people" in w for w in result.warnings))

    def test_the_interval_holds_the_true_value(self):
        chance, held = np.random.default_rng(561), 0
        for _ in range(400):
            z = chance.normal(size=30)
            x, y = chance.multivariate_normal([0, 0], [[1, .4], [.4, 1]], 30).T
            q = run(pd.DataFrame({"x": x + z, "y": y - 2 * z, "z": z}), "x", ["y"], ["z"]).quantity("x~y")
            held += q.ci_low <= 0.4 <= q.ci_high
        self.assertAlmostEqual(held / 400, 0.95, delta=0.03)


class RefusalTests(unittest.TestCase):
    def refused(self, words, frame=STUDY, x="exam_1", others=("exam_2",), controls=("study_hours",), **more):
        with self.assertRaisesRegex(ValueError, words):
            pc.analyze(frame, x, others, controls,
                       **(dict(assumptions_confirmed=True, controls_confirmed=True) | more))

    def test_controls_that_say_the_same(self):
        frame = STUDY.assign(minutes=STUDY.study_hours * 60, total=STUDY.age + STUDY.study_hours,
                             always=1.0, same=STUDY.exam_1 * 2)
        self.refused("control variable minutes is determined by study_hours", frame,
                     controls=("study_hours", "minutes"))
        self.refused("control variable total is determined by age, study_hours", frame,
                     controls=("age", "study_hours", "total"))
        self.refused("always has the same value in every complete row", frame,
                     controls=("study_hours", "always"))
        self.refused("control variables determine exam_1; nothing is left of it", frame, controls=("same",))

    def test_too_few_rows_and_wrong_choices(self):
        self.refused("at least 6 complete rows are needed with 1 control", STUDY.head(5))
        self.refused("Choose each variable only once", controls=("exam_1",))
        self.refused("Choose 1–8 control variables", controls=())
        self.refused("Choose 1–20 variables", others=())
        self.refused("Choose Pearson or Spearman", method="kendall")
        self.refused("Confirm why the control variables", controls_confirmed=False)
        self.refused("Confirm the Pearson linearity", assumptions_confirmed=False)
        self.refused("holds text", controls=("faculty",))
        self.refused("identifier", others=("student_id",))

    def test_one_pair_that_cannot_be_calculated_does_not_stop_the_others(self):
        frame = STUDY.assign(twice=STUDY.study_hours * 2)
        result = run(frame, "exam_1", ["exam_2", "twice"], ["study_hours"])
        self.assertTrue(result.quantity("exam_1~exam_2").ok)
        self.assertEqual(result.quantity("exam_1~twice").status, "failed")
        self.assertTrue(any("Not calculated: twice: the control variables determine twice" in w
                            for w in result.warnings))
        self.assertIn("1 tests", " ".join(result.warnings))

    def test_little_left_is_said(self):
        chance = np.random.default_rng(562)
        frame = STUDY.assign(nearly=STUDY.study_hours + chance.normal(0, 0.3, len(STUDY)))
        result = run(frame, "nearly", ["exam_2"], ["study_hours"])
        self.assertTrue(any("more than 90% of nearly" in w for w in result.warnings))


if __name__ == "__main__":
    unittest.main()
