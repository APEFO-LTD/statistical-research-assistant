"""D40: a report has two decimals, and three for p.

* Every number is rounded once, from the exact value: 0.3449 is 0.34, though
  the engine writes 0.345. The interval of alpha was rounded twice before.
* A coefficient or an effect that is not zero is never written as 0.00.
* Only the files of the report change. The Results page, the project, the text
  of one result and the exact results of the bundle stay as calculated, and
  nothing is calculated for the report.
* A result read from a project is calculated again, and is taken only if it is
  the saved one. Otherwise its numbers stay, and the page and the report say so.

Synthetic data only.
"""

from __future__ import annotations

import asyncio
from dataclasses import replace
import os
from pathlib import Path
import re
import sqlite3
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
os.environ.setdefault("MPLBACKEND", "Agg")

import flet as ft  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import analysis_runs  # noqa: E402
import decimals  # noqa: E402
from decimals import CALCULATED, at_most, cell, number, size  # noqa: E402
import figure_numbers  # noqa: E402
from number_style import COMMA, NumberStyle  # noqa: E402
import process_reporting  # noqa: E402
import project_session  # noqa: E402
import project_store  # noqa: E402
from reliability import analyze_cronbach  # noqa: E402
import report_tables as rt  # noqa: E402
import research_report as rr  # noqa: E402
from test_number_style import (  # noqa: E402
    ENGAGEMENT, STRESS, calculate, document_texts, every_run, prepare, strings,
)
from test_result_screen import add, jobs  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_state import ReportSettings, ResearchSession  # noqa: E402
from workspace_text import t  # noqa: E402

NUMBER = re.compile(r"[-+−]?\d*\.\d+(?:e[-+]\d+)?")
# How p is written in a sentence, and the names of its columns.
P_IN_TEXT = re.compile(r"(?i)\bp(?:\s*\([^)]*\)|-value\w*|-значени\w*|-vērtīb\w*)?"
                       r"\s*(?:=|<|≤|≥)\s*\d?\.\d+")
P_COLUMN = re.compile(r"(?i)(?:^|[\s–(])p(?:$|[\s.(])")


def places(text: str) -> int:
    return len(text.split("e")[0].split(".")[1])


def outside_p(run):
    """(where, text) of a run without its p values: sentences, and the cells of
    every table, those in the report's text too."""
    evidence = run.evidence()
    for part in rt.parts(run.report, run.tables):
        if isinstance(part, str):
            yield "text", P_IN_TEXT.sub("", part)
        else:
            yield from cells(part)
    for table in run.tables:
        yield from cells(table)
    for text in (run.summary, run.interpretation, run.descriptives, run.guide, *run.warnings):
        yield "text", P_IN_TEXT.sub("", text)
    for row in evidence.rows:
        yield "evidence", f"{row.parameter} = {row.estimate}; {row.ci}"


def cells(table):
    for row in table.rows:
        for column, value in zip(table.columns, row):
            if not P_COLUMN.search(str(column)):
                yield str(column), str(value)


class NumberTests(unittest.TestCase):
    def check(self, write, *pairs, **options):
        for value, text in pairs:
            with self.subTest(value=value):
                self.assertEqual(write(value, **options), text)

    def test_the_program_writes_as_it_always_did(self):
        for write in (number, size, cell):
            self.check(write, (0.3449, "0.345"), (0.0004, "0.000"), (-0.0001, "-0.000"),
                       (12.0, "12.000"))
            self.assertEqual(write(0.3449, 2, "+"), "+0.34")

    def test_a_report_rounds_once_from_the_exact_value(self):
        with at_most(2):
            for write in (number, size, cell):
                self.check(write, (0.3449, "0.34"), (0.345001, "0.35"), (-1.23456, "-1.23"),
                           (12.0, "12.00"), (0, "0.00"))
                self.assertEqual(write(0.3449, sign="+"), "+0.34")

    def test_what_is_not_zero_is_not_written_as_zero(self):
        with at_most(2):
            self.check(number, (0.0031, "0.003"), (-0.0049, "-0.005"), (0.0051, "0.01"),
                       (0.00042, "0.0004"), (-0.000021, "-0.00002"))
            # No unit makes an R² of 0.0004 matter; the engine writes 0.000.
            self.check(size, (0.0031, "0.003"), (0.00042, "0.00"), (-0.0002, "0.00"))
            # Beside each other numbers of one kind have the same decimals.
            self.check(cell, (0.0031, "0.00"), (-0.0031, "0.00"))
            self.assertEqual(cell(-0.0031, sign="+"), "0.00", "and zero has no sign")
            # The mean of a standardized variable is not 0.00000000000000001.
            self.check(number, (1.2e-17, "0.00"), (-1.2e-17, "0.00"))

    def test_the_path_models_keep_their_very_small_numbers(self):
        self.check(process_reporting.num, (0.00042, "4.20e-04"), (2e-8, "2.00e-08"))
        with at_most(2):
            self.check(process_reporting.num, (0.00042, "0.0004"), (2e-8, "2.00e-08"),
                       (0.3449, "0.34"), (1.2e-17, "0.00"), (0.0, "0.00"), (None, "—"))
            self.check(process_reporting.fixed, (0.0031, "0.003"), (-0.0001, "0.00"))

    def test_the_choice_ends_with_the_report(self):
        with at_most(2):
            with at_most(None):
                self.assertEqual(number(0.3449), "0.345")
            self.assertEqual(number(0.3449), "0.34")
        self.assertIsNone(decimals.wanted())
        with self.assertRaises(ZeroDivisionError), at_most(2):
            1 / 0
        self.assertIsNone(decimals.wanted())

        async def one():
            with at_most(2):
                await asyncio.sleep(0)
                return await asyncio.to_thread(number, 0.3449), number(0.3449)

        async def other():
            await asyncio.sleep(0)
            return number(0.3449)

        async def both():
            return await asyncio.gather(one(), other())
        self.assertEqual(asyncio.run(both()), [("0.34", "0.34"), "0.345"])


class EveryMethodTests(unittest.TestCase):
    """The texts of every method, written twice from one result."""

    @classmethod
    def setUpClass(cls):
        cls.runs = [(name, run, run.with_decimals(2)) for name, run in every_run()]

    def test_as_calculated_nothing_changes(self):
        for name, run, two in self.runs:
            with self.subTest(name):
                self.assertIs(run.with_decimals(None), run)
                self.assertIs(two.with_decimals(2), two)
                again = two.with_decimals(None)
                self.assertEqual(list(strings(again)), list(strings(run)))
                self.assertIs(two.result.__class__, run.result.__class__)
                self.assertIs(two.png, run.png, "nothing is drawn or calculated for this")

    def test_two_decimals_everywhere_but_in_p(self):
        read = 0
        for name, _, two in self.runs:
            for where, text in outside_p(two):
                for found in NUMBER.findall(text):
                    read += 1
                    if places(found) > 2:
                        self.assertLess(abs(float(found.replace("−", "-"))), 0.005,
                                        (name, where, text[:200]))
        self.assertGreater(read, 2500, "the texts were really read")

    def test_p_keeps_its_three(self):
        for name, run, two in self.runs:
            for before, after in zip(strings(run), strings(two)):
                self.assertEqual(P_IN_TEXT.findall(before), P_IN_TEXT.findall(after), name)
            for old, new in zip(run.tables, two.tables):
                for column, *pair in zip(old.columns, zip(*old.rows), zip(*new.rows)):
                    if P_COLUMN.search(column):
                        self.assertEqual(*pair, (name, column))
            self.assertEqual([row.p for row in run.evidence().rows],
                             [row.p for row in two.evidence().rows], name)

    def test_every_number_is_the_engines_and_in_its_place(self):
        changed = 0
        for name, run, two in self.runs:
            for before, after in zip(strings(run), strings(two), strict=True):
                olds, news = (NUMBER.findall(text) for text in (before, after))
                self.assertEqual(len(olds), len(news), (name, before[:200], after[:200]))
                for old, new in zip(olds, news):
                    if old != new:
                        changed += 1
                        gap = abs(float(old.replace("−", "-")) - float(new.replace("−", "-")))
                        self.assertLessEqual(gap, 0.0055 + 1e-9, (name, old, new))
                self.assertEqual(NUMBER.sub("#", before), NUMBER.sub("#", after), name)
        self.assertGreater(changed, 400)

    def test_a_sentence_with_two_decimals_is_translated_too(self):
        from test_result_language import LANGUAGES, NAMES, english_in, report_texts, wording

        for language in LANGUAGES:
            for name, _, two in self.runs:
                words, left = wording(language, NAMES), []
                for text, table in report_texts(two):
                    parts = [words(text)]
                    if table is not None:
                        _, heads, rows = words.table(text, table.columns, table.rows)
                        parts += [*heads, *(cell for row in rows for cell in row)]
                    left += filter(None, map(english_in, parts))
                self.assertEqual((list(words.unknown), left), ([], []), (name, language))

    def test_a_number_that_would_be_wrong_after_a_second_rounding(self):
        """0.3449 in a regression, a logistic one, a factor analysis, a matrix."""
        def of(method):
            return next(run for name, run, _ in self.runs if name.startswith(method + " "))

        def told(run):
            return "\n".join(strings(run))

        def with_result(run, **changes):
            """The run whose ``write`` finds the changed values in its result."""
            box = next(c for c, name in zip(run.write.__closure__, run.write.__code__.co_freevars)
                       if name in ("result", "found", "analysis"))
            kept, box.cell_contents = box.cell_contents, replace(box.cell_contents, **changes)
            self.addCleanup(setattr, box, "cell_contents", kept)
            return run.with_decimals(2), run.write()

        for method in ("regression", "logistic"):
            run = of(method)
            first, *rest = run.result.coefficients
            changes = {"b": 0.3449} if method == "regression" else {"odds_ratio": 0.3449}
            two, three = with_result(run, coefficients=[replace(first, **changes), *rest])
            self.assertIn("0.345", told(three))
            self.assertIn("0.34", told(two))
            self.assertNotIn("0.35", re.sub(r"\[[^]]*\]", "", two.report), method)
        run = of("factor")
        loadings = run.result.loadings.copy()
        loadings[0, 0] = 0.3449
        phi = np.array([[1.0, -0.2449], [-0.2449, 1.0]])
        two, three = with_result(run, loadings=loadings, factor_correlations=phi)
        self.assertEqual((two.tables[0].rows[0][1], three.tables[0].rows[0][1]), ("+0.34", "+0.345"))
        for text in (two.report, two.evidence().warnings, two.warnings):
            self.assertIn("association = 0.24. ", "\n".join([text] if isinstance(text, str)
                                                            else text))
        self.assertIn("association = 0.245. ", three.report)
        run = of("matrix")
        coefficients = run.result.coefficients.copy()
        coefficients[0, 1] = 0.3449
        two, three = with_result(run, coefficients=coefficients)
        self.assertEqual((two.tables[0].rows[0][2], three.tables[0].rows[0][2]), ("0.34", "0.345"))

    def test_the_value_of_a_moderator_in_a_label(self):
        """It is written into the label while the engine calculates."""
        for name, run, two in self.runs:
            if not name.startswith(("moderation", "conditional_process")) or "en" not in name:
                continue
            labels = [[row.parameter for row in r.evidence().rows if " at W = " in row.parameter]
                      for r in (run, two)]
            self.assertTrue(labels[0], name)
            for estimate in (e for e in (*run.result.conditional, *run.result.indirect)
                             if e.w is not None):
                self.assertTrue(any(f"W = {estimate.w:.3f} (" in label for label in labels[0]))
                self.assertTrue(any(f"W = {estimate.w:.2f} (" in label for label in labels[1]))

    def test_the_words_in_the_figures(self):
        """Path coefficients and the area under the curve; an axis stays."""
        from matplotlib.text import Text

        def written_in(run, most):
            seen = []

            def look(figure, _):
                seen.extend(text.get_text() for text in figure.findobj(Text))
            with mock.patch.object(figure_numbers, "rewrite", look), at_most(most), \
                    figure_numbers.written(NumberStyle(COMMA)):
                run.draw()
            return "\n".join(seen)

        found = 0
        for name, run, _ in self.runs:
            if not name.startswith(("logistic", "mediation", "moderation", "factor", "matrix")):
                continue
            before, after = written_in(run, None), written_in(run, 2)
            with self.subTest(name):
                self.assertEqual(NUMBER.sub("#", before), NUMBER.sub("#", after))
                shown = re.findall(r"(?:AUC|[abc]′?\d?|W) = (-?\d*\.\d+)", after)
                self.assertEqual([n for n in shown if places(n) > 2 and abs(float(n)) >= .005], [])
                found += len(shown)
        self.assertGreaterEqual(found, 8)


class AlphaIntervalTests(unittest.TestCase):
    """The engine rounds these bounds to three decimals, as it always has, and
    the text rounded them once more: [.62, .83] where the bound is 0.83506."""

    @staticmethod
    def frame():
        rng = np.random.default_rng(13)
        factor = rng.normal(0, 1, 60)
        return pd.DataFrame({f"q{j}": np.clip(np.round(3 + factor + rng.normal(0, 1, 60)), 1, 5)
                             for j in range(4)})

    def test_the_bound_is_rounded_once(self):
        df = self.frame()
        result = analyze_cronbach(df, list(df))
        self.assertEqual(result.ci_high, 0.835, "the value of the engine stays")
        self.assertAlmostEqual(result.interval[1], 0.83506, places=5)
        for run in (analysis_runs.run_alpha(df, list(df), True),
                    analysis_runs.run_item_diagnostics(df, list(df), True, resamples=100)):
            with self.subTest(run.title):
                self.assertRegex(run.report, r"CI \[0?\.62, 0?\.84\]")
                self.assertRegex(run.earlier, r"CI \[0?\.62, 0?\.83\]")
                interval = next(row.ci for row in run.with_decimals(2).evidence().rows
                                if row.parameter == "Cronbach’s α")
                self.assertRegex(interval, r"^\[0?\.62, 0?\.84\]$")
                # A result saved by an earlier version is still the same one.
                saved = SimpleNamespace(report=run.earlier)
                self.assertTrue(project_session.same_report(saved, run))
                self.assertFalse(project_session.same_report(
                    SimpleNamespace(report=run.earlier.replace(".83]", ".82]", 1)), run))

    def test_a_stored_result_has_the_exact_bounds_too(self):
        from result_store import from_json, to_json
        import json

        df = self.frame()
        result = analysis_runs.run_item_diagnostics(df, list(df), True, resamples=100).result
        stored = from_json(json.loads(json.dumps(to_json(result))))
        self.assertEqual(stored.alpha, result.alpha)
        self.assertEqual(stored.alpha.ci_text(), result.alpha.ci_text())
        older = json.loads(json.dumps(to_json(result)))
        del older["data"]["alpha"]["ci_exact"]
        self.assertIn("0.83", from_json(older).alpha.ci_text(), "what an earlier version stored")


class SafeguardTests(unittest.TestCase):
    def test_low_reliability_is_judged_by_the_value_and_not_by_its_text(self):
        """α = .697 is .70 with two decimals, and the warning would be gone."""
        from interpretation_wizard import build_analysis_evidence
        from stat_results import Quantity, StructuredResult

        comma = NumberStyle(COMMA)
        for exact, two, three in ((.697, ".697", ".697"), (.6941, ".69", ".694"),
                                  (.6996, None, None), (.7003, None, None), (.71, None, None)):
            classic = SimpleNamespace(alpha=exact, ci_low=.6, ci_high=.8, warnings=[])
            batch = StructuredResult("item_diagnostics", "Scale", {}, {}, (
                Quantity("alpha", "Cronbach’s α", exact),))
            for result, zero, as_calculated in ((classic, "", three), (batch, "0", two)):
                for most, expected in ((2, two), (None, as_calculated)):
                    with self.subTest(exact=exact, kind=type(result).__name__, most=most):
                        with at_most(most):
                            rows = build_analysis_evidence("reliability", "Scale", "text", None,
                                                           result).rows
                        info = rr.ResultInfo(1, "Skala", "alpha", "text", rows=tuple(rows))
                        found = rr.low_reliability(info)
                        self.assertEqual(found and found[1], expected and zero + expected)
                        self.assertEqual(rr.low_reliability(info, comma) is None, expected is None)
        self.assertEqual(rr.low_reliability(replace(info, rows=tuple(
            replace(row, estimate="0,70", value=.697) for row in rows)), comma)[1], "0,697")


class Page(unittest.TestCase):
    def workspace(self, language="lv", methods=("regression", "groups"), root=None, project="Darbs"):
        ws = Workspace(1440, language=language, root=root)
        self.addCleanup(ws.close)
        if root is not None:
            ws.app.projects.create(project)
        session = prepare(ws.app.session)
        for method in methods:
            key, roles, options, run = next(job for job in jobs() if job[0] == method)
            session.toggle_report(add(session, key, roles, options, run).id)
        ws.app.navigate("reports")
        return ws

    @staticmethod
    def preview(ws):
        return ws.find("reports-preview-text", ft.Text).value

    @staticmethod
    def word(ws):
        ws.click("reports-export-docx")
        return "\n".join(document_texts(ws.saved[-1]))


def long_ones(text: str, mark=","):
    """Numbers with three decimals that are not p and not below 0.005."""
    text = re.sub(rf"(?i)\bp(?:\s*\([^)]*\))?\s*(?:=|<)\s*0?\{mark}\d+", "", text)
    return [n for n in re.findall(rf"(?<![\d.]){{0}}-?\d+\{mark}\d{{3,}}".replace("{0}", ""), text)
            if abs(float(n.replace(mark, "."))) >= 0.005]


class ReportPageTests(Page):
    def test_every_report_has_two_unless_the_researcher_wants_more(self):
        ws = self.workspace("en")
        session = ws.app.session
        saved = [entry.run.report for entry in session.results]
        choice = ws.find("reports-decimals", ft.Dropdown)
        self.assertEqual([choice.value, *(o.key for o in choice.options)],
                         ["two", "two", CALCULATED])
        self.assertIn("R² = 0.05", self.preview(ws))
        self.assertNotIn(saved[0].strip(), self.preview(ws))
        hint = ws.find("reports-numbers-hint", ft.Text)
        self.assertEqual(hint.value, t("en", "reports.decimals.hint"))
        ws.choose("reports-decimals", CALCULATED)
        self.assertEqual(session.report.decimals, CALCULATED)
        for text in saved:
            self.assertIn(text.strip(), self.preview(ws), "the text of the engine itself")
        hint = ws.find("reports-numbers-hint", ft.Text)
        self.assertEqual(hint.value, t("en", "reports.numbers_hint"))
        ws.choose("reports-decimals", "two")
        self.assertIsNone(session.report.decimals)
        self.assertEqual([entry.run.report for entry in session.results], saved)

    def test_the_word_file_and_the_text_file(self):
        ws = self.workspace(methods=("regression", "logistic", "factor", "ancova", "alpha"))
        text = self.word(ws)
        self.assertIn(rr.text("lv", "numbers_decimals"), text)
        cells_of_p = r"(?m)^[01],\d{3}$"            # a cell of a column of p has nothing else
        self.assertEqual(long_ones(re.sub(cells_of_p, "", text)), [])
        ws.click("reports-export")
        self.assertEqual(ws.saved[-1].read_text(encoding="utf-8"), self.preview(ws))
        ws.choose("reports-decimals", CALCULATED)
        text = self.word(ws)
        self.assertGreater(len(long_ones(re.sub(cells_of_p, "", text))), 40)
        self.assertIn(rr.text("lv", "numbers_comma"), text)
        self.assertNotIn(rr.text("lv", "numbers_decimals"), text)

    def test_the_figures_of_the_files_are_drawn_with_them(self):
        ws = self.workspace(methods=("logistic",))
        page, asked = ws.app.pages["reports"], []

        def drawn(entry):
            draw = entry.run.draw

            def look():
                asked.append(decimals.wanted())
                return draw()
            entry.run = replace(entry.run, draw=look)
        drawn(ws.app.session.results[0])
        asyncio.run(page.write_figures(page.report_inputs()))
        ws.choose("reports-decimals", CALCULATED)
        asyncio.run(page.write_figures(page.report_inputs()))
        self.assertEqual(asked, [2, None])

    def test_the_numbers_of_a_hypothesis(self):
        """Its estimates come from the same rows, so they have the same decimals."""
        with TemporaryDirectory() as folder:
            ws = self.workspace(root=Path(folder))
            seen = []
            with mock.patch.object(rr, "hypothesis_evidence",
                                   side_effect=lambda s, p, entries: seen.extend(entries) or {}):
                ws.app.pages["reports"].report_inputs()
            rows = [rr._rows(entry) for entry in seen]
            estimates = [text for result in rows for _, estimate, ci, *_ in result
                         for text in (estimate, ci)]
            self.assertTrue(estimates)
            for text in estimates:
                for found in NUMBER.findall(text):
                    self.assertTrue(places(found) <= 2 or abs(float(found)) < .005, text)

    def test_the_choice_belongs_to_the_project(self):
        with TemporaryDirectory() as folder:
            ws = self.workspace(root=Path(folder))
            project = ws.app.projects.info().id
            self.assertNotIn("decimals", ws.app.projects.project.report_settings())
            ws.choose("reports-decimals", CALCULATED)
            self.assertEqual(ws.app.projects.project.report_settings()["decimals"], CALCULATED)
            ws.close()
            again = Workspace(language="lv", root=Path(folder))
            self.addCleanup(again.close)
            again.app.projects.open(project)
            again.app.navigate("reports")
            self.assertEqual(again.find("reports-decimals", ft.Dropdown).value, CALCULATED)
        self.assertIsNone(ReportSettings.from_dict({"decimals": "seven"}).decimals)
        self.assertEqual(ReportSettings().most_decimals, 2)
        self.assertNotIn("decimals", ReportSettings().to_dict())
        kept = ReportSettings(decimals=CALCULATED)
        self.assertEqual(ReportSettings.from_dict(kept.to_dict()), kept)

    def test_the_title_is_typed_without_writing_the_results_again(self):
        ws = self.workspace()
        entry = ws.app.session.results[0]
        with mock.patch.object(analysis_runs, "_written", side_effect=AssertionError):
            ws.type("reports-study-title", "Izdomāts nosaukums")
            ws.app.session.as_reported(entry)
        self.assertIn("Izdomāts nosaukums", self.preview(ws))


class OneResultTests(Page):
    def test_its_word_file_has_two_and_its_text_file_every_decimal(self):
        ws = self.workspace("en", methods=("regression",))
        page, entry = ws.app.pages["results"], ws.app.session.results[0]
        ws.app.session.selected_result = entry.id
        ws.app.navigate("results")
        exact = entry.run.result.r_squared
        asyncio.run(page._save(entry, "docx"))
        cells_ = "\n".join(document_texts(ws.saved[-1])).split("\n")
        self.assertIn(f"{exact:.2f}".removeprefix("0"), cells_)
        self.assertNotIn(f"{exact:.3f}".removeprefix("0"), cells_)
        asyncio.run(page._save(entry, "text"))
        self.assertIn(f"R² = {exact:.3f}", ws.saved[-1].read_text(encoding="utf-8"))
        ws.app.session.update_report(decimals=CALCULATED)
        asyncio.run(page._save(entry, "docx"))
        self.assertIn(f"{exact:.3f}".removeprefix("0"),
                      "\n".join(document_texts(ws.saved[-1])).split("\n"))

    def test_the_page_and_the_exact_results_stay_as_calculated(self):
        ws = self.workspace("en", methods=("regression",))
        entry = ws.app.session.results[0]
        ws.click("export-save-reports")
        with zipfile.ZipFile(ws.saved[-1]) as bundle:
            report = next(name for name in bundle.namelist() if name.startswith("report/"))
            with TemporaryDirectory() as folder:
                text = "\n".join(document_texts(bundle.extract(report, folder)))
            manifest = bundle.read("manifest.json").decode("utf-8")
        self.assertIn(rr.text("en", "numbers_decimals"), text)
        self.assertIn(str(entry.run.result.r_squared)[:12], manifest)
        ws.app.session.selected_result = entry.id
        ws.app.navigate("results")
        shown = "\n".join(str(c.value) for c in ws.controls(ws.find(f"result-detail-{entry.id}"))
                          if isinstance(c, ft.Text))
        self.assertIn(f"R² = {entry.run.result.r_squared:.3f}", shown)


class RestoredTests(Page):
    def reopened(self, folder, methods=("linear_model", "batch_groups")):
        ws = self.workspace(methods=methods, root=Path(folder))
        first, project = self.word(ws), ws.app.projects.info().id
        ws.close()
        again = Workspace(1440, language="lv", root=Path(folder))
        self.addCleanup(again.close)
        again.app.projects.open(project)
        return again, first

    def test_a_project_opened_again_has_the_same_report(self):
        with TemporaryDirectory() as folder:
            ws, first = self.reopened(folder)

            def kept():
                with sqlite3.connect(ws.app.projects.project.path / project_store.DB_NAME) as db:
                    return db.execute("SELECT * FROM runs").fetchall()

            before = kept()
            self.assertEqual({e.run.write for e in ws.app.session.results}, {None})
            ws.app.navigate("reports")
            again = self.word(ws)
            self.assertEqual(again.split("\n"), first.split("\n"))
            self.assertEqual(kept(), before, "the project keeps what it saved")
            self.assertEqual(ws.find_all("reports-decimals-kept"), [])
            self.assertEqual([e.stale_reasons for e in ws.app.session.results], [(), ()])

    def test_the_page_follows_when_they_are_calculated(self):
        with TemporaryDirectory() as folder:
            ws, _ = self.reopened(folder)
            page = ws.app.pages["reports"]
            with mock.patch.object(page, "_write_soon"):        # the page as it opens
                ws.app.navigate("reports")
                saved = re.findall(r"R² = (0,\d+)", self.preview(ws))
                self.assertEqual({len(number) for number in saved}, {5}, saved)
                # The title is being typed: the page is not made again.
                with mock.patch.object(ws.app, "render", side_effect=AssertionError):
                    asyncio.run(page._write_and_show())
            written = re.findall(r"R² = (0,\d+)", self.preview(ws))
            self.assertEqual({len(number) for number in written}, {4}, written)
            self.assertEqual(page._waiting(), [])

    def test_a_result_that_cannot_be_calculated_again_keeps_its_numbers(self):
        for cause in (mock.patch("project_session.recalculate", return_value=None),
                      mock.patch("project_session.recalculate",
                                 return_value=SimpleNamespace(report="Another report.", draw=None,
                                                              write=None))):
            with TemporaryDirectory() as folder, cause:
                ws, _ = self.reopened(folder)
                saved = [entry.run.report for entry in ws.app.session.results]
                ws.app.navigate("reports")
                text = self.word(ws)
                titles = [ws.app.session.result_title(e) for e in ws.app.session.results]
                note = ws.find("reports-decimals-kept")
                self.assertTrue(note)
                self.assertTrue(ws.has_text(t("lv", "reports.decimals.kept",
                                              titles="; ".join(titles))))
                self.assertIn(rr.text("lv", "numbers_saved", titles="; ".join(titles)), text)
                self.assertGreater(len(long_ones(text)), 10, "as saved")
                self.assertEqual([entry.run.report for entry in ws.app.session.results], saved)
                # Only how it looks is at stake: the result is not called outdated.
                self.assertEqual([e.stale_reasons for e in ws.app.session.results], [(), ()])
                ws.choose("reports-decimals", CALCULATED)
                self.assertEqual(ws.find_all("reports-decimals-kept"), [])

    def test_a_result_saved_before_a_note_existed(self):
        """Stage 37 added a line to a Spearman correlation at the floor of its
        permutation p. A result saved before that is the same result; the
        check had the two texts the wrong way round and called it different."""
        rng = np.random.default_rng(42)
        x = rng.normal(0, 1, 120)
        frame = pd.DataFrame({"x": x, "y": x + rng.normal(0, .5, 120)})
        with TemporaryDirectory() as folder:
            ws = Workspace(language="en", root=Path(folder))
            self.addCleanup(ws.close)
            ws.app.projects.create("Older")
            session = ws.app.session
            session.set_dataset(frame, "fictional.csv")
            for name in frame:
                session.confirm_level(name, "scale")
            roles = {"x": "x", "y": "y"}
            run, options, confirms = calculate(session, "correlation", roles, {"method": "spearman"})
            older = replace(run, report="\n".join(
                line for line in run.report.split("\n")
                if not line.startswith(project_session.ADDED_NOTES)))
            self.assertNotEqual(older.report, run.report)
            session.add_result(older, method="correlation", roles=roles, options=options,
                               confirms=confirms)
            project = ws.app.projects.info().id
            ws.close()
            again = Workspace(language="en", root=Path(folder))
            self.addCleanup(again.close)
            again.app.projects.open(project)
            entry = again.app.session.results[0]
            self.assertIsNone(entry.run.result)
            self.assertTrue(asyncio.run(again.app.projects.ensure_result(entry)))
            self.assertEqual(entry.stale_reasons, ())


class LightTests(unittest.TestCase):
    def test_the_module_needs_nothing_heavy(self):
        """The Reports page and the profiles read it when the program starts."""
        import subprocess

        done = subprocess.run([sys.executable, "-c", "import sys, decimals; print(sorted("
                               "{'numpy', 'pandas', 'matplotlib', 'scipy'} & set(sys.modules)))"],
                              cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout.strip(), "[]")


if __name__ == "__main__":
    unittest.main()
