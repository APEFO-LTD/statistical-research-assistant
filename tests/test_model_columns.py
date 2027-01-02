"""Can the columns of a model be told apart, and are its limits judged on the
scale of the data? Two findings of the review data (docs D55D).

* A predictor that is a copy of another but for the rounding of its values got
  coefficients of millions with opposite signs and a "significant" p, where R's
  ``lm`` gives none. Every model now refuses it by the rule of ``lm``.
* The logistic regression for quantitative predictors refused a calendar year,
  because the constant (the odds of the year 0) was judged as if it were an
  effect; a predictor in large units was hardly judged at all.

The data are ``review/datasets`` (invented). The values of R are those that
``review/reference/07_models.R`` writes.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np  # noqa: E402

from logistic_analysis import binary_logistic_regression  # noqa: E402
from model_design import determined, refusal  # noqa: E402
import pandas as pd  # noqa: E402
import review_package  # noqa: E402

DATA = ROOT / "review" / "datasets"


def run(method, data, roles, **options):
    case = {"id": "T", "method": method, "data": data, "roles": roles, "options": options}
    made, session = review_package.run(case)
    return made, review_package.numbers(case, made, session)


# One model of every kind with x and another column of collinear.csv.
def models(other):
    refs = {"event": "1", "references": "{}"}
    return {
        "regression": ("regression", {"outcome": "y", "predictors": ["x", other]}, {}),
        "linear_model": ("linear_model", {"outcome": "y", "predictors": ["x", other]}, {}),
        "ancova": ("ancova", {"outcome": "y", "group": "part", "covariates": ["x", other]},
                   {"mode": "ancova"}),
        "logistic": ("logistic", {"outcome": "half", "predictors": ["x", other]}, {}),
        "logistic_model": ("logistic_model", {"outcome": "half", "predictors": ["x", other]}, refs),
        "moderation": ("moderation", {"x": "x", "w": other, "y": "y"}, {}),
        "mediation": ("mediation", {"x": "x", "mediators": [other], "y": "y"}, {"resamples": "1000"})}


class CopiesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        frame = pd.read_csv(DATA / "collinear.csv")
        frame["part"] = np.where(np.arange(len(frame)) % 2 == 0, "a", "b")
        chance = np.random.default_rng(3)
        frame["half"] = (chance.random(len(frame)) < 0.5).astype(int)
        cls.frame = frame

    def calculate(self, method, roles, options):
        from workspace_methods import METHODS, default_options, required_confirmations, run_method
        from workspace_state import ResearchSession

        session = ResearchSession()
        session.set_dataset(self.frame.copy(), "collinear.csv")
        for name in self.frame.columns:
            session.confirm_level(name, "nominal" if name in ("part", "half") else "scale")
        chosen = {**default_options(METHODS[method]), **options}
        confirms = {c.key: True for c in required_confirmations(METHODS[method], chosen)}
        return run_method(method, session, roles, chosen, confirms)

    def test_a_copy_but_for_its_rounding_is_refused_by_every_model(self):
        for name, (method, roles, options) in models("almost").items():
            with self.subTest(model=name), self.assertRaises(ValueError) as refused:
                self.calculate(method, roles, options)
            self.assertRegex(str(refused.exception), "collinear|determine one another", name)

    def test_an_exact_copy_is_refused_as_before(self):
        for name, (method, roles, options) in models("double").items():
            with self.subTest(model=name), self.assertRaises(ValueError) as refused:
                self.calculate(method, roles, options)
            self.assertRegex(str(refused.exception), "collinear|determine one another", name)

    def test_a_strong_correlation_is_no_reason_to_refuse(self):
        """r = .999 (a VIF of 694) can be estimated, and is."""
        for name, (method, roles, options) in models("near").items():
            with self.subTest(model=name):
                self.assertIsNotNone(self.calculate(method, roles, options).result)

    def test_the_rule_is_that_of_lm(self):
        """Refused when less than 1e-7 of the length of a column is left over
        by the columns before it, whatever its unit."""
        chance = np.random.default_rng(5)
        x, noise = chance.normal(20, 5, 60), chance.normal(size=60)
        one = np.ones(60)
        noise -= np.column_stack([one, x]) @ np.linalg.lstsq(np.column_stack([one, x]), noise,
                                                             rcond=None)[0]
        noise *= np.linalg.norm(x) / np.linalg.norm(noise)          # as long as x, at right angles
        for share, copy in ((3e-7, None), (3e-8, 2)):
            for unit in (1e-9, 1.0, 1e9):
                matrix = np.column_stack([one, x, unit * (x + share * noise)])
                with self.subTest(share=share, unit=unit):
                    self.assertEqual(determined(matrix), copy)
        self.assertEqual(determined(np.column_stack([one, x, np.zeros(60)])), 2)
        powers = np.column_stack([np.arange(35.0) ** k for k in range(6)])
        self.assertIsNone(determined(powers))           # Wampler's polynomial is no copy

    def test_values_that_are_too_large_are_not_called_collinear(self):
        chance = np.random.default_rng(6)
        matrix = np.column_stack([np.ones(240), chance.normal(50, 8, 240) * 1e12])
        said = refusal(matrix, ["Constant", "money"])
        self.assertIn("money", said)
        self.assertIn("larger unit", said)
        self.assertNotIn("collinear", said)
        self.assertIsNone(refusal(matrix / [1, 1e6], ["Constant", "money"]))

    def test_values_that_hardly_differ_are_refused_with_a_sentence(self):
        """1,000,000,050 with a spread of 8: nothing is left next to the constant.
        The model with categories stopped with "math domain error"."""
        refs = {"event": "1", "references": json.dumps({"group": "old"})}
        for method, roles, options in (
                ("regression", {"outcome": "x", "predictors": ["y_shifted"]}, {}),
                ("logistic_model", {"outcome": "passed", "predictors": ["y_shifted"],
                                    "factors": ["group"]}, refs)):
            with self.subTest(method=method), self.assertRaises(ValueError) as refused:
                run(method, "units.csv", roles, **options)
            self.assertRegex(str(refused.exception), "collinear|determine one another")


class ScaleOfTheDataTests(unittest.TestCase):
    """The limits of the logistic regression, per SD and at the means."""

    @classmethod
    def setUpClass(cls):
        cls.frame = pd.read_csv(DATA / "units.csv")

    def fit(self, predictor, frame=None):
        return binary_logistic_regression(self.frame if frame is None else frame, "passed",
                                          [predictor], True)

    def test_a_calendar_year_is_calculated(self):
        found = self.fit("year")                        # R: glm(passed ~ year, binomial)
        constant, year = found.coefficients
        self.assertAlmostEqual(year.b, 0.20059287, places=6)
        self.assertAlmostEqual(constant.b, -404.836167, places=3)
        self.assertAlmostEqual(found.llr, 34.0886156, places=6)
        self.assertAlmostEqual(year.odds_ratio, np.exp(year.b), places=12)

    def test_the_zero_of_a_predictor_changes_the_constant_only(self):
        moved = self.frame.assign(year=self.frame["year"] - 2018)
        far, near = self.fit("year"), self.fit("year", moved)
        self.assertAlmostEqual(far.coefficients[1].b, near.coefficients[1].b, places=8)
        self.assertAlmostEqual(far.coefficients[1].p, near.coefficients[1].p, places=8)
        self.assertAlmostEqual(far.roc_auc, near.roc_auc, places=12)
        self.assertIsNotNone(near.coefficients[0].odds_ratio)

    def test_odds_that_no_reader_could_use_are_not_given(self):
        constant = self.fit("year").coefficients[0]
        self.assertIsNone(constant.odds_ratio)
        self.assertIsNone(constant.or_low)
        made, _ = run("logistic", "units.csv", {"outcome": "passed", "predictors": ["year"]})
        row = made.tables[0].rows[0]
        self.assertEqual((row[0], row[2], row[3]), ("Intercept", "—", "—"))
        self.assertIn("Intercept", made.report)
        self.assertNotIn("None", made.report)
        self.assertNotIn("OR: Intercept", [r.parameter for r in made.evidence().rows])

    def test_separation_is_refused_in_every_unit(self):
        """What the limit is for: the hours decide all but four outcomes. In
        thousandths of a second the b is a millionth and was not noticed."""
        chance = np.random.default_rng(8)
        hours = np.sort(chance.uniform(0, 20, 60))
        passed = (hours > 10).astype(int)
        for unit in (1.0, 3.6e6, 1 / 24):
            frame = pd.DataFrame({"hours": hours * unit, "second": chance.normal(size=60),
                                  "passed": passed})
            with self.subTest(unit=unit), self.assertRaises(ValueError):
                binary_logistic_regression(frame, "passed", ["hours", "second"], True)


if __name__ == "__main__":
    unittest.main()
