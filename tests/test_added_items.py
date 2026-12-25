"""An item that the source has and the import missed is added (docs D50).

The page shows a missing number where it is missing, with what the source has
there; the researcher compares it and puts it in. It is answered like the
items beside it, stays a proposal, survives a restart and can be taken out.

Synthetic, invented documents only.
"""

from __future__ import annotations

from dataclasses import replace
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
from added_items import (  # noqa: E402
    add_item, answers_like, is_added, missing_numbers, next_number, remove_item, source_place,
)
from import_session import ImportSession  # noqa: E402
from ocr_layout import question_ref  # noqa: E402
from scientific_survey_import import draft_questions, parse_scientific_lines  # noqa: E402
from workspace_harness import Workspace  # noqa: E402


def strain_pdf(unread=(14,), count: int = 28) -> bytes:
    """A form in which the numbers of some items are not printed."""
    return sd.numbered_items_pdf(count, unprinted=unread)


def opened(binary: bytes, name: str = "strain.pdf") -> ImportSession:
    session = ImportSession()
    session.open(binary, name)
    return session


def lines_of(session: ImportSession) -> dict[int, str]:
    """The line of the source that each item is tied to, by its number."""
    spatial, found = session.review.spatial, {}
    for index, row in enumerate(session.instrument.questions):
        for region in spatial.regions(question_ref(session.instrument_index, index))[:1]:
            found[row.number] = spatial.page(region.page).line(region.line_ids[0]).text
    return found


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.statements = sd.strain_statements(28)
        cls.session = opened(strain_pdf())

    def setUp(self):
        self.s = ImportSession()
        for name in ("filename", "source", "page_count", "review", "expected_count"):
            setattr(self.s, name, getattr(self.session, name))
        self.s.facts = list(self.session.facts)

    def test_an_item_is_put_in_where_its_number_is_missing(self):
        s = self.s
        self.assertEqual((missing_numbers(s.instrument), next_number(s.instrument)), ((14,), 14))
        self.assertEqual(s.facts, [("count_mismatch", {"found": 27, "expected": 28})])
        self.assertEqual(s.add_item(14, "  Pretend classmates leave   me feeling hurried. "), 13)
        rows = s.instrument.questions
        self.assertEqual([row.number for row in rows], list(range(1, 29)))
        self.assertEqual([row.question["prompt"] for row in rows], self.statements)
        self.assertEqual([row.question["key"] for row in rows],
                         [f"import_q{n:03d}" for n in range(1, 29)])
        added = rows[13]
        self.assertTrue(is_added(added))
        self.assertEqual((added.page, added.excerpt),
                         (1, "Pretend classmates leave me feeling hurried. 1 2 3 4"))
        self.assertEqual((added.question["kind"], added.question["options"], added.scheme_id),
                         (rows[12].question["kind"], rows[12].question["options"], "s1"))
        self.assertEqual(missing_numbers(s.instrument), ())
        self.assertEqual(s.facts, [("count_match", {"found": 28, "expected": 28})])
        self.assertFalse(any("14" in warning for warning in s.instrument.warnings))
        self.assertIn(13, {index for index, _ in s.flags()}, "it waits for a look at the source")

    def test_every_item_keeps_its_line_and_the_new_one_gets_its_own(self):
        before = lines_of(self.s)
        self.s.add_item(14, "Pretend classmates leave me feeling hurried.")
        after = lines_of(self.s)
        self.assertEqual(after.pop(14), "Pretend classmates leave me feeling hurried. 1 2 3 4")
        self.assertEqual(after, before)

    def test_a_wording_that_was_typed_finds_its_line(self):
        evidence = replace(self.s.instrument.evidence, unread=())
        self.s.store(replace(self.s.instrument, evidence=evidence))
        self.s.add_item(14, "Pretend classmates leave me feeling hurried")
        self.assertEqual(self.s.instrument.questions[13].excerpt,
                         "Pretend classmates leave me feeling hurried. 1 2 3 4")

    def test_taken_out_again_the_review_is_as_it_was(self):
        s, before = self.s, self.s.instrument
        links = s.review.spatial.links
        s.reviewed = {0, 12, 13, 26}
        at = s.add_item(14, "Pretend classmates leave me feeling hurried.")
        self.assertEqual(s.reviewed, {0, 12, 14, 27}, "what was compared stays compared")
        s.mark_reviewed(at)
        s.remove_item(at)
        self.assertEqual(s.reviewed, {0, 12, 13, 26})
        self.assertEqual(s.instrument.questions, before.questions)
        self.assertEqual(s.instrument.schemes, before.schemes)
        self.assertEqual(missing_numbers(s.instrument), (14,))
        self.assertEqual(s.review.spatial.links, links)
        self.assertEqual(s.facts, [("count_mismatch", {"found": 27, "expected": 28})])
        self.assertIn("Item number(s) 14 missing from the numbered sequence 1–28; check the "
                      "source page.", s.instrument.warnings)

    def test_an_item_that_was_read_cannot_be_taken_out(self):
        with self.assertRaisesRegex(ValueError, "Only an item that you added"):
            self.s.remove_item(3)
        self.assertEqual(len(self.s.instrument.questions), 27)

    def test_what_is_refused_changes_nothing(self):
        before = self.s.review
        for number, prompt, reason in (
                (13, "A fictional statement.", "Item 13 is there already"),
                (0, "A fictional statement.", "1 to 999"), (1000, "A statement.", "1 to 999"),
                (True, "A fictional statement.", "1 to 999"),
                (14, "", "2–300 characters"), (14, "x", "2–300 characters"),
                (14, "long " * 61, "2–300 characters")):
            with self.subTest(number=number, prompt=prompt[:12]):
                with self.assertRaisesRegex(ValueError, reason):
                    self.s.add_item(number, prompt)
                self.assertIs(self.s.review, before)

    def test_on_a_confirmed_scale_it_is_scored_like_the_others(self):
        s = self.s
        s.review_scale("s1", labels=["Almost never", "Sometimes", "Often", "Usually"],
                       codes=["1", "2", "3", "4"], reverse_items=[2], structure=True,
                       numeric=True, reverse=True)
        s.add_item(14, "Pretend classmates leave me feeling hurried.")
        draft = draft_questions(s.instrument)
        self.assertEqual(draft[13]["value_labels"], draft[12]["value_labels"])
        self.assertEqual(draft[13]["scale_id"], draft[12]["scale_id"])
        self.assertEqual([q["reverse_scored"] for q in draft].count(True), 1)

    def test_the_last_item_and_one_after_a_new_gap(self):
        s = opened(strain_pdf((28,)))
        self.assertEqual((missing_numbers(s.instrument), next_number(s.instrument)), ((), 28))
        self.assertEqual(s.add_item(28, "Sample club members leave me feeling under pressure."), 27)
        self.assertEqual(s.facts, [("count_match", {"found": 28, "expected": 28})])
        s.add_item(31, "A fictional statement on another sheet.")
        self.assertEqual(s.instrument.questions[-1].number, 31)
        self.assertEqual(missing_numbers(s.instrument), (), "nobody said that 29 and 30 exist")

    def test_the_first_item(self):
        s = opened(strain_pdf((1,)))
        self.assertEqual(missing_numbers(s.instrument), (1,))
        self.assertEqual(s.instrument.evidence.unread[0].text, self.statements[0])
        self.assertEqual(s.add_item(1, self.statements[0]), 0)
        self.assertEqual([row.question["prompt"] for row in s.instrument.questions],
                         self.statements)
        self.assertFalse(any("does not begin at item 1" in w for w in s.instrument.warnings))

    def test_where_to_look_in_the_source(self):
        page, box = source_place(self.s.review, 0, 14)
        line = next(line for line in self.s.review.spatial.unlinked_lines(1)
                    if line.text.startswith("Pretend classmates"))
        self.assertEqual((page, box), (1, line.box))
        evidence = replace(self.s.instrument.evidence, unread=())
        self.s.store(replace(self.s.instrument, evidence=evidence))
        page, box = source_place(self.s.review, 0, 14)
        above, below = (self.s.review.spatial.regions(question_ref(0, i))[0].box for i in (12, 13))
        self.assertEqual(page, 1)
        self.assertLessEqual(above[1], box[1])
        self.assertLess(box[1], below[1])
        self.assertGreater(box[3], above[3])


class AnswersTests(unittest.TestCase):
    """An added item is answered like the items beside it."""

    STATEMENTS = ("I feel rested", "I sleep badly", "I rest well", "I laugh often",
                  "I worry a lot", "I eat slowly")

    def form(self, answers):
        lines = [(1, "Fictional choice form")]
        for n, text in enumerate(self.STATEMENTS, 1):
            lines.append((1, f"{text}?" if n == 4 else f"{n}. {text}?"))
            lines += [(1, f"☐ {answer}") for answer in answers(n)]
        return parse_scientific_lines(lines, "fictional.docx")

    def test_the_same_options_on_both_sides(self):
        review, at = add_item(self.form(lambda n: ("Yes", "Now and then", "No")), 0, 4,
                              "I laugh often?")
        rows = review.instruments[0].questions
        self.assertEqual(rows[at].question["options"], ["Yes", "Now and then", "No"])
        self.assertEqual(rows[at].question["kind"], rows[at - 1].question["kind"])

    def test_different_options_are_not_guessed(self):
        review = self.form(lambda n: ("Yes", "No") if n < 4 else ("Never", "Always"))
        self.assertIsNone(answers_like(review.instruments[0], 4))
        review, at = add_item(review, 0, 4, "I laugh often?")
        row = review.instruments[0].questions[at]
        self.assertEqual(row.question["kind"], "short_text")
        self.assertNotIn("options", row.question)

    def test_any_order_of_adding_and_taking_out(self):
        """Numbers rise, names follow the places, and nothing that was read is lost."""
        chance, start = random.Random(50), self.form(lambda n: ("Yes", "No"))
        read = [row.question["prompt"] for row in start.instruments[0].questions]
        for _ in range(30):
            review = start
            for _ in range(12):
                rows = review.instruments[0].questions
                mine = [k for k, row in enumerate(rows) if is_added(row)]
                if mine and chance.random() < 0.4:
                    review = remove_item(review, 0, chance.choice(mine))
                    continue
                number = chance.randint(1, 40)
                if number not in {row.number for row in rows}:
                    review, at = add_item(review, 0, number, f"A fictional statement {number}.")
                    self.assertEqual(review.instruments[0].questions[at].number, number)
            rows = review.instruments[0].questions
            numbers = [row.number for row in rows]
            self.assertEqual(numbers, sorted(set(numbers)))
            self.assertEqual([row.question["key"] for row in rows],
                             [f"import_q{k:03d}" for k in range(1, len(rows) + 1)])
            self.assertEqual([row.question["prompt"] for row in rows if not is_added(row)], read)


class Page(unittest.TestCase):
    language = "ru"

    def setUp(self):
        self.ws = Workspace(language=self.language)
        self.addCleanup(self.ws.close)
        self.page = self.ws.app.pages["import"]
        self.ws.app.navigate("import")

    def open(self, binary: bytes, name: str = "strain.pdf"):
        self.ws.run(self.page.open_bytes(binary, name))
        self.page._use_form(0)

    def has(self, data: str) -> bool:
        return any(getattr(control, "data", None) == data for control in self.ws.controls())

    def said(self, data: str) -> str:
        return " ".join(c.value for c in self.ws.controls(self.ws.find(data))
                        if isinstance(c, ft.Text) and isinstance(c.value, str))

    def order(self) -> list[str]:
        """The items and the gaps of the list, as they stand on the screen."""
        return [c.data for c in self.ws.controls() if re.fullmatch(
            r"imp-(?:item|gap)-\d+", str(getattr(c, "data", "")))]


class GapOnThePageTests(Page):
    def test_a_missing_item_is_seen_where_it_is_missing_and_added(self):
        ws, page = self.ws, self.page
        self.open(strain_pdf())
        ws.click("imp-step-items")
        self.assertIn("не хватает: 1", ws.find("imp-step-items").content)
        self.assertEqual(self.order()[12:15], ["imp-item-12", "imp-gap-14", "imp-item-13"])
        self.assertEqual(self.said("imp-gap-14"),
                         "Нет пункта 14 В источнике на этом месте: «Pretend classmates leave me "
                         "feeling hurried.»")
        ws.click("imp-gap-add-14")
        self.assertEqual(ws.find("imp-add-wording", ft.TextField).value,
                         "Pretend classmates leave me feeling hurried.")
        self.assertIn("Almost never · Sometimes · Often · Usually", self.said("imp-add-answers"))
        self.assertEqual(page._places(), [source_place(page.session.review, 0, 14)[1]],
                         "its line is marked in the source")
        ws.click("imp-add-do")
        self.assertEqual(ws.app.status_text.value, "Пункт 14 добавлен. Сверьте его с источником.")
        self.assertEqual((page.selected, len(page.session.instrument.questions)), (13, 28))
        self.assertFalse(any(name.startswith("imp-gap") for name in self.order()))
        self.assertEqual(self.said("imp-item-note-0"),
                         "• Вы добавили этот пункт; сверьте его с источником.")
        self.assertEqual(len(page._places()), 1)
        self.assertNotIn("не хватает", ws.find("imp-step-items").content)

    def test_the_wording_is_what_the_researcher_wrote(self):
        ws, page = self.ws, self.page
        self.open(strain_pdf())
        ws.click("imp-step-items")
        ws.click("imp-gap-add-14")
        built = page.app.render
        with mock.patch.object(page.app, "render", side_effect=built) as render:
            ws.type("imp-add-wording", "Одноклассники из вымышленной школы торопят меня.")
            self.assertEqual(render.call_count, 0, "typing does not build the page again")
        ws.click("imp-add-do")
        self.assertEqual(page.session.instrument.questions[13].question["prompt"],
                         "Одноклассники из вымышленной школы торопят меня.")

    def test_it_is_there_after_a_restart(self):
        ws, page = self.ws, self.page
        binary = strain_pdf()
        self.open(binary)
        ws.click("imp-step-items")
        ws.click("imp-gap-add-14")
        ws.click("imp-add-do")
        ws.check("imp-item-reviewed")
        ws.click("imp-item-20")
        ws.client_sets(ws.find("imp-wording", ft.TextField), value="Новая формулировка пункта")
        ws.click("imp-wording-apply")
        rows = page.session.instrument.questions
        ws.run(page.open_bytes(binary, "strain.pdf"))
        self.assertFalse(page.restore_partial)
        self.assertEqual(page.session.instrument.questions, rows)
        self.assertEqual(page.session.reviewed, {13})
        self.assertEqual(page.session.instrument.questions[20].question["prompt"],
                         "Новая формулировка пункта")
        self.assertEqual(page.selected, 20)

    def test_taken_out_the_gap_is_back(self):
        ws, page = self.ws, self.page
        binary = strain_pdf()
        self.open(binary)
        ws.click("imp-step-items")
        ws.click("imp-item-5")
        self.assertFalse(self.has("imp-take-out"), "an item that was read stays")
        ws.click("imp-gap-add-14")
        ws.click("imp-add-do")
        ws.click("imp-take-out")
        self.assertEqual(ws.app.status_text.value, "Пункт 14 убран.")
        self.assertIn("imp-gap-14", self.order())
        ws.run(page.open_bytes(binary, "strain.pdf"))
        self.assertFalse(page.restore_partial)
        self.assertEqual(len(page.session.instrument.questions), 27)

    def test_the_last_step_leads_to_the_form_and_the_draft_has_the_item(self):
        ws, page = self.ws, self.page
        self.open(strain_pdf())
        page.apply_scale("s1")
        ws.click("imp-step-confirm")
        self.assertIn("если пункт там есть, добавьте его", self.said("imp-missing-items"))
        ws.click("imp-missing-add-14")
        self.assertEqual((page.step, page.adding["number"]), ("items", 14))
        ws.click("imp-add-do")
        ws.click("imp-step-confirm")
        self.assertFalse(self.has("imp-missing-items"))
        for key in ("version", "rights", "items"):
            ws.check(f"imp-check-{key}")
        questions = page.create_draft()
        self.assertEqual([q["prompt"] for q in questions], sd.strain_statements(28))

    def test_fewer_items_than_the_document_says(self):
        ws, page = self.ws, self.page
        self.open(strain_pdf((28,)))
        ws.click("imp-step-source")
        ws.click("imp-fact-add")
        self.assertEqual(ws.find("imp-add-number", ft.TextField).value, "28")
        ws.type("imp-add-wording", "Sample club members leave me feeling under pressure.")
        ws.click("imp-add-do")
        ws.click("imp-step-source")
        self.assertIn("Найдено 28 из 28", self.said("imp-fact-count_match"))

    def test_why_an_item_is_refused(self):
        ws, page = self.ws, self.page
        self.open(strain_pdf())
        ws.click("imp-step-items")
        ws.click("imp-add")
        for number, text, reason in (
                ("13", "Вымышленный пункт.", "Пункт 13 в списке уже есть."),
                ("семь", "Вымышленный пункт.",
                 "Впишите номер пункта: целое число от 1 до 999."),
                ("29", "", "Формулировка должна содержать от 2 до 300 знаков.")):
            ws.type("imp-add-number", number)
            ws.type("imp-add-wording", text)
            ws.click("imp-add-do")
            self.assertEqual(self.said("imp-add-error"), reason)
            self.assertEqual(ws.find("imp-add-number", ft.TextField).value, number, "it stays")
        ws.click("imp-add-cancel")
        self.assertFalse(self.has("imp-adding"))
        self.assertEqual(len(page.session.instrument.questions), 27)

    def test_what_was_typed_for_another_item_stays_with_it(self):
        ws, page = self.ws, self.page
        self.open(strain_pdf())
        ws.click("imp-step-items")
        ws.click("imp-item-20")
        ws.type("imp-wording", "Ещё не применено")
        ws.click("imp-gap-add-14")
        ws.click("imp-add-do")
        ws.click("imp-item-21")
        self.assertEqual(ws.find("imp-wording", ft.TextField).value, "Ещё не применено")

    def test_the_review_can_be_discarded(self):
        self.open(strain_pdf())
        self.page.session.add_item(14, "Pretend classmates leave me feeling hurried.")
        self.page._discard()
        self.assertEqual(len(self.page.session.instrument.questions), 27)
        self.assertEqual(self.page.session.facts,
                         [("count_mismatch", {"found": 27, "expected": 28})])


class LongFormGapTests(Page):
    def test_a_gap_stands_on_its_own_page_of_a_long_list(self):
        ws, page = self.ws, self.page
        self.open(strain_pdf((7, 131), 160), "long.pdf")
        ws.click("imp-step-items")
        self.assertEqual([x for x in self.order() if "gap" in x], ["imp-gap-7"])
        self.assertFalse(self.has("imp-add"), "the end of the list is on the last page")
        ws.click("imp-list-next")
        self.assertEqual([x for x in self.order() if "gap" in x], ["imp-gap-131"])
        self.assertTrue(self.has("imp-add"))
        ws.click("imp-step-confirm")
        ws.click("imp-missing-add-131")
        self.assertEqual(page.list_page, 1)
        ws.click("imp-add-do")
        self.assertEqual(page.session.instrument.questions[page.selected].number, 131)

    def test_the_items_that_need_attention_and_the_gaps(self):
        ws, page = self.ws, self.page
        self.open(strain_pdf((14,)))
        ws.click("imp-step-items")
        ws.segment("imp-filter", "attention")
        self.assertEqual(self.order(), ["imp-gap-14"])


if __name__ == "__main__":
    unittest.main()
