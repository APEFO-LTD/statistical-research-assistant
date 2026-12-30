"""Results do not hang on the last digits of the computer's arithmetic
(docs, research validation lab).

48.2 − 43.2 is 5 to a person and 5.000000000000007 to a processor. The lab
found three places where such noise reached a result: ranks of sums, changes
that are all the same, and what an exact model leaves over. The right values
here are calculated with fractions, in which nothing is rounded.
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from omega_analysis import analyze_omega  # noqa: E402
import one_sample  # noqa: E402
from paired_analysis import analyze_paired  # noqa: E402
from regression_analysis import analyze_regression  # noqa: E402
from repeated_analysis import analyze_repeated  # noqa: E402
from rounding import tidy  # noqa: E402
from validation_lab import designs  # noqa: E402


def ranks(values) -> list[Fraction]:
    """Mean ranks, equal values together."""
    return [Fraction(2 * sum(v < x for v in values) + sum(v == x for v in values) + 1, 2) for x in values]


def correlation(a, b) -> float:
    n, ma, mb = len(a), sum(a) / len(a), sum(b) / len(b)
    top = sum((a[i] - ma) * (b[i] - mb) for i in range(n))
    return float(top) / (float(sum((x - ma) ** 2 for x in a)) * float(sum((x - mb) ** 2 for x in b))) ** 0.5


class TidyTests(unittest.TestCase):
    def test_equal_differences_are_equal(self):
        before, after = np.array([43.2, 0.1, 71.7, 12.3]), np.array([48.3, 5.2, 76.8, 17.4])
        self.assertGreater(len(set(after - before)), 1, "to the processor they differ")
        self.assertEqual(set(tidy(after - before, before, after)), {5.1})

    def test_the_unit_makes_no_difference(self):
        before, after = np.array([43.2, 50.1, 71.7]), np.array([48.2, 55.1, 76.7])
        for unit in (1e-12, 1e-6, 1.0, 1e6, 1e12):
            there = tidy(after * unit - before * unit, before * unit, after * unit)
            self.assertEqual(len(set(there)), 1, unit)
            self.assertAlmostEqual(there[0] / (5 * unit), 1, places=12)

    def test_what_was_measured_stays(self):
        a, b = np.array([1_000_000_000.125, 0.0]), np.array([1_000_000_000.0, 0.0])
        self.assertEqual(tidy(a - b, a, b).tolist(), [0.125, 0.0])
        self.assertEqual(tidy(np.zeros(3)).tolist(), [0, 0, 0])


class SumsTests(unittest.TestCase):
    def test_ranks_of_the_other_items(self):
        for seed in (1, 2, 3):
            table = designs.items(seed, 80, [[.8], [.7], [.6], [.5]], scale=0)
            exact = {name: [Fraction(str(v)) for v in values] for name, values in table.items()}
            result = analyze_omega(pd.DataFrame(table), list(table))
            for item in result.diagnostics:
                rest = [sum(values[i] for name, values in exact.items() if name != item.name) for i in range(80)]
                self.assertAlmostEqual(item.rank_item_rest_r, correlation(ranks(exact[item.name]), ranks(rest)),
                                       places=12, msg=(seed, item.name))


class ChangesTests(unittest.TestCase):
    """The same people twice or more often, in several units."""

    UNITS = (1e-12, 1e-3, 1.0, 1e6)

    def test_a_change_that_is_the_same_for_everybody_has_no_t(self):
        table = designs.pairs(5, 20, exactly=5.0)
        for unit in self.UNITS:
            df = pd.DataFrame(table) * unit
            with self.assertRaisesRegex(ValueError, "no variation", msg=str(unit)):
                analyze_paired(df, "before", "after", "paired_t", "scale", True, True)

    def test_a_change_is_the_same_in_every_unit(self):
        for method, given in (("paired_t", {}), ("wilcoxon", {"same": .2}), ("wilcoxon", {"scale": 5})):
            table = pd.DataFrame(designs.pairs(6, 40, **given))
            found = [analyze_paired(table * unit, "before", "after", method, "scale", True, True) for unit in self.UNITS]
            for one in found:
                self.assertAlmostEqual(one.statistic, found[2].statistic, places=7, msg=(method, given))
                self.assertAlmostEqual(one.p_value, found[2].p_value, places=9)
                self.assertAlmostEqual(one.effect_size, found[2].effect_size, places=9)
                self.assertEqual(one.n_unchanged, found[2].n_unchanged)

    def test_several_times_in_every_unit(self):
        names = ["t1", "t2", "t3"]
        for method in ("rm_anova", "friedman"):
            table = pd.DataFrame(designs.waves(7, 20, [0, .4, .8]))
            found = [analyze_repeated(table * unit, names, method, "scale", True, True) for unit in self.UNITS]
            for one in found:
                self.assertAlmostEqual(one.statistic, found[2].statistic, places=7)
                self.assertAlmostEqual(one.p_primary, found[2].p_primary, places=9)
                for pair, same in zip(one.pairs, found[2].pairs):
                    self.assertAlmostEqual(pair.p_raw, same.p_raw, places=9)
        even = pd.DataFrame(designs.waves(8, 12, [0, .5, 1], exactly=True))
        for unit in self.UNITS:
            with self.assertRaises(ValueError, msg=str(unit)):
                analyze_repeated(even * unit, names, "rm_anova", "scale", True, True)

    def test_one_sample_in_every_unit(self):
        table = pd.DataFrame(designs.one(9, 30, place=52))
        for method in ("wilcoxon", "sign", "t"):
            found = [one_sample.analyze(table * unit, "y", method=method, reference=50 * unit, scale="scale",
                                        assumptions_confirmed=True) for unit in self.UNITS]
            key = {"wilcoxon": "w", "sign": "share", "t": "t"}[method]
            for one in found:
                self.assertAlmostEqual(one.quantity(key).value, found[2].quantity(key).value, places=7, msg=method)
                self.assertAlmostEqual(one.quantity(key).p, found[2].quantity(key).p, places=9, msg=method)


class ExactModelTests(unittest.TestCase):
    """An outcome that is calculated from its predictors, such as a total from
    its parts, is described exactly. Every test of what is left over is then a
    test of rounding errors, and the result says so."""

    def test_the_result_says_that_nothing_is_left_over(self):
        table = pd.DataFrame(designs.model(11, 40, effects=(.5, .3), exact=True))
        result = analyze_regression(table, "y", ["x1", "x2"], True)
        said = " ".join(result.warnings)
        self.assertIn("gives the outcome exactly", said)
        for noise in ("Shapiro–Wilk p < .05", "Breusch–Pagan p < .05", "Cook's D"):
            self.assertNotIn(noise, said, "a finding about rounding errors")
        self.assertAlmostEqual(result.coefficients[1].b, .5, places=9)

    def test_an_ordinary_model_does_not(self):
        table = pd.DataFrame(designs.model(12, 40, effects=(.5, .3), noise=.01))
        self.assertNotIn("exactly", " ".join(analyze_regression(table, "y", ["x1", "x2"], True).warnings))

    def test_the_model_with_categories_too(self):
        import linear_model as lm

        table = pd.DataFrame(designs.model(13, 60, effects=(.5,), factor=(0, 3), exact=True))
        result = lm.fit_linear_model(table, lm.LinearSpec("y", ("x1",), ("f",)))
        self.assertIn("gives the outcome exactly", " ".join(result.warnings))


if __name__ == "__main__":
    unittest.main()
