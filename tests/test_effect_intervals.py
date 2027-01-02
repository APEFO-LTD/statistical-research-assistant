"""Intervals of effect sizes (docs D55), compared with R and with their
definitions."""

from __future__ import annotations

import math
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import effect_intervals as ei  # noqa: E402
from reference_values import cases  # noqa: E402


class ReferenceTests(unittest.TestCase):
    def same(self, found, low, high, delta=2e-6):
        self.assertAlmostEqual(found[0], low, delta=delta)
        self.assertAlmostEqual(found[1], high, delta=delta)

    def test_differences_of_means(self):
        for case in cases("two_groups"):
            a, b = np.array(case["a"], float), np.array(case["b"], float)
            pooled = math.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1))
                               / (len(a) + len(b) - 2))
            found = ei.standardized_two(a.mean() - b.mean(), pooled, len(a), len(b))
            with self.subTest(case["data"]):
                self.same(found, case["d_low"], case["d_high"])
                # effectsize gives the interval of g as this one times g / d.
                self.same(found, case["effectsize_low"], case["effectsize_high"], 1e-4)
        for case in cases("t"):
            if case["side"] == "two.sided":
                found = ei.standardized_one(case["d"], 1, case["df"] + 1)
                with self.subTest(case["data"]):
                    self.same(found, case["d_low"], case["d_high"])

    def test_rank_biserial_of_two_groups(self):
        """nparcomp's logit interval of P(b < a) + P(a = b) / 2, to its three decimals."""
        for case in cases("two_groups"):
            with self.subTest(case["data"]):
                self.same(ei.rank_biserial(case["a"], case["b"]), case["r_low"], case["r_high"], 1.5e-3)

    def test_shares_of_variance_and_tables(self):
        for case in cases("eta_squared"):
            with self.subTest(f=case["f"]):
                self.same(ei.eta_squared(case["f"], case["df1"], case["df2"],
                                         case["df1"] + case["df2"] + 1), case["low"], case["high"])
        for case in cases("cramers_v"):
            smaller = min(len(case["table"]), len(case["table"][0]))
            with self.subTest(table=case["table"]):
                self.same(ei.cramers_v(case["chi2"], case["df"], case["n"], smaller),
                          case["low"], case["high"])
        for case in cases("goodness_of_fit"):
            found = ei.cohens_w(case["chi2"], len(case["observed"]) - 1, sum(case["observed"]))
            with self.subTest(observed=case["observed"]):
                self.same(found or (0, 0), case["w_low"], case["w_high"])


class DefinitionTests(unittest.TestCase):
    def test_the_limits_put_two_and_a_half_percent_beyond_the_statistic(self):
        for t, df in ((0, 10), (-3.2, 7), (2.1, 3), (40, 500), (12, 20000)):
            low, high = ei.noncentral_t(t, df)
            self.assertAlmostEqual(stats.nct.sf(t, df, low), 0.025, places=8)
            self.assertAlmostEqual(stats.nct.cdf(t, df, high), 0.025, places=8)
            back = ei.noncentral_t(-t, df)
            self.assertAlmostEqual(back[0], -high, places=6)
        for f, a, b in ((8.96, 2, 152), (80, 4, 300)):
            low, high = ei.noncentral_f(f, a, b)
            self.assertAlmostEqual(stats.ncf.sf(f, a, b, low), 0.025, places=8)
            self.assertAlmostEqual(stats.ncf.cdf(f, a, b, high), 0.025, places=8)

    def test_the_non_central_t_is_the_one_that_random_numbers_have(self):
        """The formula of the library against 400,000 simulated t values."""
        chance, df, shift = np.random.default_rng(552), 12, 1.7
        drawn = (chance.normal(shift, 1, 400_000)
                 / np.sqrt(chance.chisquare(df, 400_000) / df))
        for t in (0.5, 1.7, 3.4):
            self.assertAlmostEqual((drawn <= t).mean(), stats.nct.cdf(t, df, shift), delta=0.003)

    def test_the_two_shares_are_counted_pair_by_pair(self):
        chance = np.random.default_rng(553)
        for n1, n2 in ((8, 13), (20, 11)):
            a, b = chance.integers(1, 6, n1) * 1.0, chance.integers(2, 7, n2) * 1.0
            wins = np.array([[(x > y) + (x == y) / 2 for y in b] for x in a])
            share = wins.mean()
            variance = wins.mean(1).var(ddof=1) / n1 + wins.mean(0).var(ddof=1) / n2
            half = ei.Z95 * math.sqrt(variance) / (share * (1 - share))
            wanted = [2 / (1 + math.exp(-(math.log(share / (1 - share)) + side * half))) - 1
                      for side in (-1, 1)]
            np.testing.assert_allclose(ei.rank_biserial(a, b), wanted, atol=1e-12)
            low, high = ei.rank_biserial(b, a)
            np.testing.assert_allclose((-high, -low), wanted, atol=1e-12)

    def test_the_jackknife_leaves_out_one_by_one(self):
        chance = np.random.default_rng(554)
        for n in (6, 15, 40):
            d = np.round(chance.normal(0.5, 1, n), 1)
            d = d[d != 0]
            whole = ei.signed_share(d)
            rest = np.array([ei.signed_share(np.delete(d, i)) for i in range(len(d))])
            variance = (len(d) - 1) / len(d) * ((rest - rest.mean()) ** 2).sum()
            half = ei.Z95 * math.sqrt(variance) / (whole * (1 - whole))
            wanted = [2 / (1 + math.exp(-(math.log(whole / (1 - whole)) + side * half))) - 1
                      for side in (-1, 1)]
            np.testing.assert_allclose(ei.rank_biserial_paired(d), wanted, atol=1e-12)


class NoIntervalTests(unittest.TestCase):
    """What a method cannot give is None, not a number that looks like one."""

    def test_groups_that_do_not_overlap_and_differences_of_one_sign(self):
        self.assertIsNone(ei.rank_biserial([5, 6, 7], [1, 2, 3]))
        self.assertIsNone(ei.rank_biserial_paired([1, 2, 3, 4]))
        self.assertIsNone(ei.rank_biserial_paired([1, -2]))

    def test_a_statistic_smaller_than_chance_lets_it_be(self):
        self.assertIsNone(ei.cramers_v(0.2, 4, 90, 3))
        self.assertIsNone(ei.cohens_w(0.05, 3, 40))
        self.assertIsNone(ei.eta_squared(0.01, 2, 30, 33))

    def test_an_interval_that_begins_at_zero(self):
        self.assertEqual(ei.cramers_v(5.0, 4, 90, 3)[0], 0)
        self.assertEqual(ei.eta_squared(1.0, 3, 40, 44)[0], 0)

    def test_values_beyond_the_library(self):
        found = ei.standardized_one(5000.0, 0.001, 10)
        self.assertTrue(found is None or all(map(math.isfinite, found)))


class CoverageTests(unittest.TestCase):
    """How often the interval holds the true value, in samples from known
    populations. docs/measurements/d55/README.md has the larger study."""

    def held(self, draw, interval, truth, samples=600):
        found = [interval(*draw()) for _ in range(samples)]
        found = [x for x in found if x is not None]
        return np.mean([low <= truth <= high for low, high in found])

    def test_the_intervals_hold_what_they_promise(self):
        chance = np.random.default_rng(555)

        def standardized(a, b):
            pooled = math.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1))
                               / (len(a) + len(b) - 2))
            return ei.standardized_two(a.mean() - b.mean(), pooled, len(a), len(b))

        two = lambda: (chance.normal(0.8, 1, 12), chance.normal(0, 1, 20))  # noqa: E731
        self.assertAlmostEqual(self.held(two, standardized, 0.8, 400), 0.95, delta=0.03)
        shift = 2 * stats.norm.cdf(0.8 / math.sqrt(2)) - 1
        self.assertAlmostEqual(self.held(two, ei.rank_biserial, shift), 0.955, delta=0.03)


if __name__ == "__main__":
    unittest.main()
