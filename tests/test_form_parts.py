"""Every numbered list of a document in its place (docs D51).

A questionnaire in parts, steps before a form, a table among questions and
numbered answers: each list is read as what it is, and no numbered line is
lost without a word. Synthetic, invented texts only.
"""

from __future__ import annotations

import io
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from form_parts import AsideLine, PartHeading, PartStart, is_part_heading  # noqa: E402
from scientific_survey_import import parse_scientific_lines  # noqa: E402
import synthetic_documents as sd  # noqa: E402

CELLS = "   1   2   3   4"
STATEMENTS = {
    "en": ["I feel rested after a night of sleep", "It is easy for me to begin my work",
           "I often think about things left undone", "I like to be with my friends",
           "I get tired in the afternoon", "I remember what I have read",
           "A long lecture is hard for me", "I have time for my hobbies"],
    "lv": ["Es jūtos atpūties pēc nakts miega", "Man ir viegli sākt darbu no rīta",
           "Es bieži domāju par nedarītiem darbiem", "Man patīk būt kopā ar draugiem",
           "Es nogurstu dienas otrajā pusē", "Es atceros visu, ko esmu izlasījis",
           "Man ir grūti klausīties garu lekciju", "Man pietiek laika vaļaspriekiem"],
    "ru": ["Я чувствую себя отдохнувшим после сна", "Мне легко начать работу утром",
           "Я часто думаю о несделанных делах", "Мне нравится быть с друзьями",
           "Я устаю во второй половине дня", "Я помню всё, что прочитал",
           "Мне трудно слушать долгую лекцию", "Мне хватает времени на увлечения"],
}
ABOUT = {
    "en": ["Your age in full years: ______", "Your year of study: ______", "Do you work?"],
    "lv": ["Jūsu vecums: ______", "Jūsu studiju gads: ______", "Vai Jūs strādājat?"],
    "ru": ["Ваш возраст: ______", "Ваш год обучения: ______", "Работаете ли Вы?"],
}
HEADINGS = {
    "en": [("Part 1. About you", "Part 2. Your rest"), ("Part I. About you", "Part II. Your rest"),
           ("1. About you", "2. Your rest"), ("About you", "Your rest"), ("", "")],
    "lv": [("1. daļa. Par Jums", "2. daļa. Jūsu atpūta"), ("I daļa. Par Jums", "II daļa. Jūsu atpūta"),
           ("1. Par Jums", "2. Jūsu atpūta"), ("Par Jums", "Jūsu atpūta"), ("", "")],
    "ru": [("Часть 1. О Вас", "Часть 2. Ваш отдых"), ("I часть. О Вас", "II часть. Ваш отдых"),
           ("1. О Вас", "2. Ваш отдых"), ("О Вас", "Ваш отдых"), ("", "")],
}
LEGEND = {"en": "1 = never   2 = rarely   3 = often   4 = always",
          "lv": "1 = nekad   2 = reti   3 = bieži   4 = vienmēr",
          "ru": "1 = никогда   2 = редко   3 = часто   4 = всегда"}
STEPS = ["1. Read every statement carefully.", "2. Circle one number in every row.",
         "3. Do not leave out any statement."]


def read(lines, name: str = "form.pdf"):
    return parse_scientific_lines([(1, line) for line in lines], name)


def numbered(texts, first: int = 1, tail: str = "") -> list[str]:
    return [f"{n}. {text}{tail}" for n, text in enumerate(texts, first)]


def found(review) -> list[list[tuple[int, str]]]:
    return [[(row.number, row.question["prompt"]) for row in form.questions]
            for form in review.instruments]


def bare(text: str) -> str:
    return text.rstrip(": _")


class HeadingTests(unittest.TestCase):
    def test_names_of_parts(self):
        for line in ("1. daļa. Par Jums", "2. DAĻA", "II daļa. Jūsu atpūta", "Daļa Nr. 2. Darbs",
                     "3. bloks – darbs", "1 часть. О Вас", "Часть 2. Ваш отдых", "Раздел 3: Работа",
                     "Part II: Work", "Section B. Your work", "2. pielikums. Aptaujas anketa",
                     "1. tabula. Studentu apgalvojumi", "Таблица 1. Утверждения", "Table 3: Items"):
            with self.subTest(line):
                self.assertTrue(is_part_heading(line))

    def test_statements_that_begin_alike(self):
        for line in ("1. Part of me feels tired", "4. Daļa Jūsu draugu ir studenti",
                     "Part I like most is the end", "2. Часть моих друзей работает",
                     "3. Table tennis is fun", "1. daļa no maniem draugiem", "Is this part 2?",
                     "Tables", "1. Es jūtos atpūties"):
            with self.subTest(line):
                self.assertFalse(is_part_heading(line))

    def test_a_caption_names_no_questions(self):
        self.assertTrue(PartHeading("1. daļa. Par Jums").is_section)
        self.assertFalse(PartHeading("2. pielikums. Aptaujas anketa").is_section)
        self.assertFalse(PartHeading("Table 3: Items").is_section)


class QuestionnaireInPartsTests(unittest.TestCase):
    """Questions about the respondent, then statements: what a student's
    questionnaire mostly is. The first statements used to be lost."""

    def lines(self, language: str, headings, first: int, tail: str):
        above, below = headings
        return [*filter(None, [above]), *numbered(ABOUT[language]), *filter(None, [below]),
                LEGEND[language], *numbered(STATEMENTS[language], first, tail)]

    def test_numbers_that_begin_again(self):
        for language, kinds in HEADINGS.items():
            for headings in kinds:
                for tail in (CELLS, ""):
                    with self.subTest(language, headings=headings, cells=bool(tail)):
                        review = read(self.lines(language, headings, 1, tail))
                        about, form = found(review)
                        self.assertEqual([bare(t) for _, t in about],
                                         [bare(t) for t in ABOUT[language]])
                        self.assertEqual(form, list(enumerate(STATEMENTS[language], 1)))
                        self.assertEqual(review.asides, ())

    def test_numbers_that_go_on(self):
        for language, kinds in HEADINGS.items():
            for headings in kinds:
                with self.subTest(language, headings=headings):
                    form, = found(read(self.lines(language, headings, 4, CELLS)))
                    self.assertEqual([n for n, _ in form], list(range(1, 12)))
                    self.assertEqual([t for _, t in form[3:]], STATEMENTS[language])
                    self.assertEqual(bare(form[1][1]), bare(ABOUT[language][1]))

    def test_the_parts_have_their_names(self):
        apart = read(self.lines("lv", HEADINGS["lv"][0], 1, CELLS))
        self.assertEqual([form.title for form in apart.instruments],
                         ["1. daļa. Par Jums", "2. daļa. Jūsu atpūta"])
        form, = read(["Aptauja Par Studentu Atpūtu",
                      *self.lines("lv", HEADINGS["lv"][0], 4, CELLS)]).instruments
        self.assertEqual(form.title, "Aptauja Par Studentu Atpūtu")
        self.assertEqual([row.question["section"] for row in form.questions],
                         ["1. daļa. Par Jums"] * 3 + ["2. daļa. Jūsu atpūta"] * 8)

    def test_an_explanation_above_all_parts_is_that_of_the_form(self):
        lines = [LEGEND["en"], *numbered(ABOUT["en"]), "Your rest",
                 *numbered(STATEMENTS["en"], 1, CELLS)]
        about, form = read(lines).instruments
        self.assertEqual([len(s.items) for s in about.schemes], [])
        self.assertEqual(form.schemes[0].labels, ("never", "rarely", "often", "always"))
        self.assertEqual(len(form.schemes[0].items), 8)

    def test_each_part_has_its_own_answers(self):
        lines = ["1 = never   2 = often   3 = always",
                 *numbered(STATEMENTS["en"], 1, "   1   2   3"), "At work",
                 "1 = no   2 = hardly   3 = partly   4 = yes",
                 *numbered([t + " now" for t in STATEMENTS["en"]], 1, CELLS)]
        labels = [form.schemes[0].labels for form in read(lines).instruments]
        self.assertEqual(labels, [("never", "often", "always"), ("no", "hardly", "partly", "yes")])

    def test_short_questions_about_the_respondent(self):
        about, form = found(read(["1. Vecums: ____", "2. Dzimums: ____", "3. Kurss: ____",
                                  "Jūsu atpūta", *numbered(STATEMENTS["lv"], 1, CELLS)]))
        self.assertEqual([bare(t) for _, t in about], ["Vecums", "Dzimums", "Kurss"])
        self.assertEqual(len(form), 8)

    def test_the_heading_of_an_appendix_is_no_item(self):
        for above in ("2. pielikums. Aptaujas anketa studentiem", "1. tabula. Studentu atpūta"):
            with self.subTest(above):
                review = read([above, LEGEND["lv"], *numbered(STATEMENTS["lv"], 1, CELLS)])
                form, = found(review)
                self.assertEqual(form, list(enumerate(STATEMENTS["lv"], 1)))
                self.assertEqual(review.instruments[0].title, above)
                self.assertEqual({row.question["section"] for row in review.instruments[0].questions},
                                 {"Imported questions"})


class ListsBesideAFormTests(unittest.TestCase):
    ITEMS = numbered(STATEMENTS["en"], 1, CELLS)

    def test_steps_before_the_form(self):
        for between in ([LEGEND["en"]], ["My Rest", LEGEND["en"]], []):
            for many in (1, 2, 3):
                with self.subTest(between=between, steps=many):
                    review = read([*STEPS[:many], *between, *self.ITEMS])
                    self.assertEqual(found(review), [list(enumerate(STATEMENTS["en"], 1))])
                    self.assertEqual([t for _, t in review.asides], STEPS[:many])

    def test_notes_after_the_form_are_no_items_and_stay_evidence(self):
        notes = ["1. Reverse the scores of the marked rows.",
                 "2. Reverse your scores for items 2, 5 and 7."]
        review = read([LEGEND["en"], *self.ITEMS, *notes])
        self.assertEqual(found(review), [list(enumerate(STATEMENTS["en"], 1))])
        self.assertEqual([t for _, t in review.asides], notes)
        self.assertEqual(review.instruments[0].scoring.reverse_numbers, (2, 5, 7))

    def test_a_list_like_the_form_is_a_form(self):
        """Without a sign of what it is, the researcher chooses."""
        steps, form = found(read([*STEPS, "How much do you agree?",
                                  *numbered(STATEMENTS["en"])]))
        self.assertEqual((len(steps), len(form)), (3, 8))

    def test_a_form_whose_answers_are_explained_above_it(self):
        first, second = found(read([
            "About you", LEGEND["en"], *numbered(STATEMENTS["en"][:5]),
            "Your Work", "1. How often do you read a book?", "2. When do you go to bed?",
            "3. Where do you meet your friends?", "4. Why do you cook at home?",
            "5. How do you go to work?", "6. With whom do you live?"]))
        self.assertEqual((len(first), len(second)), (5, 6))

    def test_a_bibliography_is_no_form(self):
        review = read([LEGEND["en"], *self.ITEMS, "References",
                       "1. Author, A. (2001). A synthetic title. Journal, 3(2), 1–9.",
                       "2. World Fictional Organization. A synthetic report of the year.",
                       "3. Writer, B. (1999). Another synthetic title. Press."])
        self.assertEqual([len(form) for form in found(review)], [8])
        self.assertEqual(len(review.non_items), 3)
        self.assertEqual(review.asides, ())


class ListsInsideAListTests(unittest.TestCase):
    QUESTIONS = ["How many hours did you sleep?", "How often do you walk to work?",
                 "Which season do you like best?", "Where do you meet your friends?",
                 "What do you do when you are tired?", "How do you plan your week?",
                 "When do you go to bed?", "Who helps you with your work?"]

    def test_a_table_of_statements_among_the_questions(self):
        for rows in (8, 5, 3):                  # 5: both lists wait for a 6
            with self.subTest(rows=rows):
                review = read([*numbered(self.QUESTIONS[:5]), LEGEND["en"],
                               *numbered(STATEMENTS["en"][:rows], 1, CELLS),
                               *numbered(self.QUESTIONS[5:], 6)])
                questions, table = found(review)
                self.assertEqual(questions, list(enumerate(self.QUESTIONS, 1)))
                self.assertEqual(table, list(enumerate(STATEMENTS["en"][:rows], 1)))
                self.assertEqual(review.instruments[1].title, self.QUESTIONS[4])
                self.assertEqual(review.instruments[1].schemes[0].labels[0], "never")

    def test_numbered_answers_belong_to_their_question(self):
        answers = [["less than six hours", "six to eight hours", "more than that"],
                   ["every day", "a few times a week"], ["winter", "spring", "summer", "autumn"]]
        for mark in ("{n}) ", "{n}. "):
            lines = []
            for n, question in enumerate(self.QUESTIONS, 1):
                lines.append(f"{n}. {question}")
                lines += [mark.format(n=k) + text for k, text in
                          enumerate(answers[n - 1] if n < 4 else (), 1)]
            with self.subTest(mark):
                review = read(lines)
                self.assertEqual(found(review), [list(enumerate(self.QUESTIONS, 1))])
                rows = review.instruments[0].questions
                self.assertEqual([row.question.get("options") for row in rows[:4]], [*answers, None])
                self.assertEqual(review.asides, ())

    def test_the_next_part_keeps_its_questions(self):
        """Part 1 has numbered answers under some of its questions. It waited
        for the next number, and took it from part 2 (docs D52)."""
        day = ["Why do you cook at home?", "With whom do you live?", "When do you get up?",
               "How do you go to work?", "What do you read?", "Who calls you in the evening?",
               "Where do you buy your food?", "How do you spend a free day?"]
        answers = ["every day", "a few times a week", "almost never"]
        for first in (3, 4, 6):
            for under in ((1,), (1, 2), range(1, 9)):
                lines = ["About You"]
                for n, question in enumerate(self.QUESTIONS[:first], 1):
                    lines += [f"{n}. {question}", *(f"{k}) {text}" for k, text in enumerate(
                        answers if n in under else (), 1))]
                with self.subTest(questions=first, answers_under=under):
                    review = read([*lines, "Your Day", *numbered(day)])
                    self.assertEqual(found(review), [list(enumerate(self.QUESTIONS[:first], 1)),
                                                     list(enumerate(day, 1))])
                    self.assertEqual([x.title for x in review.instruments],
                                     ["About You", "Your Day"])

    def test_the_numbers_go_on_in_the_next_part(self):
        """Statements 7 to 10 after the questions 1 to 6, one of which has a
        table under it that ends with 7: the table does not go on as 8."""
        more = ["I cook at home", "I walk in the park", "I call my parents", "I read a book"]
        review = read(["Part 1. About you", *numbered(self.QUESTIONS[:3]), LEGEND["en"],
                       *numbered(STATEMENTS["en"][:7], 1, CELLS), *numbered(self.QUESTIONS[3:6], 4),
                       "Part 2. Your rest", LEGEND["en"], *numbered(more, 7, CELLS)])
        self.assertEqual(found(review), [list(enumerate([*self.QUESTIONS[:6], *more], 1)),
                                         list(enumerate(STATEMENTS["en"][:7], 1))])

    def test_a_number_that_cannot_be_read_beside_a_list_that_waits(self):
        """Three questions wait for a 4, and in the form after them "3." is
        lost: "4." belongs to the form all the same."""
        for language in STATEMENTS:
            for tail in (CELLS, ""):
                rows = numbered(STATEMENTS[language], 1, tail)
                rows[2] = rows[2].partition(". ")[2]
                first = numbered(ABOUT[language] if tail else STATEMENTS[language][5:8])
                with self.subTest(language=language, cells=bool(tail)):
                    review = read([HEADINGS[language][0][0], *first, HEADINGS[language][0][1],
                                   LEGEND[language], *rows])
                    self.assertEqual([[n for n, _ in form] for form in found(review)],
                                     [[1, 2, 3], [1, 2, 4, 5, 6, 7, 8]])
                    unread, = review.instruments[1].evidence.unread
                    self.assertEqual((unread.number, unread.text.startswith(STATEMENTS[language][2])),
                                     (3, True))

    def test_a_question_with_cells_after_a_table(self):
        """No row without a number stands between, so none is missing: the
        questions go on."""
        lines = [*numbered(self.QUESTIONS[:3]), LEGEND["en"],
                 *numbered(STATEMENTS["en"][:2], 1, CELLS),
                 f"4. {self.QUESTIONS[3]}{CELLS}", *numbered(self.QUESTIONS[4:7], 5)]
        self.assertEqual([n for n, _ in found(read(lines))[0]], [1, 2, 3, 4, 5, 6, 7])

    def test_a_wrapped_answer_is_whole(self):
        lines = numbered(self.QUESTIONS[:4]) + ["1) I meet them at home and in the evening after",
                                                "the last lecture", "2) in the city centre"] \
            + numbered(self.QUESTIONS[4:], 5)
        row = read(lines).instruments[0].questions[3]
        self.assertEqual(row.question["options"], [
            "I meet them at home and in the evening after the last lecture", "in the city centre"])

    def test_titles_with_sentences_to_choose_from(self):
        titles = ["Tiredness", "Sleep", "Plans", "Friends"]
        for mark, first in (("{n}. ", 1), ("{n}) ", 1), ("{n}   ", 0)):
            lines = ["How I Feel in These Weeks"]
            for n, title in enumerate(titles, 1):
                lines.append(f"{n}. {title}")
                lines += [mark.format(n=k) + f"{title} is as it was {word}" for k, word in
                          enumerate(("before", "last week", "last month", "last year"), first)]
            with self.subTest(mark):
                review = read(lines)
                self.assertEqual(found(review), [list(enumerate(titles, 1))])
                self.assertTrue(all(len(row.question["options"]) == 4
                                    for row in review.instruments[0].questions))


class AnswersOfAQuestionTests(unittest.TestCase):
    """Most questions have the same numbered answers, and some have others
    (docs D52). Those got the answers of the rest, or lost their last one."""

    MARKS = ("{}) ", "{}. ", "({}) ", "{} - ")
    QUESTIONS = {
        "en": ["Do you work?", "Do you live alone?", "Do you like your studies?",
               "Do you do sports?", "Do you read books?", "Do you sleep enough?"],
        "lv": ["Vai Jūs strādājat?", "Vai Jūs dzīvojat viens?", "Vai Jums patīk studijas?",
               "Vai Jūs sportojat?", "Vai Jūs lasāt grāmatas?", "Vai Jūs guļat pietiekami?"],
        "ru": ["Работаете ли Вы?", "Живёте ли Вы один?", "Нравится ли Вам учёба?",
               "Занимаетесь ли Вы спортом?", "Читаете ли Вы книги?", "Достаточно ли Вы спите?"]}
    USUAL = {"en": ["never", "sometimes", "often"], "lv": ["nekad", "reizēm", "bieži"],
             "ru": ["никогда", "иногда", "часто"]}
    MORE = {"en": "I do not know", "lv": "nezinu", "ru": "не знаю"}
    SEX = {"en": ["male", "female"], "lv": ["vīrietis", "sieviete"], "ru": ["мужской", "женский"]}

    def read_with(self, language: str, mark: str, answers: dict) -> list[tuple[int, list]]:
        lines = []
        for n, question in enumerate(self.QUESTIONS[language], 1):
            lines.append(f"{n}. {question}")
            lines += [mark.format(k) + text for k, text in
                      enumerate(answers.get(n, self.USUAL[language]), 1)]
        review = read(lines)
        self.assertEqual(review.asides, ())
        form, = review.instruments
        self.assertEqual([row.question["prompt"] for row in form.questions],
                         self.QUESTIONS[language])
        return [(row.number, row.question.get("options")) for row in form.questions]

    def test_one_question_has_other_answers(self):
        for language, usual in self.USUAL.items():
            for name, other in (("one more", [*usual, self.MORE[language]]),
                                ("fewer", usual[:2]), ("its own", self.SEX[language])):
                for mark in self.MARKS:
                    for at in (1, 4, 6):
                        with self.subTest(language=language, answers=name, mark=mark, question=at):
                            found_ = self.read_with(language, mark, {at: other})
                            self.assertEqual(found_, [(n, other if n == at else usual)
                                                      for n in range(1, 7)])

    def test_two_sets_of_answers(self):
        more = [*self.USUAL["en"], self.MORE["en"]]
        yes_no = ["yes", "no"]
        for mark in self.MARKS:
            for name, answers in (("more, and yes or no", {1: self.SEX["en"], 3: yes_no, 5: more}),
                                  ("half of them", {2: yes_no, 4: yes_no, 6: yes_no}),
                                  ("each its own", {1: yes_no, 2: self.SEX["en"], 3: more})):
                with self.subTest(mark=mark, answers=name):
                    self.assertEqual(self.read_with("en", mark, answers),
                                     [(n, answers.get(n, self.USUAL["en"])) for n in range(1, 7)])

    def test_the_others_still_share_their_scale(self):
        lines = []
        for n, question in enumerate(self.QUESTIONS["en"], 1):
            answers = self.SEX["en"] if n == 1 else self.USUAL["en"]
            lines += [f"{n}. {question}", *(f"{k}) {text}" for k, text in enumerate(answers, 1))]
        form, = read(lines).instruments
        scale, = form.schemes
        self.assertEqual((scale.labels, scale.items), (tuple(self.USUAL["en"]), (2, 3, 4, 5, 6)))
        self.assertIsNone(form.questions[0].scheme_id)

    def test_the_words_of_a_scale_above_the_statements(self):
        """Marked as answers are, on lines of their own: they stay its words,
        also under a question that the table belongs to."""
        words = ["never", "rarely", "often", "always"]
        for mark in ("({}) ", "{} - "):
            legend = [mark.format(k) + word for k, word in enumerate(words, 1)]
            with self.subTest(mark):
                review = read([*numbered(ListsInsideAListTests.QUESTIONS[:5]), *legend,
                               *numbered(STATEMENTS["en"], 1, CELLS)])
                self.assertEqual([len(form.questions) for form in review.instruments], [5, 8])
                self.assertIsNone(review.instruments[0].questions[4].question.get("options"))


class WordTableTests(unittest.TestCase):
    HEAD = ("Statement", "Never", "Rarely", "Often", "Always")

    def table(self, rows, *, number_column=False, around=((), ())):
        import docx

        document = docx.Document()
        for text in ("Fictional rest form", *around[0]):
            document.add_paragraph(text)
        head = (("No.",) if number_column else ()) + self.HEAD
        table = document.add_table(rows=1, cols=len(head))
        for row in (head, *rows):
            cells = table.rows[0].cells if row is head else table.add_row().cells
            if len(row) == 1:                   # one cell across the table
                cells[0].merge(cells[-1]).text = row[0]
            else:
                for cell, text in zip(cells, row):
                    cell.text = text
        for text in around[1]:
            document.add_paragraph(text)
        out = io.BytesIO()
        document.save(out)
        return self.session(out.getvalue())

    def session(self, binary: bytes):
        from import_session import ImportSession

        session = ImportSession()
        session.open(binary, "form.docx")
        return session

    def rows(self, first, last, mark=""):
        texts = sd.strain_statements(12)
        return [((mark.format(n=n),) if mark.endswith("|") else ()) + (texts[n - 1], "1", "2", "3", "4")
                for n in range(first, last + 1)]

    def test_rows_that_name_the_rows_under_them(self):
        texts = sd.strain_statements(12)
        for name, row in (("one cell", ("At work",)), ("the header again", self.HEAD),
                          ("a heading with the answers", ("At work", *self.HEAD[1:])),
                          ("the sum", ("Total score of this page", "___", "___", "___", "___"))):
            with self.subTest(name):
                form = self.table([*self.rows(1, 6), row, *self.rows(7, 12)]).instrument
                self.assertEqual([r.question["prompt"] for r in form.questions], texts)
                self.assertEqual(form.schemes[0].labels, self.HEAD[1:])
                self.assertEqual(len(form.schemes[0].items), 12)

    def test_a_heading_across_the_table_names_the_questions(self):
        form = self.table([("At home",), *self.rows(1, 6), ("At work",), *self.rows(7, 12)]).instrument
        self.assertEqual([row.question["section"] for row in form.questions],
                         ["At home"] * 6 + ["At work"] * 6)
        self.assertTrue(any("names the rows under it (“At work”)" in w for w in form.warnings))

    def test_tables_among_paragraphs(self):
        questions = ListsInsideAListTests.QUESTIONS
        before, after = numbered(questions[:5]), numbered(questions[5:], 6)
        for number_column in (False, True):
            rows = [((f"{n}.",) if number_column else ()) + row
                    for n, row in enumerate(self.rows(1, 8), 1)]
            with self.subTest(number_column=number_column):
                session = self.table(rows, number_column=number_column, around=(before, after))
                self.assertEqual([[row.number for row in form.questions]
                                  for form in session.instruments],
                                 [list(range(1, 9)), list(range(1, 9))])
                self.assertEqual([row.question["prompt"] for row in session.instruments[0].questions],
                                 questions)
                self.assertEqual(session.asides, ())


class AnswerColumnsTests(unittest.TestCase):
    """The table of statements of a digital PDF."""

    def test_the_title_of_the_statements_is_no_answer(self):
        for head, labels in (("No. Statement Never Rarely Often Always", "Never"),
                             ("Nr. Apgalvojums Nekad Reti Bieži Vienmēr", "Nekad"),
                             ("№ Утверждение Никогда Редко Часто Всегда", "Никогда")):
            with self.subTest(head):
                form, = read([head, *numbered(STATEMENTS["en"], 1, CELLS)]).instruments
                self.assertEqual((form.schemes[0].labels[0], len(form.schemes[0].labels)),
                                 (labels, 4))

    def test_a_statement_in_a_narrow_column(self):
        lines = ["No. Statement Never Rarely Often Always",
                 "1. I feel rested after a night of", "sleep", "1 2 3 4",
                 "2. It is easy for me to begin my", "work", "1 2 3 4",
                 "3. I like to be with my friends 1 2 3 4",
                 "4. I get tired in the afternoon 1 2 3 4",
                 "5. How many hours do you sleep on working days in a common week?"]
        form, = found(read(lines))
        self.assertEqual([t for _, t in form[:4]], [
            "I feel rested after a night of sleep", "It is easy for me to begin my work",
            "I like to be with my friends", "I get tired in the afternoon"])

    def test_questions_after_the_table_are_no_answers(self):
        """1. to 4. of the next part are not the choices 1 to 4 again."""
        lines = ["Rest"]
        for n, text in enumerate(STATEMENTS["en"], 1):
            lines += [f"{n}. {text}", "1", "2", "3", "4"]
        lines += ["Part 3. Your day", *numbered(ListsInsideAListTests.QUESTIONS[:4])]
        first, second = found(read(lines))
        self.assertEqual(first, list(enumerate(STATEMENTS["en"], 1)))
        self.assertEqual(second, list(enumerate(ListsInsideAListTests.QUESTIONS[:4], 1)))


class LineUnderAStatementTests(unittest.TestCase):
    def test_what_is_not_its_wrapped_end(self):
        for under in ("At work", "AT WORK", "Now think about the last two weeks.",
                      "Paldies par atbildēm!"):
            with self.subTest(under):
                texts = STATEMENTS["en"][:4]
                form, = found(read([*numbered(texts), under, *numbered(STATEMENTS["en"][4:], 5)]))
                self.assertEqual(form, list(enumerate(STATEMENTS["en"], 1)))

    def test_what_cannot_be_told_is_said(self):
        """A heading under a full line: it is not taken, and the item says so."""
        lines = ["1. I often think about the many things", "that are left undone",
                 "2. I like to be with my friends in the", "late evening",
                 "3. I like to work in my garden with them", "Rest with others",
                 "4. I have time for all of my hobbies now"]
        review = read(lines)
        row = review.instruments[0].questions[2]
        self.assertEqual(row.question["prompt"], "I like to work in my garden with them")
        self.assertIn("The line “Rest with others” under this item was not taken for its text; "
                      "compare the wording with the source page.", row.notes)

    def test_what_is(self):
        """A line is full where the next word had no room."""
        lines = ["1. I often think about the things that", "I have left undone on the day before",
                 "2. I like to be with my friends in the", "late evening", "3. My days are long and full of things",
                 "4. It is a good day when I see that", "Jūsu garden is green"]
        form, = found(read(lines))
        self.assertEqual([t for _, t in form], [
            "I often think about the things that I have left undone on the day before",
            "I like to be with my friends in the late evening", "My days are long and full of things",
            "It is a good day when I see that Jūsu garden is green"])

    def test_a_place_to_write_ends_a_question(self):
        form, = found(read(["1. The city that you live in: ______", "mark how often this is so",
                            *numbered(STATEMENTS["en"], 2)]))
        self.assertEqual(form[0][1], "The city that you live in: ______")


class NothingIsLostTests(unittest.TestCase):
    def test_a_document_with_one_list_stays_as_it_is(self):
        from form_parts import arrange
        from scientific_survey_import import (
            _closes, _has_cells, _reference_like, _scale_or_legend_line, _title_line,
        )
        from form_parts import Reading

        reading = Reading(_reference_like, _has_cells, _title_line, _scale_or_legend_line, _closes)
        lines = [(1, line) for line in ["My Rest", LEGEND["en"], *ListsBesideAFormTests.ITEMS,
                                        "Thank you!"]]
        self.assertEqual(arrange(lines, reading), lines)
        steps = [(1, line) for line in STEPS]
        arranged = arrange(steps + lines, reading)
        self.assertEqual(arranged, steps + lines, "every line is there, in its order")
        self.assertEqual([type(line) for _, line in arranged[:3]], [AsideLine] * 3)
        about = [(1, line) for line in numbered(ABOUT["en"])]
        self.assertEqual([type(line) for _, line in arrange(about + lines, reading)].count(PartStart), 1)

    def test_a_document_of_many_lists_has_not_too_many_forms(self):
        lists = [f"{n}. Some words about the matter {k}" for k in range(300) for n in (1, 2, 3)]
        form = [f"{n}. {text}{CELLS}" for n, text in enumerate(STATEMENTS["en"], 1)]
        review = read([*lists, "My Rest", LEGEND["en"], *form])
        self.assertEqual(found(review), [list(enumerate(STATEMENTS["en"], 1))])
        self.assertEqual(len(review.asides), 500, "the first of them are listed")
        self.assertEqual(len(read(lists).instruments), 40)

    def test_questionnaires_put_together_at_random(self):
        """Every item is read under its number, whatever stands around it."""
        chance = random.Random(51)
        for turn in range(60):
            language = chance.choice(("en", "lv", "ru"))
            texts = chance.sample(STATEMENTS[language], 8)
            above, below = chance.choice(HEADINGS[language])
            tail, first = chance.choice((CELLS, "")), chance.choice((1, 4))
            table = chance.random() < 0.5
            questions = [t.replace("?", f" {turn}?") for t in ListsInsideAListTests.QUESTIONS]
            lines = [*(STEPS if above == "" and first == 1 and tail else []), *filter(None, [above]),
                     *numbered(ABOUT[language]), *filter(None, [below]), LEGEND[language],
                     *numbered(texts, first, tail), "Your Day"]
            lines += [*numbered(questions[:4]), *numbered(STATEMENTS[language][:6], 1, CELLS),
                      *numbered(questions[4:], 5)] if table else numbered(questions)
            review = read(lines)
            with self.subTest(turn=turn, lines=lines):
                read_as = {(n, bare(t)) for form in found(review) for n, t in form}
                for n, text in [*enumerate(ABOUT[language], 1), *enumerate(texts, first),
                                *enumerate(questions, 1)]:
                    self.assertIn((n, bare(text)), read_as)
                self.assertTrue({t for _, t in review.asides} <= set(STEPS))

    def test_a_table_without_numbers_is_reported(self):
        """Its rows cannot be read yet, and that is said."""
        rows = [text + CELLS for text in STATEMENTS["en"]]
        review = read([*numbered(ABOUT["en"]), "Part 2. Your rest", LEGEND["en"], *rows,
                       "Thank you!"])
        self.assertEqual([len(form) for form in found(review)], [3])
        self.assertEqual([t for _, t in review.asides], [" ".join(row.split()) for row in rows])

    def test_the_header_of_such_a_table_is_not_for_the_questions_after_it(self):
        questions = ListsInsideAListTests.QUESTIONS
        rows = ["Statement Never Rarely Often Always", *(t + CELLS for t in STATEMENTS["en"])]
        for lines in ([*numbered(questions[:4]), *rows, *numbered(questions[4:], 5)],
                      [*numbered(ABOUT["en"]), "Part 2. Your rest", *rows, "Part 3. Your day",
                       *numbered(questions)],
                      [*rows, "Part 2. Your day", *numbered(questions)]):
            with self.subTest(lines=lines[:4]):
                review = read(lines)
                self.assertEqual([form.schemes for form in review.instruments],
                                 [()] * len(review.instruments))
                self.assertEqual(len(review.asides), 8)

    def test_a_line_without_a_place_is_reported(self):
        lines = [*numbered(STATEMENTS["en"], 1, CELLS), "57. A lonely statement in a far place",
                 "2.1. Statements that are numbered in two levels", "2.2. Another of these statements"]
        review = read(lines)
        self.assertEqual([len(form) for form in found(review)], [8])
        self.assertEqual([t for _, t in review.asides], lines[8:])


if __name__ == "__main__":
    unittest.main()
