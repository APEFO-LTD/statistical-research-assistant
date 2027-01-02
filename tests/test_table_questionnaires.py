"""Questionnaires that are tables without item numbers (docs D53).

Every item of such a table was lost without a word, in a PDF and on a scan,
and in a Word file too when its answer cells were boxes or empty. The rows
are items now, in their order and with their place in the source; the head,
the headings of parts and the row of sums are none; what cannot be told is
said and not guessed.
"""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import synthetic_documents as sd  # noqa: E402
import table_questionnaires as tq  # noqa: E402
from import_session import ImportSession  # noqa: E402
from ocr_layout import question_ref  # noqa: E402
from ocr_runtime import ocr_readiness, tesseract_available  # noqa: E402
from page_tables import Cell, PageTable, TableRow, ocr_answer, settled  # noqa: E402
from response_scales import whole_legends  # noqa: E402
from scientific_survey_import import (  # noqa: E402
    MAY_BE_A_HEADING, read_scientific_document, rows_by_order,
)
from table_forms import DocxBlock, find_forms, rows_in_no_form  # noqa: E402

LANGUAGES = ("en", "lv", "ru")
BOXES = ("□",) * 4
EMPTY = ("",) * 4


def opened(binary: bytes, name: str = "form.pdf", **options) -> ImportSession:
    session = ImportSession()
    session.open(binary, name, **options)
    return session


def prompts(form) -> tuple[str, ...]:
    return tuple(row.question["prompt"] for row in form.questions)


def said_at(session: ImportSession, index: int, form: int = 0) -> str:
    """What stands in the source at the place that an item is tied to."""
    spatial = session.review.spatial
    return " ".join(word.text for region in spatial.regions(question_ref(form, index))
                    for word in spatial.page(region.page).words_in(region.box))


class PdfTests(unittest.TestCase):
    def assert_the_form(self, session, language, *, codes=(None,) * 4):
        (form,) = session.instruments
        self.assertEqual(prompts(form), tq.STATEMENTS[language])
        self.assertEqual([row.number for row in form.questions], list(range(1, 13)))
        self.assertTrue(form.evidence.by_order, "the source prints no numbers")
        self.assertEqual(form.title, tq.TITLES[language])
        self.assertIn(rows_by_order(1, 12), form.warnings)
        (scheme,) = form.schemes
        self.assertEqual((scheme.labels, scheme.codes), (tq.LABELS[language], codes))
        self.assertFalse(scheme.structure_confirmed, "a proposal")
        return form

    def test_every_statement_is_an_item_in_three_languages(self):
        for language in LANGUAGES:
            for rules, cells, middle in (("grid", BOXES, False), ("level", BOXES, True),
                                         ("shaded", tuple("1234"), False), ("none", tuple("1234"), True),
                                         ("none", BOXES, False), ("grid", EMPTY, True), ("level", EMPTY, False)):
                with self.subTest(language, rules=rules, cells=cells[0], middle=middle):
                    session = opened(tq.as_pdf(tq.form(language, cells=cells), rules=rules, middle=middle))
                    self.assert_the_form(session, language,
                                         codes=tuple("1234") if cells[0] == "1" else (None,) * 4)

    def test_every_item_keeps_its_place_in_the_source(self):
        session = opened(tq.as_pdf(tq.form("en"), start=600.0, divide=False))
        pages = [row.page for row in session.instrument.questions]
        self.assertEqual((pages[0], pages[-1]), (1, 2))
        for index, statement in enumerate(tq.STATEMENTS["en"]):
            self.assertEqual(said_at(session, index), statement)

    def test_what_is_no_statement_is_no_item(self):
        """Headings of parts name the items under them; a row of sums is
        named in the notes, and is no item."""
        own = tq.STATEMENTS["lv"]
        rows = [tq.Heading(tq.PARTS["lv"][0]), *own[:5], tq.Heading(tq.PARTS["lv"][1]), *own[5:],
                tq.Total(tq.TOTAL["lv"])]
        for rules in ("grid", "level", "none"):
            with self.subTest(rules):
                form = self.assert_the_form(opened(tq.as_pdf(tq.form("lv", rows=rows, cells=BOXES),
                                                             rules=rules)), "lv")
                sections = [row.question["section"] for row in form.questions]
                self.assertEqual(sections, [tq.PARTS["lv"][0]] * 5 + [tq.PARTS["lv"][1]] * 7)
                if rules == "grid":         # elsewhere it stands below the table
                    self.assertIn(f"Table row 16 is a row of sums (“{tq.TOTAL['lv']}”); it was not "
                                  "counted as an item.", form.warnings)

    def test_a_table_goes_on_on_the_next_page(self):
        """Its head is printed again, and a statement is divided between the
        pages: it is one item, and the head is none."""
        for rules in ("grid", "level", "shaded", "none"):
            for repeat in (True, False):
                with self.subTest(rules, repeat=repeat):
                    binary = tq.as_pdf(tq.form("ru", cells=BOXES), rules=rules, repeat=repeat, start=640.0)
                    session = opened(binary)
                    self.assertEqual(session.page_count, 2)
                    self.assert_the_form(session, "ru")

    def test_a_first_statement_with_a_misread_cell_is_no_head(self):
        """OCR read "1 | 2 | 3 | 4" as "al | 2 | sj | 4" in the first row: the
        statement went with the head of the table, and nothing said so."""
        said = tq.STATEMENTS["lv"][:9]
        for first in (("al", "2", "sj", "4"), ("1", "2", "3", "")):
            rows = [("", *tq.LABELS["lv"]), (said[0], *first), *((x, "1", "2", "3", "4") for x in said[1:])]
            (form,) = find_forms([DocxBlock(0, "table", rows=tuple(rows))])
            self.assertEqual([row.statement for row in form.rows], list(said))
            self.assertTrue(any("prints different answer cells" in issue for issue in form.issues))
        rows = [("How often does this happen to you?", "1", "2", "3", "4+"), *((x, "1", "2", "3", "4") for x in said)]
        (form,) = find_forms([DocxBlock(0, "table", rows=tuple(rows))])
        self.assertEqual([row.statement for row in form.rows], list(said), "a question over the codes is one")

    def test_a_question_over_the_codes_is_the_head(self):
        """"How often …? | 1 | 2 | 3 | 4" prints the codes of the items."""
        blocks = [tq.Block("text", "1 = never   2 = rarely   3 = often   4 = always"),
                  tq.table("en", title="How often do you do this?", labels=("1", "2", "3", "4"))]
        (form,) = opened(tq.as_pdf(blocks)).instruments
        self.assertEqual(prompts(form), tq.STATEMENTS["en"])
        self.assertEqual([s.labels for s in form.schemes], [("never", "rarely", "often", "always")])

    def test_ordinary_questions_stand_beside_the_table(self):
        blocks = [tq.Block("heading", "About you"), tq.Block("text", "1. Your age in full years: ______"),
                  tq.Block("text", "2. The town that you live in: ______"),
                  tq.Block("text", "3. How many people live with you? ______"),
                  tq.Block("heading", "Your days"), tq.table("en", cells=BOXES)]
        about, days = opened(tq.as_pdf(blocks)).instruments
        self.assertEqual((about.title, len(about.questions), about.evidence.by_order), ("About you", 3, False))
        self.assertEqual((days.title, prompts(days), days.evidence.by_order),
                         ("Your days", tq.STATEMENTS["en"], True))

    def test_two_tables_have_their_own_answers(self):
        other = ("Not at all", "A little", "Rather", "Fully")
        blocks = [tq.Block("heading", "First part"), tq.table("en", rows=tq.STATEMENTS["en"][:5]),
                  tq.Block("heading", "Second part"), tq.table("en", rows=tq.STATEMENTS["en"][5:], labels=other)]
        forms = opened(tq.as_pdf(blocks)).instruments
        self.assertEqual([(f.title, len(f.questions), [s.labels for s in f.schemes]) for f in forms],
                         [("First part", 5, [tq.LABELS["en"]]), ("Second part", 7, [other])])

    def test_a_table_with_item_numbers_keeps_them(self):
        session = opened(tq.as_pdf(tq.form("en", numbers=True, cells=BOXES)))
        (form,) = session.instruments
        self.assertEqual(prompts(form), tq.STATEMENTS["en"], "no box stays in the wording")
        self.assertFalse(form.evidence.by_order)
        self.assertFalse([w for w in form.warnings if "prints no item numbers" in w])
        self.assertEqual([s.labels for s in form.schemes], [tq.LABELS["en"]])

    def test_a_fault_of_the_table_reader_leaves_the_lines(self):
        binary = sd.numbered_items_pdf(12)
        with mock.patch("pdf_tables.with_forms", side_effect=RuntimeError("no rules")):
            self.assertEqual(len(opened(binary).instrument.questions), 12)


class UnclearTests(unittest.TestCase):
    """What the table does not say is shown to the researcher."""

    def test_the_answers_differ_from_row_to_row(self):
        """"calm 1 2 3 4 5 tense": no scale of one form."""
        pairs = (("calm", "tense"), ("warm", "cold"), ("quick", "slow"), ("bright", "dark"))
        blocks = [DocxBlock(0, "table", rows=tuple((a, "1", "2", "3", b) for a, b in pairs))]
        self.assertEqual(find_forms(blocks), ())
        self.assertEqual([text for *_, text in rows_in_no_form(blocks, ())],
                         ["calm … tense", "warm … cold", "quick … slow", "bright … dark"])

    def test_they_are_offered_beside_the_forms(self):
        import docx

        document = docx.Document()
        for number, text in enumerate(tq.STATEMENTS["en"][:4], 1):
            document.add_paragraph(f"{number}. {text}")
        table = document.add_table(rows=0, cols=5)
        for left, right in (("calm", "tense"), ("warm", "cold"), ("quick", "slow")):
            for cell, value in zip(table.add_row().cells, (left, "1", "2", "3", right)):
                cell.text = value
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "pairs.docx")
            document.save(path)
            review = read_scientific_document(path)
        self.assertEqual([line for _, line in review.asides], ["calm … tense", "warm … cold", "quick … slow"])
        self.assertEqual(len(review.asides), len(review.asides_after))

    def test_two_questions_about_every_statement(self):
        statements = tq.STATEMENTS["en"][:5]
        for name, rows in {
            "codes": [("Statement", *"123123"), *((s, *"123123") for s in statements)],
            "labels": [("", *("Low", "Middle", "High") * 2), *((s, *[""] * 6) for s in statements)],
        }.items():
            with self.subTest(name):
                (form,) = find_forms([DocxBlock(0, "table", rows=tuple(rows))])
                self.assertEqual([row.statement for row in form.rows], list(statements))
                self.assertIsNone(form.scale, "not guessed")
                self.assertIn("asks more than one question about every statement", form.issues[0])

    def test_a_row_without_answers_between_two_numbers_is_no_heading(self):
        rows = [(f"{n}.", text, *(EMPTY if n == 3 else tuple("1234")))
                for n, text in enumerate(tq.STATEMENTS["en"][:6], 1)]
        rows[2] = ("", "I walk to work", *EMPTY)
        blocks = [DocxBlock(0, "table", rows=tuple(rows))]
        forms = find_forms(blocks)
        self.assertEqual((forms[0].headings, forms[0].left_out), ((), (3,)))
        self.assertEqual(rows_in_no_form(blocks, forms), [(0, 3, "I walk to work")])

    def test_a_short_row_among_empty_cells_may_be_a_heading(self):
        said = [tq.STATEMENTS["en"][k] for k in (1, 2, 4, 7, 9)]
        said.insert(2, "Rest")
        (form,) = find_forms([DocxBlock(0, "table", rows=(
            ("", *tq.LABELS["en"]), *((s, *EMPTY) for s in said)))])
        self.assertEqual([row.may_be_heading for row in form.rows], [False, False, True, False, False, False])
        binary = tq.as_docx([tq.table("en", cells=EMPTY, rows=said)])
        doubtful = opened(binary, "form.docx").instrument.questions[2]
        self.assertIn(MAY_BE_A_HEADING, doubtful.notes)


class WordTests(unittest.TestCase):
    def test_boxes_circles_and_empty_cells(self):
        """Only cells with digits were read; each item of the others was lost."""
        for cells in (BOXES, ("○",) * 4, EMPTY):
            for spans in (True, False):
                with self.subTest(cells=cells[0], spans=spans):
                    own = tq.STATEMENTS["ru"]
                    binary = tq.as_docx(tq.form("ru", cells=cells, rows=[
                        *own[:6], tq.Heading(tq.PARTS["ru"][1]), *own[6:]]), spans=spans)
                    (form,) = opened(binary, "form.docx").instruments
                    self.assertEqual([p for p in prompts(form) if p != tq.PARTS["ru"][1]], list(own))
                    self.assertEqual([s.labels for s in form.schemes], [tq.LABELS["ru"]])

    def test_the_row_that_word_repeats_on_every_page_is_the_head(self):
        blocks = [tq.Block("text", "1 = never   2 = rarely   3 = often   4 = always"),
                  tq.table("en", title="How often do you do this?", labels=("1", "2", "3", "4"))]
        (form,) = opened(tq.as_docx(blocks, repeat=True), "form.docx").instruments
        self.assertEqual(prompts(form), tq.STATEMENTS["en"])

    def test_a_heading_in_a_table_with_numbers_is_no_part_of_an_item(self):
        own = tq.STATEMENTS["en"]
        binary = tq.as_docx(tq.form("en", numbers=True, cells=EMPTY, rows=[
            *own[:5], tq.Heading("On the way home"), *own[5:]]))
        (form,) = opened(binary, "form.docx").instruments
        self.assertEqual(prompts(form), own)
        self.assertEqual(form.questions[5].question["section"], "On the way home")


class LegendTests(unittest.TestCase):
    def test_a_legend_on_two_lines_is_one(self):
        first = "Circle one number:   1 = never   2 = rarely   3 = sometimes   4 = often   5 ="
        for lines in ([first, "always"], [first[:-3], "5 = always"]):
            whole = whole_legends([(1, line) for line in [*lines, "1. I plan my day"]])
            self.assertEqual([line for _, line in whole], [
                "Circle one number:   1 = never   2 = rarely   3 = sometimes   4 = often   "
                "5 = always".replace("   5", " 5" if lines[1][0] == "5" else "   5"), "1. I plan my day"])

    def test_other_lines_stay(self):
        lines = [(1, "1 = never   2 = rarely   3 = often"), (1, "1. I plan my day"), (2, "4 = always")]
        self.assertEqual(whole_legends(lines), lines)


def scanned(rows, columns: int = 5) -> PageTable:
    """A table of a scan: the texts that OCR read in its cells."""
    side = 1 / columns
    return PageTable(1, (0.0, 0.0, 1.0, 1.0), tuple(
        TableRow(tuple(Cell(tuple(text.split("/")) if text else (), (), (k * side, n / 20, (k + 1) * side,
                                                                         (n + 1) / 20), k, k)
                       for k, text in enumerate(row)), n / 20, (n + 1) / 20)
        for n, row in enumerate(rows)), tuple((k * side, (k + 1) * side) for k in range(columns)), True)


class OcrAnswerTests(unittest.TestCase):
    """An answer cell of a scan holds what most rows of its column show."""

    def test_what_ocr_makes_of_an_answer(self):
        for read, meant in (("2", "2"), ("|2", "2"), ("[3", "3"), ("4.", "4"), ("O", "☐"), ("oO", "☐"),
                            ("[]", "☐"), ("°", "☐"), ("", ""), ("Never", None), ("oOo", "☐")):
            self.assertEqual(ocr_answer(read), meant, read)

    def test_a_code_that_is_misread_in_some_rows(self):
        table = settled(scanned([("", "Never", "Rarely", "Often", "Always"), ("I plan my day", "1", "2", "3", "4"),
                                 ("I walk to work", "1", "ai", "3", "4"), ("I drink tea", "|1", "2", "3", "a"),
                                 ("I read at home", "1", "2", "[3", "4")]))
        self.assertEqual([row[1:] for row in table.texts[1:]], [("1", "2", "3", "4")] * 4)
        self.assertEqual(table.texts[0], ("", "Never", "Rarely", "Often", "Always"))

    def test_no_code_is_made_of_a_box(self):
        """A circle that is read as "5" now and then is no printed code."""
        table = settled(scanned([("", "Never", "Rarely", "Often", "Always"), ("I plan my day", "5", "°", "o", "0"),
                                 ("I walk to work", "°", "5", "°", "°"), ("I drink tea", "o", "°", "3", "°"),
                                 ("I read at home", "°", "°", "°", "S")]))
        self.assertEqual([row[1:] for row in table.texts[1:]], [("☐",) * 4] * 4)

    def test_a_bar_is_the_word_i_before_small_letters_only(self):
        table = settled(scanned([("| walk to work", "o", "o", "o", "o"), ("Mans | darbs", "o", "o", "o", "o"),
                                 ("_ My friends call me", "o", "o", "o", "o")]))
        self.assertEqual([row[0] for row in table.texts], ["I walk to work", "Mans I darbs", "My friends call me"])


@unittest.skipUnless(tesseract_available(), "No local Tesseract engine installed")
class ScanTests(unittest.TestCase):
    def read(self, blocks, language="eng", **options):
        if language not in ocr_readiness().languages:
            self.skipTest(f"Tesseract has no data for {language}")
        return opened(tq.as_scan(tq.as_pdf(blocks, size=11, **options)), "scan.pdf", language=language)

    def test_a_scanned_table_without_numbers(self):
        for rules, cells in (("grid", tuple("1234")), ("level", EMPTY)):
            with self.subTest(rules):
                session = self.read(tq.form("en", cells=cells, rows=tq.STATEMENTS["en"][:8]), rules=rules)
                (form,) = session.instruments
                self.assertEqual(prompts(form), tq.STATEMENTS["en"][:8])
                self.assertEqual([s.labels for s in form.schemes], [tq.LABELS["en"]])
                self.assertTrue(form.evidence.by_order)
                self.assertTrue(said_at(session, 1).startswith("My neighbours"))

    def test_a_scan_with_numbers_keeps_them(self):
        session = self.read(tq.form("en", numbers=True, rows=tq.STATEMENTS["en"][:8]))
        (form,) = session.instruments
        self.assertEqual([row.number for row in form.questions], list(range(1, 9)))
        self.assertFalse(form.evidence.by_order)


class GeometryTests(unittest.TestCase):
    def test_a_page_whose_box_does_not_begin_at_zero(self):
        """The place of an item is counted from the corner that is shown."""
        from io import BytesIO

        from pypdf import PdfWriter, Transformation
        from pypdf.generic import RectangleObject

        writer = PdfWriter(clone_from=BytesIO(tq.as_pdf(tq.form("en"))))
        for page in writer.pages:
            wide, high = float(page.mediabox.width), float(page.mediabox.height)
            page.add_transformation(Transformation().translate(90, 50))
            page.mediabox = RectangleObject((0, 0, wide + 180, high + 100))
            page.cropbox = RectangleObject((90, 50, 90 + wide, 50 + high))
        stream = BytesIO()
        writer.write(stream)
        session = opened(stream.getvalue())
        for index in (0, 6, 11):
            self.assertEqual(said_at(session, index), tq.STATEMENTS["en"][index])

    def test_pages_that_are_turned(self):
        from io import BytesIO

        from pypdf import PdfWriter

        for angle in (90, 180):
            with self.subTest(angle):
                writer = PdfWriter(clone_from=BytesIO(tq.as_pdf(tq.form("en", cells=BOXES))))
                for page in writer.pages:
                    page.rotate(angle)
                stream = BytesIO()
                writer.write(stream)
                (form,) = opened(stream.getvalue()).instruments
                self.assertEqual(prompts(form), tq.STATEMENTS["en"])


if __name__ == "__main__":
    unittest.main()
