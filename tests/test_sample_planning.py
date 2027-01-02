"""The research planner (docs D55B): how many people, which effect, how narrow.

Compared with R (tests/reference/d55b_reference.R: ``pwr``, ``power.*.test``,
``exact2x2`` and R's own tests on every possible sample), with published tables,
and with simulated studies that the program's own tests analyse."""

from __future__ import annotations

import math
from pathlib import Path
import sys
import unittest
import unittest.mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import sample_planning as sp  # noqa: E402
from reference_values import cases  # noqa: E402
from sample_planning import Assumptions, Problem  # noqa: E402


def plan(design, question="size", **changes):
    return sp.plan(Assumptions(design, question, **changes))


class ReferenceTests(unittest.TestCase):
    """R in tests/reference/d55b_reference.json."""

    def near(self, found, wanted, delta=1e-9):
        self.assertAlmostEqual(found, wanted, delta=delta)

    def test_t_tests(self):
        for case in cases("t", "d55b"):
            design = "two_means" if case["type"] == "two.sample" else "one_mean"
            with self.subTest(**case):
                found = plan(design, way="d", values={"d": case["d"]}, power=case["goal"],
                             side=case["side"], alpha=case["alpha"])
                self.assertEqual(found.groups[0], case["n"])
                self.near(found.power, case["power"])
                paired = plan("paired_means", way="d", values={"d": -case["d"]}, power=case["goal"],
                              side=case["side"], alpha=case["alpha"])
                if design == "one_mean":
                    self.assertEqual((paired.groups, paired.power), (found.groups, found.power))

    def test_welch_with_unequal_spreads_and_sizes(self):
        for case in cases("welch", "d55b"):
            with self.subTest(**case):
                a = Assumptions("two_means", values={"difference": case["gap"], "sd": case["sd"],
                                                     "sd2": case["sd2"]},
                                ratio=case["n2"] / case["n"], side=case["side"])
                self.assertEqual(sp.second(a, case["n"]), case["n2"])
                self.near(sp.power(a, case["n"]), case["power"])

    def test_correlation_exactly(self):
        for case in cases("correlation", "d55b"):
            with self.subTest(**case):
                found = plan("correlation", values={"r": case["r"]}, side=case["side"])
                self.assertEqual(found.groups, (case["n"],))
                self.near(found.power, case["power"], 1e-11)
                # The usual approximation (pwr) is at most two people away.
                self.assertLessEqual(abs(case["pwr_n"] - case["n"]), 2)

    def test_anova(self):
        for case in cases("anova", "d55b"):
            with self.subTest(**case):
                found = plan("anova", way="f", values={"f": case["f"]}, groups=case["groups"],
                             power=case["goal"])
                self.assertEqual(found.groups, (case["n"],) * case["groups"])
                self.near(found.power, case["power"])

    def test_one_share_counts_every_sample(self):
        for case in cases("one_share", "d55b"):
            with self.subTest(**case):
                a = Assumptions("one_proportion", side=case["side"], values={
                    "reference": case["reference"], "share": case["share"]})
                self.near(sp.power(a, case["n"]), case["power"], 1e-12)

    def test_fisher_counts_every_table(self):
        for case in cases("fisher", "d55b"):
            with self.subTest(**case):
                a = Assumptions("two_proportions", side=case["side"], ratio=case["n2"] / case["n"],
                                values={"share": case["share"], "share2": case["share2"]})
                self.assertEqual(sp.second(a, case["n"]), case["n2"])
                self.near(sp.power(a, case["n"]), case["power"], 2e-6)      # power2x2 stops at 1e-6

    def test_the_z_test(self):
        for case in cases("z", "d55b"):
            with self.subTest(**case):
                found = plan("two_proportions", test="z", side=case["side"],
                             values={"share": case["share"], "share2": case["share2"]})
                self.assertEqual(found.groups, (case["n"], case["n"]))
                self.near(found.power, case["power"])

    def test_mcnemar_counts_every_table(self):
        for case in cases("mcnemar", "d55b"):
            with self.subTest(**case):
                a = Assumptions("paired_proportions", side=case["side"],
                                values={"gained": case["gained"], "lost": case["lost"]})
                self.near(sp.power(a, case["n"]), case["power"], 1e-12)

    def test_the_widths_of_the_intervals(self):
        for case in cases("width", "d55b"):
            values = {k: case[k] for k in ("sd", "sd2", "r", "share", "share2") if k in case}
            with self.subTest(**case):
                a = Assumptions(case["design"], "width", values=values, level=case["level"],
                                ratio=case.get("ratio", 1.0), width=case["width"])
                self.near(sp.half_width(a, case["n"]), case["width"], 1e-9 * max(1, case["width"]))
                self.assertEqual(sp.people(a), case["n"], "the width asks for these people again")
        case, = cases("assurance", "d55b")
        found = plan("one_mean", "width", values={"sd": case["sd"]}, width=case["width"])
        self.assertEqual(found.groups, (case["n"],))
        self.near(found.likely, case["chance"], 1e-10)


class PublishedTests(unittest.TestCase):
    """Numbers that others printed: Cohen's "A power primer" (1992, Table 2) and
    the manual of G*Power 3.1 (its example of a one-way ANOVA)."""

    def test_cohen_1992(self):
        for d, wanted in ((0.2, 393), (0.5, 64), (0.8, 26)):
            self.assertAlmostEqual(plan("two_means", way="d", values={"d": d}).groups[0], wanted,
                                   delta=1)
        for r, wanted in ((0.1, 783), (0.3, 85), (0.5, 28)):
            self.assertAlmostEqual(plan("correlation", values={"r": r}).total, wanted, delta=1)
        table = {2: (393, 64, 26), 3: (322, 52, 21), 4: (274, 45, 18), 5: (240, 39, 16),
                 6: (215, 35, 14), 7: (195, 32, 13)}
        for groups, wanted in table.items():
            for f, n in zip((0.1, 0.25, 0.4), wanted):
                with self.subTest(groups=groups, f=f):
                    self.assertAlmostEqual(plan("anova", way="f", values={"f": f}, groups=groups)
                                           .groups[0], n, delta=1)

    def test_g_power_s_ten_groups(self):
        found = plan("anova", way="f", values={"f": 0.25}, groups=10, power=0.95)
        self.assertEqual((found.groups[0], found.total), (39, 390))


class SimulationTests(unittest.TestCase):
    """Studies are drawn from the assumptions and analysed with the tests that
    the program uses; so often they have to be significant."""

    STUDIES = 4000

    def share(self, study, seed, times=None):
        rng, times = np.random.default_rng([55, seed]), times or self.STUDIES
        return sum(study(rng) < 0.05 for _ in range(times)) / times

    def test_welch(self):
        from scipy import stats

        found = plan("two_means", values={"difference": 5, "sd": 8, "sd2": 14}, ratio=0.5)
        n1, n2 = found.groups
        seen = self.share(lambda rng: stats.ttest_ind(rng.normal(5, 8, n1), rng.normal(0, 14, n2),
                                                      equal_var=False).pvalue, 1)
        self.assertAlmostEqual(seen, found.power, delta=0.02)

    def test_correlation(self):
        from scipy import stats

        found = plan("correlation", values={"r": 0.35})

        def study(rng):
            x = rng.normal(size=found.total)
            return stats.pearsonr(x, 0.35 * x + math.sqrt(1 - 0.35 ** 2) *
                                  rng.normal(size=found.total)).pvalue

        self.assertAlmostEqual(self.share(study, 2), found.power, delta=0.02)

    def test_the_program_s_own_tests_of_shares(self):
        """The planner's exact power and the engine's p (categorical_tests)."""
        import pandas as pd
        import categorical_tests as ct

        one = plan("one_proportion", values={"reference": 50, "share": 70})
        mc = plan("paired_proportions", values={"gained": 40, "lost": 10})
        two = plan("two_proportions", values={"share": 30, "share2": 70})

        def share(rng):
            df = pd.DataFrame({"v": rng.random(one.total) < 0.7}).astype(int)
            return ct.one_proportion(df, "v", "1", reference=50, confirmed=True).quantity("difference").p

        def change(rng):
            kind = rng.choice(3, mc.total, p=(0.4, 0.1, 0.5))
            df = pd.DataFrame({"a": np.where(kind == 1, 1, 0), "b": np.where(kind == 0, 1, 0)})
            return ct.mcnemar(df, "a", "b", "1", same_people=True).quantity("change").p

        def shares(rng):
            n1, n2 = two.groups
            df = pd.DataFrame({"g": ["a"] * n1 + ["b"] * n2, "v": np.concatenate([
                rng.random(n1) < 0.3, rng.random(n2) < 0.7]).astype(int)})
            return ct.two_proportions(df, "g", "v", "1", confirmed=True).quantity("difference").p

        for seed, (study, planned) in enumerate(((share, one), (change, mc), (shares, two)), 3):
            with self.subTest(design=planned.assumptions.design):
                self.assertAlmostEqual(self.share(study, seed, 500), planned.power, delta=0.055)


class AnswerTests(unittest.TestCase):
    def test_one_person_less_is_not_enough(self):
        for design, changes in (
                ("one_mean", {"values": {"difference": 3, "sd": 9}}),
                ("two_means", {"values": {"difference": 5, "sd": 8, "sd2": 14}, "ratio": 2.0}),
                ("paired_means", {"way": "sds", "values": {"difference": 3, "sd": 10, "sd2": 12,
                                                           "r": 0.6}}),
                ("correlation", {"values": {"r": -0.25}}),
                ("anova", {"values": {"means": [50, 52, 57], "sd": 10}})):
            with self.subTest(design=design):
                a = Assumptions(design, **changes)
                n = sp.people(a)
                self.assertGreaterEqual(sp.power(a, n), a.power)
                self.assertLess(sp.power(a, n - 1), a.power)

    def test_a_power_that_goes_up_and_down_has_settled(self):
        """The first size that reaches the goal is not enough: with one person
        more the power falls below it again."""
        a = Assumptions("one_proportion", values={"reference": 50, "share": 65})
        n = sp.people(a)
        powers = {k: sp.power(a, k) for k in range(60, 260)}
        first = min(k for k, value in powers.items() if value >= 0.8)
        self.assertLess(first, n)
        self.assertLess(powers[n - 1], 0.8)
        self.assertTrue(all(value >= 0.8 for k, value in powers.items() if k >= n))
        self.assertIn("steps", sp.plan(a).notes)

    def test_the_smallest_effect_has_the_wanted_power(self):
        for design, name, changes in (
                ("one_mean", "d", {"way": "d"}), ("two_means", "d", {"way": "d", "ratio": 1.5}),
                ("two_means", "d", {"values": {"sd": 8, "sd2": 14}}),
                ("paired_means", "dz", {"way": "d"}), ("correlation", "r", {}),
                ("anova", "f", {"way": "f", "groups": 4})):
            with self.subTest(design=design, **changes):
                found = plan(design, "detect", n=45, **changes)
                a = found.assumptions
                spreads = sp._width_effect(a).spreads if "values" in changes else (1.0, 1.0)
                effect = sp.Effect(name, found.detect[name], spreads=spreads)
                self.assertAlmostEqual(sp.power(a, 45, effect), 0.8, places=8)
                self.assertIsNone(found.power, "no effect is expected, so nothing is said of it")

    def test_shares_are_looked_for_on_both_sides(self):
        found = plan("two_proportions", "detect", n=100, values={"share": 60})
        a = found.assumptions
        for side in ("above", "below"):
            effect = sp.Effect("share", 1, shares=(0.6, found.detect[side]))
            self.assertAlmostEqual(sp.power(a, 100, effect), 0.8, places=5)
        self.assertGreater(found.detect["above"], 0.6)
        self.assertNotIn("steps", found.notes, "the number of people was given")
        near = plan("one_proportion", "detect", n=20, values={"reference": 90})
        self.assertNotIn("above", near.detect, "no share above 90% can be found with 20 people")

    def test_nobody_against_everybody_still_needs_enough_people(self):
        """0 % against 100 % leaves no chance, so the test rejects always or
        never. Three people a group were called enough at α = .001, where the
        p of that table is .014."""
        from scipy import stats

        for alpha in (.05, .01, .001):
            n = sp.people(Assumptions("two_proportions", test="z", alpha=alpha, values={"share": 0, "share2": 100}))
            p = lambda people: 2 * stats.norm.sf(math.sqrt(2 * people))  # noqa: E731
            self.assertLessEqual(p(n), alpha)
            if n > 2:
                self.assertEqual(sp._z_power(0.0, 1.0, n - 1, n - 1, alpha, "two-sided"), float(p(n - 1) <= alpha))
        self.assertEqual(sp._z_power(0.0, 1.0, 3, 3, .001, "two-sided"), 0.0)
        self.assertEqual(sp._z_power(0.0, 1.0, 6, 6, .001, "two-sided"), 1.0)

    def test_people_that_can_be_reached_and_the_effect_that_is_expected(self):
        found = plan("two_means", "detect", n=50, values={"difference": 5, "sd": 10}, dropout=20)
        self.assertEqual((found.groups, found.recruit), ((50, 50), (63, 63)))
        self.assertAlmostEqual(found.power, 0.6968934, places=6)
        self.assertGreater(found.detect["d"], 0.5)

    def test_people_to_analyse_are_not_the_people_to_recruit(self):
        found = plan("two_means", way="d", values={"d": 0.5}, dropout=15)
        self.assertEqual((found.groups, found.total), ((64, 64), 128))
        self.assertEqual((found.recruit, found.recruit_total), ((76, 76), 152))
        self.assertGreaterEqual(76 * 0.85, 64)
        self.assertLess(75 * 0.85, 64)
        self.assertEqual(sp.recruit(100, 0), 100)
        self.assertEqual(sp.recruit(90, 10), 100, "no person more by rounding")
        self.assertIn("no_dropout", plan("one_mean", way="d", values={"d": 0.5}).notes)

    def test_a_smaller_effect_needs_more_people(self):
        for design, values in (("two_means", {"difference": 5, "sd": 10}),
                               ("two_proportions", {"share": 30, "share2": 50}),
                               ("paired_proportions", {"gained": 30, "lost": 10})):
            with self.subTest(design=design):
                found = plan(design, values=values)
                rows = sp.what_if(found)
                self.assertEqual(rows[0][2], found.groups[0])
                self.assertAlmostEqual(rows[0][1], found.power)
                needed, powers = [r[2] for r in rows], [r[1] for r in rows]
                self.assertEqual(needed, sorted(needed))
                self.assertEqual(powers, sorted(powers, reverse=True))
                lines = sp.curves(found, points=12)
                self.assertEqual(len(lines), 3)
                self.assertIn((found.groups[0], found.power), [
                    (n, p) for n, p in lines[0][1]])
        self.assertAlmostEqual(sp.what_if(plan("paired_proportions", values={
            "gained": 30, "lost": 10}))[-1][0].shares[0], 0.25)

    def test_an_exact_test_costs_a_few_people_more(self):
        shares = {"share": 60, "share2": 75}
        self.assertGreater(plan("two_proportions", values=shares).total,
                           plan("two_proportions", values=shares, test="z").total)

    def test_the_width_says_how_likely_it_is(self):
        found = plan("one_mean", "width", values={"sd": 10}, width=2)
        self.assertLessEqual(found.width, 2)
        self.assertTrue(0.45 < found.likely < 0.6)
        self.assertIsNone(found.power, "a plan for precision has no power")
        self.assertIn("width_spread", found.notes)


class RefusalTests(unittest.TestCase):
    def refused(self, key, name, design, question="size", **changes):
        with self.subTest(key=key, field=name, design=design):
            with self.assertRaises(Problem) as caught:
                plan(design, question, **changes)
            self.assertEqual((caught.exception.key, caught.exception.field), (key, name))

    def test_nothing_is_assumed_for_the_researcher(self):
        for design, ways in sp.WAYS.items():
            for way in ways:
                fields = [f for f in sp.FIELDS[design, way] if f not in sp.OPTIONAL or way == "sds"]
                groups = {"groups": 3} if design == "anova" else {}
                self.refused("missing", fields[0], design, way=way, **groups)
        self.refused("missing", "width", "one_mean", "width", values={"sd": 1})
        self.refused("missing", "n", "one_mean", "detect", way="d")
        self.assertIsNone(sp.effect(Assumptions("two_means", values={
            "difference": 1, "sd": 2})).__dict__.get("source"))

    def test_values_that_mean_nothing(self):
        self.refused("zero", "difference", "two_means", values={"difference": 0, "sd": 1})
        self.refused("range", "sd", "two_means", values={"difference": 1, "sd": -1})
        self.refused("number", "sd", "two_means", values={"difference": 1, "sd": "ten"})
        self.refused("range", "r", "correlation", values={"r": 1})
        self.refused("zero", "r", "correlation", values={"r": 0})
        self.refused("same", "share", "one_proportion", values={"reference": 50, "share": 50})
        self.refused("range", "reference", "one_proportion", values={"reference": 0, "share": 5})
        self.refused("sum", "lost", "paired_proportions", values={"gained": 70, "lost": 40})
        self.refused("same", "means", "anova", values={"means": [5, 5, 5], "sd": 1})
        self.refused("means", "means", "anova", values={"means": [5, 6], "sd": 1})

    def test_settings_out_of_range(self):
        good = {"way": "d", "values": {"d": 0.5}}
        for name, value in (("alpha", 0.9), ("power", 0.3), ("dropout", 95), ("ratio", 50)):
            self.refused("range", name, "two_means", **good, **{name: value})
        self.refused("side", "side", "anova", way="f", values={"f": 0.2}, side="one-sided")
        self.refused("range", "groups", "anova", way="f", values={"f": 0.2}, groups=1)
        self.refused("level", "level", "one_mean", "width", values={"sd": 1}, width=1, level=0.5)
        self.refused("range", "n", "one_mean", "detect", way="d", n=1)

    def test_what_is_not_supported_says_so(self):
        self.refused("question", "question", "anova", "width", way="f", values={"f": 0.2}, width=1)
        self.refused("question", "question", "paired_proportions", "width", width=1)
        self.refused("design", "design", "mixed_model")

    def test_a_calculation_that_gives_no_number_gives_no_plan(self):
        """SciPy's non-central t is not a number in its far tails, and
        min(1.0, nan) is 1.0: five people seemed to be enough for r = .8."""
        found = [sp.power(Assumptions("correlation", values={"r": 0.8}), n) for n in range(5, 10)]
        self.assertEqual(found, sorted(found))
        self.assertLess(found[0], 0.45)
        for d in (0.01, 5, 19.9):
            for n in (3, 50, 90_000):
                self.assertTrue(0.04 < sp.power(Assumptions("one_mean", way="d", values={"d": d}), n)
                                <= 1)
        with unittest.mock.patch.object(sp, "_power", return_value=math.nan):
            self.refused("calculation", "", "one_mean", way="d", values={"d": 0.5})

    def test_more_people_than_there_are(self):
        self.refused("too_many", "", "two_means", way="d", values={"d": 0.001})
        self.refused("too_many", "", "two_proportions", values={"share": 50, "share2": 51})
        # The z test has a formula and needs no table.
        self.assertGreater(plan("two_proportions", test="z", values={"share": 50, "share2": 51})
                           .total, 70_000)

    def test_no_function_takes_the_result_of_a_study(self):
        """Power from the observed effect only repeats p (Hoenig & Heisey, 2001)."""
        for name in dir(sp):
            self.assertNotRegex(name.lower(), "post|observed|retro")
        self.assertIn("Hoenig", sp.__doc__)


if __name__ == "__main__":
    unittest.main()
