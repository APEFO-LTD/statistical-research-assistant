"""D55: why a method calculated nothing is said in the interface's language.

The new methods refuse data that they cannot answer about. Here each reason is
brought out with data, by the engine itself, and read in Latvian and Russian;
``tests/test_result_language.py`` compares the table with the engine's source.
Synthetic data only.
"""

from __future__ import annotations

from pathlib import Path
import re
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

import categorical_tests as ct  # noqa: E402
import factorial_anova  # noqa: E402
import logistic_model  # noqa: E402
import one_sample  # noqa: E402
import partial_correlation  # noqa: E402
from result_language import _ENGLISH  # noqa: E402
from workspace_state import ResearchSession  # noqa: E402

N = 60
K = np.arange(N)
FRAME = pd.DataFrame({
    "score": 10 + (K * 7) % 13 + (K % 4) / 10, "other": (K * 5) % 17 + (K % 3) / 10, "same": 4.0,
    "words": ["low", "high"] * (N // 2), "endless": [np.inf, *range(1, N)], "few": [1.5, 2.5, *[np.nan] * (N - 2)],
    "nearly": [4.0] * (N - 3) + [5, 6, 7], "twice": 2 * ((K * 5) % 17 + (K % 3) / 10),
    "answer": np.where((K * 7) % 13 > 5, "yes", "no"), "always": "yes", "three": [*"abc"] * (N // 3),
    "group": ["x", "y"] * (N // 2), "small": ["x"] * (N - 2) + ["y"] * 2, "rare": ["yes"] * 4 + ["no"] * (N - 4),
    "four": ["yes", "no", "yes", "no", *[None] * (N - 4)], "many": [f"c{k % 13:02d}" for k in K],
    "single": ["x"] * N, "beside": ["p", "q"] * (N // 2),
    "split": np.where((K * 7) % 13 > 5, np.where(K % 3 == 0, "c", "a"), np.where(K % 2, "a", "b")),
    "empty": [None] * N, "hole": np.where(K % 2, "h", np.where(K % 3 == 0, "h", "i")),
    "level": (K % 2) * 3.0 + (K % 3)})


def model(outcome="answer", predictors=(), factors=(), references=None, event="yes", **more):
    return lambda: logistic_model.analyze(FRAME, outcome, event, predictors=predictors, factors=factors,
                                          references=references or {}, confirmed=True, **more)


def test_of(variable, method="t"):
    return lambda: one_sample.analyze(FRAME, variable, method=method, reference=4, scale="scale",
                                      assumptions_confirmed=True)


def partial(x, y, *controls, frame=FRAME):
    return lambda: partial_correlation.analyze(frame, x, [y], list(controls), method="pearson",
                                               controls_confirmed=True, assumptions_confirmed=True)


def two_way(outcome, a, b, frame=FRAME):
    return lambda: factorial_anova.analyze(frame, outcome, a, b, squares="III", confirmed=True)


REFUSED = {
    "text": (test_of("words"), "holds text"), "endless": (test_of("endless"), "Infinite"),
    "few": (test_of("few"), "At least three values"), "same": (test_of("same"), "are the same"),
    "wilcoxon": (test_of("nearly", "wilcoxon"), "signed-rank test needs"),
    "sign": (test_of("nearly", "sign"), "sign test needs"),
    "three groups": (lambda: ct.two_proportions(FRAME, "three", "answer", "yes", confirmed=True), "Exactly two"),
    "a small group": (lambda: ct.two_proportions(FRAME, "small", "answer", "yes", confirmed=True), "three people"),
    "everyone": (lambda: ct.two_proportions(FRAME, "group", "always", "yes", confirmed=True), "Everyone or no one"),
    "three categories": (lambda: ct.mcnemar(FRAME, "three", "words", "a", same_people=True), "compares two"),
    "few pairs": (lambda: ct.mcnemar(FRAME, "four", "answer", "yes", same_people=True), "five complete pairs"),
    "one-sided": (lambda: ct.mcnemar(FRAME, "answer", "rare", "yes", same_people=True, test="chi2",
                                     alternative="greater"), "are two-sided"),
    "a constant control": (partial("score", "level", "same"), "held constant"),
    "two equal controls": (partial("score", "level", "other", "twice"), "leave one of them out"),
    "few rows": (partial("score", "level", "other", frame=FRAME.head(5)), "complete rows are needed"),
    "a constant": (partial("score", "same", "other"), "same value in every"),
    "nothing left": (partial("other", "score", "twice"), "nothing is left"),
    "nobody complete": (model(factors=["empty"], references={"empty": "x"}), "No row has"),
    "no variation": (model(predictors=["same"]), "no variation"),
    "one category": (model(factors=["single"], references={"single": "x"}), "only one category"),
    "many categories": (model(factors=["many"], references={"many": "c00"}), "at most"),
    "determined": (model(factors=["group", "beside"], references={"group": "x", "beside": "p"}),
                   "determine one another"),
    "three outcomes": (model("three", ["score"], event="a"), "exactly two categories"),
    "few events": (model("rare", ["score"]), "Too few people"),
    "separated": (model(factors=["split"], references={"split": "a"}), "separation: predictors"),
    "two values": (two_way("level", "group", "three", FRAME.assign(level=K % 2)), "three different values"),
    "nobody there": (two_way("score", "group", "hole"), "has nobody in it"),
    "one person": (two_way("score", "group", "three", FRAME.head(7)), "at least two people"),
    "no spread": (two_way("level", "group", "three"), "do not vary"),
    "too many": (two_way("score", "group", "many"), "supported here"),
}


class NoteTests(unittest.TestCase):
    """What the logistic model says when its zero, its unit or the data do not
    let an odds ratio be read: in Latvian and Russian too."""

    def test_the_notes_about_odds_ratios_that_describe_nobody(self):
        from number_style import NumberStyle, usual
        from result_language import Wording
        from test_logistic_model import NoteCases

        said = {}
        for name, result in NoteCases.results().items():
            texts = [*result.warnings, *logistic_model.sentences(result)]
            for language in ("lv", "ru"):
                words = Wording(language, NumberStyle(usual(language)).naming(
                    "year", "group", "old", "new", "passed", "yes", "x", "g", "y", "a", "b", "c", "no"))
                for text in texts:
                    words(text)
                self.assertEqual(list(words.unknown), [], (name, language))
            said[name] = " ".join(texts)
        for name, part in (("plain", "Nobody has year = 0"), ("centred", "Mean-centred before"),
                           ("two numbers", "mean-centre year."), ("far", "Too large or too small"),
                           ("almost separated", "Hardly determined")):
            self.assertIn(part, said[name], name)


class RefusalTests(unittest.TestCase):
    def said(self, language: str, error: Exception) -> str:
        session = ResearchSession()
        session.set_dataset(FRAME, "frame.csv")
        session.language = language
        return session.refusal(error)

    def test_every_reason_is_said_in_the_language_of_the_interface(self):
        for name, (calculate, reason) in REFUSED.items():
            with self.subTest(name):
                with self.assertRaises(ValueError) as caught:
                    calculate()
                self.assertIn(reason, str(caught.exception))
                self.assertEqual(self.said("en", caught.exception), str(caught.exception))
                for language, letters in (("lv", "[a-zāčēģīķļņšūž]"), ("ru", "[а-я]")):
                    text = self.said(language, caught.exception)
                    # The names of the data, and the Latvian "to", which is English too.
                    left = re.sub(rf"\b(?:{'|'.join(FRAME)}|a|c|yes|mid-p|to)\b", "", text)
                    self.assertIsNone(_ENGLISH.search(left), text)
                    self.assertRegex(left, letters + "{4}")

    def test_a_reason_without_a_translation_stays_as_it_is(self):
        self.assertEqual(self.said("ru", ValueError("A new reason nobody has translated.")),
                         "A new reason nobody has translated.")


if __name__ == "__main__":
    unittest.main()
