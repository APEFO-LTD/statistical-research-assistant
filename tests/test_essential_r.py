"""The R code of the export bundle for the essential methods (docs D55): run
with base R on the exported table, it gives the engine's unrounded numbers."""

from __future__ import annotations

import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import warnings
import zipfile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

import data_export as de  # noqa: E402
import export_bundle as eb  # noqa: E402
from workspace_methods import (  # noqa: E402
    METHODS, default_options, required_confirmations, run_method, settled_options,
)
from workspace_state import ResearchSession  # noqa: E402

SHARES = json.dumps({"kind": "share", "values": {"01": "20", "1": "30", "2": "50"}})
EQUAL = json.dumps({"kind": "equal", "codes": ["0", "1"]})
JOBS = (
    ("one_sample", {"variable": "score"}, {"method": "t", "reference": "49,5"}),
    ("one_sample", {"variable": "score"}, {"method": "t", "reference": "49.5",
                                           "alternative": "less"}),
    ("one_sample", {"variable": "item"}, {"method": "wilcoxon", "reference": "3"}),
    ("one_sample", {"variable": "item"}, {"method": "wilcoxon", "reference": "3",
                                          "alternative": "greater"}),
    ("one_sample", {"variable": "=long"}, {"method": "wilcoxon", "reference": "0"}),
    ("one_sample", {"variable": "item"}, {"method": "sign", "reference": "3",
                                          "alternative": "less"}),
    ("one_proportion", {"variable": "yes"}, {"category": "1"}),
    ("one_proportion", {"variable": "arm"}, {"category": "01", "reference": "25",
                                             "alternative": "greater"}),
    ("two_proportions", {"outcome": "yes", "group": "cond"}, {"category": "1"}),
    ("two_proportions", {"outcome": "yes", "group": "cond"}, {"category": "0", "test": "z",
                                                              "alternative": "less"}),
    ("mcnemar", {"before": "yes", "after": "later"}, {"category": "1"}),
    ("mcnemar", {"before": "yes", "after": "later"}, {"category": "1", "test": "midp",
                                                      "alternative": "greater"}),
    ("mcnemar", {"before": "yes", "after": "later"}, {"category": "1", "test": "chi2"}),
    ("mcnemar", {"before": "yes", "after": "later"}, {"category": "1", "test": "corrected"}),
    # docs D55C: every kind of product, and both ways to average.
    ("logistic_model", {"outcome": "yes", "predictors": ["age", "score"], "factors": ["cond", "arm"]},
     {"event": "1", "references": json.dumps({"cond": "=c", "arm": "1"}), "compare": "arm",
      "weights": "equal"}),
    ("logistic_model", {"outcome": "yes", "predictors": ["age"], "factors": ["cond", "arm"],
                        "product_a": "arm", "product_b": "age"},
     {"event": "0", "references": json.dumps({"cond": "a, b", "arm": "2"}), "compare": "arm",
      "weights": "proportional", "adjust": "bh"}),
    ("logistic_model", {"outcome": "later", "predictors": ["score"], "factors": ["cond", "arm"],
                        "product_a": "cond", "product_b": "arm"},
     {"event": "1", "references": json.dumps({"cond": "=c", "arm": "01"}), "compare": "cond",
      "adjust": "none"}),
    ("logistic_model", {"outcome": "later", "predictors": ["score", "age"],
                        "product_a": "age", "product_b": "score"}, {"event": "1"}),
    ("logistic_model", {"outcome": "yes", "predictors": ["age", "score"], "factors": ["arm"],
                        "product_a": "arm", "product_b": "age"},
     {"event": "1", "references": json.dumps({"arm": "1"}), "compare": "arm", "center": "yes"}),
    ("factorial", {"outcome": "score", "a": "arm", "b": "cond"}, {"squares": "II"}),
    ("factorial", {"outcome": "score", "a": "arm", "b": "cond"},
     {"squares": "III", "compare": "marginal", "focus": "arm", "weights": "proportional"}),
    ("factorial", {"outcome": "score", "a": "arm", "b": "cond"},
     {"squares": "III", "compare": "marginal", "focus": "cond", "weights": "equal", "adjust": "bh"}),
    ("factorial", {"outcome": "score", "a": "arm", "b": "cond"},
     {"squares": "II", "compare": "simple", "focus": "cond", "adjust": "bonferroni"}),
    ("goodness_of_fit", {"variable": "arm"}, {"expected": SHARES}),
    ("goodness_of_fit", {"variable": "yes"}, {"expected": EQUAL, "p_value": "monte_carlo"}),
    ("partial_correlation", {"x": "score", "ys": ["item", "=long"], "controls": ["age", "yes"]},
     {"method": "pearson"}),
    ("partial_correlation", {"x": "score", "ys": ["item"], "controls": ["age"]},
     {"method": "spearman"}),
)


def table() -> pd.DataFrame:
    chance = np.random.default_rng(550)
    n = 460
    age = chance.normal(30, 8, n).round(1)
    yes = (chance.random(n) < 0.4).astype(float)
    later = np.where(chance.random(n) < 0.7, yes, (chance.random(n) < 0.7).astype(float))
    df = pd.DataFrame({
        "score": (50 + 0.4 * (age - 30) + chance.normal(0, 10, n)).round(2),
        "item": np.clip(np.round(3.1 + 0.03 * (age - 30) + chance.normal(0, 1.1, n)), 1, 5),
        "=long": chance.normal(0.1, 1, n).round(3), "age": age, "yes": yes, "later": later,
        "cond": chance.choice(["a, b", "=c"], n), "arm": chance.choice(["01", "1", "2"], n)})
    for column in ("score", "item", "yes", "later", "cond", "arm"):
        df.loc[chance.choice(n, 9, replace=False), column] = None
    # Under 400 values that differ from 3: the exact distribution; "=long" has more.
    df.loc[380:, "item"] = 3.0
    return df


@unittest.skipUnless(shutil.which("Rscript"), "R is not installed here")
class ScriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        warnings.simplefilter("ignore")
        cls.session = session = ResearchSession()
        session.set_dataset(table(), "essential.csv")
        for name, level in {"score": "scale", "item": "ordinal", "=long": "scale", "age": "scale",
                            "yes": "nominal", "later": "nominal", "cond": "nominal",
                            "arm": "nominal"}.items():
            session.confirm_level(name, level)
        for key, roles, options in JOBS:
            spec = METHODS[key]
            chosen = settled_options(spec, {**default_options(spec), **options}, roles)
            given = {c.key: True for c in required_confirmations(spec, chosen)}
            session.add_result(run_method(key, session, roles, chosen, given), method=key,
                               roles=roles, options=chosen, confirms=given)

    def test_every_script_gives_the_numbers_of_the_engine(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "bundle.zip"
            eb.write_bundle(path, df=self.session.df, codebook=de.build_codebook(
                self.session.df, "essential"), entries=self.session.results,
                app={"version": "test"})
            unpacked = Path(folder) / "bundle"
            with zipfile.ZipFile(path) as archive:
                archive.extractall(unpacked)
                analyses = json.loads(archive.read("manifest.json"))["analyses"]
            self.assertEqual(len(analyses), len(JOBS))
            running = [subprocess.Popen(["Rscript", str(unpacked / a["syntax"]["r"]), str(unpacked)],
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                       for a in analyses]
            checked = 0
            for job, analysis, process in zip(JOBS, analyses, running):
                output, errors = process.communicate(timeout=120)
                with self.subTest(job[0], options=job[2]):
                    self.assertEqual(process.returncode, 0, errors)
                    found = dict(re.findall(r"^(\S+) = (\S+)$", output, flags=re.M))
                    for name, expected in analysis["syntax"]["check_values"].items():
                        self.assertTrue(
                            math.isclose(float(found[name]), expected, rel_tol=1e-9, abs_tol=1e-11),
                            (name, found[name], expected))
                        checked += 1
            self.assertGreater(checked, 100)


if __name__ == "__main__":
    unittest.main()
