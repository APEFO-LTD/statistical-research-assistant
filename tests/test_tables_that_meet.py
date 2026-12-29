"""Where one table ends and another begins (docs D53): lists that count from 1
again, what stands between two tables, and rows at the end of a page. Found in
invented questionnaires that no version of the program had seen. Invented
wording only."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import table_questionnaires as tq  # noqa: E402
from import_session import ImportSession  # noqa: E402
from item_numbers import numbers_with_text  # noqa: E402
from ocr_layout import OCRWord  # noqa: E402
from page_tables import _above  # noqa: E402
from pdf_tables import NumberedTable, OwnLine  # noqa: E402
from scientific_survey_import import _checked_by_tables, parse_scientific_lines  # noqa: E402
from table_forms import DocxBlock, find_forms  # noqa: E402

SAID = [f"{a} {b}" for a in ("I plan", "I like", "I remember", "I forget")
        for b in ("the weekend", "a quiet morning", "the exams", "long walks", "the library",
                  "a letter to a friend", "the way home")]
MUCH = ("Not at all", "A little", "Quite a bit", "Very much")
TWO_LINES = ("Quite rarely", "Rather rarely", "Rather often", "Quite often")
BETWEEN = ("Your studies", "1. With whom do you go for a walk?", "☐ with a friend", "☐ alone",
           "2. When do you usually go to the library?", "☐ in the morning", "☐ in the evening",
           "3. Why do you meet your friends?", "☐ to talk", "☐ to walk")


def read(blocks, make, name: str) -> ImportSession:
    session = ImportSession()
    session.open(make(blocks), name)
    return session


def wording(form) -> list[str]:
    return [row.question["prompt"] for row in form.questions]


class SecondTableTests(unittest.TestCase):
    def blocks(self, first: int, second: int, between: bool):
        text = lambda line: tq.Block("text", line)  # noqa: E731
        return [tq.Block("title", "Survey of days"), tq.Block("heading", "At home"),
                tq.table(rows=SAID[:first], numbers=True),
                *(map(text, BETWEEN) if between else ()), tq.Block("heading", "On the way"),
                tq.table(rows=SAID[-second:], numbers=True, cells=("1", "2", "3", "4"), labels=MUCH)]

    def test_a_shorter_table_after_a_long_one_is_a_form_of_its_own(self):
        """Its nine rows became the items 19 to 27 of the first one, with
        their numbers and the head of their table in the text."""
        for between in (False, True):
            for make, name in ((tq.as_docx, "form.docx"), (tq.as_pdf, "form.pdf")):
                with self.subTest(between=between, name=name):
                    forms = read(self.blocks(18, 9, between), make, name).instruments
                    tables = [form for form in forms if form.schemes]
                    self.assertEqual([wording(form) for form in tables], [SAID[:18], SAID[-9:]])
                    self.assertEqual([[row.number for row in form.questions] for form in tables],
                                     [list(range(1, 19)), list(range(1, 10))])
                    self.assertEqual([form.schemes[0].labels for form in tables],
                                     [tq.LABELS["en"], MUCH])
                    self.assertEqual(len(forms), 3 if between else 2)

    def test_answers_with_their_labels_after_every_item(self):
        """The layout of an inventory whose answers are printed again under
        every item, twice in one document."""
        def part(items, labels):
            return [line for k, item in enumerate(items, 1) for line in (
                f"{k}. {item}", *(f"{code} {label}" for code, label in enumerate(labels, 1)))]

        lines = ["At home", *part(SAID[:12], tq.LABELS["en"]), "On the way", *part(SAID[-5:], MUCH)]
        review = parse_scientific_lines([(1, line) for line in lines], "form.pdf")
        self.assertEqual([wording(form) for form in review.instruments], [SAID[:12], SAID[-5:]])
        self.assertEqual([form.schemes[0].labels for form in review.instruments],
                         [tq.LABELS["en"], MUCH])
        self.assertEqual([len(layout.items) for layout in review.choice_layout.every], [12, 5])


class NumbersByThemselvesTests(unittest.TestCase):
    def lines(self, *lines: str) -> list[str]:
        return [line for _, line in numbers_with_text(
            [(1, line) for line in lines], is_reference=lambda line: False)]

    def test_a_number_goes_with_the_line_after_it(self):
        self.assertEqual(self.lines("9. I walk to work", "10.", "I look out", "of the window", "11.",
                                    "I listen to music"),
                         ["9. I walk to work", "10. I look out", "of the window",
                          "11. I listen to music"])

    def test_not_without_its_neighbour(self):
        for lines in (("Page", "7.", "Your days", "1. I walk to work"),
                      ("2024.", "Survey of days"), ("1.", "2.", "3."), ("5.", "____")):
            with self.subTest(lines):
                self.assertEqual(self.lines(*lines), list(lines))

    def test_a_statement_across_two_pages_and_the_rows_after_it(self):
        """No rule closes the table at the foot of the page, and its head is
        not printed again: the last items were lost, at the end of the form,
        where no gap in the numbers shows it."""
        lines = [(1, "Survey of days"), *((1, f"{k}. {SAID[k]}") for k in range(1, 8)),
                 (1, "8. I remember the friends that"), (2, "I met last year"),
                 *((2, line) for k in (9, 10, 11) for line in (f"{k}.", SAID[k]))]
        form, = parse_scientific_lines(lines, "form.pdf").instruments
        self.assertEqual([row.number for row in form.questions], list(range(1, 12)))
        self.assertEqual(wording(form)[-3:], SAID[9:12])


class RowOfSumsTests(unittest.TestCase):
    def prompts(self, *lines: str) -> list[str]:
        form, = parse_scientific_lines([(1, line) for line in lines], "form.pdf").instruments
        return wording(form)

    def test_it_is_no_part_of_the_last_statement(self):
        for title, items, total in (
                ("Survey of days", SAID[:3], "Total score ____"), ("Survey of days", SAID[:3], "Total"),
                ("Aptauja par dienām", ["Es plānoju nedēļu", "Man patīk rīti", "Es eju mājās"],
                 "Kopējais punktu skaits: ____"),
                ("Опрос о днях", ["Я планирую неделю", "Я люблю утро", "Я иду домой"], "Сумма баллов")):
            with self.subTest(total):
                numbered = [f"{k}. {item}" for k, item in enumerate(items, 1)]
                self.assertEqual(self.prompts(title, *numbered, total), items)

    def test_the_same_word_at_the_end_of_a_statement_stays(self):
        """"kopā" is "together", and a statement can end with "total"."""
        self.assertEqual(self.prompts(
            "Aptauja par dienām", "1. Es plānoju nedēļu", "2. Vakaros mēs visi ģimenē ēdam",
            "kopā", "3. Mēs ejam mājās visi", "kopā"),
            ["Es plānoju nedēļu", "Vakaros mēs visi ģimenē ēdam kopā", "Mēs ejam mājās visi kopā"])
        self.assertEqual(self.prompts(
            "Survey of days", "1. I plan the weekend", "2. I count the hours and look at the",
            "total", "3. I like a quiet morning"),
            ["I plan the weekend", "I count the hours and look at the total", "I like a quiet morning"])


class SmallTableTests(unittest.TestCase):
    def test_a_total_and_a_note_are_no_reason_against_a_table(self):
        rows = [*SAID[:4], tq.Total("Total score"),
                tq.Heading("Please check that every row has one mark.")]
        for numbers in (False, True):
            for make, name in ((tq.as_docx, "form.docx"), (tq.as_pdf, "form.pdf")):
                with self.subTest(numbers=numbers, name=name):
                    session = read([tq.Block("title", "Survey of days"),
                                    tq.table(rows=rows, numbers=numbers, cells=("☐",) * 4)], make, name)
                    self.assertEqual([wording(form) for form in session.instruments], [SAID[:4]])
                    self.assertEqual(session.instrument.schemes[0].labels, tq.LABELS["en"])

    def test_headings_between_numbered_rows_with_empty_cells(self):
        rows = [tq.Heading("At home"), *SAID[:3], tq.Heading("On the way"), *SAID[3:6],
                tq.Heading("In the evening"), *SAID[6:9], tq.Heading("Thank you for your time.")]
        for make, name in ((tq.as_docx, "form.docx"), (tq.as_pdf, "form.pdf")):
            with self.subTest(name):
                session = read([tq.Block("title", "Survey of days"),
                                tq.table(rows=rows, numbers=True, cells=("",) * 4)], make, name)
                self.assertEqual([wording(form) for form in session.instruments], [SAID[:9]])
                self.assertEqual(session.instrument.schemes[0].labels, tq.LABELS["en"])


class TwoPagesTests(unittest.TestCase):
    """What a table looks like when a page ends in it, with rules between its
    rows only."""

    LONG = [f"{x}, even when there is much to do and little time is left for it" for x in SAID[:24]]

    def forms(self, blocks, **options):
        return read(blocks, lambda x: tq.as_pdf(x, rules="level", **options), "form.pdf").instruments

    def test_the_first_statement_of_a_page_is_whole(self):
        """The room between two rows is a little more than between lines, but
        a rule stands in it: the first lines of the row were left out."""
        for start in range(430, 580, 25):
            with self.subTest(start=start):
                form, = self.forms(
                    [tq.Block("title", "Survey of days"), tq.table(rows=self.LONG, numbers=True, cells=("○",) * 4)],
                    start=start, repeat=False, middle=True, pad=7.0)
                self.assertEqual(wording(form), self.LONG)
                self.assertEqual([len(scale.items) for scale in form.schemes], [24])

    def test_one_row_at_the_foot_of_a_page(self):
        """The empty boxes of that row were taken for the names of the answers."""
        form, = self.forms(
            [tq.Block("title", "Survey of days"),
             tq.table(rows=self.LONG[:12], numbers=True, cells=("○",) * 4, labels=TWO_LINES)],
            start=680, repeat=False)
        self.assertEqual([row.page for row in form.questions[:3]], [1, 2, 2])
        self.assertEqual([scale.labels for scale in form.schemes], [TWO_LINES])
        self.assertEqual(wording(form), self.LONG[:12])

    def test_the_first_row_begins_at_the_foot_of_a_page(self):
        """The rest of its statement stands above the rows of the next page,
        which has no head: the item was lost."""
        rows = [f"{x}." for x in self.LONG[:20]]
        for rules in ("shaded", "level", "none"):
            with self.subTest(rules):
                form, = read([tq.Block("title", "Survey of days"),
                              tq.table(rows=rows, cells=("□",) * 4, labels=TWO_LINES)],
                             lambda x: tq.as_pdf(x, rules=rules, start=700, repeat=False), "form.pdf").instruments
                self.assertEqual([row.page for row in form.questions[:2]], [1, 2])
                self.assertEqual(wording(form), rows)
                self.assertEqual([scale.labels for scale in form.schemes], [TWO_LINES])

    def test_a_head_or_a_row_alone_on_its_page(self):
        """Two rules and nothing in the cells: no table was seen there. With
        the head alone on the page the whole form was lost, and with the last
        row alone that item."""
        for start, count, pages in ((722, 12, (2, 2)), (404, 12, (1, 2))):
            with self.subTest(start=start):
                form, = self.forms([tq.Block("title", "Survey of days"),
                                    tq.table(rows=SAID[:count], cells=("",) * 4, title="Statement")],
                                   start=start, repeat=False, pad=8.0)
                self.assertEqual((form.questions[0].page, form.questions[-1].page), pages)
                self.assertEqual({row.page for row in form.questions[:-1]}, {pages[0]})
                self.assertEqual(wording(form), SAID[:count])
                self.assertEqual([scale.labels for scale in form.schemes], [tq.LABELS["en"]])

    def test_the_end_of_the_only_row_of_a_page(self):
        """With a heading and one row on the first page the numbers were not
        seen to be a column, and the rest of the statement was left out."""
        rows = [tq.Heading("At home"), *self.LONG[:9]]
        for rules, labels in ((rules, labels) for rules in ("grid", "level")
                              for labels in (("1", "2", "3", "4"), TWO_LINES)):
            with self.subTest(rules, labels=labels):
                form, = read([tq.Block("title", "Survey of days"),
                              tq.table(rows=rows, numbers=True, labels=labels)],
                             lambda x: tq.as_pdf(x, rules=rules, start=682 if len(labels[0]) > 1 else 690),
                             "form.pdf").instruments
                self.assertEqual([row.page for row in form.questions[:2]], [1, 2])
                self.assertEqual(wording(form), self.LONG[:9])

    def test_the_last_page_with_one_row_and_the_sums(self):
        """The end of a statement and the row of sums have no answers. Most
        rows of the page had none, so it was taken for another table: the end
        was lost, and the last item had no scale."""
        rows = [*self.LONG[:10], tq.Total("Total score")]
        for rules in ("grid", "level"):
            for start in (442, 448, 454):
                with self.subTest(rules, start=start):
                    form, = read([tq.Block("title", "Survey of days"), tq.table(rows=rows, numbers=True)],
                                 lambda x: tq.as_pdf(x, rules=rules, start=start, repeat=False),
                                 "form.pdf").instruments
                    self.assertEqual(wording(form), self.LONG[:10])
                    self.assertEqual([(scale.labels, len(scale.items)) for scale in form.schemes],
                                     [(tq.LABELS["en"], 10)])

    def test_what_a_row_leaves_out_is_named(self):
        """The rows of a table are read in place of its lines where these do
        not give them whole. Words that only the lines have are shown."""
        rows = (("No.", "Statement", *tq.LABELS["en"]), *((f"{k}.", said, "□", "□", "□", "□")
                                                         for k, said in enumerate(SAID[:5], 1)))
        form, = find_forms([DocxBlock(0, "table", rows=rows)])
        table = NumberedTable(form, 0, tuple((1, f"{k}. {said}") for k, said in enumerate(SAID[:5], 1)))
        # "the exams" ends another statement too: that is no reason to be silent.
        for more, named in (("and the way home", ("and the way home",)), ("and the exams", ("and the exams",)),
                            ("the exams", ("the exams",)), ("Total score ____", ()), ("□ □ □ □", ())):
            with self.subTest(more):
                lines = [(1, "Survey of days"), *((1, OwnLine(line, table=0)) for k, said in enumerate(SAID[:5], 1)
                                                  for line in (f"{k}. {said} {more if k == 5 else ''}".strip(),))]
                review = _checked_by_tables(lambda x: parse_scientific_lines(x, "form.pdf"), lines, [table])
                self.assertEqual(wording(review.instruments[0]), SAID[:5])
                self.assertEqual(tuple(text for _, text in review.asides), named)

    def two(self, first: dict, second: dict, **options):
        """Two tables with a heading over each, and the forms that are read."""
        make = lambda x: tq.as_pdf(x, **options)  # noqa: E731
        blocks = [tq.Block("title", "Survey of days"), tq.Block("heading", "At home"),
                  tq.table(title="Statement", **first), tq.Block("heading", "On the way"),
                  tq.table(title="Statement", **second)]
        forms = read(blocks, make, "form.pdf").instruments
        return [(wording(form), [scale.labels for scale in form.schemes]) for form in forms]

    def test_another_table_with_the_same_head_is_no_continuation(self):
        """The second one begins on a new page, with its heading at the foot
        of the page before. Taken for one table, the rows had nothing in
        common, and both forms were lost."""
        self.assertEqual(self.two(dict(rows=SAID[:20]), dict(rows=self.LONG[:12], cells=("○",) * 4),
                                  rules="shaded", pad=6.0, start=175, repeat=False),
                         [(SAID[:20], [tq.LABELS["en"]]), (self.LONG[:12], [tq.LABELS["en"]])])

    def test_the_last_row_or_two_under_the_head_that_is_printed_again(self):
        """Another table follows them on the page: they were lost."""
        for start in (340, 360):
            with self.subTest(start=start):
                self.assertEqual(self.two(dict(rows=self.LONG[:12], cells=("",) * 4, labels=TWO_LINES),
                                          dict(rows=SAID[:18], cells=("",) * 4),
                                          rules="level", middle=True, start=start, divide=False),
                                 [(self.LONG[:12], [TWO_LINES]), (SAID[:18], [tq.LABELS["en"]])])

    def test_rows_above_a_table_are_not_its_head(self):
        """The codes in the middle of a statement of two lines, and a short
        statement with its number, right above the next table."""
        def line(top, *words):
            return [OCRWord(f"{top}-{x}", text, (x, top, x + 0.008 * len(text), top + 0.012), None, str(top))
                    for x, text in words]

        answers = lambda *said: tuple(zip((0.62, 0.70, 0.78, 0.86), said))  # noqa: E731
        heading = line(0.335, (0.10, "Your"), (0.15, "evenings"))
        labels = line(0.352, *answers(*tq.LABELS["en"]))
        row = line(0.372, (0.10, "I"), (0.12, "read"), *answers("□", "□", "□", "□"))
        for above in (
                [line(0.300, (0.10, "I"), (0.12, "walk"), (0.17, "home,"), (0.23, "if"), (0.26, "nobody")),
                 line(0.307, *answers("1", "2", "3", "4")), line(0.314, (0.10, "asks"))],
                [line(0.318, (0.10, "4."), (0.14, "I"), (0.16, "sleep"), *answers("1", "2", "3", "4"))]):
            with self.subTest(len(above)):
                lines = [*above, heading, labels, row]
                self.assertEqual(_above(lines, len(lines) - 1, 0.62, 0.08, 0.012),
                                 (len(lines) - 2, len(lines) - 1))

    def test_a_table_with_empty_cells_and_one_with_codes(self):
        """The first table began on the page before. The second one, of the
        same width, has no head: its codes are explained above it."""
        first, second = SAID[:14], SAID[14:22]
        forms = self.forms([tq.Block("title", "Survey of days"), tq.table(rows=first, cells=("",) * 4),
                            tq.Block("heading", "On the way"), tq.Block("text", "Say how much you agree."),
                            tq.Block("text", "1 = never  2 = seldom  3 = often  4 = always"),
                            tq.table(rows=second, labels=())], start=640)
        self.assertEqual([wording(form) for form in forms], [first, second])
        self.assertEqual([[scale.labels for scale in form.schemes] for form in forms],
                         [[tq.LABELS["en"]], [("never", "seldom", "often", "always")]])


class HeadsTests(unittest.TestCase):
    def test_the_codes_explained_between_two_tables_are_no_item(self):
        """They became an item with the number after the last one, which the
        document does not have."""
        said = "1 = never   2 = seldom   3 = often   4 = always   5 = every day"
        for lines in (("Say how much you agree.", said), (said,)):
            with self.subTest(lines=len(lines)):
                session = read(
                    [tq.Block("heading", "At home"), tq.table(rows=SAID[:5], numbers=True, title="Statement"),
                     tq.Block("heading", "On the way"), *(tq.Block("text", line) for line in lines),
                     tq.table(rows=SAID[5:14], numbers=True, title="Statement", labels=("1", "2", "3", "4", "5"),
                              cells=("1", "2", "3", "4", "5"))], tq.as_docx, "form.docx")
                self.assertEqual([wording(form) for form in session.instruments], [SAID[:5], SAID[5:14]])
                self.assertEqual([form.schemes[0].labels for form in session.instruments],
                                 [tq.LABELS["en"], ("never", "seldom", "often", "always", "every day")])

    def test_rows_of_one_word_are_no_answers(self):
        """"1. Work 2. Family 3. Health 4. Sleep" after a table with the codes
        1 to 4: the labels of its head became an item, and the rows were lost."""
        rows = ["Work", "Family", "Health", "Sleep", "Money", "Meals"]
        session = read([tq.Block("heading", "At home"), tq.table(rows=SAID[:7], numbers=True, labels=()),
                        tq.Block("heading", "What matters"),
                        tq.table(rows=rows, numbers=True, title="Statement", cells=("",) * 4)],
                       tq.as_docx, "form.docx")
        self.assertEqual([wording(form) for form in session.instruments], [SAID[:7], rows])
        self.assertEqual(session.instruments[1].schemes[0].labels, tq.LABELS["en"])

    def test_labels_close_to_the_words_over_the_statements(self):
        """The answers stand at the left of their columns, near the end of
        "How often does this happen to you, …": the first line of the labels
        was left out."""
        title = "How often does this happen to you, and how much do you think about it when it does"
        form, = read([tq.Block("title", "Survey of days"),
                      tq.table(rows=SAID[:12], cells=("○",) * 4, title=title, labels=TWO_LINES)],
                     lambda x: tq.as_pdf(x, rules="none", aside=True, middle=True), "form.pdf").instruments
        self.assertEqual([scale.labels for scale in form.schemes], [TWO_LINES])


if __name__ == "__main__":
    unittest.main()
