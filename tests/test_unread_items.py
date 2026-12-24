"""Items whose number cannot be read (docs D50).

A font or a scan spoils an item number ("l4." for "14."), or loses it. The
form behind it must not be lost with it, the item before must keep its own
wording, and what the source has at that place is kept for the researcher.

Synthetic, invented statements only.
"""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from scientific_survey_import import parse_scientific_lines  # noqa: E402

STATEMENTS = (
    "I feel tense", "I sleep badly", "I rest well", "My head aches", "I laugh often",
    "I worry about work", "I eat in a hurry", "I like my garden", "I call my friends",
    "I walk every day", "I feel at ease", "I forget things", "I am on time", "I like the quiet",
    "I lose my keys", "I read at night", "I plan my week", "I feel rushed", "I enjoy cooking",
    "I miss my stop")


def form(marks=None, statements=STATEMENTS, *, stop="", head="Fictional everyday form", tail=()):
    """The lines of a form; ``marks`` replaces what stands before an item."""
    marks = marks or {}
    lines = [head] if head else []
    lines += [f"{marks.get(n, f'{n}. ')}{text}{stop}" for n, text in enumerate(statements, 1)]
    return [(1, line) for line in (*lines, *tail)]


def read(lines):
    review = parse_scientific_lines(lines, "fictional.pdf")
    if len(review.instruments) != 1:
        raise AssertionError([x.title for x in review.instruments])
    return review.instruments[0]


def items(instrument) -> dict[int, str]:
    return {row.number: row.question["prompt"] for row in instrument.questions}


class SeveralUnreadNumbersTests(unittest.TestCase):
    """One unread number was survived; after two in a row the rest of the form
    was gone, or stood inside the item before, without a word about it."""

    def test_the_form_goes_on_after_several_numbers_that_cannot_be_read(self):
        for gap in ((14,), (14, 15), (6, 7, 8), (3, 4, 5, 6, 7)):
            for stop in ("", "."):
                with self.subTest(gap=gap, stop=stop):
                    found = read(form({n: "" for n in gap}, stop=stop))
                    kept = {n: text + stop for n, text in enumerate(STATEMENTS, 1) if n not in gap}
                    self.assertEqual(items(found), kept)
                    self.assertEqual(found.evidence.missing_items, gap)
                    for n in gap:
                        self.assertIn(f"Item {n} was not recognized; check the source page.",
                                      found.warnings)

    def test_what_the_source_has_there_is_kept_for_each_number(self):
        found = read(form({14: "", 15: ""}))
        self.assertEqual([(x.number, x.page, x.text) for x in found.evidence.unread],
                         [(14, 1, "I like the quiet"), (15, 1, "I lose my keys")])

    def test_short_items_after_a_gap(self):
        # (A form is known by a first item of three words; that is older.)
        symptoms = ("Headache or migraine", "Nausea", "Poor appetite", "Back pain", "Dizziness",
                    "Fatigue", "Cold hands", "Dry mouth", "Sweating", "Trembling")
        found = read(form({4: ""}, symptoms))
        self.assertEqual(items(found), {n: s for n, s in enumerate(symptoms, 1) if n != 4})
        self.assertEqual([(x.number, x.text) for x in found.evidence.unread], [(4, "Back pain")])

    def test_the_answers_of_a_row_are_not_part_of_the_text(self):
        statements = tuple(f"{text}. 1 2 3 4" for text in STATEMENTS)
        found = read(form({9: ""}, statements))
        self.assertEqual([x.text for x in found.evidence.unread], ["I call my friends."])
        self.assertEqual([x.printed for x in found.evidence.unread], ["I call my friends. 1 2 3 4"])

    def test_the_answers_under_an_item_stay_with_it(self):
        """Item 13 keeps its answers, and the text for item 14 has none."""
        for marks in (("☐ ", "☐ ", "☐ "), ("a) ", "b) ", "c) "), ("", "", "")):
            with self.subTest(marks=marks):
                lines = [(1, "Fictional choice form")]
                for n, text in enumerate(STATEMENTS, 1):
                    lines.append((1, f"{text}." if n == 14 else f"{n}. {text}."))
                    lines += [(1, mark + answer) for mark, answer in zip(
                        marks, ("Every day", "Now and then", "Never at all"))]
                whole = read([(p, f"14. {t}" if t == f"{STATEMENTS[13]}." else t)
                              for p, t in lines])
                found = read(lines)
                self.assertEqual(found.evidence.missing_items, (14,))
                self.assertEqual([x.text for x in found.evidence.unread], [f"{STATEMENTS[13]}."])
                self.assertEqual([row.question for row in found.questions[:13]],
                                 [row.question for row in whole.questions[:13]])

    def test_empty_boxes_are_not_part_of_the_text(self):
        statements = tuple(f"{text} ○ ○ ○ ○" for text in STATEMENTS)
        self.assertEqual([x.text for x in read(form({9: ""}, statements)).evidence.unread],
                         ["I call my friends"])

    def test_a_long_statement_of_several_lines(self):
        lines = form({14: ""})
        at = lines.index((1, "I like the quiet"))
        lines[at:at + 1] = [(1, "I like the quiet hours after the end"), (1, "of a long working day")]
        found = read(lines)
        self.assertEqual(items(found)[13], "I am on time")
        self.assertEqual([x.text for x in found.evidence.unread],
                         ["I like the quiet hours after the end of a long working day"])

    def test_the_answers_beside_the_last_line_of_a_statement(self):
        lines = [(1, "Fictional table")]
        for n, text in enumerate(STATEMENTS, 1):
            lines += [(1, f"{text} on most" if n == 14 else f"{n}. {text} on most"),
                      (1, "evenings. 1 2 3 4 5")]
        found = read(lines)
        self.assertEqual([x.text for x in found.evidence.unread],
                         ["I like the quiet on most evenings."])
        self.assertEqual(items(found)[13], "I am on time on most evenings.")

    def test_a_wrapped_line_before_a_gap_stays_with_its_item(self):
        lines = form({14: None})
        at = lines.index((1, "NoneI like the quiet"))
        lines[at] = (1, "whenever I am expected somewhere")          # item 14 is not in the source
        found = read(lines)
        self.assertEqual(items(found)[13], "I am on time whenever I am expected somewhere")
        self.assertEqual(found.evidence.missing_items, (14,))
        self.assertEqual(found.evidence.unread, ())

    def test_a_number_far_ahead_needs_the_numbers_after_it(self):
        """A number in the text behind a form is no item."""
        found = read(form(tail=("25. This line stands in a text about the form",
                                "and nothing follows it.")))
        self.assertEqual(max(items(found)), 20)
        self.assertEqual(found.evidence.missing_items, ())

    def test_the_last_items_with_one_follower(self):
        found = read(form({17: "", 18: ""}))
        self.assertEqual(sorted(items(found)), [*range(1, 17), 19, 20])
        self.assertEqual(found.evidence.missing_items, (17, 18))

    def test_a_list_of_sources_after_the_form_is_not_part_of_it(self):
        sources = ("References",) + tuple(
            f"{n}. Fictional A, Invented B. A study of rest ({2000 + n}). Journal of Nothing."
            for n in range(23, 28))
        self.assertEqual(max(items(read(form(tail=sources)))), 20)


class TableRowTests(unittest.TestCase):
    """Rows that arrive with their number: a Word table, answers after every item."""

    def table(self, *, printed: bool):
        """A Word table in which row 5 has empty cells, with or without its number."""
        import io
        import tempfile

        import docx

        from scientific_survey_import import read_scientific_document

        document = docx.Document()
        document.add_paragraph("Fictional rest form")
        table = document.add_table(rows=1, cols=6)
        for cell, text in zip(table.rows[0].cells, ("No.", "Statement", "Never", "Rarely",
                                                     "Often", "Always")):
            cell.text = text
        for number, text in enumerate(STATEMENTS[:12], 1):
            values = ("",) * 4 if number == 5 else ("1", "2", "3", "4")
            mark = "" if number == 5 and not printed else f"{number}."
            for cell, value in zip(table.add_row().cells, (mark, text, *values)):
                cell.text = value
        stream = io.BytesIO()
        document.save(stream)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "form.docx")
            path.write_bytes(stream.getvalue())
            return read_scientific_document(path).instruments[0]

    def test_with_its_number_it_is_an_item(self):
        found = self.table(printed=True)
        self.assertEqual(items(found), dict(enumerate(STATEMENTS[:12], 1)))
        self.assertEqual(found.evidence.missing_items, ())
        self.assertEqual(found.questions[4].scheme_id, found.questions[3].scheme_id)
        self.assertEqual(len(found.schemes[0].items), 12)
        self.assertIn("The table prints no answers in this row; those of the other rows were "
                      "taken. Check the source page.", found.questions[4].notes)

    def test_without_its_number_its_text_is_kept(self):
        found = self.table(printed=False)
        self.assertEqual(items(found), {n: s for n, s in enumerate(STATEMENTS[:12], 1) if n != 5})
        self.assertEqual(found.evidence.missing_items, (5,))
        self.assertEqual([(x.number, x.text) for x in found.evidence.unread], [(5, STATEMENTS[4])])


class SpoiledNumberTests(unittest.TestCase):
    """The number can be told: it is the next one, and the one after it follows."""

    def test_letters_that_look_like_digits(self):
        for mark, shown in (("l4. ", "l4."), ("I4) ", "I4)"), ("1 4. ", "1 4."), ("14 ", "14"),
                            ("|4. ", "|4."), ("l4 ", "l4")):
            with self.subTest(mark=mark):
                found = read(form({14: mark}))
                self.assertEqual(items(found), dict(enumerate(STATEMENTS, 1)))
                self.assertEqual(found.evidence.missing_items, ())
                row = found.questions[13]
                self.assertEqual(row.excerpt, f"{mark}I like the quiet", "as the document has it")
                self.assertEqual(row.notes, (
                    f"The item number was read as “{shown}”; it was taken as 14 because it "
                    "continues the numbered sequence. Check this number on the source page.",))

    def test_several_in_a_row(self):
        found = read(form({10: "1O. ", 11: "ll. ", 12: "l2. "}))
        self.assertEqual(items(found), dict(enumerate(STATEMENTS, 1)))
        self.assertEqual([row.number for row in found.questions if row.notes], [10, 11, 12])

    def test_the_last_item(self):
        self.assertEqual(max(items(read(form({20: "2O. "})))), 20)

    def test_a_number_in_a_wrapped_line_is_no_item(self):
        lines = form()
        at = lines.index((1, "13. I am on time"))
        lines[at:at + 1] = [(1, "13. How often have you been on time in the last"),
                            (1, "14 days before today")]
        found = read(lines)
        self.assertEqual(items(found)[13],
                         "How often have you been on time in the last 14 days before today")
        self.assertEqual(items(found)[14], "I like the quiet")
        self.assertEqual(len(items(found)), 20)

    def test_answers_with_letters_are_no_items(self):
        lines = [(1, "Fictional choice form")]
        for n, text in enumerate(STATEMENTS[:7], 1):
            lines += [(1, f"{n}. {text}?"), (1, "A) every day"), (1, "B) now and then"),
                      (1, "C) never at all")]
        found = read(lines)
        self.assertEqual(sorted(items(found)), list(range(1, 8)))
        self.assertTrue(all(row.question["kind"] == "single_choice" for row in found.questions))

    def test_another_number_is_not_changed(self):
        """13 printed twice: which one is wrong is for the researcher."""
        found = read(form({14: "13. "}))
        self.assertNotIn(14, items(found))
        self.assertEqual(found.evidence.missing_items, (14,))


if __name__ == "__main__":
    unittest.main()
