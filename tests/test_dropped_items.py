"""A line that was read as an item and is none is taken out (docs D51).

It stays in the list, marked, and comes back as it was: its wording, its
scale, its place in the source. Synthetic, invented documents only.
"""

from __future__ import annotations

from dataclasses import replace
import io
from pathlib import Path
import random
import re
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import flet as ft  # noqa: E402

import synthetic_documents as sd  # noqa: E402
from added_items import is_added, missing_numbers  # noqa: E402
from dropped_items import drop_item, put_back, said_now  # noqa: E402
from import_session import ImportSession  # noqa: E402
from ocr_layout import question_ref  # noqa: E402
from scientific_survey_import import draft_questions, parse_scientific_lines  # noqa: E402
from workspace_harness import Workspace  # noqa: E402

NOTE = sd.THANKS.removeprefix("21. ")


def form_pdf(count: int = 20, note: str = sd.THANKS, **options) -> bytes:
    """A form that says how many items it has, and a numbered note under it."""
    return sd.numbered_items_pdf(count, note=note, **options)


def word_table(rows: int = 10, *extra) -> bytes:
    """A Word table without numbers; ``extra``: (place, statement) of rows
    that look like items and are none."""
    import docx

    document = docx.Document()
    document.add_paragraph("Fictional rest form")
    head = ("Statement", "Never", "Rarely", "Often", "Always")
    texts = sd.strain_statements(rows)
    for place, text in extra:
        texts.insert(place, text)
    table = document.add_table(rows=1, cols=5)
    for row in [head, *((text, "1", "2", "3", "4") for text in texts)]:
        cells = table.rows[0].cells if row is head else table.add_row().cells
        for cell, text in zip(cells, row):
            cell.text = text
    out = io.BytesIO()
    document.save(out)
    return out.getvalue()


def opened(binary: bytes, name: str = "form.pdf") -> ImportSession:
    session = ImportSession()
    session.open(binary, name)
    return session


def places(session: ImportSession) -> list[str]:
    """The line of the source that each item is tied to."""
    spatial = session.review.spatial
    return [spatial.page(region.page).line(region.line_ids[0]).text
            for index in range(len(session.instrument.questions))
            for region in spatial.regions(question_ref(session.instrument_index, index))[:1]]


class NumberedFormTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.read = opened(form_pdf())

    def setUp(self):
        self.s = ImportSession()
        for name in ("filename", "source", "page_count", "review", "expected_count"):
            setattr(self.s, name, getattr(self.read, name))
        self.s.facts = list(self.read.facts)

    def test_a_note_under_the_form(self):
        s, statements = self.s, sd.strain_statements(20)
        self.assertEqual(s.facts, [("count_mismatch", {"found": 21, "expected": 20})])
        s.drop_item(20)
        form = s.instrument
        self.assertEqual([row.question["prompt"] for row in form.questions], statements)
        self.assertEqual(form.schemes[0].items, tuple(range(1, 21)))
        self.assertEqual((missing_numbers(form), s.facts),
                         ((), [("count_match", {"found": 20, "expected": 20})]))
        dropped, = form.evidence.dropped
        self.assertEqual((dropped.row.question["prompt"], dropped.before), (NOTE, 20))

    def test_put_back_everything_is_as_it_was(self):
        s, before = self.s, self.s.review
        s.reviewed = {0, 7, 8, 16}
        for index in (8, 0, 12, 17):
            s.drop_item(index)
        self.assertEqual(s.reviewed, {6, 13}, "what was compared stays compared")
        self.assertEqual([x.row.number for x in s.instrument.evidence.dropped], [1, 9, 15, 21])
        for place in (1, 2, 0, 0):
            s.put_back(place)
        self.assertEqual(s.instrument, before.instruments[0])
        self.assertEqual(s.review.spatial.links, before.spatial.links)
        self.assertEqual(s.review.spatial.original_links, before.spatial.original_links)

    def test_the_others_keep_their_numbers_and_their_lines(self):
        s, lines = self.s, places(self.s)
        s.drop_item(6)
        self.assertEqual([row.number for row in s.instrument.questions],
                         [*range(1, 7), *range(8, 22)])
        self.assertEqual([row.question["key"] for row in s.instrument.questions][5:8],
                         ["import_q006", "import_q007", "import_q008"])
        self.assertEqual(places(s), lines[:6] + lines[7:])
        self.assertEqual(missing_numbers(s.instrument), (), "the researcher has looked at 7")
        self.assertFalse(any("missing" in w or "begin at item 1" in w
                             for w in s.instrument.warnings))
        s.drop_item(0)
        self.assertFalse(any("begin at item 1" in w for w in s.instrument.warnings))

    def test_the_right_item_can_take_the_number(self):
        s = self.s
        s.drop_item(6)
        s.add_item(7, "The item that the source really has.")
        self.assertEqual([row.number for row in s.instrument.questions], list(range(1, 22)))
        with self.assertRaisesRegex(ValueError, "Item 7 is there already"):
            s.put_back(0)
        s.remove_item(6)
        s.put_back(0)
        self.assertEqual(s.instrument.questions, self.read.instrument.questions)

    def test_on_a_confirmed_scale(self):
        s = self.s
        s.review_scale("s1", labels=["Almost never", "Sometimes", "Often", "Usually"],
                       codes=["1", "2", "3", "4"], reverse_items=[3, 9], structure=True,
                       numeric=True, reverse=True)
        whole = draft_questions(s.instrument)
        s.drop_item(8)
        self.assertEqual((s.instrument.schemes[0].reverse_items,
                          s.instrument.schemes[0].reverse_confirmed), ((3,), True))
        draft = draft_questions(s.instrument)
        self.assertEqual([q["prompt"] for q in draft],
                         [q["prompt"] for q in whole[:8] + whole[9:]])
        self.assertEqual([q["reverse_scored"] for q in draft].count(True), 1)
        s.put_back(0)
        self.assertEqual(draft_questions(s.instrument), whole)

    def test_a_scale_that_was_changed_meanwhile(self):
        s = self.s
        s.drop_item(20)
        s.review_scale("s1", labels=["Never", "Rarely", "Often", "Always"],
                       codes=["1", "2", "3", "4"], reverse_items=[], structure=True,
                       numeric=True)
        s.put_back(0)
        self.assertEqual(s.instrument.questions[20].question["options"],
                         ["Never", "Rarely", "Often", "Always"])
        s.drop_item(20)
        s.not_shared("s1")
        s.put_back(0)
        row = s.instrument.questions[20]
        self.assertEqual((row.scheme_id, row.question["kind"]), (None, "short_text"))
        self.assertNotIn("options", row.question)

    def test_what_is_refused(self):
        s, before = self.s, self.s.review
        with self.assertRaisesRegex(ValueError, "Only an item that was read"):
            s.drop_item(99)
        with self.assertRaisesRegex(ValueError, "Only an item that was taken out"):
            s.put_back(0)
        s.add_item(30, "An item of the researcher.")
        with self.assertRaisesRegex(ValueError, "Only an item that was read"):
            s.drop_item(21)
        s.review = before
        for _ in range(20):
            s.drop_item(0)
        with self.assertRaisesRegex(ValueError, "keeps at least one item"):
            s.drop_item(0)

    def test_the_only_item_of_a_scale(self):
        lines = ["1. How are you today?", "☐ Well", "☐ Badly",
                 *[f"{n}. {text}" for n, text in enumerate(sd.strain_statements(6), 2)]]
        review = parse_scientific_lines([(1, line) for line in lines], "form.pdf")
        without, _ = drop_item(review, 0, 0)
        self.assertEqual(len(without.instruments[0].questions), 6)
        self.assertEqual(put_back(without, 0, 0)[0].instruments, review.instruments)


class NumbersOfTheirPlacesTests(unittest.TestCase):
    """A Word table without numbers: the program counts its rows."""

    def test_the_numbers_after_it_move_up(self):
        s = opened(word_table(10, (4, "The next statements are about your work")), "form.docx")
        self.assertTrue(s.instrument.evidence.by_order)
        before = s.instrument
        s.drop_item(4)
        form = s.instrument
        self.assertEqual([(row.number, row.question["prompt"]) for row in form.questions],
                         list(enumerate(sd.strain_statements(10), 1)))
        self.assertEqual(form.schemes[0].items, tuple(range(1, 11)))
        self.assertEqual(form.warnings[0].split(". ")[0],
                         "Word table 1 prints no item numbers: its 10 statement rows were numbered "
                         "1–10 in table order (the header row is not an item)")
        self.assertEqual(s.put_back(0), 4)
        self.assertEqual(s.instrument, before)

    def test_the_source_counts_its_items_without_that_row(self):
        """"Items 3 and 6 are reversed" is about the statements."""
        s = opened(word_table(10, (4, "The next statements are about your work")), "form.docx")
        s.store(replace(
            s.instrument, scoring=replace(s.instrument.scoring, reverse_numbers=(3, 6)),
            schemes=(replace(s.instrument.schemes[0], reverse_items=(3, 6)),)))
        s.drop_item(4)
        self.assertEqual(s.instrument.schemes[0].reverse_items, (3, 6))
        s.review_scale("s1", labels=["Never", "Rarely", "Often", "Always"],
                       codes=["1", "2", "3", "4"], reverse_items=[3, 6], structure=True,
                       numeric=True, reverse=True)
        s.drop_item(0)
        self.assertEqual(s.instrument.schemes[0].reverse_items, (2, 5),
                         "what was confirmed goes with its items")
        s.put_back(0)
        self.assertEqual(s.instrument.schemes[0].reverse_items, (3, 6))

    def test_a_note_says_the_numbers_of_now(self):
        s = opened(word_table(10), "form.docx")
        note = "Printed answer cells differ on item(s) 2, 5, 9; check them on the source page."
        self.assertEqual(said_now(s.instrument, note), note)
        s.drop_item(4)
        self.assertEqual(said_now(s.instrument, note), note.replace("2, 5, 9", "2, 8"))
        s.drop_item(0)
        self.assertEqual(said_now(s.instrument, note), note.replace("2, 5, 9", "1, 7"))
        self.assertIsNone(said_now(s.instrument, "Item 5, Often: shows “x”"))
        self.assertEqual(said_now(s.instrument, "Item 6, Often: shows “x”"),
                         "Item 4, Often: shows “x”")
        self.assertEqual(said_now(s.instrument, "Check the order."), "Check the order.")


class AnyOrderTests(unittest.TestCase):
    def test_changes_at_random_and_all_of_them_undone(self):
        chance = random.Random(51)
        numbered = opened(form_pdf())
        by_order = opened(word_table(12), "form.docx")
        for turn in range(40):
            session = chance.choice((numbered, by_order))
            read = review = session.review
            texts = [row.question["prompt"] for row in read.instruments[0].questions]
            for _ in range(chance.randint(1, 15)):
                form = review.instruments[0]
                if form.evidence.dropped and chance.random() < 0.4:
                    review, _ = put_back(review, 0, chance.randrange(len(form.evidence.dropped)))
                elif len(form.questions) > 1:
                    gone = chance.randrange(len(form.questions))
                    review, place = drop_item(review, 0, gone)
                    self.assertEqual(review.instruments[0].evidence.dropped[place].row.question[
                        "prompt"], form.questions[gone].question["prompt"])
                form = review.instruments[0]
                with self.subTest(turn=turn):
                    self.assertEqual([row.question["key"] for row in form.questions],
                                     [f"import_q{k:03d}" for k in range(1, len(form.questions) + 1)])
                    numbers = [row.number for row in form.questions]
                    self.assertEqual(numbers, sorted(set(numbers)))
                    self.assertEqual(form.schemes[0].items, tuple(numbers))
                    # In their places the lines are the document again.
                    whole = [row.question["prompt"] for row in form.questions]
                    for k, x in enumerate(form.evidence.dropped):
                        whole.insert(x.before + k, x.row.question["prompt"])
                    self.assertEqual(whole, texts)
            while review.instruments[0].evidence.dropped:
                left = len(review.instruments[0].evidence.dropped)
                review, _ = put_back(review, 0, chance.randrange(left))
            self.assertEqual(review.instruments, read.instruments)
            self.assertEqual(getattr(review.spatial, "links", None),
                             getattr(read.spatial, "links", None))


class Page(unittest.TestCase):
    language = "ru"

    def setUp(self):
        self.ws = Workspace(language=self.language)
        self.addCleanup(self.ws.close)
        self.page = self.ws.app.pages["import"]
        self.ws.app.navigate("import")

    def open(self, binary: bytes, name: str = "form.pdf", form: int = 0):
        self.ws.run(self.page.open_bytes(binary, name))
        self.page._use_form(form)
        self.ws.click("imp-step-items")

    def has(self, data: str) -> bool:
        return any(getattr(control, "data", None) == data for control in self.ws.controls())

    def said(self, data: str) -> str:
        return " ".join(c.value for c in self.ws.controls(self.ws.find(data))
                        if isinstance(c, ft.Text) and isinstance(c.value, str))

    def order(self) -> list[str]:
        """The items and the lines that were left out, as they stand."""
        return [c.data for c in self.ws.controls() if re.fullmatch(
            r"imp-(?:item|dropped)-\d+", str(getattr(c, "data", "")))]


class LeftOutOnThePageTests(Page):
    def test_a_line_that_is_no_item(self):
        ws, page = self.ws, self.page
        self.open(form_pdf())
        ws.click("imp-item-20")
        ws.click("imp-drop")
        self.assertEqual(ws.app.status_text.value,
                         "Строка 21 не войдёт в анкету. Её можно вернуть в списке.")
        self.assertEqual(self.order()[-2:], ["imp-item-19", "imp-dropped-0"])
        self.assertEqual(self.said("imp-dropped-0"), f"Не пункт: 21. {NOTE}")
        self.assertEqual(page.selected, 19, "the item beside it is open")
        self.assertEqual(len(page.session.instrument.questions), 20)
        self.assertFalse(any(name.startswith("imp-gap") for name in self.order()))
        ws.click("imp-step-source")
        self.assertIn("Найдено 20 из 20", self.said("imp-fact-count_match"))
        ws.click("imp-step-items")
        ws.click("imp-put-back-0")
        self.assertEqual(ws.app.status_text.value, "Пункт 21 снова в анкете.")
        self.assertEqual((page.selected, self.order()[-1]), (20, "imp-item-20"))

    def test_several_one_after_another(self):
        """The next item opens, with the same button at the same place."""
        self.open(form_pdf())
        self.ws.click("imp-item-3")
        for _ in range(3):
            self.ws.click("imp-drop")
        self.assertEqual(self.order()[:7], ["imp-item-0", "imp-item-1", "imp-item-2",
                                            "imp-dropped-0", "imp-dropped-1", "imp-dropped-2",
                                            "imp-item-3"])
        self.assertEqual(self.page.session.instrument.questions[self.page.selected].number, 7)
        self.assertNotIn("не хватает", self.ws.find("imp-step-items").content)

    def test_it_is_so_after_a_restart(self):
        ws, page, binary = self.ws, self.page, form_pdf()
        self.open(binary)
        for index in (20, 4):
            ws.click(f"imp-item-{index}")
            ws.click("imp-drop")
        ws.click("imp-put-back-0")
        ws.click("imp-item-10")
        ws.check("imp-item-reviewed")
        ws.client_sets(ws.find("imp-wording", ft.TextField), value="Новая формулировка")
        ws.click("imp-wording-apply")
        ws.click("imp-item-0")
        ws.click("imp-drop")
        form = page.session.instrument
        ws.run(page.open_bytes(binary, "form.pdf"))
        self.assertFalse(page.restore_partial)
        self.assertEqual(page.session.instrument, form)
        self.assertEqual(page.session.reviewed, {9})
        self.assertEqual(page.session.instrument.questions[9].question["prompt"],
                         "Новая формулировка")

    def test_a_program_that_does_not_know_it_says_so(self):
        """It reads the document anew instead of a review that is not whole."""
        import import_review

        ws, page, binary = self.ws, self.page, form_pdf()
        self.open(binary)
        ws.click("imp-item-20")
        ws.click("imp-drop")
        with mock.patch.object(import_review, "ACTIONS",
                               ("wording", "scale", "not_shared", "add", "remove")):
            ws.run(page.open_bytes(binary, "form.pdf"))
        self.assertTrue(page.restore_partial)
        self.assertEqual(len(page.session.instrument.questions), 21)

    def test_the_draft_is_without_it(self):
        ws, page = self.ws, self.page
        self.open(form_pdf())
        page.apply_scale("s1")
        ws.click("imp-item-20")
        ws.click("imp-drop")
        ws.click("imp-step-confirm")
        self.assertEqual(self.said("imp-sum-left_out"), "− 1 Вы убрали, потому что это не пункты")
        self.assertEqual(self.said("imp-sum-taken"), "= 20 войдёт в анкету")
        for key in ("version", "rights", "items"):
            ws.check(f"imp-check-{key}")
        self.assertEqual([q["prompt"] for q in page.create_draft()], sd.strain_statements(20))

    def test_what_was_typed_goes_with_its_item(self):
        ws, page = self.ws, self.page
        self.open(form_pdf())
        ws.click("imp-step-scale")
        page.scale_edits["s1"]["reverse"] = "5, 9"
        ws.click("imp-step-items")
        ws.click("imp-item-10")
        ws.type("imp-wording", "Ещё не применено")
        ws.click("imp-item-4")
        ws.click("imp-drop")
        ws.click("imp-item-9")
        self.assertEqual(ws.find("imp-wording", ft.TextField).value, "Ещё не применено")
        self.assertEqual(page.scale_edits["s1"]["reverse"], "9", "5 is no item any more")
        page.apply_scale("s1", numeric=True, reverse=True)
        ws.click("imp-put-back-0")
        self.assertEqual(page.session.instrument.schemes[0].reverse_items, (9,))

    def test_only_what_needs_attention(self):
        self.open(form_pdf())
        self.ws.click("imp-item-4")
        self.ws.click("imp-drop")
        self.page.selected = None
        self.ws.segment("imp-filter", "attention")
        self.assertEqual([x for x in self.order() if "dropped" in x], [])

    def test_the_numbers_of_a_table_without_numbers(self):
        self.open(word_table(10, (4, "The next statements are about your work")), "form.docx")
        self.ws.click("imp-item-4")
        self.ws.click("imp-drop")
        self.assertEqual(self.said("imp-dropped-0"),
                         "Не пункт: The next statements are about your work")
        self.assertIn(f"5. {sd.strain_statements(5)[4]}", self.said("imp-item-4"))

    def test_a_long_form(self):
        """It stands on the page of the list where it stood."""
        self.open(sd.numbered_items_pdf(160), "long.pdf")
        self.page._select(130)
        self.ws.click("imp-drop")
        self.assertEqual(self.page.list_page, 1)
        self.assertIn("imp-dropped-0", self.order())
        self.ws.click("imp-list-prev")
        self.assertNotIn("imp-dropped-0", self.order())

    def test_the_last_item_stays(self):
        lines = "1. How do you rest after your work?"
        import docx

        document = docx.Document()
        for text in (lines, "☐ Well", "☐ Badly"):
            document.add_paragraph(text)
        out = io.BytesIO()
        document.save(out)
        self.open(out.getvalue(), "one.docx")
        self.ws.click("imp-item-0")
        self.ws.click("imp-drop")
        self.assertIn("Это последний пункт формы.", self.ws.app.status_text.value)
        self.assertEqual(len(self.page.session.instrument.questions), 1)


class LineInNoFormTests(Page):
    language = "lv"

    def test_a_line_that_is_an_item_after_all(self):
        ws, page = self.ws, self.page
        self.open(form_pdf(20, "", above=("1. Read every statement carefully.",
                                          "2. Circle one number in every row.")))
        self.assertEqual(len(page.session.instrument.questions), 20)
        ws.click("imp-step-source")
        self.assertIn("nav nevienā formā (1. lappuse): 2.", self.said("imp-fact-asides"))
        page.opened.add("imp-asides")
        ws.app.render()
        self.assertIn("1. lpp.: 2. Circle one number in every row.", self.said("imp-asides"))
        ws.click("imp-aside-add-1")
        self.assertEqual((ws.find("imp-add-number", ft.TextField).value,
                          ws.find("imp-add-wording", ft.TextField).value),
                         ("2", "Circle one number in every row."))
        ws.type("imp-add-number", "21")
        ws.click("imp-add-do")
        self.assertEqual(page.session.instrument.questions[20].question["prompt"],
                         "Circle one number in every row.")

    def test_a_questionnaire_in_parts(self):
        self.open(form_pdf(above=sd.ABOUT_THE_RESPONDENT), form=1)
        self.assertEqual([len(form.questions) for form in self.page.session.instruments], [3, 21])
        self.ws.click("imp-item-20")
        self.ws.click("imp-drop")
        self.assertEqual(self.said("imp-dropped-0"), f"Nav jautājums: 21. {NOTE}")
        self.assertEqual(self.ws.app.status_text.value,
                         "Rinda 21 nav iekļauta anketā. Sarakstā to var atjaunot.")


if __name__ == "__main__":
    unittest.main()
