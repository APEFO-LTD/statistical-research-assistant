"""Two-way ANOVA (docs D55C), compared with R's car and emmeans
(tests/reference/d55c_reference.R), on invented data and on R's warpbreaks."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import factorial_anova as fa  # noqa: E402
from reference_values import cases  # noqa: E402


def data(name) -> tuple:
    if name == "study":
        return pd.read_csv(ROOT / "examples" / "handbook_study.csv"), "exam_2", "faculty", "course_format"
    case = next(c for c in cases("data", "d55c") if c["name"] == name)
    return pd.DataFrame({k: case[k] for k in ("y", "a", "b")}), "y", "a", "b"


def run(name, squares="III", **changes):
    df, y, a, b = data(name)
    return fa.analyze(df, y, a, b, squares=squares, confirmed=True, **changes), a, b


class ReferenceTests(unittest.TestCase):
    def test_both_kinds_of_sums_of_squares(self):
        for case in cases("factorial", "d55c"):
            for test in case["tests"]:
                result, a, b = run(case["name"], test["type"])
                key = {"a": a, "b": b}.get(test["effect"], f"{a} × {b}")
                f, eta = result.quantity(f"f:{key}"), result.quantity(f"eta:{key}")
                with self.subTest(data=case["name"], type=test["type"], effect=test["effect"]):
                    self.assertAlmostEqual(f.value, test["f"], delta=1e-8 * max(1, test["f"]))
                    self.assertAlmostEqual(f.p, test["p"], places=9)
                    self.assertIn(f"F({test['df']}, {test['df_error']})", f.label)
                    self.assertAlmostEqual(eta.value, test["eta"], places=9)
                    if eta.ci_low is not None:
                        np.testing.assert_allclose((eta.ci_low, eta.ci_high), (test["low"], test["high"]),
                                                   atol=1e-7)
                    else:
                        self.assertEqual(test["high"], 0, "no interval only where R's is empty")

    def test_estimated_means_and_differences(self):
        for case in cases("factorial", "d55c"):
            for kind, changes in (("equal", dict(compare="marginal", weights="equal")),
                                  ("proportional", dict(compare="marginal", weights="proportional")),
                                  ("simple", dict(compare="simple"))):
                df, y, a, b = data(case["name"])
                result = fa.analyze(df, y, a, b, squares="III", focus=a, confirmed=True, **changes)
                means = [q for q in result.quantities if q.key.startswith("mean:")]
                pairs = [q for q in result.quantities if q.key.startswith("pair:")]
                wanted = {k: np.atleast_1d(v) for k, v in case[kind].items()}
                with self.subTest(data=case["name"], kind=kind):
                    np.testing.assert_allclose([q.value for q in means], wanted["mean"], rtol=1e-9)
                    np.testing.assert_allclose([q.ci_low for q in means], wanted["low"], rtol=1e-8)
                    np.testing.assert_allclose([q.value for q in pairs], wanted["gap"], atol=1e-9)
                    np.testing.assert_allclose([q.ci_high for q in pairs], wanted["gap_high"], atol=1e-8)
                    np.testing.assert_allclose([q.p for q in pairs], wanted["holm"], atol=1e-9)

    def test_levene(self):
        for case in cases("factorial", "d55c"):
            result, *_ = run(case["name"])
            self.assertAlmostEqual(result.diagnostics[0].p, case["levene"], places=9)


class DefinitionTests(unittest.TestCase):
    def test_equal_cells_make_the_kinds_agree(self):
        two, *_ = run("warpbreaks", "II")
        three, *_ = run("warpbreaks", "III")
        for a, b in zip(two.quantities, three.quantities):
            self.assertAlmostEqual(a.value, b.value, places=9)
        self.assertTrue(any("give the same result" in w for w in two.warnings))
        # The published table of warpbreaks: F = 8.50, 3.77 and 4.19.
        self.assertEqual([f"{two.quantity(f'f:{k}').value:.2f}" for k in ("a", "b", "a × b")],
                         ["8.50", "3.77", "4.19"])

    def test_unequal_cells_make_them_differ_and_the_interaction_is_the_same(self):
        two, a, b = run("uneven", "II")
        three, *_ = run("uneven", "III")
        self.assertNotAlmostEqual(two.quantity(f"f:{a}").value, three.quantity(f"f:{a}").value, places=2)
        self.assertAlmostEqual(two.quantity("f:a × b").value, three.quantity("f:a × b").value)

    def test_the_order_of_the_variables_does_not_matter(self):
        df, y, a, b = data("uneven")
        for kind in fa.TYPES:
            one = fa.analyze(df, y, a, b, squares=kind, confirmed=True)
            other = fa.analyze(df, y, b, a, squares=kind, confirmed=True)
            for name, back in ((a, a), (b, b), ("a × b", "b × a")):
                self.assertAlmostEqual(one.quantity(f"f:{name}").value, other.quantity(f"f:{back}").value)

    def test_the_interval_of_partial_eta_holds_what_it_promises(self):
        rng, held, times = np.random.default_rng(55), 0, 500
        means = np.array([[0.0, 0.0], [0.0, 0.8]])
        cells = np.repeat([[0, 0], [0, 1], [1, 0], [1, 1]], 20, axis=0)
        real = means[cells[:, 0], cells[:, 1]]
        grand = means.mean()
        a = means.mean(axis=1) - grand
        true = (a ** 2).mean() / ((a ** 2).mean() + 1)
        df = pd.DataFrame({"a": cells[:, 0], "b": cells[:, 1]})
        for _ in range(times):
            df["y"] = real + rng.normal(size=len(df))
            eta = fa.analyze(df, "y", "a", "b", squares="III", confirmed=True).quantity("eta:a")
            held += eta.ci_low is not None and eta.ci_low <= true <= eta.ci_high
        self.assertAlmostEqual(held / times, 0.95, delta=0.035)


class DecisionTests(unittest.TestCase):
    def refused(self, words, name="uneven", **changes):
        df, y, a, b = data(name)
        with self.subTest(words=words):
            with self.assertRaisesRegex(ValueError, words):
                fa.analyze(df, y, a, b, **{"squares": "III", "confirmed": True, **changes})

    def test_nothing_is_chosen_for_the_researcher(self):
        self.refused("Choose Type II or Type III", squares="")
        self.refused("Choose Type II or Type III", squares="I")
        self.refused("Choose how the categories of the other variable", compare="marginal", focus="a")
        self.refused("Choose the variable whose categories", compare="simple")
        self.refused("Confirm that every person", confirmed=False)

    def test_data_that_give_no_answer(self):
        df, y, a, b = data("uneven")
        gone = df[~((df.a == "p") & (df.b == "w"))]
        with self.assertRaisesRegex(ValueError, "has nobody in it"):
            fa.analyze(gone, y, a, b, squares="III", confirmed=True)
        one = pd.concat([gone, df[(df.a == "p") & (df.b == "w")].head(1)])
        with self.assertRaisesRegex(ValueError, "at least two people"):
            fa.analyze(one, y, a, b, squares="III", confirmed=True)
        flat = df.assign(y=df.b.map({"u": 1.0, "v": 2.0, "w": 3.0}))
        with self.assertRaisesRegex(ValueError, "do not vary within"):
            fa.analyze(flat, y, a, b, squares="III", confirmed=True)
        with self.assertRaisesRegex(ValueError, "holds text"):
            fa.analyze(df, "a", "y", b, squares="III", confirmed=True)

    def test_what_a_result_says(self):
        result, a, b = run("study", compare="simple", focus="faculty")
        text = " ".join(fa.sentences(result))
        self.assertIn("Type III sums of squares: N = 156", text)
        self.assertIn("course_format: F(1, 150) = 7.83, p = .006, partial η² = .05, 95% CI [", text)
        self.assertIn("The interaction is not significant at .05. This does not show that there is none.", text)
        self.assertTrue(any("a value of the model is missing: 4 of 160." in w for w in result.warnings))
        again = type(result).from_dict(result.to_dict())
        self.assertEqual((again.to_dict(), fa.sentences(again)), (result.to_dict(), fa.sentences(result)))
        tension, *_ = run("warpbreaks", "II")
        self.assertIn("how y differs by a depends on b", " ".join(fa.sentences(tension)))


if __name__ == "__main__":
    unittest.main()
