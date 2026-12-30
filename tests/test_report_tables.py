"""D38: the tables of a Word report: each one a table, and each one once.

* The engine writes a table as lines of cells, and most results have it as a
  table too. The Word report has one table for both, with every number of the
  text in it, for every method.
* A correlation matrix is a triangle: every coefficient once, a dash on the
  diagonal, and stars from the exact adjusted p of the engine.
* Heads and cells stand as APA and the guides of RSU and DU have them.

Synthetic data only.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
os.environ.setdefault("MPLBACKEND", "Agg")

from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.table import Table  # noqa: E402
from docx.text.paragraph import Paragraph  # noqa: E402

from analysis_runs import ResultTable  # noqa: E402
from number_style import NumberStyle, usual  # noqa: E402
import report_docx  # noqa: E402
from report_layout import APA7, THESIS  # noqa: E402
import report_tables as rt  # noqa: E402
import research_report as rr  # noqa: E402
from result_store import from_json, to_json  # noqa: E402
from stat_results import Quantity  # noqa: E402
from test_result_screen import jobs  # noqa: E402

CENTER = WD_ALIGN_PARAGRAPH.CENTER
GROUPS = ("Business", "Engineering", "Social sciences", "on site", "online")


@lru_cache(maxsize=1)
def every_job():
    return tuple(jobs())


def run_of(key_of, **options):
    return next(run for key, _, chosen, run in every_job() if key == key_of
                and all(chosen.get(name) == value for name, value in options.items()))


def numbers(*texts) -> Counter:
    return Counter(n for text in texts for n in re.findall(r"\d*\.?\d+", text))


def split(run):
    """(text, tables) of a result as the report has them."""
    parts = rt.parts(run.report, run.tables)
    return ("\n".join(p for p in parts if isinstance(p, str)),
            [p for p in parts if not isinstance(p, str)])


def info(number, method, run, options):
    return rr.ResultInfo(number, run.title, method, run.report, tuple(run.tables),
                         warnings=tuple(run.warnings), options=dict(options),
                         triangle=rt.triangle(method, run.tables,
                                              getattr(run.result, "quantities", ())))


def report(language, *methods):
    """The report of the results of ``methods``; its named inputs."""
    chosen = [(key, o, run) for key, _, o, run in every_job() if key in methods]
    names = {name for _, roles, _, _ in every_job() for value in roles.values()
             for name in ([value] if isinstance(value, str) else value)}
    inputs = rr.ReportInputs(title="Izdomāts darbs", language=language,
                             results=[info(n, key, run, o) for n, (key, o, run)
                                      in enumerate(chosen, start=1)],
                             numbers=NumberStyle(usual(language)).naming(*names, *GROUPS))
    return rr.plan_report(inputs), inputs


def items(plan, kind="table", section="tests"):
    return [item for item in plan.section(section).items if item.kind == kind]


class PartsTests(unittest.TestCase):
    def test_no_method_leaves_a_table_in_its_text(self):
        for key, _, options, run in every_job():
            with self.subTest(method=key, options=options):
                text, tables = split(run)
                lines = text.split("\n")
                for first, second in zip(lines, lines[1:]):
                    self.assertFalse(rt._cells(first) and
                                     len(rt._cells(first)) == len(rt._cells(second)), first)
                for table in tables:
                    self.assertTrue(table.rows)
                    self.assertEqual({len(row) for row in table.rows}, {len(table.columns)})

    def test_no_number_is_lost_and_no_table_is_written_twice(self):
        for key, _, options, run in every_job():
            with self.subTest(method=key, options=options):
                text, tables = split(run)
                cells = [cell for t in tables for row in (t.columns, *t.rows) for cell in row]
                titles = [t.title for t in tables]
                self.assertEqual(numbers(run.report) - numbers(text, *cells, *titles), Counter())
                for given in run.tables:                 # every table of the engine is there
                    self.assertEqual(sum(rt._same(rt._table(given), t) for t in tables), 1,
                                     given.title)
                for n, table in enumerate(tables):
                    self.assertFalse(any(rt._same(table, other) for other in tables[n + 1:]))

    def test_the_version_that_says_more_stays(self):
        _, (table,) = split(run_of("posthoc", method="kruskal"))
        self.assertEqual(table.title, "Post-hoc pairwise comparisons")
        self.assertEqual(table.columns, ("Groups", "Mean-rank difference (first − second)", "z",
                                         "Unadjusted p", "Holm-adjusted p"))
        _, (table,) = split(run_of("logistic"))
        self.assertEqual(table.columns, ("Variable", "B", "SE", "z", "p", "OR", "OR 95% CI"))

    def test_a_column_of_p_says_p_once(self):
        run = run_of("regression")
        _, (table,) = split(run)
        p = [row[table.columns.index("p")] for row in table.rows]
        self.assertIn("p < .001", run.report)
        self.assertEqual(p[0], "< .001")
        self.assertTrue(all(re.fullmatch(r"(< )?\.\d{3}", value) for value in p), p)

    def test_a_table_without_a_title_is_called_by_its_model(self):
        """The guides want the variables in the title of a table."""
        run = run_of("regression")
        text, (table,) = split(run)
        self.assertEqual(table.title, "Multiple linear regression: exam_2 ~ study_hours + stress")
        self.assertIn(table.title, text, "and the text still says it")
        plan, inputs = report("ru", "regression")
        self.assertEqual(items(plan)[0].title,
                         "Множественная линейная регрессия: exam_2 ~ study_hours + stress")
        self.assertEqual(list(inputs.words().unknown), [])

    def test_a_result_without_cells_is_its_text(self):
        run = run_of("paired")
        self.assertEqual(rt.parts(run.report, run.tables), (run.report,))
        self.assertEqual(rt.parts("", ()), ())

    def test_what_only_looks_like_cells_stays_text(self):
        for text in ("a = 1 | b = 2 | c = 3\nd = 4 | e = 5 | f = 6",      # values, not a head
                     "one | two | three", "one | two\nthree | four"):
            self.assertEqual(rt.parts(text), (text,))

    def test_a_last_empty_cell_may_have_lost_its_space(self):
        text = "Pair | p | Note\na – b | .01 | \nb – c | .02 |"
        self.assertEqual(rt.parts(text), (rt.ReportTable(
            "", ("Pair", "p", "Note"), (("a – b", ".01", ""), ("b – c", ".02", ""))),))

    def test_two_different_tables_about_the_same_rows_are_both_written(self):
        """The loadings and the structure matrix of a factor analysis."""
        _, tables = split(run_of("factor"))
        titles = [table.title.split(" ")[0] for table in tables]
        self.assertEqual(titles, ["Correlation", "Pattern/loadings", "Oblique", "Structure"])
        self.assertEqual(tables[0].columns, rt.EIGENVALUES)


class TriangleTests(unittest.TestCase):
    def test_every_coefficient_once_as_the_engine_wrote_it(self):
        run = run_of("correlation_table")
        found = rt.triangle("correlation_table", run.tables, run.result.quantities)
        table = rt.written(found, title="T", head="Variable")
        rows = {(row[0], row[1]): row for row in run.tables[0].rows}
        self.assertEqual(table.columns, ("Variable", "1", "2", "3", "4"))
        seen = 0
        for i, row in enumerate(table.rows):
            self.assertEqual(row[0], f"{i + 1}. {found.names[i]}")
            self.assertEqual((row[i + 1], set(row[i + 2:]) or {""}), ("–", {""}))
            for j in range(i):
                pair = rows.get((found.names[j], found.names[i])) or \
                    rows[found.names[i], found.names[j]]
                self.assertEqual(row[j + 1].rstrip("*"), pair[3])
                seen += 1
        self.assertEqual(seen, len(rows))
        self.assertEqual(found.n, (156, 160))

    def test_a_star_is_the_level_of_the_exact_adjusted_p(self):
        run = run_of("correlation_table")
        found = rt.triangle("correlation_table", run.tables, run.result.quantities)
        for quantity in run.result.quantities:
            x, y = quantity.key.split("~")
            _, stars = found.cells[found.names.index(y), found.names.index(x)]
            self.assertEqual(len(stars), sum(quantity.p < limit for limit in (.05, .01, .001)),
                             quantity.key)
        table = ResultTable("T", ("Variable 1", "Variable 2", "N", "Coefficient", "95% CI", "p",
                                  "p (adjusted)"),
                            (("a", "b", "90", "0.21", "[0.00, 0.40]", ".050", ".050"),))
        for p, stars in ((.0497, "*"), (.0503, ""), (None, "")):
            exact = () if p is None else (Quantity("a~b", "r(a, b)", .21, p=p),)
            self.assertEqual(rt.triangle("correlation_table", (table,), exact).cells[1, 0],
                             ("0.21", stars))

    def test_a_matrix_without_p_has_no_stars(self):
        run = run_of("matrix")
        found = rt.triangle("matrix", run.tables)
        square = run.tables[0].rows
        self.assertEqual({key: cell for key, (cell, _) in found.cells.items()},
                         {(i, j): square[i][j + 1] for i in range(4) for j in range(i)})
        self.assertEqual((found.levels, found.n, {s for _, s in found.cells.values()}),
                         ((), (), {""}))

    def test_a_reopened_project_gives_the_same_triangle(self):
        run = run_of("correlation_table")
        saved = from_json(json.loads(json.dumps(to_json(run.result), default=str)))
        self.assertEqual(rt.triangle("correlation_table", run.tables, saved.quantities),
                         rt.triangle("correlation_table", run.tables, run.result.quantities))

    def test_other_tables_have_none(self):
        for method in ("batch_correlation", "descriptives_many", "regression"):
            self.assertIsNone(rt.triangle(method, run_of(method).tables))
        pairs = run_of("correlation_table").tables[0]
        self.assertIsNone(rt.triangle("correlation_table", (replace(pairs, rows=pairs.rows[1:]),)),
                          "a pair is missing")


class ReportTests(unittest.TestCase):
    def test_a_matrix_is_written_once_as_a_triangle(self):
        plan, inputs = report("lv", "matrix")
        (table,) = items(plan)
        self.assertEqual((table.title, table.columns),
                         ("Korelācijas (Spīrmena ρ)", ("Mainīgais", "1.", "2.", "3.", "4.")))
        self.assertEqual(table.rows[1], ("2. exam_2", "0,654", "–", "", ""))
        self.assertEqual(table.note, "Izpētes koeficienti; p vērtības tiem nav aprēķinātas.")
        self.assertNotIn("0,654", "\n".join(i.text for i in items(plan, "paragraph")))
        self.assertEqual(list(inputs.words().unknown), [])

    def test_the_pairs_follow_the_triangle_with_their_intervals(self):
        for language, title, p in (("en", "Correlations (Pearson’s r)", "*** p < .001"),
                                   ("lv", "Korelācijas (Pīrsona r)", "*** p < 0,001"),
                                   ("ru", "Корреляции (r Пирсона)", "*** p < 0,001")):
            with self.subTest(language=language):
                plan, inputs = report(language, "correlation_table")
                triangle, pairs, listwise, _ = items(plan)
                self.assertEqual(triangle.title, title)
                self.assertRegex(triangle.note, r"^N = 156–160 \(.+\)\. " + re.escape(p) + ";")
                self.assertNotIn("** p <", triangle.note.replace("*** p <", ""), "a level not used")
                self.assertEqual((len(pairs.columns), len(pairs.rows)), (7, 6))
                # Listwise every number is of the same people: one N for the table.
                self.assertRegex(listwise.note, r"^N = \d+ \(")
                self.assertEqual(len(listwise.columns), len(triangle.columns) - 1)
                self.assertEqual(list(inputs.words().unknown), [])

    def test_n_m_and_sd_stand_in_the_triangle_and_not_in_a_table_of_their_own(self):
        """APA 7, Table 7.10 (docs D55): the engine's own numbers, once."""
        for listwise in (False, True):
            run = run_of("correlation_table", missing="listwise" if listwise else "pairwise")
            own = {row[0]: row[1:] for row in run.tables[1].rows}
            table = items(rr.plan_report(rr.ReportInputs(language="en", results=[
                info(1, "correlation_table", run, {"method": "pearson", "adjust": "holm"})],
                numbers=NumberStyle(usual("en")).naming(*own))))[0]
            with self.subTest(listwise=listwise):
                first = 1 if listwise else 0
                self.assertEqual(table.columns[1:4 - first], ("n", "M", "SD")[first:])
                for row in table.rows:
                    self.assertEqual(row[1:4 - first], own[row[0].split(". ", 1)[1]][first:])
                self.assertIn("same people as the correlations" if listwise else
                              "of all values of a variable", table.note)

    def test_a_table_saved_before_has_no_means_in_its_triangle(self):
        run = run_of("correlation_table", missing="pairwise").as_before()
        table = items(rr.plan_report(rr.ReportInputs(language="en", results=[
            info(1, "correlation_table", run, {"method": "pearson", "adjust": "holm"})],
            numbers=NumberStyle(usual("en")).naming(*run.inputs["items"]))))[0]
        self.assertEqual(table.columns, ("Variable", "1", "2", "3", "4"))
        self.assertNotIn("M and SD", table.note)

    def test_a_table_without_stars_says_so(self):
        run = run_of("correlation_table")
        quiet = tuple(replace(q, p=.4) for q in run.result.quantities)
        one = replace(info(1, "correlation_table", run, {"method": "pearson", "adjust": "bh"}),
                      triangle=rt.triangle("correlation_table", run.tables, quiet))
        plan = rr.plan_report(rr.ReportInputs(language="lv", results=[one],
                                              numbers=NumberStyle("comma")))
        self.assertIn("nav mazāks par 0,05", items(plan)[0].note)
        self.assertIn("Benjamini", items(plan)[0].note)

    def test_no_language_leaves_an_english_word_in_a_table(self):
        methods = {key for key, *_ in every_job()}
        for language in ("lv", "ru"):
            _, inputs = report(language, *methods)
            self.assertEqual(list(inputs.words().unknown), [], language)


class WordTests(unittest.TestCase):
    """The form of a table: APA's "Table setup", and pp. 53–55, 38–39 and
    15–16 of the guides of RSU and DU."""

    @classmethod
    def setUpClass(cls):
        cls.plan, _ = report("lv", "correlation_table", "chi", "batch_groups", "regression")

    def tables(self, layout):
        document = report_docx.build_research_docx(self.plan, page_layout=layout)
        return document, [Table(element, document) for element in
                          document.element.body.iterchildren(qn("w:tbl"))]

    def test_heads_stand_in_the_middle_and_are_not_bold(self):
        for layout in (APA7, THESIS):
            _, tables = self.tables(layout)
            for table in tables:
                for cell in table.rows[0].cells:
                    (paragraph,) = cell.paragraphs
                    self.assertEqual(paragraph.alignment, CENTER, cell.text)
                    self.assertFalse(any(run.bold for run in paragraph.runs), cell.text)

    def test_names_and_long_texts_begin_at_the_left_and_numbers_stand_in_the_middle(self):
        _, tables = self.tables(THESIS)
        for table in tables:
            for n, column in enumerate(table.columns):
                cells = column.cells[1:]
                left = n == 0 or any(len(cell.text) > report_docx.LONG_TEXT for cell in cells)
                self.assertEqual({cell.paragraphs[0].alignment for cell in cells},
                                 {None if left else CENTER})
        sizes = next(t for t in tables if t.rows[0].cells[1].text == "n grupās")
        self.assertIsNone(sizes.rows[1].cells[1].paragraphs[0].alignment, "a long text")

    def test_a_table_that_fits_on_a_page_is_not_divided(self):
        columns = ("Mainīgais", "M", "SD")
        note = "Piezīme"
        for rows, whole in ((3, True), (40, True), (60, False)):
            table = rr.Item("table", title="T", columns=columns, note=note,
                            rows=tuple((f"v{n}", "1,00", "0,50") for n in range(rows)))
            plan = rr.ReportPlan("T", "", "lv", (rr.Section("tests", "Testi", (table,)),), (), 1)
            document = report_docx.build_research_docx(plan, page_layout=THESIS)
            (word,) = document.tables
            held = {bool(p.paragraph_format.keep_with_next) for row in word.rows
                    for cell in row.cells for p in cell.paragraphs}
            self.assertEqual(held, {whole}, f"{rows} rows")

    def test_the_height_of_a_table_is_about_right(self):
        from table_layout import Layout, height

        rows = (("a", "vārds " * 12),)
        self.assertAlmostEqual(height(("A", "B"), rows, Layout((1.0, 1.2), 12)), 7 * 12 * 1.15 / 72,
                               delta=0.4, msg="twelve words, two or three on a line, and the head")

    def test_no_coloured_line_stands_under_the_title(self):
        document, _ = self.tables(APA7)
        title = document.styles["Title"].element
        self.assertIsNone(title.pPr.find(qn("w:pBdr")))

    def test_the_note_belongs_to_its_table_and_text_stands_apart(self):
        document, tables = self.tables(THESIS)
        table = next(t for t in tables if t.rows[1].cells[0].text == "1. exam_1")
        note = Paragraph(table._tbl.getnext(), document)
        self.assertTrue(note.text.startswith("Piezīme. N = 156–160"))
        self.assertEqual(note.paragraph_format.line_spacing, 1)
        regression = next(t for t in tables if t.rows[1].cells[0].text == "Konstante")
        after = Paragraph(regression._tbl.getnext(), document)
        self.assertGreaterEqual(after.paragraph_format.space_before.pt, 10)


if __name__ == "__main__":
    unittest.main()
