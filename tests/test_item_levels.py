"""Item numbers of two levels, 1.1, 1.2, 2.1 (docs D53).

They were no numbers to the importer: "1.1. Your age" became item 1 with the
wording "1. Your age", a heading became an item, and all others were lost. A
list that counts like one is read in its order now, and every item keeps the
number that the source prints. What only looks like it stays as it was.
"""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import table_questionnaires as tq  # noqa: E402
from added_items import add_item, remove_item  # noqa: E402
from import_review import FormReview, form_fingerprint, read_the_same  # noqa: E402
from import_session import ImportSession  # noqa: E402
from item_levels import counts_up, in_order, missing_name, place_for, shown_number  # noqa: E402
from ocr_layout import question_ref  # noqa: E402
from scientific_survey_import import missing_items_banner, parse_scientific_lines  # noqa: E402
from workspace_harness import Workspace  # noqa: E402

ASKED = ("Your age in full years: ______", "The town that you live in: ______", "How many people live with you?")
SAID = ("I sleep well at night", "I walk to work", "I read before I go to sleep", "I drink tea in the morning")
CELLS = "   1   2   3   4"


def read(*lines: str):
    return parse_scientific_lines([(1, line) for line in lines], "form.pdf")


def shown(form) -> list[tuple[str, str, str]]:
    return [(shown_number(row), row.question["prompt"], row.question["section"]) for row in form.questions]


class TextTests(unittest.TestCase):
    def test_parts_with_items(self):
        for stop in ("", ".", ")"):
            with self.subTest(stop):
                (form,) = read("Survey of days", "1. About you", *(f"1.{k}{stop} {t}" for k, t in enumerate(ASKED, 1)),
                               "2. Your rest", *(f"2.{k}{stop} {t}{CELLS}" for k, t in enumerate(SAID, 1))).instruments
                self.assertEqual(shown(form), [
                    *((f"1.{k}", t, "1. About you") for k, t in enumerate(ASKED, 1)),
                    *((f"2.{k}", t, "2. Your rest") for k, t in enumerate(SAID, 1))])
                self.assertEqual([row.number for row in form.questions], list(range(1, 8)))
                self.assertEqual([row.question["key"] for row in form.questions][:2],
                                 ["import_q001", "import_q002"], "the name of the variable is the program's own")
                self.assertEqual(form.questions[3].excerpt, f"2.1{stop} {SAID[0]}{CELLS}".replace("   ", " "))
                self.assertEqual(form.evidence.missing_items, ())
                self.assertEqual(len([w for w in form.warnings if "in two levels (1.1 to 2.4)" in w]), 1)

    def test_a_short_question_at_the_beginning(self):
        for first in ("Jūsu dzimums:", "Vecums: ____"):
            form, = read("Anketa", "1. Par Jums", f"1.1. {first}", "□ sieviete", "□ vīrietis",
                         "1.2. Jūsu pilsēta: ____", "1.3. Kur Jūs strādājat?").instruments
            self.assertEqual([(number, text) for number, text, _ in shown(form)], [
                ("1.1", first), ("1.2", "Jūsu pilsēta: ____"), ("1.3", "Kur Jūs strādājat?")])

    def test_questions_of_the_first_level_between_them(self):
        (form,) = read("Survey of days", "1. How often do you do this?", *(
            f"1.{k}. {t}{CELLS}" for k, t in enumerate(SAID, 1)), "2. Do you work?", "3. About the evening",
            "3.1. What do you read?", "3.2. When do you go to sleep?", "4. Where do you live?").instruments
        self.assertEqual([(number, section) for number, _, section in shown(form)], [
            *((f"1.{k}", "1. How often do you do this?") for k in range(1, 5)), ("2", ""),
            ("3.1", "3. About the evening"), ("3.2", "3. About the evening"), ("4", "")])

    def test_steps_before_it_are_another_list(self):
        (form,) = read("1. Read every statement carefully", "2. Mark one answer in every row",
                       "3. The answers are anonymous", *(f"1.{k}. {t}" for k, t in enumerate(ASKED, 1)),
                       "1 = never   2 = rarely   3 = often   4 = always",
                       *(f"2.{k}. {t}{CELLS}" for k, t in enumerate(SAID, 1))).instruments
        self.assertEqual([number for number, *_ in shown(form)], ["1.1", "1.2", "1.3", "2.1", "2.2", "2.3", "2.4"])

    def test_a_number_that_is_left_out(self):
        """It is named as the source has it, and can be added at its place."""
        lines = [f"1.{k}. {t}{CELLS}" for k, t in enumerate((*SAID, "I look out of the window"), 1) if k != 3]
        review = read("Survey of days", *lines)
        (form,) = review.instruments
        self.assertEqual([(row.number, row.source_number) for row in form.questions],
                         [(1, "1.1"), (2, "1.2"), (4, "1.4"), (5, "1.5")])
        self.assertEqual((form.evidence.missing_items, missing_name(form.questions, 3)), ((3,), "1.3"))
        self.assertIn("Item 1.3 is missing from the numbers of the source.", missing_items_banner(form))
        added = add_item(review, 0, 3, SAID[2])[0].instruments[0]
        self.assertEqual([shown_number(row) for row in added.questions], ["1.1", "1.2", "1.3", "1.4", "1.5"])
        self.assertEqual(added.evidence.missing_items, ())

    def test_a_long_heading_is_not_cut_in_silence(self):
        heading = ("1. How often in the last two weeks did you notice each of the following things in the "
                   "evening, when you came home?")
        (form,) = read(heading, *(f"1.{k}. {t}{CELLS}" for k, t in enumerate(SAID, 1))).instruments
        self.assertEqual(form.title, heading[:75])
        self.assertIn(f"“{heading}”", form.questions[0].notes[0])

    def test_what_is_no_such_list(self):
        items = [f"{k}. {t}{CELLS}" for k, t in enumerate(SAID, 1)]
        for name, lines in {
            "sections of a text": ["1.1 Purpose of the study", "We ask how people spend their days.",
                                   "1.2 Who takes part", "Adults of the town.", "1.3 How the data are kept"],
            "decimals": ["1.1 hours of sleep are too few", "1.2 hours are a little more", "1.3 hours are enough"],
            "dates": ["12.01. the exam", "12.02. the report", "13.01. the results"],
            "a bibliography": ["1.1. Smith, J. (2010). Sleep. Journal of Rest, 12(3), 45–67.",
                               "1.2. Brown, A. (2012). Days. Journal of Rest, 14(1), 5–17.",
                               "1.3. Green, L. (2014). Tea. Journal of Rest, 15(2), 25–37."],
            "numbers in sentences": ["Version 2.1 of the form", "See 1.1 and 1.2 below"],
        }.items():
            with self.subTest(name):
                (form,) = read(*lines, "Survey of days", *items).instruments
                self.assertEqual([(row.number, row.source_number) for row in form.questions],
                                 [(1, ""), (2, ""), (3, ""), (4, "")])


class TableTests(unittest.TestCase):
    def rows(self, inline: bool):
        numbers = ("1.1", "1.2", "1.3", "2.1", "2.2", "2.3")
        return [(f"{n}. {t}",) if inline else (f"{n}.", t)
                for n, t in zip(numbers, tq.STATEMENTS["en"])], numbers

    def test_a_word_table(self):
        from io import BytesIO

        import docx

        for inline in (True, False):
            with self.subTest(inline=inline):
                rows, numbers = self.rows(inline)
                document = docx.Document()
                table = document.add_table(rows=0, cols=len(rows[0]) + 4)
                for texts in [(*([] if inline else ["No."]), "Statement", *tq.LABELS["en"]),
                              *((*row, *["□"] * 4) for row in rows)]:
                    for cell, text in zip(table.add_row().cells, texts):
                        cell.text = text
                stream = BytesIO()
                document.save(stream)
                session = ImportSession()
                session.open(stream.getvalue(), "form.docx")
                (form,) = session.instruments
                self.assertEqual([(shown_number(r), r.question["prompt"]) for r in form.questions],
                                 list(zip(numbers, tq.STATEMENTS["en"])))
                self.assertFalse([w for w in form.warnings if "prints no item numbers" in w])

    def test_a_pdf_table_keeps_the_place_of_its_items(self):
        rows, numbers = self.rows(True)
        session = ImportSession()
        session.open(tq.as_pdf(tq.form("en", rows=[text for text, in rows], cells=("□",) * 4)), "form.pdf")
        (form,) = session.instruments
        self.assertEqual([shown_number(row) for row in form.questions], list(numbers))
        region = session.review.spatial.regions(question_ref(0, 4))[0]
        said = " ".join(w.text for w in session.review.spatial.page(region.page).words_in(region.box))
        self.assertEqual(said, rows[4][0])


class RuleTests(unittest.TestCase):
    def test_what_counts_up(self):
        for numbers, does in ((("1.1", "1.2", "1.3"), True), (("1.1", "1.2", "2.1"), True),
                              (("2.1", "2.2", "3.1", "3.2"), True), (("1.1", "2.1", "3.1"), False),
                              (("1.5", "2.5", "3.5"), False), (("1.1", "1.2"), False),
                              (("1.1", "1.2", "1.9", "2.1"), False), (("1.2", "1.3", "1.4"), False)):
            self.assertEqual(counts_up(numbers), does, numbers)

    def test_the_order(self):
        self.assertEqual(in_order(("1.1", "1.2", "1.4", "2.1")), [1, 2, 4, 5])


class PlaceTests(unittest.TestCase):
    """An item is put in between two others where the program counts them."""

    def form(self):
        review = read("Survey", *(f"1.{k}. {t}" for k, t in enumerate(ASKED, 1)),
                      *(f"2.{k}. {t}{CELLS}" for k, t in enumerate(SAID, 1)))
        return review, review.instruments[0].questions

    def test_the_number_that_the_researcher_types(self):
        _, rows = self.form()
        for typed, number in (("1.4", 4), ("2.5", 8), ("2.1", 4), ("1.4.", 4), ("3.1", 8), ("3", 8)):
            self.assertEqual(place_for(rows, typed), (number, typed.rstrip(".")))
        for typed in ("", "a", "1.2.3", "1,4"):
            self.assertIsNone(place_for(rows, typed), typed)

    def test_the_last_item_of_a_part(self):
        """Nothing shows that it is missing; the items after it move down,
        with the scale that they are on."""
        review, rows = self.form()
        scale = review.instruments[0].schemes[0]
        self.assertEqual(scale.items, (4, 5, 6, 7))
        added, at = add_item(review, 0, place_for(rows, "1.4")[0], "Do you work?", "1.4")
        form = added.instruments[0]
        self.assertEqual((at, [shown_number(row) for row in form.questions]),
                         (3, ["1.1", "1.2", "1.3", "1.4", "2.1", "2.2", "2.3", "2.4"]))
        self.assertEqual([row.number for row in form.questions], list(range(1, 9)))
        self.assertEqual(form.schemes[0].items, (5, 6, 7, 8))
        self.assertEqual(remove_item(added, 0, at).instruments[0].questions, tuple(rows))
        with self.assertRaisesRegex(ValueError, "Item 2.1 is there already"):
            add_item(review, 0, 4, "Again", "2.1")

    def test_a_table_without_numbers(self):
        session = ImportSession()
        session.open(tq.as_docx(tq.form("en", rows=tq.STATEMENTS["en"][:5])), "form.docx")
        before = session.instrument
        for place, at in ((1, 0), (4, 3), (6, 5), (40, 5)):
            with self.subTest(place):
                review, found = add_item(session.review, 0, place, "What the reader has missed")
                form = review.instruments[0]
                self.assertEqual(found, at)
                self.assertEqual([row.number for row in form.questions], list(range(1, 7)))
                self.assertEqual(form.questions[at].question["prompt"], "What the reader has missed")
                self.assertEqual(form.schemes[0].items, tuple(range(1, 7)))
                back = remove_item(review, 0, at).instruments[0]
                self.assertEqual((back.questions, back.schemes, back.evidence.missing_items),
                                 (before.questions, before.schemes, ()))

    def test_a_review_that_an_earlier_version_saved(self):
        """The scale of the form is found over the columns of its table now,
        and was found in its rows; its items and answers are the same."""
        from dataclasses import replace

        form = self.form()[0].instruments[0]
        former = replace(form, schemes=tuple(replace(x, evidence="row+matrix") for x in form.schemes))
        saved = FormReview(form_fingerprint(former), former.title, len(form.questions))
        self.assertTrue(read_the_same(form, saved))
        other = replace(former, schemes=tuple(replace(x, labels=("a", "b", "c", "d")) for x in form.schemes))
        self.assertFalse(read_the_same(form, FormReview(form_fingerprint(other), "", 7)))


class PageTests(unittest.TestCase):
    """The import page has the numbers of the source."""

    def setUp(self):
        self.ws = Workspace(language="en")
        self.addCleanup(self.ws.close)
        self.page = self.ws.app.pages["import"]
        self.ws.app.navigate("import")

    def open(self, binary: bytes, name: str):
        self.ws.run(self.page.open_bytes(binary, name))
        self.page._use_form(0)

    def test_the_numbers_on_the_page(self):
        self.open(tq.as_docx([tq.Block("text", line) for line in (
            "Survey of days", "1. About you", *(f"1.{k}. {t}" for k, t in enumerate(ASKED, 1)), "2. Your rest",
            *(f"2.{k}. {t}{CELLS}" for k, t in enumerate(SAID, 1) if k != 2))]), "levels.docx")
        ws = self.ws
        ws.click("imp-step-items")
        shown_on_page = " ".join(ws.texts())
        for number in ("1.1. Your age", "2.1. I sleep well", "2.3. I read before", "Item 2.2 is missing"):
            self.assertIn(number, shown_on_page)
        ws.click("imp-gap-add-5")
        ws.type("imp-add-wording", "I walk to work")
        ws.click("imp-add-do")
        rows = self.page.session.instrument.questions
        self.assertEqual([shown_number(row) for row in rows], ["1.1", "1.2", "1.3", "2.1", "2.2", "2.3", "2.4"])
        ws.click("imp-add")
        self.assertEqual(ws.find("imp-add-number").value, "2.5")
        ws.type("imp-add-number", "1.4")
        ws.type("imp-add-wording", "Do you work beside your studies?")
        ws.click("imp-add-do")
        self.assertEqual([shown_number(row) for row in self.page.session.instrument.questions][2:5],
                         ["1.3", "1.4", "2.1"])

    def test_it_is_there_after_a_restart(self):
        binary = tq.as_docx(tq.form("en", rows=tq.STATEMENTS["en"][:5]))
        self.open(binary, "places.docx")
        ws = self.ws
        ws.click("imp-step-items")
        ws.click("imp-add")
        self.assertIn("imp-add-place-hint", [c.data for c in ws.controls() if c.data])
        ws.type("imp-add-number", "1")
        ws.type("imp-add-wording", "The first line of the table")
        ws.click("imp-add-do")
        before = self.page.session.instrument.questions
        self.assertEqual(before[0].question["prompt"], "The first line of the table")
        self.open(binary, "places.docx")
        self.assertEqual(self.page.session.instrument.questions, before)


if __name__ == "__main__":
    unittest.main()
