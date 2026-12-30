"""Logistic regression with categorical predictors (docs D55C), compared with
R's glm, car and emmeans (tests/reference/d55c_reference.R)."""

from __future__ import annotations

import math
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import logistic_model as lm  # noqa: E402
from reference_values import cases  # noqa: E402

STUDY = ROOT / "examples" / "handbook_study.csv"
FACULTY, FORMAT, WORKS = {"faculty": "Business"}, {"course_format": "on site"}, {"works": "0"}
MODELS = {
    "main": dict(predictors=["study_hours"], factors=["faculty", "course_format"],
                 references={**FACULTY, **FORMAT}, compare="faculty"),
    "two factors": dict(predictors=["sleep_hours"], factors=["faculty", "course_format"],
                        references={**FACULTY, **FORMAT}, product=("faculty", "course_format"),
                        compare="faculty"),
    "factor and number": dict(predictors=["study_hours"], factors=["course_format", "works"],
                              references={**FORMAT, **WORKS}, product=("study_hours", "course_format"),
                              compare="course_format"),
    "two numbers": dict(predictors=["study_hours", "sleep_hours"], factors=["works", "faculty"],
                        references={**WORKS, **FACULTY}, product=("study_hours", "sleep_hours"),
                        compare="works"),
}


def run(name, weights="equal", adjust="holm", **changes):
    return lm.analyze(pd.read_csv(STUDY), "passed_first_try", "1", weights=weights, adjust=adjust,
                      confirmed=True, **{**MODELS[name], **changes})


class ReferenceTests(unittest.TestCase):
    def test_coefficients_and_the_model(self):
        for case in cases("logistic", "d55c"):
            result = run(case["name"])
            q = result.quantity
            with self.subTest(model=case["name"]):
                self.assertEqual((q("n").value, q("events").value, q("df").value),
                                 (case["n"], case["events"], case["df"]))
                for key in ("chi2", "mcfadden", "aic", "auc"):
                    self.assertAlmostEqual(q(key).value, case[key], delta=1e-8 * max(1, case[key]))
                shown = [q("constant"), *(x for x in result.quantities if x.key.startswith("or:"))]
                self.assertEqual(len(shown), len(case["b"]))
                for place, (one, b, se, p) in enumerate(zip(shown, case["b"], case["se"], case["p"])):
                    estimate = one.value if not place else math.log(one.value)
                    limits = (one.ci_low, one.ci_high) if not place else map(math.log, (one.ci_low, one.ci_high))
                    self.assertAlmostEqual(estimate, b, places=8)
                    # glm takes the covariances from the step before its last one.
                    self.assertAlmostEqual(one.p, p, places=6)
                    np.testing.assert_allclose(list(limits), (b - 1.959963984540054 * se,
                                                              b + 1.959963984540054 * se), atol=1e-6)

    def test_each_predictor_as_a_whole_and_its_inflation(self):
        for case in cases("logistic", "d55c"):
            result = run(case["name"])
            found = {x.key[3:]: x for x in result.quantities if x.key.startswith("lr:")}
            for term in case["whole"]:
                name = next((k for k in found if " × " in k), "") if term["term"] == "product" else term["term"]
                with self.subTest(model=case["name"], term=name):
                    self.assertAlmostEqual(found[name].value, term["chi2"], places=7)
                    self.assertAlmostEqual(found[name].p, term["p"], places=8)
                    self.assertIn(f"{term['df']} df", found[name].p_method)
            inflation = [x.value for x in result.quantities if x.key.startswith("gvif:")]
            np.testing.assert_allclose(inflation, case["gvif"], rtol=1e-7)

    def test_adjusted_percentages_and_their_comparison(self):
        for case in cases("logistic", "d55c"):
            for means in case["means"]:
                result = run(case["name"], means["weights"])
                shares = [x for x in result.quantities if x.key.startswith("share:")]
                pairs = [x for x in result.quantities if x.key.startswith("pair:")]
                with self.subTest(model=case["name"], weights=means["weights"]):
                    np.testing.assert_allclose([x.value for x in shares], 100 * np.array(means["share"]),
                                               rtol=1e-7)
                    np.testing.assert_allclose([x.ci_low for x in shares], 100 * np.array(means["low"]), rtol=1e-7)
                    np.testing.assert_allclose([x.ci_high for x in shares], 100 * np.array(means["high"]),
                                               rtol=1e-7)
                    np.testing.assert_allclose([x.value for x in pairs], np.atleast_1d(means["ratio"]), rtol=1e-7)
                    np.testing.assert_allclose([x.ci_low for x in pairs], np.atleast_1d(means["ratio_low"]),
                                               rtol=1e-6)
                    np.testing.assert_allclose([x.p for x in pairs], np.atleast_1d(means["holm"]), rtol=1e-6)

    def test_separation_is_seen_where_glm_never_settles(self):
        """78 small random tables; in 47 of them R's coefficients grow with
        every step, because some combination of predictors splits the outcomes."""
        seen = 0
        for case in cases("separation", "d55c"):
            matrix = np.column_stack([np.ones(len(case["y"])), case["x"], np.array(case["g"]) == "b",
                                      np.array(case["g"]) == "c"]).astype(float)
            kind, infinite = lm.separated(matrix, np.array(case["y"]) == 1)
            seen += bool(kind)
            self.assertEqual(bool(kind), case["grows"], case)
            self.assertEqual(bool(infinite), bool(kind))
        self.assertEqual(seen, 47)

    def test_the_method_for_numbers_alone_gives_the_same_model(self):
        from logistic_analysis import binary_logistic_regression

        df = pd.read_csv(STUDY)
        old = binary_logistic_regression(df, "passed_first_try", ["study_hours", "sleep_hours"], True)
        new = lm.analyze(df, "passed_first_try", "1", predictors=["study_hours", "sleep_hours"],
                         confirmed=True).quantity
        for row in old.coefficients[1:]:
            q = new(f"or:{row.name}")
            np.testing.assert_allclose((q.value, q.ci_low, q.ci_high, q.p),
                                       (row.odds_ratio, row.or_low, row.or_high, row.p), rtol=1e-6)
        self.assertAlmostEqual(new("auc").value, old.roc_auc, places=12)


class SeparationTests(unittest.TestCase):
    def table(self, extra=0):
        """60 people; everybody in category "c" has the event."""
        g = ["a"] * 25 + ["b"] * 25 + ["c"] * 10
        y = [1] * 12 + [0] * 13 + [1] * 9 + [0] * 16 + [1] * (10 - extra) + [0] * extra
        return pd.DataFrame({"g": g, "y": y})

    def test_a_category_without_one_of_the_outcomes(self):
        with self.assertRaises(ValueError) as caught:
            lm.analyze(self.table(), "y", "1", factors=["g"], references={"g": "a"}, confirmed=True)
        self.assertIn("Quasi-complete separation", str(caught.exception))
        self.assertIn("g = c (vs a)", str(caught.exception))
        self.assertNotIn("g = b", str(caught.exception))
        self.assertIsNotNone(lm.analyze(self.table(1), "y", "1", factors=["g"], references={"g": "a"},
                                        confirmed=True))

    def test_a_number_that_decides_the_outcome(self):
        df = pd.DataFrame({"x": np.arange(60.0), "y": (np.arange(60) >= 30).astype(int)})
        with self.assertRaises(ValueError) as caught:
            lm.analyze(df, "y", "1", predictors=["x"], confirmed=True)
        self.assertIn("Complete separation", str(caught.exception))
        df.loc[29, "y"] = 1                     # one person on the wrong side: quasi is gone too
        df.loc[31, "y"] = 0
        self.assertGreater(lm.analyze(df, "y", "1", predictors=["x"], confirmed=True)
                           .quantity("or:x").value, 1)


class DecisionTests(unittest.TestCase):
    """What is the researcher's to say is never filled in."""

    def refused(self, words, name="main", **changes):
        with self.assertRaises(ValueError) as caught:
            run(name, **changes)
        self.assertIn(words, str(caught.exception))

    def test_event_reference_and_weights_are_asked_for(self):
        self.refused("Choose the reference category of course_format", references=FACULTY)
        self.refused("Choose the reference category of faculty", references={**FORMAT, "faculty": "Law"})
        self.refused("Choose how the other category variables are averaged", weights="")
        with self.assertRaisesRegex(ValueError, "Choose which category of passed_first_try is the event"):
            lm.analyze(pd.read_csv(STUDY), "passed_first_try", "yes", predictors=["age"], confirmed=True)
        with self.assertRaisesRegex(ValueError, "Confirm independent"):
            lm.analyze(pd.read_csv(STUDY), "passed_first_try", "1", predictors=["age"])

    def test_an_odds_ratio_has_two_decimals_but_is_never_nothing(self):
        for value, text in ((0.0521, "0.05"), (0.00312, "0.003"), (0.000042, "0.00004"), (0.8216, "0.82"),
                            (29.562, "29.56"), (1234.5, "1234"), (2.5e7, "2.50e+07")):
            self.assertEqual(lm._ratio(value), text)

    def test_the_other_event_turns_the_odds_ratios_round(self):
        one = run("main", compare=None)
        other = lm.analyze(pd.read_csv(STUDY), "passed_first_try", "0", confirmed=True,
                           **{**MODELS["main"], "compare": None})
        for a, b in zip(one.quantities, other.quantities):
            if a.key.startswith("or:"):
                self.assertAlmostEqual(a.value * b.value, 1)
                self.assertAlmostEqual(a.ci_low * b.ci_high, 1)
                self.assertAlmostEqual(a.p, b.p)
        self.assertAlmostEqual(one.quantity("chi2").value, other.quantity("chi2").value)

    def test_the_reference_changes_the_ratios_and_not_the_model(self):
        one, other = run("main"), run("main", references={**FORMAT, "faculty": "Engineering"})
        self.assertAlmostEqual(one.quantity("chi2").value, other.quantity("chi2").value)
        self.assertAlmostEqual(one.quantity("lr:faculty").value, other.quantity("lr:faculty").value)
        self.assertAlmostEqual(one.quantity("gvif:faculty").value, other.quantity("gvif:faculty").value)
        self.assertAlmostEqual(one.quantity("or:faculty = Engineering (vs Business)").value *
                               other.quantity("or:faculty = Business (vs Engineering)").value, 1)
        for code in ("Business", "Engineering", "Social sciences"):
            self.assertAlmostEqual(one.quantity(f"share:0:{code}").value,
                                   other.quantity(f"share:0:{code}").value)

    def test_models_that_cannot_be_trusted_are_refused(self):
        df = pd.read_csv(STUDY)
        df["copy"], df["twice"] = df["faculty"], 2 * df["study_hours"]
        df["three"] = np.arange(len(df)) % 3
        for words, changes in (
                ("determine one another", dict(factors=["faculty", "copy"],
                                               references={**FACULTY, "copy": "Business"})),
                ("determine one another", dict(predictors=["study_hours", "twice"])),
                ("exactly two categories", dict(outcome="three", event="1", predictors=["age"])),
                ("Too few people for this model", dict(factors=["faculty", "course_format"], predictors=[
                    "age", "sleep_hours", "study_hours", "exam_1", "exam_2", "stress_1", "stress_2",
                    "stress_3", "stress_5"], references={**FACULTY, **FORMAT})),
                ("chosen twice", dict(predictors=["age", "age"])),
                ("at least one predictor", {}),
                ("A product needs two", dict(predictors=["age"], product=("age", "sleep_hours"))),
                ("no variation", dict(predictors=["same"]))):
            df["same"] = 1.0
            with self.subTest(words=words, **{k: str(v) for k, v in changes.items()}):
                given = {"outcome": "passed_first_try", "event": "1", **changes}
                with self.assertRaisesRegex(ValueError, words):
                    lm.analyze(df, given.pop("outcome"), given.pop("event"), confirmed=True, **given)


class ResultTests(unittest.TestCase):
    def test_what_a_result_says(self):
        result = run("main")
        text = " ".join(lm.sentences(result))
        self.assertIn("faculty: χ²(2) = ", text)
        self.assertIn("faculty, “Engineering” against “Business”: odds ratio of “1” = 0.82, 95% CI [0.33, 2.04], "
                      "p = .668.", text)
        self.assertIn("study_hours, one unit more: odds ratio of “1” = 1.16", text)
        self.assertIn("No two categories of faculty differ significantly at the .05 level.", text)
        notes = " ".join(result.warnings)
        self.assertIn("An odds ratio is not a ratio of percentages.", notes)
        self.assertIn("It is an association and does not show a cause.", notes)
        self.assertIn("averaged with every combination counting the same", notes)
        self.assertEqual(result.inputs["references"], {"faculty": "Business", "course_format": "on site"})
        again = type(result).from_dict(result.to_dict())
        self.assertEqual(again.to_dict(), result.to_dict())
        self.assertEqual(lm.sentences(again), lm.sentences(result))

    def test_with_a_product_no_single_ratio_is_told_as_the_result(self):
        result = run("two factors")
        said = lm.sentences(result)
        self.assertFalse(any("odds ratio of" in s for s in said if "sleep_hours" not in s))
        self.assertTrue(any("sleep_hours, one unit more: odds ratio of" in s for s in said))
        self.assertIn("The odds ratios of faculty and course_format depend on one another, so no single number "
                      "describes them.", said)
        self.assertTrue(any("holds only where the other one is 0 or in its reference category" in w
                            for w in result.warnings))
        self.assertTrue(any(s.startswith("faculty and its product: χ²(4) = ") for s in said))
        table = next(t for t in result.tables if t.title.startswith("Adjusted percentages"))
        self.assertEqual(table.columns[0], "Where")
        self.assertEqual({row[0] for row in table.rows}, {"course_format = on site", "course_format = online"})

    def test_missing_values_and_labels(self):
        df = pd.read_csv(STUDY)
        result = lm.analyze(df, "passed_first_try", "1", predictors=["sleep_hours"], factors=["works"],
                            references=WORKS, labels={"works": {"0": "no job", "1": "has a job"},
                                                      "passed_first_try": {"0": "failed", "1": "passed"}},
                            confirmed=True)
        self.assertEqual(result.sample["n_missing"], 3)
        self.assertTrue(any("a value of the model is missing: 3 of 160." in w for w in result.warnings))
        self.assertEqual(result.title, "Logistic regression: “passed” in passed_first_try")
        self.assertIsNotNone(result.quantity("or:works = has a job (vs no job)"))


if __name__ == "__main__":
    unittest.main()
