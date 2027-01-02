"""Groups compared on a question with several answers (docs D55): R's ``MRCV``
on its published example, the definitions, and samples in which nothing
differs."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import response_sets as rs  # noqa: E402
import response_tests as rt  # noqa: E402
from reference_values import cases  # noqa: E402


def question(answers: int, **more) -> rs.ResponseSet:
    names = tuple(f"q_{i}" for i in range(1, answers + 1))
    return rs.ResponseSet("q", "Which sources?", columns=names, answers=tuple(
        rs.Answer(str(i), f"Source {i}", name) for i, name in enumerate(names, start=1)), **more)


def table(chosen, group) -> pd.DataFrame:
    chosen = np.asarray(chosen, dtype=float)
    return pd.DataFrame({"group": group, **{f"q_{i + 1}": chosen[:, i] for i in range(chosen.shape[1])}})


class ReferenceTests(unittest.TestCase):
    def test_the_farmers_of_bilder_and_loughin(self):
        for case in cases("several_answers"):
            frame = table(case["chosen"], case["group"])
            answers = frame.shape[1] - 1
            result = rs.analyze(frame, question(answers), group="group", compare="asymptotic",
                                adjust="bonferroni")
            with self.subTest(case["data"]):
                self.assertAlmostEqual(result.quantity("whole").value, case["total"], places=9)
                corrected = result.quantity("whole_corrected")
                self.assertAlmostEqual(corrected.value, case["corrected"], places=8)
                self.assertAlmostEqual(corrected.p, case["p"], places=9)
                self.assertAlmostEqual(result.quantity("whole_df").value, case["df"], places=8)
                rows = result.tables[-2].rows
                for i, chi2 in enumerate(case["each"]):
                    q = result.quantity(f"compare:{i + 1}")
                    self.assertEqual(rows[i][-4], f"{chi2:.2f}")
                    self.assertAlmostEqual(q.p, stats.chi2.sf(chi2, len(set(case["group"])) - 1),
                                           places=9)
                # The smallest adjusted p is the package's Bonferroni p of the whole question.
                smallest = min(result.quantity(f"compare:{i + 1}").p_adjusted for i in range(answers))
                self.assertAlmostEqual(smallest, min(1, case["bonferroni"]), places=9)

    def test_the_published_numbers(self):
        farmers = next(c for c in cases("several_answers") if c["data"] == "farmers")
        result = rs.analyze(table(farmers["chosen"], farmers["group"]), question(5), group="group",
                            compare="asymptotic")
        self.assertEqual(result.tables[-1].rows[0][:2], ("30.84", "28.68"))
        self.assertAlmostEqual(result.quantity("whole_corrected").p, 0.063, places=3)

    def test_the_permutations_agree_with_the_package_s_bootstrap(self):
        for case in cases("several_answers"):
            result = rs.analyze(table(case["chosen"], case["group"]), question(len(case["each"])),
                                group="group", compare="permutation")
            with self.subTest(case["data"]):
                self.assertAlmostEqual(result.quantity("whole_corrected").p, case["bootstrap"],
                                       delta=0.025)


class DefinitionTests(unittest.TestCase):
    def setUp(self):
        chance = np.random.default_rng(570)
        self.group = chance.integers(0, 3, 150)
        first = chance.random((150, 4)) < 0.4
        first[:, 1] |= first[:, 0] & (chance.random(150) < 0.6)
        self.chosen = first.astype(float)

    def test_the_chi_square_of_an_answer_is_the_ordinary_one(self):
        found = rt.answer_chi2(self.chosen, self.group, 3)
        for at in range(4):
            wanted = stats.chi2_contingency(pd.crosstab(self.group, self.chosen[:, at]),
                                            correction=False).statistic
            self.assertAlmostEqual(found[at], wanted, places=9)

    def test_one_answer_alone_is_nearly_its_own_test(self):
        """With one answer there is nothing to correct but the two estimates of
        its variance, within the groups and over all of them."""
        chi2 = rt.answer_chi2(self.chosen[:, :1], self.group, 3).sum()
        corrected, df, p = rt.rao_scott(self.chosen[:, :1], self.group, 3, chi2)
        self.assertAlmostEqual(df, 2, delta=0.1)
        self.assertAlmostEqual(p, stats.chi2.sf(chi2, 2), delta=0.01)

    def test_a_copy_of_an_answer_is_seen_through(self):
        """Twice the same answer doubles the sum of χ² and says nothing new: the
        corrected test stays where it was, the naive one does not."""
        one, two = self.chosen[:, :1], np.repeat(self.chosen[:, :1], 2, axis=1)
        single = rt.answer_chi2(one, self.group, 3).sum()
        p_one, p_two = (rt.rao_scott(x, self.group, 3, total)[2] for x, total in
                        ((one, single), (two, 2 * single)))
        self.assertAlmostEqual(p_one, p_two, delta=0.01)

    def test_a_person_is_counted_once_and_kept_whole(self):
        observed = rt.answer_chi2(self.chosen, self.group, 3)
        each, whole = rt.permutation(self.chosen, self.group, 3, observed, 400, seed=1)
        chance, larger = np.random.default_rng(1), 0
        for order in np.argsort(chance.random((400, 150)), axis=1):
            larger += rt.answer_chi2(self.chosen, self.group[order], 3).sum() >= observed.sum() * (1 - 1e-9)
        self.assertAlmostEqual(whole, (larger + 1) / 401)
        self.assertTrue(((each > 0) & (each <= 1)).all())

    def test_where_nothing_differs_five_percent_are_found(self):
        """Answers that depend strongly on each other, the same in both groups."""
        chance, hits, naive = np.random.default_rng(571), 0, 0
        for _ in range(1200):
            trait = chance.normal(size=120)[:, None]
            chosen = (trait + 0.6 * chance.normal(size=(120, 5)) > [-.4, 0, .2, .5, .8]).astype(float)
            group = np.repeat([0, 1], 60)
            total = rt.answer_chi2(chosen, group, 2).sum()
            hits += rt.rao_scott(chosen, group, 2, total)[2] < 0.05
            naive += stats.chi2.sf(total, 5) < 0.05
        self.assertAlmostEqual(hits / 1200, 0.05, delta=0.02)
        self.assertGreater(naive / 1200, 0.09, "the sum as if the answers were independent")


class ResultTests(unittest.TestCase):
    def setUp(self):
        chance = np.random.default_rng(572)
        self.group = np.repeat(["A", "B"], [70, 60])
        share = np.where(self.group == "A", 0.75, 0.25)[:, None]
        chosen = (chance.random((130, 4)) < np.hstack([share, share * 0 + 0.4, share * 0 + 0.5,
                                                       share * 0])).astype(float)
        self.frame = table(chosen, self.group)

    def test_what_is_added_to_the_description_and_what_stays(self):
        plain = rs.analyze(self.frame, question(4), group="group")
        tested = rs.analyze(self.frame, question(4), group="group", compare="asymptotic")
        self.assertEqual(tested.tables[:len(plain.tables)], plain.tables)
        self.assertEqual(tested.quantities, plain.quantities)
        self.assertEqual(len(tested.tables), len(plain.tables) + 2)
        self.assertIn(rs.GROUPS_DESCRIBED, " ".join(plain.warnings))
        self.assertNotIn(rs.GROUPS_DESCRIBED, " ".join([*tested.warnings, *rs.interpretation(tested)]))
        self.assertNotIn("compare", plain.inputs)
        self.assertEqual({k: tested.inputs[k] for k in ("compare", "adjust")},
                         {"compare": "asymptotic", "adjust": "holm"})

    def test_two_groups_have_a_difference_with_its_interval(self):
        from proportions import newcombe

        result = rs.analyze(self.frame, question(4), group="group", compare="asymptotic")
        a, b = (self.frame.q_1[self.group == g] for g in "AB")
        q = result.quantity("compare:1")
        self.assertAlmostEqual(q.value, 100 * (a.mean() - b.mean()))
        low, high = newcombe(int(a.sum()), 70, int(b.sum()), 60)
        self.assertAlmostEqual(q.ci_low, 100 * low)
        self.assertAlmostEqual(q.ci_high, 100 * high)
        text = " ".join(rs.interpretation(result))
        self.assertIn("the groups differ at the .05 level in: Source 1.", text)

    def test_an_answer_that_nobody_gave_is_named_and_not_tested(self):
        result = rs.analyze(self.frame, question(4), group="group", compare="asymptotic")
        self.assertIsNone(result.quantity("compare:4"))
        self.assertIn("Not tested, because everyone or nobody selected it: Source 4.", result.warnings)
        self.assertIn("3 tests", " ".join(result.warnings))

    def test_groups_in_which_all_say_the_same(self):
        """Group A chose only the first answer, group B only the second: inside
        the groups nothing differs, and the correction divided by zero."""
        frame = table([[1, 0]] * 10 + [[0, 1]] * 10, ["A"] * 10 + ["B"] * 10)
        with self.assertRaises(ValueError) as caught:
            rs.analyze(frame, question(2), group="group", compare="asymptotic")
        self.assertIn("by permutations", str(caught.exception))
        self.assertLess(rs.analyze(frame, question(2), group="group", compare="permutation").quantity("whole_corrected").p, .01)
        # One person who differs is enough for the correction.
        self.assertLess(rs.analyze(table([[1, 0]] * 9 + [[1, 1]] + [[0, 1]] * 10, ["A"] * 10 + ["B"] * 10), question(2), group="group",
                                   compare="asymptotic").quantity("whole_corrected").p, .01)
        from result_language import Wording

        for language in ("lv", "ru"):
            said = Wording(language)(str(caught.exception))
            self.assertRegex(said, "permut|перестановк")
            self.assertNotIn("Within", said)

    def test_the_result_comes_back_as_it_was(self):
        result = rs.analyze(self.frame, question(4), group="group", compare="permutation")
        again = type(result).from_dict(result.to_dict())
        self.assertEqual(rs.interpretation(again), rs.interpretation(result))
        self.assertEqual((result.inputs["seed"], result.inputs["resamples"]), (55, 10_000))
        self.assertEqual(rs.analyze(self.frame, question(4), group="group", compare="permutation").to_dict()
                         ["diagnostics"], result.to_dict()["diagnostics"])

    def test_refusals(self):
        call = lambda frame=self.frame, **more: rs.analyze(  # noqa: E731
            frame, question(4), **({"group": "group", "compare": "asymptotic"} | more))
        for words, more in (("Choose the variable whose groups", {"group": None}),
                            ("among people who answered", {"base": "asked"}),
                            ("choose an adjustment", {"adjust": "none"}),
                            ("Choose how the groups", {"compare": "t"}),
                            ("At least two groups", {"frame": self.frame.head(70)}),
                            ("nothing to compare", {"frame": self.frame.assign(q_1=0, q_2=0, q_3=0)})):
            with self.subTest(words), self.assertRaisesRegex(ValueError, words):
                call(**more)


if __name__ == "__main__":
    unittest.main()
