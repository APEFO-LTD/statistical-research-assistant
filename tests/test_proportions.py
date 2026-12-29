"""Intervals of proportions (docs D55), compared with R's ``contingencytables``,
with statsmodels and with their definitions."""

from __future__ import annotations

import math
from pathlib import Path
import sys
import unittest
import warnings

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import proportions as pr  # noqa: E402
from reference_values import cases, number  # noqa: E402


class IntervalCase(unittest.TestCase):
    def same(self, found, wanted, places=1e-7):
        for a, b in zip(found, map(number, wanted), strict=True):
            if math.isinf(b):
                self.assertEqual(a, b)
            else:
                self.assertAlmostEqual(a, b, delta=places * max(1, abs(b)))


class ReferenceTests(IntervalCase):
    """R: Fagerland, Lydersen & Laake's programs."""

    def test_one_proportion(self):
        for case in cases("one_proportion"):
            with self.subTest(x=case["x"], n=case["n"]):
                self.same(pr.wilson(case["x"], case["n"]), case["wilson"])
                self.same(pr.clopper_pearson(case["x"], case["n"]), case["exact"])

    def test_two_independent_proportions(self):
        for case in cases("two_proportions"):
            table = case["table"]
            with self.subTest(table=table):
                self.same(pr.newcombe(*table), case["newcombe"])
                self.same(pr.koopman(*table), case["koopman"], 1e-5)
                self.same(pr.miettinen_nurminen(*table), case["miettinen"], 1e-5)

    def test_the_same_people_twice(self):
        for case in cases("mcnemar"):
            both, lost, gained, neither = case["table"]
            with self.subTest(table=case["table"]):
                self.same(pr.newcombe_paired(both, lost, gained, neither), case["change"])


class LibraryTests(IntervalCase):
    def test_statsmodels_agrees_on_random_tables(self):
        from statsmodels.stats.proportion import confint_proportions_2indep as library

        chance = np.random.default_rng(551)
        for _ in range(60):
            n1, n2 = (int(n) for n in chance.integers(5, 150, 2))
            table = (int(chance.integers(1, n1)), n1, int(chance.integers(1, n2)), n2)
            with self.subTest(table=table), warnings.catch_warnings():
                warnings.simplefilter("ignore")
                self.same(pr.newcombe(*table), library(*table, method="newcomb", compare="diff"))
                self.same(pr.koopman(*table),
                          library(*table, method="score", compare="ratio", correction=False))
                self.same(pr.miettinen_nurminen(*table),
                          library(*table, method="score", compare="odds-ratio", correction=True))


class DefinitionTests(IntervalCase):
    def test_wilson_s_limits_are_where_the_score_test_changes_its_mind(self):
        for x, n in ((3, 17), (9, 12), (40, 200)):
            for p in pr.wilson(x, n):
                self.assertAlmostEqual(abs(x / n - p) / math.sqrt(p * (1 - p) / n), pr.Z95, places=9)

    def test_the_exact_limits_have_two_and_a_half_percent_outside(self):
        for x, n in ((3, 17), (9, 12), (40, 200)):
            low, high = pr.clopper_pearson(x, n)
            self.assertAlmostEqual(stats.binom.sf(x - 1, n, low), 0.025, places=9)
            self.assertAlmostEqual(stats.binom.cdf(x, n, high), 0.025, places=9)

    def test_koopman_s_limits_reject_exactly_there(self):
        """The largest likelihood under p1 = ratio · p2, looked for on a fine
        grid instead of by its formula."""
        x1, n1, x2, n2 = 12, 40, 20, 45
        for ratio in pr.koopman(x1, n1, x2, n2):
            p2 = np.linspace(1e-6, min(1, 1 / ratio) - 1e-6, 2_000_001)
            likelihood = (x1 * np.log(ratio * p2) + (n1 - x1) * np.log1p(-ratio * p2)
                          + x2 * np.log(p2) + (n2 - x2) * np.log1p(-p2))
            b = float(p2[likelihood.argmax()])
            a = ratio * b
            score = (x1 - n1 * a) ** 2 / (n1 * a * (1 - a)) + (x2 - n2 * b) ** 2 / (n2 * b * (1 - b))
            self.assertAlmostEqual(score, pr.Z95 ** 2, places=5)

    def test_changing_the_groups_turns_the_intervals_round(self):
        for table in ((14, 31, 15, 27), (0, 15, 6, 14), (25, 25, 18, 24)):
            other = (*table[2:], *table[:2])
            low, high = pr.newcombe(*table)
            self.same(pr.newcombe(*other), (-high, -low))
            for interval in (pr.koopman, pr.miettinen_nurminen):
                low, high = interval(*table)
                turned = tuple(math.inf if x == 0 else 0.0 if math.isinf(x) else 1 / x
                               for x in (high, low))
                self.same(interval(*other), turned, 1e-6)

    def test_the_paired_interval_with_no_correlation_is_the_sum_of_squares(self):
        # 25 in every cell: the two times are independent, phi is 0.
        low, high = pr.newcombe_paired(25, 25, 25, 25)
        l, u = pr.wilson(50, 100)
        self.same((low, high), (-math.hypot(.5 - l, u - .5), math.hypot(.5 - l, u - .5)))


class EdgeTests(IntervalCase):
    def test_a_zero_gives_an_open_end_and_no_invented_number(self):
        self.assertEqual(pr.koopman(3, 10, 0, 12)[1], math.inf)
        self.assertGreater(pr.koopman(3, 10, 0, 12)[0], 1)
        self.assertEqual(pr.koopman(0, 10, 5, 12)[0], 0)
        self.assertEqual(pr.koopman(0, 10, 0, 12), (0, math.inf))
        self.assertEqual(pr.miettinen_nurminen(10, 10, 12, 12), (0, math.inf))
        self.assertEqual(pr.miettinen_nurminen(10, 10, 5, 12)[1], math.inf)
        self.assertTrue(math.isnan(pr.odds_ratio(0, 10, 0, 12)))
        self.assertEqual(pr.odds_ratio(10, 10, 5, 12), math.inf)
        self.assertEqual(pr.odds_of((0.0, 1.0)), (0, math.inf))

    def test_every_interval_stays_in_its_range_and_holds_the_estimate(self):
        for n1, n2 in ((3, 4), (10, 7)):
            for x1 in range(n1 + 1):
                for x2 in range(n2 + 1):
                    low, high = pr.newcombe(x1, n1, x2, n2)
                    self.assertTrue(-1 <= low <= x1 / n1 - x2 / n2 <= high <= 1, (x1, n1, x2, n2))
                    if x2:
                        low, high = pr.koopman(x1, n1, x2, n2)
                        self.assertTrue(0 <= low <= x1 / n1 / (x2 / n2) * (1 + 1e-9) and
                                        high * (1 + 1e-9) >= x1 / n1 / (x2 / n2), (x1, n1, x2, n2))
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    low, high = pr.newcombe_paired(a, b, c, 4)
                    self.assertTrue(-1 <= low <= (c - b) / (a + b + c + 4) <= high <= 1)

    def test_impossible_counts_are_refused(self):
        for wrong in ((5, 4), (-1, 4), (0, 0), (1.5, 4)):
            with self.assertRaises(ValueError):
                pr.clopper_pearson(*wrong)
            with self.assertRaises(ValueError):
                pr.newcombe(*wrong, 1, 3)


class CoverageTests(unittest.TestCase):
    def test_the_intervals_hold_the_true_difference_as_often_as_they_say(self):
        """Every possible result of two groups of 15 and 20, weighted by its
        probability: the average over many true shares is close to 95 %."""
        n1, n2 = 15, 20
        found = [[pr.newcombe(x1, n1, x2, n2) for x2 in range(n2 + 1)] for x1 in range(n1 + 1)]
        low, high = np.array(found)[..., 0], np.array(found)[..., 1]
        held = []
        for p1 in np.arange(0.05, 1, 0.1):
            for p2 in np.arange(0.05, 1, 0.1):
                chance = np.outer(stats.binom.pmf(range(n1 + 1), n1, p1),
                                  stats.binom.pmf(range(n2 + 1), n2, p2))
                held.append(chance[(low <= p1 - p2) & (p1 - p2 <= high)].sum())
        self.assertGreater(np.mean(held), 0.95)
        self.assertGreater(min(held), 0.90)


if __name__ == "__main__":
    unittest.main()
