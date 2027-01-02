"""D41: a p value says which one it is, and on which side of .05 it lies.

The owner found a Pearson correlation with p = .041, .082 after Holm's
correction, of which a summary table showed a bare .041. Here:

* wherever a result of a family is read (the page, the Word file of one
  result, the report, the workbook, the text for an assistant), each p has a
  name that says whether it is adjusted, and an interval that is not adjusted
  says so;
* a p that three decimals would put on .05 or .01 is written with more, and
  what is said of it follows its exact value;
* a project of the version before opens with the same results.

Synthetic data only.
"""

from __future__ import annotations

from hashlib import sha256
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]
os.environ.setdefault("MPLBACKEND", "Agg")

from docx import Document  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import optimize, stats  # noqa: E402

import ai_assist  # noqa: E402
import analysis_runs as ar  # noqa: E402
import decimals  # noqa: E402
import export_bundle  # noqa: E402
from interpretation_docx import save_apa_docx  # noqa: E402
from interpretation_wizard import (  # noqa: E402
    EvidenceRow, evidence_table, interpretation_summary,
)
from multiple_comparisons import p_heads  # noqa: E402
from number_style import NumberStyle, usual  # noqa: E402
import project_session  # noqa: E402
import research_report as rr  # noqa: E402
from result_language import Wording  # noqa: E402
from result_store import from_json, to_json  # noqa: E402
from stat_results import StructuredResult  # noqa: E402
from test_number_style import calculate, prepare  # noqa: E402
from test_result_screen import texts  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_state import ResearchSession  # noqa: E402

FOUR = ["sleep_hours", "engagement", "exam_2", "study_hours"]
STRESS = {"x": "stress", "ys": FOUR}
SCORES = {"items": ["exam_1", "exam_2", "stress", "engagement"]}
BY_FACULTY = {"group": "faculty", "outcomes": ["exam_1", "exam_2", "study_hours"]}
BY_FORMAT = {"group": "course_format", "outcomes": ["exam_1", "exam_2"]}
# The methods whose p values are adjusted together; the p that stands alone.
FAMILIES = (("batch_correlation", STRESS, {"method": "pearson"}), ("correlation_table", SCORES, {}),
            ("batch_groups", BY_FACULTY, {}),
            ("batch_groups", BY_FORMAT, {"two_group_method": "welch"}))
UNNAMED = re.compile(r"(?<!\) )(?<![A-Za-z])p (?:[=<]) \.?\d")
SESSION = prepare(ResearchSession())


def result(key, roles, options):
    return calculate(SESSION, key, roles, options)[0]


def near(target: float, seed: int = 5, n: int = 60) -> pd.DataFrame:
    """Two variables whose Pearson correlation has exactly this p value."""
    rng = np.random.default_rng(seed)
    x, noise = rng.normal(size=n), rng.normal(size=n)
    noise -= np.polyval(np.polyfit(x, noise, 1), x)
    slope = optimize.brentq(lambda b: stats.pearsonr(x, b * x + noise).pvalue - target, 1e-6, 2,
                            xtol=1e-15, rtol=1e-14)
    return pd.DataFrame({"x": x, "y": slope * x + noise, "z": rng.normal(size=n)})


class NameTests(unittest.TestCase):
    """The case of the owner: stress and exam_2 in the study of the Handbook."""

    @classmethod
    def setUpClass(cls):
        cls.run_ = result("batch_correlation", STRESS, {"method": "pearson"})
        cls.row = next(row for row in cls.run_.evidence().rows if "exam_2" in row.parameter)

    def test_the_row_keeps_both_and_names_both(self):
        self.assertEqual((self.row.p, self.row.p_adjusted, self.row.adjustment),
                         ("= .041", "= .082", "holm"))
        self.assertEqual(self.row.p_values, (("p (Holm)", "= .082"), ("p (unadjusted)", "= .041")))
        heads, rows = evidence_table(self.run_.evidence().rows)
        self.assertEqual(heads, ("Parameter", "Estimate", "Individual 95% CI", "p (unadjusted)",
                                 "p (Holm)"))
        self.assertIn(("Pearson r: stress – exam_2", "-0.16", "[-0.31, -0.01]", "= .041", "= .082"),
                      rows)
        table = self.run_.tables[0]
        self.assertEqual(table.columns[-4:-1], ("Individual 95% CI", "p (unadjusted)", "p (Holm)"))

    def test_every_place_names_the_p_it_shows(self):
        with TemporaryDirectory() as folder:
            path = save_apa_docx(Path(folder) / "one.docx", self.run_.evidence())
            word = Document(path)
            table = word.tables[0]
            body = "\n".join(p.text for p in word.paragraphs)
        self.assertEqual([cell.text for cell in table.rows[0].cells],
                         ["Statistic", "Estimate", "Individual 95% CI", "p (unadjusted)", "p (Holm)"])
        self.assertIn(["Pearson r: stress – exam_2", "-0.16", "[-0.31, -0.01]", ".041", ".082"],
                      [[cell.text for cell in row.cells] for row in table.rows])
        entry = SESSION.add_result(self.run_, [], method="batch_correlation", roles=STRESS,
                                   options={"method": "pearson", "adjust": "holm"})
        sheet = [[cell[0] if isinstance(cell, tuple) else cell for cell in row]
                 for row in export_bundle.analysis_rows(1, entry)]
        self.assertIn(["Parameter", "Estimate", "Individual 95% CI", "p (unadjusted)", "p (Holm)"],
                      sheet)
        values = dict(export_bundle.engine_values(self.run_.result))
        self.assertAlmostEqual(values["r:exam_2.p_unadjusted"], .0409, places=4)
        self.assertAlmostEqual(values["r:exam_2.p_holm"], .0818, places=4)
        self.assertNotIn("r:exam_2.p", values)
        summary = interpretation_summary(self.run_.evidence(), set())
        self.assertIn("Pearson r: stress – exam_2: -0.16, individual 95% CI [-0.31, -0.01], "
                      "p (Holm) = .082, p (unadjusted) = .041.", summary)
        self.assertIn("Parameter | Estimate | Individual 95% CI | p (unadjusted) | p (Holm)",
                      ai_assist.result_tables(self.run_))
        for text in (body, summary, self.run_.report, ai_assist.result_tables(self.run_)):
            self.assertIsNone(UNNAMED.search(text), text)
        # The interval leaves out 0 and the adjusted p is above .05: the
        # sentence says why these do not contradict each other.
        self.assertIn("stress and exam_2: r = -.16, individual 95% CI [-.31, -.01], p (Holm) = "
                      ".082. These data do not provide evidence", self.run_.interpretation)

    def test_the_page_names_them_in_three_languages(self):
        for language, holm, plain, interval in (
                ("en", "p (Holm) = .082", "p (unadjusted) = .041", "individual 95% CI"),
                ("lv", "p (Holma korekcija) = 0,082", "p (bez korekcijas) = 0,041",
                 "individuālais 95% TI"),
                ("ru", "p (поправка Холма) = 0,082", "p (без поправки) = 0,041",
                 "индивидуальный 95% ДИ")):
            with self.subTest(language=language):
                ws = Workspace(1440, language=language)
                self.addCleanup(ws.close)
                session = prepare(ws.app.session)
                session.add_result(self.run_, [], method="batch_correlation", roles=STRESS,
                                   options={"method": "pearson", "adjust": "holm"})
                ws.app.navigate("results")
                shown = "\n".join(texts(ws, ws.find("result-estimates")))
                line = next(line for line in shown.split("\n") if holm in line)
                self.assertTrue(line.startswith(interval), line)
                self.assertTrue(line.endswith(plain), line)
                self.assertIsNone(UNNAMED.search(shown.replace(",", ".").replace(" 0.", " .")))
                ws.app.pages["results"].view = "tables"
                ws.app.navigate("results")
                table = list(texts(ws, ws.find("result-table")))
                self.assertIn(ws.app.ui.t("results.family_note"), " ".join(table))
                self.assertNotIn("p", table, "a head that does not say which p it is")

    def test_the_report_has_a_column_for_each(self):
        regression = result("regression", {"outcome": "exam_2",
                                           "predictors": ["study_hours", "stress"]}, {})
        single = rr.ResultInfo(2, regression.title, "regression", regression.report,
                               rows=regression.evidence().rows)
        family = rr.ResultInfo(1, self.run_.title, "batch_correlation", self.run_.report,
                               tuple(self.run_.tables), rows=self.run_.evidence().rows)
        other = result("batch_correlation", STRESS, {"method": "pearson", "adjust": "bonferroni"})
        second = rr.ResultInfo(3, other.title + " again", "batch_correlation", other.report,
                               rows=other.evidence().rows)
        for language, heads, both, holm in (
                ("en", ("Individual 95% CI", "p (unadjusted)", "p (Holm)"), "p (adjusted)",
                 ".082 (Holm)"),
                ("lv", ("Individuālais 95% TI", "p (bez korekcijas)", "p (Holma korekcija)"),
                 "p (koriģētā)", "0,082 (Holma korekcija)"),
                ("ru", ("Индивидуальный 95% ДИ", "p (без поправки)", "p (поправка Холма)"),
                 "p (скорр.)", "0,082 (поправка Холма)")):
            with self.subTest(language=language):
                numbers = NumberStyle(usual(language)).naming("stress", *FOUR)
                plan = rr.plan_report(rr.ReportInputs(language=language, results=[family, single],
                                                      numbers=numbers))
                table, note = plan.section("effects").items
                self.assertEqual(table.columns[3:], heads)
                self.assertEqual([row[4:] for row in table.rows if "exam_2" in row[1]
                                  and "stress" in row[1]], [(numbers(".041"), numbers(".082"))])
                self.assertEqual({row[5] for row in table.rows if row[0] == table.rows[-1][0]},
                                 {"—"}, "a regression has no family")
                self.assertIn(numbers(".05"), note.text)
                two = rr.plan_report(rr.ReportInputs(language=language, results=[family, second],
                                                     numbers=numbers)).section("effects").items[0]
                self.assertEqual(two.columns[-1], both)
                self.assertIn((numbers(".041"), holm), [row[4:] for row in two.rows],
                              "with two procedures each cell names its own")
                alone = rr.plan_report(rr.ReportInputs(language=language, results=[single],
                                                       numbers=numbers)).section("effects").items
                self.assertEqual((alone[0].columns[-1], len(alone[0].columns)), ("p", 5))
                self.assertLess(len(alone[1].text), len(note.text))

    def test_every_family_and_procedure_in_three_languages(self):
        for key, roles, options in FAMILIES:
            for adjust in ("holm", "bh", "bonferroni", "none"):
                if (key, adjust) == ("correlation_table", "none"):
                    continue                            # the program does not offer it
                run = result(key, roles, {**options, "adjust": adjust})
                heads = p_heads(adjust)
                self.assertEqual(len(heads), 1 if adjust == "none" else 2)
                self.assertTrue(set(heads) <= set(run.tables[0].columns), run.tables[0].columns)
                self.assertFalse({"p", "p (raw)", "95% CI"} & set(run.tables[0].columns))
                self.assertEqual({len(row) for row in run.tables[0].rows},
                                 {len(run.tables[0].columns)})
                evidence = run.evidence()
                self.assertEqual({row.adjustment for row in evidence.rows if row.p_values}, {adjust})
                self.assertEqual(evidence_table(evidence.rows)[0][3:], heads)
                summary = interpretation_summary(evidence, set())
                self.assertIsNone(UNNAMED.search(summary), summary)
                names = {name for value in roles.values()
                         for name in ([value] if isinstance(value, str) else value)}
                for language in ("lv", "ru"):
                    words = Wording(language, NumberStyle(usual(language))).naming(*names)
                    interpretation_summary(evidence, set(), words=words)
                    words(run.report)
                    [words.table(t.title, t.columns, t.rows) for t in run.tables]
                    self.assertEqual(list(words.unknown), [], (key, adjust, language))

    def test_the_intervals_of_pairs_say_what_they_are(self):
        omnibus = result("omnibus", {"outcome": "study_hours", "group": "faculty"},
                         {"method": "welch"})
        self.assertIn("95% simultaneous CI", ar.run_posthoc(omnibus).tables[0].columns)
        ancova = result("ancova", {"outcome": "exam_2", "group": "faculty",
                                   "covariates": ["exam_1"]}, {})
        self.assertIn("Individual 95% CI", ancova.tables[0].columns)
        self.assertIn("Unadjusted p | Holm-adjusted p | Unadjusted 95% CI", ancova.report)

    def test_a_test_on_its_own_has_a_p(self):
        row = EvidenceRow("t", "2.50", "Not calculated", "= .013")
        self.assertEqual(row.p_values, (("p", "= .013"),))
        self.assertEqual(EvidenceRow("N", "9").p_values, ())
        self.assertEqual(evidence_table((row,)),
                         (("Parameter", "Estimate", "95% CI", "p"),
                          (("t", "2.50", "Not calculated", "= .013"),)))


class LevelTests(unittest.TestCase):
    """A p value at a level of significance."""

    def test_three_decimals_unless_they_hide_the_side(self):
        for value, text in ((.0409, "0.041"), (.0494, "0.049"), (.0495, "0.0495"),
                            (.0497, "0.0497"), (.04996, "0.04996"), (.0499999, "0.0499999"),
                            (.05, "0.050"), (.0503, "0.0503"), (.0506, "0.051"), (.0096, "0.0096"),
                            (.01, "0.010"), (.0104, "0.0104"), (.02, "0.020"), (1.0, "1.000")):
            self.assertEqual(decimals.p_value(value), text)
            self.assertEqual(float(text) < .05, value < .05, "the text says the same as the value")
            self.assertEqual(float(text) < .01, value < .01)
        self.assertEqual([decimals.p_text(p) for p in (.00004, .0012, .0497)],
                         ["p < 0.001", "p = 0.001", "p = 0.0497"])
        for most in (None, decimals.TWO):
            with decimals.at_most(most):
                self.assertEqual(decimals.p_value(.0497), "0.0497", "in a report too")

    def test_what_is_said_follows_the_exact_value(self):
        for target, text, significant in ((.0497, ".0497", True), (.0503, ".0503", False)):
            frame = near(target)
            self.assertEqual(f"{stats.pearsonr(frame.x, frame.y).pvalue:.4f}", f"{target}")
            run = ar.run_correlation(frame, "x", "y", "pearson", "scale", "scale", True)
            self.assertIn(f"p = {text}", run.report)
            self.assertEqual(("provides evidence against zero association" in run.report,
                              "is not statistically significant" in run.report),
                             (significant, not significant))
            row = next(row for row in run.evidence().rows if row.p != "Not calculated")
            self.assertEqual(row.p, f"= {text}")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                family = ar.run_batch_correlation(frame, "x", ["y", "z"], "pearson", adjust="none",
                                                  pearson_confirmed=True)
            sentence = next(line for line in family.interpretation.split("\n") if "x and y" in line)
            self.assertIn(f"p (unadjusted) = {text}.", sentence)
            self.assertEqual("These data do not provide evidence" in sentence, not significant,
                             sentence)

    def test_the_adjusted_p_near_the_level(self):
        """Raw p of .0249 is .0498 for two tests: below .05, and it says so."""
        frame = near(.0249)
        frame["z"] = np.where(np.arange(len(frame)) % 2, 1.0, -1.0)
        run = ar.run_batch_correlation(frame, "x", ["y", "z"], "pearson", adjust="bonferroni",
                                       pearson_confirmed=True)
        cells = dict(zip(run.tables[0].columns, run.tables[0].rows[0]))
        self.assertEqual((cells["p (unadjusted)"], cells["p (Bonferroni)"]), (".025", ".0498"))
        sentence = next(line for line in run.interpretation.split("\n") if "x and y" in line)
        self.assertIn("p (Bonferroni) = .0498. A positive small association", sentence)

    def test_no_p_is_written_as_zero(self):
        rng = np.random.default_rng(3)
        frame = pd.DataFrame({"skewed": rng.lognormal(sigma=1.4, size=200),
                              "group": np.repeat(["a", "b"], 100), "x": rng.normal(size=200)})
        frame.loc[frame.group == "b", "skewed"] *= 6
        for run in (ar.run_explore(frame, "skewed", "group"),
                    ar.run_regression(frame, "skewed", ["x"], True)):
            self.assertNotRegex(run.report, r"p = 0?\.000")
            self.assertRegex(run.report, r"Shapiro–Wilk .*p < 0\.001")
            for language in ("lv", "ru"):
                words = Wording(language, NumberStyle(usual(language))).naming("skewed", "group", "x")
                self.assertIn("p < 0,001", words(run.report))
                self.assertEqual(list(words.unknown), [])


class SavedTests(unittest.TestCase):
    """A project of the version before (5595523): SHA-256 of what it wrote."""

    BEFORE = {
        "a6a3d05ba9c2b42e": ("batch_correlation", STRESS, {"method": "pearson"}),
        "e3df11f074cedfaa": ("batch_correlation", {"x": "stress", "ys": ["exam_1", "exam_2"]},
                             {"method": "pearson", "adjust": "none"}),
        "4e532381a291cb9d": ("correlation_table", SCORES, {}),
        "4d32ed69eb507b2b": ("batch_groups", BY_FACULTY, {}),
        "6bc8456667f4800e": ("batch_groups",
                             {"group": "faculty", "outcomes": ["exam_1", "study_hours"]},
                             {"adjust": "none"}),
        "0332763a7ceb293e": ("batch_groups", BY_FORMAT, {"two_group_method": "welch"}),
        "b8b13a8ce67ed3c2": ("ancova", {"outcome": "exam_2", "group": "faculty",
                                        "covariates": ["exam_1"]}, {}),
        "23f2b7fd6de77d78": ("repeated", {"measures": ["exam_1", "exam_2", "study_hours"]},
                             {"method": "rm_anova"}),
        "6a33f3923b0854f7": ("repeated", {"measures": ["exam_1", "exam_2", "study_hours"]},
                             {"method": "friedman"}),
    }

    def test_the_text_of_the_version_before_is_known(self):
        for digest, job in self.BEFORE.items():
            with self.subTest(job=job):
                run = result(*job)
                self.assertNotEqual(run.report, run.earlier)
                self.assertEqual(sha256(run.earlier.encode()).hexdigest()[:16], digest)
                self.assertTrue(project_session.same_report(SimpleNamespace(report=run.earlier), run))
                changed = re.sub(r"(\.\d)(\d)", lambda m: m[1] + str(9 - int(m[2])), run.earlier,
                                 count=1)
                self.assertFalse(project_session.same_report(SimpleNamespace(report=changed), run))

    def test_a_p_that_had_three_decimals(self):
        frame = near(.0497)
        run = ar.run_correlation(frame, "x", "y", "pearson", "scale", "scale", True)
        old = run.report.replace("p = .0497", "p = .050")
        self.assertNotEqual(old, run.report)
        self.assertTrue(project_session.same_report(SimpleNamespace(report=old), run))
        self.assertFalse(project_session.same_report(
            SimpleNamespace(report=run.report.replace("p = .0497", "p = .0503")), run),
            "another value of the same version is another result")
        self.assertTrue(project_session.same_report(
            SimpleNamespace(report="Residual Shapiro–Wilk p = 0.000; x"),
            SimpleNamespace(report="Residual Shapiro–Wilk p < 0.001; x")))
        self.assertFalse(project_session.same_report(
            SimpleNamespace(report="Residual Shapiro–Wilk p = 0.002; x"),
            SimpleNamespace(report="Residual Shapiro–Wilk p < 0.001; x")))

    def test_a_saved_table_of_correlations_says_which_p_it_has(self):
        """It kept the adjusted p only, under the name p."""
        run = result("correlation_table", {"items": ["stress", *FOUR]}, {})
        data = to_json(run.result)
        for quantity in data["data"]["quantities"]:
            for name in ("adjustment", "p_unadjusted", "p_adjusted"):
                quantity.pop(name, None)
        saved = from_json(data)
        self.assertIsInstance(saved, StructuredResult)
        old = ar.AnalysisRun(run.section, run.title, run.report, None, saved)
        self.assertEqual(old.evidence().rows, run.evidence().rows)
        row = next(row for row in old.evidence().rows if row.parameter == "r(stress, exam_2)")
        self.assertEqual(row.p_values, (("p (Holm)", "= .123"), ("p (unadjusted)", "= .041")))

    def test_what_is_stored_now_comes_back(self):
        for key, roles, options in FAMILIES:
            run = result(key, roles, options)
            saved = ar.AnalysisRun(run.section, run.title, run.report, None,
                                   from_json(to_json(run.result)))
            self.assertEqual(saved.evidence().rows, run.evidence().rows, key)
            self.assertEqual(export_bundle.engine_values(saved.result),
                             export_bundle.engine_values(run.result))


if __name__ == "__main__":
    unittest.main()
