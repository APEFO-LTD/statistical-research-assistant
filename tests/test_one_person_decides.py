"""One person can alone decide a coefficient: the only one of a category, or
the only one with another value. The model then gives the answer of this person
exactly. Cook's distance and HC3 divide what is left over, 0, by 1 minus the
leverage, 0. That is no number. What a processor made of it was shown as one:
a distance of 0.19, of 1,122 or none, and robust t values of −13, 11 and 16 for
data made in the same way. Found by the research validation lab.
"""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from linear_model import LinearSpec, fit_linear_model  # noqa: E402
from number_style import PROGRAM  # noqa: E402
from process_models import ProcessSpec, _ols, fit_process  # noqa: E402
from regression_analysis import analyze_regression  # noqa: E402
from result_language import Wording  # noqa: E402
from validation_lab import designs  # noqa: E402

SAID = "alone decide a coefficient"


def one_of_a_category(seed: int, n: int = 40) -> pd.DataFrame:
    df = pd.DataFrame(designs.model(seed, n))
    df["f"] = ["other", *["usual"] * (n - 1)]
    return df


def distances(df: pd.DataFrame, columns: list) -> np.ndarray:
    """Cook's distance by its definition: how far all predicted values move
    when one person is left out. Not for a person whom the model needs."""
    x, y = np.column_stack([np.ones(len(df)), *columns]), df["y"].to_numpy(float)
    b = np.linalg.lstsq(x, y, rcond=None)[0]
    spread = ((y - x @ b) ** 2).sum() / (len(y) - x.shape[1])
    found = []
    for person in range(len(y)):
        rest = np.arange(len(y)) != person
        if np.linalg.matrix_rank(x[rest]) < x.shape[1]:
            found.append(np.nan)
            continue
        without = np.linalg.lstsq(x[rest], y[rest], rcond=None)[0]
        found.append(((x @ (b - without)) ** 2).sum() / (x.shape[1] * spread))
    return np.array(found)


class CookTests(unittest.TestCase):
    def test_the_distances_are_those_of_the_others(self):
        for seed in range(8):
            df = one_of_a_category(seed)
            expected = distances(df, [df["x1"], df["x2"], (df["f"] == "other").astype(float)])
            self.assertEqual(int(np.isnan(expected).sum()), 1)
            result = fit_linear_model(df, LinearSpec("y", ("x1", "x2"), ("f",)))
            self.assertAlmostEqual(result.cooks_max, np.nanmax(expected), 9, seed)
            self.assertEqual(result.cooks_over, int(np.nansum(expected > 4 / len(df))), seed)
            self.assertEqual(result.leverage_max, 1.0)
            self.assertIn(f"1 person(s) {SAID}", " ".join(result.warnings))

    def test_nothing_is_said_where_nobody_decides_alone(self):
        df = one_of_a_category(3)
        df.loc[:4, "f"] = "other"
        result = fit_linear_model(df, LinearSpec("y", ("x1", "x2"), ("f",)))
        self.assertNotIn(SAID, " ".join(result.warnings))
        self.assertLess(result.leverage_max, 1)

    def test_an_equation_of_a_path_model(self):
        df = pd.DataFrame(designs.paths(4, 60))
        df["x"] = [40.0, *[50.0] * 59]
        result = fit_process(df, ProcessSpec("4", "x", "y", ("m1",), resamples=1000))
        total = next(e for e in result.equations if e.key == "total")
        expected = distances(df, [df["x"]])
        self.assertAlmostEqual(total.cooks_max, np.nanmax(expected), 9)
        self.assertEqual(total.cooks_over, int(np.nansum(expected > 4 / 60)))


class RobustTests(unittest.TestCase):
    """HC3 is refused with the reason, and the usual standard errors stay."""

    def test_a_linear_model(self):
        df = one_of_a_category(4)
        with self.assertRaisesRegex(ValueError, f"HC3.*1 person\\(s\\) {SAID}"):
            fit_linear_model(df, LinearSpec("y", ("x1", "x2"), ("f",), hc3=True))
        self.assertTrue(np.isfinite(fit_linear_model(df, LinearSpec("y", ("x1", "x2"), ("f",))).coefficients[-1].se))

    def test_a_path_model(self):
        df = pd.DataFrame(designs.paths(4, 60))
        df["x"] = [40.0, *[50.0] * 59]
        with self.assertRaisesRegex(ValueError, f"equation of m1.*HC3.*{SAID}"):
            fit_process(df, ProcessSpec("4", "x", "y", ("m1",), resamples=1000, hc3=True))

    def test_a_regression_with_two_people_and_two_predictors(self):
        df = pd.DataFrame(designs.model(5, 40))
        df["x1"], df["x2"] = [49.0, 52.0, *[50.0] * 38], [53.0, 47.0, *[50.0] * 38]
        with self.assertRaisesRegex(ValueError, f"HC3.*2 person\\(s\\) {SAID}"):
            analyze_regression(df, "y", ["x1", "x2"], robust_hc3=True, assumptions_confirmed=True)
        result = analyze_regression(df, "y", ["x1", "x2"], assumptions_confirmed=True)
        self.assertIn(f"2 person(s) {SAID}", " ".join(result.warnings))

    def test_a_simulated_sample_with_such_a_person_is_left_out(self):
        x = np.column_stack([np.ones(20), [1.0, *[0.0] * 19]])
        self.assertIsNone(_ols(x, np.arange(20.0) ** 1.5, True))
        self.assertIsNotNone(_ols(x, np.arange(20.0) ** 1.5, False))


class WordsTests(unittest.TestCase):
    def test_the_sentence_has_words_in_latvian_and_russian(self):
        result = fit_linear_model(one_of_a_category(3), LinearSpec("y", ("x1", "x2"), ("f",)))
        said = next(text for text in result.warnings if SAID in text)
        for language in ("lv", "ru"):
            wording = Wording(language, PROGRAM.naming("y", "x1", "x2", "f"))
            self.assertNotIn("alone", wording(said))
            self.assertFalse(wording.unknown)


if __name__ == "__main__":
    unittest.main()
