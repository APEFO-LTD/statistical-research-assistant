"""A word among the numbers of a column is never left out in silence.

Found by the research validation lab: several groups compared on several
outcomes dropped such a value without a word, and the table of correlations
named a reason that was not the one.
"""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import pandas as pd  # noqa: E402

from ancova_analysis import analyze_ancova  # noqa: E402
from batch_correlation import correlate_many  # noqa: E402
from batch_groups import compare_many  # noqa: E402
from linear_model import LinearSpec, fit_linear_model  # noqa: E402
from number_style import PROGRAM  # noqa: E402
from result_language import Wording  # noqa: E402
from validation_lab import designs  # noqa: E402
from variable_tables import correlation_table  # noqa: E402


def with_a_word(table: dict, name: str) -> pd.DataFrame:
    return pd.DataFrame({**table, name: ["many", *table[name][1:]]})


class WordTests(unittest.TestCase):
    def test_groups_on_several_outcomes_say_what_they_leave_out(self):
        table = designs.groups(3, [15, 15, 15], outcomes=2, shifts=[0, .5, 1])
        plain = compare_many(pd.DataFrame(table), "group", ["y1", "y2"])
        self.assertNotIn("non-numeric", " ".join(plain.warnings))
        found = compare_many(with_a_word(table, "y1"), "group", ["y1", "y2"])
        self.assertIn("y1: 1 non-numeric value(s) were left out.", found.warnings)
        self.assertEqual(sum(found.rows[0].ns), 44)

    def test_a_table_of_correlations_names_the_reason(self):
        table = designs.cloud(4, 40, others=1)
        result = correlation_table(with_a_word(table, "y"), ["x", "y", "z1"], method="pearson", pearson_confirmed=True)
        said = " ".join(result.warnings)
        self.assertIn("y: 1 value(s) are text, not numbers. Its correlations are not calculated until the data "
                      "are corrected.", said)
        self.assertNotIn("without variation", said, "that is not the reason")
        constant = correlation_table(pd.DataFrame({**table, "y": [3] * 40}), ["x", "y", "z1"], method="pearson", pearson_confirmed=True)
        self.assertIn("without variation", " ".join(constant.warnings))
        self.assertNotIn("text", " ".join(constant.warnings))

    def test_a_table_of_the_same_people_says_who_was_left_out(self):
        table = designs.cloud(4, 40, others=1)
        result = correlation_table(with_a_word(table, "y"), ["x", "y", "z1"], missing="listwise", pearson_confirmed=True)
        self.assertIn("y: 1 non-numeric value(s) were left out.", result.warnings)
        self.assertNotIn("not calculated", " ".join(result.warnings))

    def test_kendall_says_what_it_leaves_out_and_the_others_refuse_the_pair(self):
        df = with_a_word(designs.cloud(4, 40, others=1), "y")
        kendall = correlate_many(df, "x", ["y", "z1"], method="kendall", resamples=200)
        self.assertEqual([row.status for row in kendall.rows], ["ok", "ok"])
        self.assertIn("y: 1 non-numeric value(s) were left out.", kendall.warnings)
        spearman = correlate_many(df, "x", ["y", "z1"], method="spearman", resamples=200)
        self.assertEqual([row.status for row in spearman.rows], ["failed", "ok"])
        self.assertIn("non-numeric", spearman.rows[0].note)
        self.assertNotIn("left out", " ".join(spearman.warnings))

    def test_both_sentences_have_words_in_latvian_and_russian(self):
        for text in ("y1: 1 non-numeric value(s) were left out.",
                     "y: 2 value(s) are text, not numbers. Its correlations are not calculated until the data are corrected."):
            for language in ("lv", "ru"):
                wording = Wording(language, PROGRAM.naming("y", "y1"))
                said = wording(text)
                self.assertFalse(wording.unknown, (language, said))
                self.assertNotIn("value", said, (language, said))


class NobodyTests(unittest.TestCase):
    """Half of the people lack one variable of a model, the others another one:
    the reason is that, and not the outcome or the groups, which are fine."""
    REASON = "No row has a value of every variable of the model."

    def table(self, **more) -> pd.DataFrame:
        return pd.DataFrame(designs.model(5, 60, **more))

    def test_a_linear_model(self):
        df = self.table(factor=(0, 1))
        df.loc[:29, "x1"], df.loc[30:, "x2"] = float("nan"), float("nan")
        with self.assertRaisesRegex(ValueError, self.REASON):
            fit_linear_model(df, LinearSpec("y", ("x1", "x2"), ("f",)))

    def test_an_analysis_of_covariance(self):
        df = self.table(effects=(.5,), group=(0, 1))
        df.loc[:29, "x1"], df.loc[30:, "y"] = float("nan"), float("nan")
        with self.assertRaisesRegex(ValueError, self.REASON):
            analyze_ancova(df, "y", "group", ["x1"], "ancova", assumptions_confirmed=True)


if __name__ == "__main__":
    unittest.main()
