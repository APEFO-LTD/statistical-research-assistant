"""Two independent groups and the table of two variables, calculated again from
their definitions (docs D47: *verified* in the list of what the program can do
means that something independent agrees).

The engine uses SciPy's tests. Here nothing of them is used: sums, ranks,
enumeration of all tables and of all splits of the ranks. Of SciPy only the
distribution functions of t, normal and chi-square are taken. Random data."""

from __future__ import annotations

from itertools import combinations
import math
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from chi_square import analyze_chi_square  # noqa: E402
from group_comparison import compare_independent_groups  # noqa: E402


def midranks(values: np.ndarray) -> np.ndarray:
    """The mean rank of equal values, by counting."""
    return np.array([(values < v).sum() + ((values == v).sum() + 1) / 2 for v in values])


class TwoGroupsTruth(unittest.TestCase):
    def frame(self, a, b) -> pd.DataFrame:
        return pd.DataFrame({"group": ["A"] * len(a) + ["B"] * len(b),
                             "outcome": np.concatenate([a, b])})

    def test_welch_s_t_its_interval_and_hedges_g(self):
        chance = np.random.default_rng(470)
        for size_a, size_b, spread in ((12, 30, 3.0), (25, 9, 0.4), (60, 61, 1.0), (3, 4, 2.0)):
            a = np.round(chance.normal(10, 1, size_a), 2)
            b = np.round(chance.normal(10.8, spread, size_b), 2)
            found = compare_independent_groups(self.frame(a, b), "group", "outcome", "welch",
                                               "scale", True, True)
            va, vb = (sum((x - x.mean()) ** 2) / (len(x) - 1) for x in (a, b))
            difference, error = a.mean() - b.mean(), math.sqrt(va / size_a + vb / size_b)
            df = (va / size_a + vb / size_b) ** 2 / (
                (va / size_a) ** 2 / (size_a - 1) + (vb / size_b) ** 2 / (size_b - 1))
            t = difference / error
            half = stats.t.ppf(0.975, df) * error
            pooled = math.sqrt(((size_a - 1) * va + (size_b - 1) * vb) / (size_a + size_b - 2))
            correction = 1 - 3 / (4 * (size_a + size_b) - 9)
            for name, value in (("statistic", t), ("degrees_of_freedom", df),
                                ("p_value", 2 * stats.t.sf(abs(t), df)),
                                ("mean_difference", difference), ("ci_low", difference - half),
                                ("ci_high", difference + half),
                                ("effect_size", correction * difference / pooled)):
                with self.subTest(sizes=(size_a, size_b), name=name):
                    self.assertAlmostEqual(getattr(found, name), value, delta=1e-10)

    def test_mann_whitney_with_ties_from_the_ranks(self):
        """U by ranks, the rank-biserial correlation by counting pairs, and p
        from the normal distribution with the correction for ties."""
        chance = np.random.default_rng(471)
        for size_a, size_b in ((20, 25), (31, 14), (12, 12)):
            a, b = chance.integers(1, 6, size_a) * 1.0, chance.integers(2, 8, size_b) * 1.0
            found = compare_independent_groups(self.frame(a, b), "group", "outcome",
                                               "mannwhitney", "ordinal", True, True)
            both = np.concatenate([a, b])
            u = midranks(both)[:size_a].sum() - size_a * (size_a + 1) / 2
            wins = sum(int(x > y) - int(x < y) for x in a for y in b)
            total = size_a + size_b
            ties = sum(c ** 3 - c for c in np.unique(both, return_counts=True)[1])
            sigma = math.sqrt(size_a * size_b / 12 * (total + 1 - ties / (total * (total - 1))))
            z = (abs(u - size_a * size_b / 2) - 0.5) / sigma
            with self.subTest(sizes=(size_a, size_b)):
                self.assertAlmostEqual(found.statistic, u, delta=1e-9)
                self.assertAlmostEqual(found.effect_size, wins / (size_a * size_b), delta=1e-12)
                self.assertAlmostEqual(found.p_value, 2 * stats.norm.sf(z), delta=1e-10)

    def test_mann_whitney_without_ties_from_every_split_of_the_ranks(self):
        """Small groups without equal values: the exact p is counted."""
        chance = np.random.default_rng(472)
        for size_a, size_b in ((6, 7), (5, 8)):
            values = chance.permutation(np.arange(1, size_a + size_b + 1)) * 1.0
            found = compare_independent_groups(
                self.frame(values[:size_a], values[size_a:]), "group", "outcome", "mannwhitney",
                "ordinal", True, True)
            middle, u = size_a * size_b / 2, found.statistic
            splits = [sum(split) - size_a * (size_a + 1) / 2
                      for split in combinations(range(1, size_a + size_b + 1), size_a)]
            far = sum(abs(s - middle) >= abs(u - middle) - 1e-9 for s in splits)
            self.assertIn("exact", found.p_method.lower())
            self.assertAlmostEqual(found.p_value, far / len(splits), delta=1e-12)


class TableTruth(unittest.TestCase):
    def table(self, counts) -> pd.DataFrame:
        rows = [(f"r{i}", f"c{j}") for i, row in enumerate(counts) for j, n in enumerate(row)
                for _ in range(n)]
        return pd.DataFrame(rows, columns=["row", "column"])

    def test_chi_square_and_cramer_s_v_from_the_margins(self):
        chance = np.random.default_rng(473)
        for shape in ((2, 2), (2, 4), (3, 3), (4, 5)):
            counts = chance.integers(6, 30, shape)
            found = analyze_chi_square(self.table(counts), "row", "column", True)
            total = counts.sum()
            expected = np.outer(counts.sum(axis=1), counts.sum(axis=0)) / total
            chi2 = sum((o - e) ** 2 / e for o, e in zip(counts.ravel(), expected.ravel()))
            df = (shape[0] - 1) * (shape[1] - 1)
            with self.subTest(shape=shape):
                np.testing.assert_array_equal(found.observed, counts)
                np.testing.assert_allclose(found.expected, expected, rtol=1e-12)
                self.assertEqual((found.df, found.n_complete), (df, total))
                self.assertAlmostEqual(found.chi2, chi2, delta=1e-10)
                self.assertAlmostEqual(found.p_value, stats.chi2.sf(chi2, df), delta=1e-12)
                self.assertAlmostEqual(found.cramers_v,
                                       math.sqrt(chi2 / (total * (min(shape) - 1))), delta=1e-12)

    def test_fisher_s_exact_p_from_every_table_with_the_margins(self):
        for counts in ([[7, 1], [1, 7]], [[3, 7], [8, 2]], [[2, 5], [6, 1]]):
            found = analyze_chi_square(self.table(counts), "row", "column", True)
            (a, b), (c, d) = counts
            first, column, total = a + b, a + c, a + b + c + d
            ways = {x: math.comb(column, x) * math.comb(total - column, first - x)
                    for x in range(max(0, first + column - total), min(first, column) + 1)}
            as_rare = sum(n for n in ways.values() if n <= ways[a])
            with self.subTest(counts=counts):
                self.assertTrue(found.sparse)
                self.assertAlmostEqual(found.fisher_p, as_rare / math.comb(total, first),
                                       delta=1e-12)


if __name__ == "__main__":
    unittest.main()
