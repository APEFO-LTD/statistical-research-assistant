"""One sample against a reference value (docs D55), compared with R (t.test,
coin's exact signed-rank test, binom.test, wilcox.test's estimate) and with a
count of all possible signs."""

from __future__ import annotations

from itertools import product
import math
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import one_sample as one  # noqa: E402
from reference_values import SIDES, cases, reference  # noqa: E402


def run(values, method, to, side="two-sided", scale="scale", **more):
    frame = pd.DataFrame({"score": values})
    return one.analyze(frame, "score", method=method, reference=to, scale=scale, alternative=side,
                       assumptions_confirmed=True, **more)


class ReferenceTests(unittest.TestCase):
    def near(self, found, wanted, delta=1e-9):
        self.assertAlmostEqual(found, wanted, delta=delta * max(1, abs(wanted)))

    def test_the_t_test(self):
        for case in cases("t"):
            result = run(reference()["samples"][case["data"]], "t", case["reference"],
                         SIDES[case["side"]])
            t, gap, d = (result.quantity(key) for key in ("t", "difference", "d"))
            with self.subTest(case["data"], side=case["side"]):
                self.near(t.value, case["t"])
                self.near(t.p, case["p"])
                self.assertEqual(result.quantity("df").value, case["df"])
                self.near(gap.ci_low, case["low"])
                self.near(gap.ci_high, case["high"])
                self.near(d.value, case["d"])
                self.near(d.ci_low, case["d_low"], 2e-6)
                self.near(d.ci_high, case["d_high"], 2e-6)

    def test_the_signed_ranks_exact_also_with_equal_distances(self):
        for case in cases("wilcoxon"):
            result = run(reference()["samples"][case["data"]], "wilcoxon", case["reference"],
                         SIDES[case["side"]])
            w = result.quantity("w")
            with self.subTest(case["data"], side=case["side"]):
                self.near(w.value, case["w"])
                self.near(w.p, case["p"])
                self.near(result.quantity("r").value, case["r"])
                self.assertEqual(result.quantity("n_ranked").value, case["n"])

    def test_the_signs(self):
        for case in cases("sign"):
            result = run(reference()["samples"][case["data"]], "sign", case["reference"],
                         SIDES[case["side"]])
            share = result.quantity("share")
            with self.subTest(case["data"], side=case["side"]):
                self.near(share.p, case["p"])
                self.near(share.value, 100 * case["above"] / case["n"])
                self.near(share.ci_low, 100 * case["low"])
                self.near(share.ci_high, 100 * case["high"])

    def test_the_estimates_and_their_intervals(self):
        for case in cases("estimate"):
            with self.subTest(case["data"]):
                centre, limits = one.pseudomedian(case["x"])
                self.near(centre, case["pseudomedian"])
                np.testing.assert_allclose(limits, (case["low"], case["high"]), atol=1e-8)
                np.testing.assert_allclose(one.median_interval(case["x"]),
                                           (case["median_low"], case["median_high"]), atol=1e-8)


class DefinitionTests(unittest.TestCase):
    def test_p_is_the_share_of_all_ways_to_give_the_ranks_a_sign(self):
        chance = np.random.default_rng(556)
        for n in (5, 8, 11):
            d = chance.integers(1, 6, n) * chance.choice([-1, 1], n) * 1.0      # with ties
            ranks = stats.rankdata(np.abs(d))
            sums = np.array([ranks[np.array(signs) > 0].sum() for signs in product((-1, 1), repeat=n)])
            plus = ranks[d > 0].sum()
            above, below = (sums >= plus - 1e-9).mean(), (sums <= plus + 1e-9).mean()
            for side, wanted in (("greater", above), ("less", below),
                                 ("two-sided", min(1, 2 * min(above, below)))):
                w, p, how = one.signed_rank_test(d, side)
                with self.subTest(n=n, side=side):
                    self.assertEqual((w, how), (plus, "exact"))
                    self.assertAlmostEqual(p, wanted, places=12)

    def test_scipy_s_exact_test_without_ties_and_its_approximation_for_many_values(self):
        chance = np.random.default_rng(557)
        d = chance.normal(0.2, 1, 45)
        self.assertAlmostEqual(one.signed_rank_test(d)[1],
                               stats.wilcoxon(d, method="exact").pvalue, places=12)
        many = np.round(chance.normal(0.05, 1, 700), 1)
        many = many[many != 0]
        found = one.signed_rank_test(many)
        self.assertEqual(found[2], "asymptotic")
        self.assertAlmostEqual(found[1], stats.wilcoxon(many, method="asymptotic").pvalue, places=12)

    def test_exact_and_approximate_p_meet_where_the_way_changes(self):
        d = np.random.default_rng(558).normal(0.08, 1, one.EXACT_RANKS)
        exact = one.signed_rank_test(d)[1]
        self.assertAlmostEqual(exact, stats.wilcoxon(d, method="asymptotic").pvalue, delta=2e-3)

    def test_the_pseudomedian_does_not_depend_on_the_reference_value(self):
        values = [1, 2, 2, 3, 3, 3, 4, 5, 5, 4, 3, 2]
        first, second = (run(values, "wilcoxon", to).quantity("pseudomedian") for to in (2, 3.5))
        self.assertEqual((first.value, first.interval), (second.value, second.interval))

    def test_the_interval_of_the_median_covers_at_least_95_percent(self):
        for n in (6, 7, 20, 51, 200):
            values = np.arange(1, n + 1)
            low, high = one.median_interval(values)
            k = int(low)                                  # the k-th value from each end
            self.assertEqual(high, n - k + 1)
            self.assertGreaterEqual(1 - 2 * stats.binom.cdf(k - 1, n, 0.5), 0.95)
            self.assertLess(1 - 2 * stats.binom.cdf(k, n, 0.5), 0.95)


class ResultTests(unittest.TestCase):
    def test_what_a_result_says_of_itself(self):
        frame = pd.DataFrame({"score": [48, 55, np.nan, 61, 52, 57, 50, 49]})
        result = one.analyze(frame, "score", method="t", reference=50, scale="scale",
                             alternative="greater", assumptions_confirmed=True)
        self.assertEqual(result.method_id, "one_sample")
        self.assertEqual(result.sample, {"n_total": 8, "n_used": 7, "n_missing": 1})
        self.assertEqual({k: result.inputs[k] for k in ("reference", "alternative", "level", "method")},
                         {"reference": 50.0, "alternative": "greater", "level": 0.95, "method": "t"})
        self.assertIn("Left out because score is missing: n = 1.", result.warnings)
        self.assertTrue(any("one-sided" in note for note in result.warnings))
        text = " ".join(one.sentences(result))
        self.assertIn("A one-sided (greater) one-sample t test compared the mean of score (n = 7", text)
        self.assertIn("with the reference value 50: t(6) = ", text)
        again = type(result).from_dict(result.to_dict())
        self.assertEqual(again.to_dict(), result.to_dict())
        self.assertEqual(one.sentences(again), one.sentences(result))

    def test_a_result_that_is_not_significant_claims_no_equality(self):
        text = " ".join(one.sentences(run([48, 55, 50, 47, 52, 49, 51, 48], "t", 50)))
        self.assertIn("does not show that the reference value is the true one", text)

    def test_the_direction_is_the_one_of_the_estimate(self):
        high, low = [6, 7, 5, 8, 7, 6, 9, 7, 6, 8], [2, 1, 3, 2, 1, 2, 3, 1, 2, 2]
        for method, word in (("t", "the mean of score is {} than 4"),
                             ("wilcoxon", "the values of score tend to be {} than 4")):
            for values, side in ((high, "higher"), (low, "lower")):
                last = one.sentences(run(values, method, 4))[-1]
                with self.subTest(method=method, side=side):
                    self.assertIn(word.format(side), last)
        for values, side in ((high, "above 4 than below it"), (low, "below 4 than above it")):
            self.assertIn(f"more values of score are {side}.",
                          one.sentences(run(values, "sign", 4))[-1])

    def test_a_significant_sign_test_does_not_claim_another_median(self):
        """Most people are exactly at the reference value, and it is the median."""
        result = run([4] * 30 + [5] * 14 + [3] * 2, "sign", 4)
        self.assertEqual(result.quantity("median").value, 4)
        self.assertLess(result.quantity("share").p, 0.05)
        self.assertEqual(one.sentences(result)[-1],
                         "At the .05 level more values of score are above 4 than below it.")

    def test_zeros_are_named_and_left_out_of_the_ranks_only(self):
        result = run([3, 3, 3, 4, 5, 5, 2, 4, 4, 1], "wilcoxon", 3)
        self.assertEqual(result.quantity("zeros").value, 3)
        self.assertEqual(result.quantity("n_ranked").value, 7)
        self.assertEqual(result.quantity("n").value, 10)
        self.assertTrue(any("equal to the reference value: n = 3" in w for w in result.warnings))
        signs = run([3, 3, 3, 4, 5, 5, 2, 4, 4, 1], "sign", 3)
        self.assertEqual([signs.quantity(k).value for k in ("above", "below", "equal")], [5, 2, 3])

    def test_distances_that_are_equal_by_hand_share_a_rank(self):
        # 0.3 - 0.2 and 0.1 - 0.2 differ in the 17th decimal of a computer.
        result = run([0.3, 0.1, 0.4, 0.5, 0.6, 0.0], "wilcoxon", 0.2)
        self.assertEqual(result.quantity("w").value, 1.5 + 3.5 + 5 + 6)

    def test_all_on_one_side_has_no_interval_of_r(self):
        r = run([6, 7, 5, 8, 7, 6], "wilcoxon", 4).quantity("r")
        self.assertEqual(r.value, 1)
        self.assertFalse(r.has_ci)


class RefusalTests(unittest.TestCase):
    """An analysis that means nothing gives a reason and no number."""

    def refused(self, words, frame, variable="x", **more):
        chosen = dict(method="t", reference=3, scale="scale", assumptions_confirmed=True) | more
        with self.assertRaisesRegex(ValueError, words):
            one.analyze(pd.DataFrame(frame), variable, **chosen)

    def test_data(self):
        self.refused("At least three values", {"x": [1, np.nan, 2]})
        self.refused("At least three values are required; x has 0", {"x": [np.nan] * 4})
        self.refused("All values of x are the same", {"x": [4, 4, 4, 4]})
        self.refused("holds text", {"x": ["a", "b", "c", "d"]})
        self.refused("Infinite", {"x": [1, 2, 3, math.inf]})
        self.refused("identifier", {"participant_id": [1, 2, 3, 4]}, "participant_id")
        self.refused("Unknown variable", {"x": [1, 2, 3]}, "y")
        for method in ("wilcoxon", "sign"):
            self.refused("at least five values that differ", {"x": [3, 3, 3, 3, 4, 5, 2, 1]},
                         method=method)

    def test_choices(self):
        data = {"x": [1, 2, 3, 4, 5, 6]}
        self.refused("quantitative variable", data, scale="ordinal")
        self.refused("measurement scale", data, scale="nominal")
        self.refused("Confirm that you reviewed", data, assumptions_confirmed=False)
        self.refused("as a number", data, reference=math.nan)
        self.refused("Choose the one-sample t test", data, method="z")
        self.refused("Unknown alternative", data, alternative="both")

    def test_an_order_is_enough_for_the_sign_test(self):
        result = run([1, 2, 5, 4, 4, 5, 3, 4], "sign", 3, scale="ordinal")
        self.assertEqual(result.quantity("above").value, 5)


if __name__ == "__main__":
    unittest.main()
