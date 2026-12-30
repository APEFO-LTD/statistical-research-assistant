"""One share, two shares, a change of a share and goodness of fit (docs D55),
compared with R and with counts of all possible tables."""

from __future__ import annotations

from itertools import product
import json
import math
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import categorical_tests as ct  # noqa: E402
from reference_values import SIDES, cases, number  # noqa: E402


def two_groups(x1, n1, x2, n2) -> pd.DataFrame:
    return pd.DataFrame({"group": ["A"] * n1 + ["B"] * n2,
                         "answer": [1] * x1 + [0] * (n1 - x1) + [1] * x2 + [0] * (n2 - x2)})


def pairs(both, lost, gained, neither) -> pd.DataFrame:
    return pd.DataFrame({"t1": [1] * (both + lost) + [0] * (gained + neither),
                         "t2": [1] * both + [0] * lost + [1] * gained + [0] * neither})


class Case(unittest.TestCase):
    def near(self, found, wanted, delta=1e-9):
        wanted = number(wanted)
        self.assertAlmostEqual(found, wanted, delta=delta * max(1, abs(wanted)))


class ReferenceTests(Case):
    def test_one_proportion(self):
        for case in cases("one_proportion"):
            frame = pd.DataFrame({"x": [1] * case["x"] + [0] * (case["n"] - case["x"])})
            for side, p in zip(SIDES.values(), case["p"]):
                result = ct.one_proportion(frame, "x", "1", reference=100 * case["p0"],
                                           alternative=side, labels={"1": "Yes"}, confirmed=True)
                with self.subTest(x=case["x"], n=case["n"], side=side):
                    self.near(result.quantity("difference").p, p)
                    self.near(result.quantity("share").ci_low, 100 * case["wilson"][0], 1e-7)
                    self.near(result.quantity("share_exact").ci_high, 100 * case["exact"][1])

    def test_two_proportions(self):
        for case in cases("two_proportions"):
            x1, n1, x2, n2 = case["table"]
            frame = two_groups(*case["table"])
            for side, p in zip(SIDES.values(), case["p_fisher"]):
                result = ct.two_proportions(frame, "group", "answer", "1", alternative=side,
                                            confirmed=True)
                gap = result.quantity("difference")
                with self.subTest(table=case["table"], side=side):
                    self.near(gap.p, p, 1e-8)
                    self.near(gap.value, 100 * (x1 / n1 - x2 / n2))
                    self.near(gap.ci_low, 100 * case["newcombe"][0], 1e-7)
            z = ct.two_proportions(frame, "group", "answer", "1", test="z", confirmed=True).quantity("z")
            more = ct.two_proportions(frame, "group", "answer", "1", test="z", alternative="greater",
                                      confirmed=True).quantity("z")
            with self.subTest(table=case["table"], test="z"):
                self.near(z.value ** 2, case["chi2"])
                self.near(z.p, case["p_z"])
                self.near(more.p, case["p_z_greater"])

    def test_mcnemar(self):
        for case in cases("mcnemar"):
            if "exact" not in case:
                continue
            frame = pairs(*case["table"])
            find = lambda test, side="two-sided": ct.mcnemar(  # noqa: E731
                frame, "t1", "t2", "1", test=test, alternative=side, same_people=True)
            with self.subTest(table=case["table"]):
                self.near(find("exact").quantity("change").p, case["exact"])
                self.near(find("exact", "greater").quantity("change").p, case["exact_greater"])
                self.near(find("midp").quantity("change").p, case["midp"])
                if case["table"][1] != case["table"][2]:
                    self.near(case["midp"], case["midp_again"])
                else:
                    # As many changed one way as the other: twice the one-sided
                    # mid-p is 1 (exact2x2, and here); contingencytables takes
                    # half of the observed probability from 1 instead.
                    self.assertEqual(find("midp").quantity("change").p, 1)
                    self.assertLess(case["midp_again"], 1)
                self.near(find("chi2").quantity("chi2").value, case["chi2"])
                self.near(find("chi2").quantity("change").p, case["p_chi2"])
                self.near(find("corrected").quantity("chi2").value, case["corrected"])
                self.near(find("corrected").quantity("change").p, case["p_corrected"])
                self.near(find("exact").quantity("change").ci_low, 100 * case["change"][0], 1e-7)
                odds = find("exact").quantity("odds_ratio")
                if odds.has_ci:
                    self.near(odds.ci_low, case["odds"][0], 1e-8)
                    self.near(odds.ci_high, case["odds"][1], 1e-8)

    def test_goodness_of_fit(self):
        for case in cases("goodness_of_fit"):
            codes = [str(i) for i in range(1, len(case["observed"]) + 1)]
            frame = pd.DataFrame({"x": np.repeat(codes, case["observed"])})
            expected = {"kind": "share", "values": dict(zip(codes, case["shares"]))}
            result = ct.goodness_of_fit(frame, "x", expected, confirmed=True)
            with self.subTest(observed=case["observed"]):
                self.near(result.quantity("chi2").value, case["chi2"])
                self.near(result.quantity("chi2").p, case["p"])
                self.near(result.quantity("w").value, case["w"])
                self.assertEqual([row[-1] for row in result.tables[0].rows[:-1]],
                                 [f"{r:.2f}" for r in case["residuals"]])
                if case["exact"] is not None:
                    drawn = ct.goodness_of_fit(frame, "x", expected, p_value="monte_carlo",
                                               confirmed=True).quantity("chi2").p
                    # 10,000 draws: the standard error is below 0.005.
                    self.assertAlmostEqual(drawn, case["exact"], delta=0.015)


class DefinitionTests(Case):
    def test_fisher_s_p_adds_the_tables_that_are_no_more_likely(self):
        x1, n1, x2, n2 = 7, 9, 3, 11
        cases_, n = x1 + x2, n1 + n2
        chance = {x: math.comb(n1, x) * math.comb(n2, cases_ - x) / math.comb(n, cases_)
                  for x in range(max(0, cases_ - n2), min(n1, cases_) + 1)}
        wanted = {"two-sided": sum(p for p in chance.values() if p <= chance[x1] * (1 + 1e-9)),
                  "greater": sum(p for x, p in chance.items() if x >= x1),
                  "less": sum(p for x, p in chance.items() if x <= x1)}
        for side, p in wanted.items():
            found = ct.two_proportions(two_groups(x1, n1, x2, n2), "group", "answer", "1",
                                       alternative=side, confirmed=True)
            self.near(found.quantity("difference").p, p)

    def test_mcnemar_s_exact_p_counts_all_ways_to_change(self):
        for gained, lost in ((7, 2), (1, 6), (3, 3), (0, 5)):
            ways = [sum(way) for way in product((0, 1), repeat=gained + lost)]
            above = np.mean([w >= gained for w in ways])
            below = np.mean([w <= gained for w in ways])
            same = np.mean([w == gained for w in ways])
            for test, side, wanted in (
                    ("exact", "greater", above), ("exact", "less", below),
                    ("exact", "two-sided", min(1, 2 * min(above, below))),
                    ("midp", "greater", above - same / 2),
                    ("midp", "two-sided", min(1, 2 * min(above, below) - same))):
                with self.subTest(gained=gained, lost=lost, test=test, side=side):
                    self.near(ct.mcnemar_p(gained, lost, test, side)[0], wanted)

    def test_the_two_sided_binomial_p(self):
        n, x, p0 = 12, 8, 0.4
        chance = [math.comb(n, k) * p0 ** k * (1 - p0) ** (n - k) for k in range(n + 1)]
        found = ct.one_proportion(pd.DataFrame({"x": [1] * x + [0] * (n - x)}), "x", "1",
                                  reference=40, confirmed=True)
        self.near(found.quantity("difference").p,
                  sum(p for p in chance if p <= chance[x] * (1 + 1e-9)))

    def test_goodness_of_fit_by_hand(self):
        # Mendel's peas (1866): 315, 108, 101 and 32 where 9:3:3:1 is expected.
        observed = {"round yellow": 315, "round green": 108, "wrinkled yellow": 101,
                    "wrinkled green": 32}
        frame = pd.DataFrame({"pea": np.repeat(list(observed), list(observed.values()))})
        shares = dict(zip(observed, (56.25, 18.75, 18.75, 6.25)))
        result = ct.goodness_of_fit(frame, "pea", {"kind": "share", "values": shares},
                                    confirmed=True)
        wanted = [556 * s / 100 for s in shares.values()]
        chi2 = sum((o - e) ** 2 / e for o, e in zip(observed.values(), wanted))
        self.near(result.quantity("chi2").value, chi2)
        self.assertAlmostEqual(result.quantity("chi2").value, 0.470, places=3)
        self.assertAlmostEqual(result.quantity("chi2").p, 0.925, places=3)
        counts = {"kind": "count", "values": dict(zip(observed, wanted))}
        self.near(ct.goodness_of_fit(frame, "pea", counts, confirmed=True).quantity("chi2").p,
                  result.quantity("chi2").p)


class ExpectedTests(unittest.TestCase):
    """Nothing is expected that the researcher did not say."""

    seen = {"a": 30, "b": 20, "c": 10}

    def refused(self, words, expected, seen=None):
        with self.assertRaisesRegex(ValueError, words):
            ct.expected_shares(expected, seen or self.seen)

    def test_equal_shares_are_of_the_categories_that_were_named(self):
        shares, notes = ct.expected_shares({"kind": "equal", "codes": ["a", "b", "c", "d"]}, self.seen)
        self.assertEqual(shares, dict.fromkeys("abcd", 0.25))
        self.assertEqual(notes, [])
        self.refused("“c” occurs in the data and has no expected value",
                     {"kind": "equal", "codes": ["a", "b"]})

    def test_shares_add_up_to_one_hundred_or_to_one(self):
        for values in ({"a": 50, "b": 30, "c": 20}, {"a": .5, "b": .3, "c": .2}):
            self.assertEqual(ct.expected_shares({"kind": "share", "values": values}, self.seen),
                             ({"a": .5, "b": .3, "c": .2}, []))
        shares, notes = ct.expected_shares(
            {"kind": "share", "values": {"a": 33.3, "b": 33.3, "c": 33.3}}, self.seen)
        self.assertAlmostEqual(shares["a"], 1 / 3)
        self.assertEqual(notes, ["The expected shares add up to 99.9 and were scaled to 100."])
        self.refused("add up to 90; they must", {"kind": "share", "values": {"a": 40, "b": 30, "c": 20}})

    def test_counts_are_those_of_this_sample(self):
        shares, _ = ct.expected_shares({"kind": "count", "values": {"a": 24, "b": 24, "c": 12}}, self.seen)
        self.assertEqual(shares, {"a": .4, "b": .4, "c": .2})
        self.refused("add up to 100, and there are 60 values",
                     {"kind": "count", "values": {"a": 40, "b": 40, "c": 20}})

    def test_values_that_mean_nothing(self):
        self.refused("must be 0 or more", {"kind": "share", "values": {"a": 80, "b": 40, "c": -20}})
        self.refused("must be 0 or more", {"kind": "share", "values": {"a": math.nan, "b": 40, "c": 60}})
        self.refused("is not a number", {"kind": "share", "values": {"a": "x", "b": 40, "c": 60}})
        self.refused("“c” occurs in the data", {"kind": "share", "values": {"a": 50, "b": 50, "c": 0}})
        self.refused("At least two categories", {"kind": "share", "values": {"a": 100}}, {"a": 60})
        self.refused("Say what you expect", {"kind": "", "values": {}})

    def test_a_category_that_is_not_expected_and_does_not_occur_is_out(self):
        shares, _ = ct.expected_shares(
            {"kind": "share", "values": {"a": 50, "b": 30, "c": 20, "d": 0}}, self.seen)
        self.assertEqual(list(shares), ["a", "b", "c"])

    def test_the_expectation_is_kept_with_the_result(self):
        frame = pd.DataFrame({"x": list("aaabbbccab")})
        text = json.dumps({"kind": "share", "values": {"a": 40, "b": 40, "c": 20}})
        result = ct.goodness_of_fit(frame, "x", text, confirmed=True)
        self.assertEqual(result.inputs["expected"], json.loads(text))
        self.assertTrue(any("expected counts are below 5" in w for w in result.warnings))
        drawn = ct.goodness_of_fit(frame, "x", text, p_value="monte_carlo", confirmed=True)
        self.assertEqual((drawn.inputs["seed"], drawn.inputs["resamples"]), (55, 10_000))
        self.assertEqual(drawn.to_dict()["quantities"], ct.goodness_of_fit(
            frame, "x", text, p_value="monte_carlo", confirmed=True).to_dict()["quantities"])


class ResultTests(unittest.TestCase):
    def test_labels_stand_for_the_codes(self):
        frame = two_groups(9, 20, 4, 21)
        frame.loc[0, "answer"] = np.nan
        result = ct.two_proportions(frame, "group", "answer", "1", outcome_names={"1": "Yes", "0": "No"},
                                    group_names={"A": "Course", "B": "Control"}, confirmed=True)
        self.assertEqual(result.title, "Two independent proportions: “Yes” by group")
        self.assertEqual(result.tables[0].rows[0][:3], ("Course", "8", "19"))
        self.assertIn("Excluded 1 records missing the group or the answer.", result.warnings)
        text = " ".join(ct.sentences(result))
        self.assertIn("“Yes”: 42.1% in Course and 19.0% in Control", text)
        self.assertEqual(ct.sentences(type(result).from_dict(result.to_dict())), ct.sentences(result))

    def test_a_poor_approximation_says_so_and_shows_the_exact_p(self):
        result = ct.two_proportions(two_groups(3, 10, 0, 12), "group", "answer", "1", test="z",
                                    confirmed=True)
        self.assertTrue(any("Below 5 the z test is a poor approximation" in w for w in result.warnings))
        self.assertIsNotNone(result.quantity("fisher"))
        few = ct.mcnemar(pairs(4, 1, 6, 5), "t1", "t2", "1", test="chi2", same_people=True)
        self.assertTrue(any("Only 7 people changed" in w for w in few.warnings))

    def test_a_ratio_with_a_zero_has_no_number_and_a_reason(self):
        result = ct.two_proportions(two_groups(3, 10, 0, 12), "group", "answer", "1", confirmed=True)
        for key in ("ratio", "odds_ratio"):
            self.assertEqual(result.quantity(key).status, "not_applicable")
            self.assertIn("a zero in the table", result.quantity(key).note)
        self.assertEqual(result.tables[1].rows[1][1], "∞")

    def test_nobody_changed(self):
        result = ct.mcnemar(pairs(33, 0, 0, 9), "t1", "t2", "1", same_people=True)
        self.assertIsNone(result.quantity("change").p)
        self.assertTrue(result.quantity("change").has_ci)
        self.assertIn("Nobody changed, so there is nothing to test.", ct.sentences(result))

    def test_the_direction_of_a_change(self):
        for table, word in (((5, 2, 20, 9), "rose"), ((5, 20, 2, 9), "fell")):
            result = ct.mcnemar(pairs(*table), "t1", "t2", "1", same_people=True)
            self.assertIn(f"the share of “1” {word}.", ct.sentences(result)[-1])

    def test_a_labelled_category_that_nobody_chose_is_a_share_of_zero(self):
        frame = pd.DataFrame({"x": [1, 2, 1, 2, 2, 1, 1]})
        result = ct.one_proportion(frame, "x", "3", labels={"3": "Never"}, confirmed=True)
        self.assertEqual(result.quantity("count").value, 0)
        self.assertGreater(result.quantity("share").ci_high, 0)
        with self.assertRaisesRegex(ValueError, "“4” is not a category of x"):
            ct.one_proportion(frame, "x", "4", labels={"3": "Never"}, confirmed=True)


class RefusalTests(unittest.TestCase):
    def refused(self, words, call, *args, **more):
        with self.assertRaisesRegex(ValueError, words):
            call(*args, **more)

    def test_one_proportion(self):
        frame = pd.DataFrame({"x": [1, 0, 1, 0, 1, 1], "participant_id": range(6)})
        call = lambda **more: ct.one_proportion(  # noqa: E731
            frame, **({"variable": "x", "category": "1", "confirmed": True} | more))
        self.refused("Confirm categorical", call, confirmed=False)
        self.refused("Choose the category", call, category="")
        for wrong in (0, 100, -3, 140):
            self.refused("above 0 and below 100", call, reference=wrong)
        self.refused("Identifiers", call, variable="participant_id")
        self.refused("At least five values", ct.one_proportion, frame.head(4), "x", "1", confirmed=True)

    def test_two_proportions(self):
        frame = two_groups(3, 10, 5, 12)
        call = lambda data=frame, **more: ct.two_proportions(  # noqa: E731
            data, **({"group": "group", "outcome": "answer", "category": "1", "confirmed": True} | more))
        self.refused("Confirm categorical", call, confirmed=False)
        self.refused("Choose Fisher", call, test="exact")
        self.refused("two different", call, outcome="group")
        self.refused("Everyone or no one", call, two_groups(0, 10, 0, 12), outcome_names={"1": "Yes"})
        self.refused("not a category", call, two_groups(0, 10, 0, 12))
        self.refused("Everyone or no one", call, two_groups(10, 10, 12, 12))
        self.refused("three people per group", call, two_groups(1, 2, 5, 12))
        third = pd.concat([frame, pd.DataFrame({"group": ["C"] * 3, "answer": [0, 1, 1]})])
        self.refused("Exactly two groups with an answer are required; group has 3", call, third)
        self.refused("group has 1", call, frame.head(10))

    def test_mcnemar(self):
        frame = pairs(4, 1, 6, 5)
        call = lambda data=frame, **more: ct.mcnemar(  # noqa: E731
            data, **({"before": "t1", "after": "t2", "category": "1", "same_people": True} | more))
        self.refused("same participant", call, same_people=False)
        self.refused("different before and after", call, after="t1")
        self.refused("two-sided", call, test="chi2", alternative="greater")
        self.refused("compares two categories; t1 and t2 have 3", call, frame.replace({"t2": {1: 7}}))
        self.refused("At least five complete pairs", call, frame.head(3))
        self.refused("Choose how", call, test="fisher")


if __name__ == "__main__":
    unittest.main()
