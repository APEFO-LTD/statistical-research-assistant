"""The synthetic example of docs D55 (``examples/sample_workshop.csv``): it is
what its tool makes, and the results that the acceptance list names are those
that can be worked out by hand from its set counts."""

from __future__ import annotations

from math import comb, sqrt
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import make_workshop_example as made  # noqa: E402
import categorical_tests as ct  # noqa: E402
from data_loader import load_dataset  # noqa: E402


class WorkshopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = load_dataset(made.TARGET)

    def test_the_file_is_what_the_tool_makes(self):
        self.assertEqual(made.main(["--check"]), 0)
        self.assertEqual(len(self.df), 120)

    def test_the_change_of_a_share_by_hand(self):
        result = ct.mcnemar(self.df, "ready_before", "ready_after", "yes", same_people=True)
        self.assertEqual(result.inputs["table"], [40, 8, 37, 33])
        self.assertAlmostEqual(result.quantity("change").value, 100 * (37 - 8) / 118)
        tail = sum(comb(45, k) for k in range(9)) / 2 ** 45
        self.assertAlmostEqual(result.quantity("change").p, 2 * tail, places=15)

    def test_the_shares_by_hand(self):
        one = ct.one_proportion(self.df, "would_recommend", "yes", reference=70, confirmed=True)
        self.assertEqual((one.quantity("count").value, one.quantity("n").value), (93, 114))
        two = ct.two_proportions(self.df, "format", "would_recommend", "yes", confirmed=True)
        self.assertEqual(two.inputs["counts"], [[45, 62], [48, 52]])
        self.assertAlmostEqual(two.quantity("difference").value, 100 * (45 / 62 - 48 / 52))

    def test_the_expected_distribution_by_hand(self):
        expected = {"kind": "share", "values": {"Business": 40, "Engineering": 35,
                                                "Social sciences": 25}}
        result = ct.goodness_of_fit(self.df, "programme", expected, confirmed=True)
        chi2 = (54 - 48) ** 2 / 48 + (36 - 42) ** 2 / 42 + (30 - 30) ** 2 / 30
        self.assertAlmostEqual(result.quantity("chi2").value, chi2)
        self.assertAlmostEqual(result.quantity("w").value, sqrt(chi2 / 120))


if __name__ == "__main__":
    unittest.main()
