"""The headings of a document's forms and its title (docs D52). Every text is
invented."""

from dataclasses import replace
import io
import json
from pathlib import Path
import sys
import unittest

import docx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import form_titles  # noqa: E402
from form_parts import PartHeading  # noqa: E402
from import_session import ImportSession  # noqa: E402
from scientific_survey_import import (  # noqa: E402
    is_title_line, named_by_its_file, parse_scientific_lines,
)

CELLS = "   1   2   3   4"
ABOUT = {"en": ["1. Your age in full years: ______", "2. Do you work beside your studies?"],
         "lv": ["1. Jūsu vecums pilnos gados: ______", "2. Vai Jūs strādājat studiju laikā?"],
         "ru": ["1. Ваш возраст полных лет: ______", "2. Работаете ли Вы во время учёбы?"]}
STATEMENTS = {"en": ["I sleep well before an exam", "My friends ask how I feel",
                     "I plan the week on Sunday", "I walk home after lectures"],
              "lv": ["Es labi guļu pirms eksāmena", "Draugi jautā, kā man klājas",
                     "Es plānoju nedēļu svētdien", "Es eju mājās kājām"],
              "ru": ["Я хорошо сплю перед экзаменом", "Друзья спрашивают, как у меня дела",
                     "Я планирую неделю в воскресенье", "Я иду домой пешком"]}
LEGEND = {"en": "1 = never   2 = rarely   3 = often   4 = always",
          "lv": "1 = nekad   2 = reti   3 = bieži   4 = vienmēr",
          "ru": "1 = никогда   2 = редко   3 = часто   4 = всегда"}
TITLES = {"en": ("Survey of the days of students", "General information", "Statements about rest"),
          "lv": ("Aptauja par studentu dienām", "Vispārīga informācija", "Apgalvojumi par atpūtu"),
          "ru": ("Опрос о днях студентов", "Общие сведения", "Утверждения об отдыхе")}


def read(lines, name="file"):
    return parse_scientific_lines([(1, line) for line in lines], name)


def rows(language, tail=CELLS):
    return [f"{n}. {text}{tail}" for n, text in enumerate(STATEMENTS[language], 1)]


class PlainHeadingTests(unittest.TestCase):
    def test_headings_in_three_languages(self):
        for line in ("Опрос об отдыхе студентов", "Общие сведения", "Вопросы о Вашем дне",
                     "Vispārīga informācija", "Demogrāfiskie dati", "Jautājumi par dienu",
                     "General information", "About you", "Items of daily life", "ANKETA",
                     "Aptauja", "Stresa novērtējuma skala"):
            self.assertTrue(form_titles.is_plain_heading(line), line)

    def test_lines_that_name_nothing(self):
        for line in ("Šī ir izdomāta aptauja.", "Jūsu dzimums:", "Vai Jūs strādājat?",
                     "Es zvanu draugiem vakarā   1   2   3   4",
                     "1. Par Jums", "Vecums ______", "Nē", "а", "на все вопросы",
                     # They say what to do, or are about the answers.
                     "Отметьте один вариант", "Izvēlieties vienu atbildi", "Choose one answer",
                     "Atbilžu varianti", "Варианты ответа", "Response options",
                     # The first row of a table.
                     "№ Утверждение Никогд", "Nr. Apgalvojums Nekad", "No. Statement Never",
                     "Apgalvojums Nekad", "Утверждение Никогд",
                     # A word of a table, over "agree".
                     "Strongly", "Pilnīgi"):
            self.assertFalse(form_titles.is_plain_heading(line), line)

    def test_a_line_that_is_a_part_of_another(self):
        self.assertFalse(form_titles.is_plain_heading("Survey of the days", below="of students"))
        above = "This is an invented survey for the students of all the faculties of the city of"
        self.assertFalse(form_titles.is_plain_heading("Riga and Liepaja", above))
        self.assertTrue(form_titles.is_plain_heading("Riga and Liepaja", above + " Riga."))


class HeadingAboveTests(unittest.TestCase):
    LINES = ["SYNTHETIC REST INVENTORY", "Vispārīga informācija", "1. Jūsu vecums: ____"]

    def above(self, lines=None, **how):
        return form_titles.heading_above(lines or self.LINES, is_title_line, **how)

    def test_one_form_keeps_what_is_certainly_a_title(self):
        self.assertEqual(self.above(), "SYNTHETIC REST INVENTORY")

    def test_one_of_several_forms_has_the_nearest(self):
        self.assertEqual(self.above(nearest=True), "Vispārīga informācija")
        self.assertEqual(self.above([PartHeading("2. daļa. Atpūta"), "1. Es"], nearest=True),
                         "2. daļa. Atpūta")

    def test_what_stands_under_the_head_of_a_table_names_some_rows_only(self):
        lines = ["Apgalvojumi par atpūtu", "Atpūta mājās", "1. Es labi guļu"]
        self.assertEqual(self.above(lines, nearest=True, table=1), "Apgalvojumi par atpūtu")
        self.assertEqual(self.above(lines[1:], nearest=True, table=0), "")


class DocumentTests(unittest.TestCase):
    def test_every_part_has_the_heading_above_it(self):
        for language, (title, first, second) in TITLES.items():
            with self.subTest(language=language):
                review = read([title, first, *ABOUT[language], second, LEGEND[language],
                               *rows(language)])
                self.assertEqual(review.title, title)
                self.assertEqual([form.title for form in review.instruments], [first, second])
                self.assertEqual([len(form.questions) for form in review.instruments], [2, 4])

    def test_a_heading_under_answer_cells(self):
        """The statement above it is complete: its answers stand at its end."""
        for heading in ("Apgalvojumi par darbu", "2. Jūsu darbs", "II daļa. Jūsu darbs"):
            with self.subTest(heading=heading):
                lines = ["1. Jūsu atpūta"] if heading.startswith("2.") else []
                review = read([*lines, *rows("lv"), heading, LEGEND["lv"],
                               *[row.replace("Es ", "Mēs ") for row in rows("lv")]])
                self.assertEqual(review.instruments[1].title, heading)
                self.assertEqual([len(form.questions) for form in review.instruments], [4, 4])

    def test_the_first_row_of_a_table_is_no_title(self):
        """A narrow column of a PDF had broken its last word."""
        review = read(["Опрос о днях студентов", "Часть 1. Общие сведения", *ABOUT["ru"],
                       "Часть 2. Утверждения об отдыхе", "№ Утверждение Никогд", "а",
                       *rows("ru")])
        self.assertEqual([form.title for form in review.instruments],
                         ["Часть 1. Общие сведения", "Часть 2. Утверждения об отдыхе"])

    def test_the_name_of_a_university_is_not_the_title(self):
        review = read(["Latvijas Universitāte", "Psiholoģijas fakultāte",
                       "Aptauja par studentu dienām", "Šī ir izdomāta aptauja.", *rows("lv")])
        self.assertEqual((review.title, review.instruments[0].title),
                         ("Aptauja par studentu dienām",) * 2)
        scale = read(["Riga Technical University", "University Stress Scale", *rows("en")])
        self.assertEqual(scale.instruments[0].title, "University Stress Scale")

    def test_the_heading_of_the_first_part_is_not_the_title(self):
        """A document can begin with "About you". The parts taken together
        have the name of the file then, and the first page its heading."""
        for first, rest, title in (
                ("Par Jums", "Jūsu atpūta", ""),
                ("Stresa anketa", "Miega anketa", ""),              # each part is called so
                ("Aptauja par studentu dienām", "Jūsu atpūta", "Aptauja par studentu dienām")):
            with self.subTest(first=first):
                review = read([first, *ABOUT["lv"], rest, LEGEND["lv"], *rows("lv")])
                self.assertEqual([form.title for form in review.instruments], [first, rest])
                self.assertEqual(review.title, title)
        introduction = ["Cienījamie studenti! Šī ir izdomāta anketa.",
                        "Atbildes ir anonīmas un paliek pie pētnieka."]
        review = read(["Studentu atpūta", *introduction, *ABOUT["lv"], "Jūsu miegs",
                       LEGEND["lv"], *rows("lv")])
        self.assertEqual(review.title, "Studentu atpūta", "an introduction stands under it")
        self.assertEqual(read(["Par Jums", *ABOUT["lv"]]).title, "Par Jums", "the only form")

    def test_a_file_that_is_called_questionnaire(self):
        """A part without a heading has the name of the file: "anketa — part
        2" does not say that the parts are questionnaires of their own."""
        review = read(["Studentu anketa", *ABOUT["lv"], *rows("lv")], "anketa.docx")
        self.assertEqual(([form.title for form in review.instruments], review.title),
                         (["Studentu anketa", "anketa — part 2"], "Studentu anketa"))

    def test_a_title_above_a_heading_that_begins_with_a_number(self):
        review = read(["Studentu anketa", "1. bloks", *ABOUT["lv"], "2. bloks", LEGEND["lv"],
                       *rows("lv")])
        self.assertEqual(([form.title for form in review.instruments], review.title),
                         (["1. bloks", "2. bloks"], "Studentu anketa"))

    def test_a_heading_with_a_colon(self):
        for language, (title, about, rest) in TITLES.items():
            with self.subTest(language=language):
                review = read([title, about + ":", *ABOUT[language], rest + ":", LEGEND[language],
                               *rows(language)])
                self.assertEqual([form.title for form in review.instruments], [about, rest])
                self.assertEqual(review.title, title)

    def test_what_else_has_a_colon(self):
        """A field to fill in, what is said about the answers, and what to do
        name no part. The beginning of the statements is worth a page title."""
        for line, title in (("Jūsu dzimums:", ""), ("Ваш пол:", ""), ("Your age:", ""),
                            ("Vērtējuma skala:", ""), ("Atbilžu varianti:", ""),
                            ("Lūdzu, novērtējiet apgalvojumus:", ""), ("Vecums:", ""),
                            ("Cik bieži pēdējā mēneša laikā:", "Cik bieži pēdējā mēneša laikā")):
            with self.subTest(line=line):
                review = read(["Par Jums", *ABOUT["lv"], line, LEGEND["lv"], *rows("lv")])
                self.assertEqual(review.instruments[1].title, title or "file — part 2")
        review = read(["Jūsu miegs", "Cik bieži pēdējā mēneša laikā:", *ABOUT["lv"], "Jūsu diena",
                       LEGEND["lv"], *rows("lv")])
        self.assertEqual(review.instruments[0].title, "Jūsu miegs", "the heading goes first")

    def test_without_a_heading_the_form_has_the_name_of_the_file(self):
        review = read([*ABOUT["lv"], LEGEND["lv"], *rows("lv")], "anketa.pdf")
        titles = [form.title for form in review.instruments]
        self.assertEqual((review.title, titles), ("", ["anketa", "anketa — part 2"]))
        self.assertTrue(all(named_by_its_file(title, "anketa.pdf") for title in titles))
        self.assertFalse(named_by_its_file("Vispārīga informācija", "anketa.pdf"))


class StepsUnderANameTests(unittest.TestCase):
    """The steps of an instruction under the name of a part are no questions,
    and the name is that of the form after them."""

    STEPS = {
        "en": ["Read every statement carefully.", "Circle one number in every row.",
               "Do not think for too long.", "Do not leave out any statement.",
               "Answer as you feel today."],
        "lv": ["Izlasiet katru apgalvojumu.", "Apvelciet vienu skaitli katrā rindā.",
               "Nedomājiet pārāk ilgi.", "Neizlaidiet nevienu apgalvojumu.",
               "Atbildiet tā, kā jūtaties šodien."],
        "ru": ["Прочитайте каждое утверждение.", "Обведите одно число в каждой строке.",
               "Не задумывайтесь надолго.", "Не пропускайте ни одного утверждения.",
               "Отвечайте так, как чувствуете сегодня."]}
    PARTS = {"en": ("Part 1. About you", "Part 2. Your rest"),
             "lv": ("1. daļa. Par Jums", "2. daļa. Jūsu atpūta"),
             "ru": ("Часть 1. О Вас", "Часть 2. Ваш отдых")}

    def test_in_three_languages(self):
        for language, texts in self.STEPS.items():
            title, *plain = TITLES[language]
            for about, rest in (self.PARTS[language], plain):
                for many in (1, 2, 3, 5):
                    steps = [f"{n}. {text}" for n, text in enumerate(texts[:many], 1)]
                    for above in ([*steps, LEGEND[language]], [LEGEND[language], *steps], steps):
                        with self.subTest(name=rest, steps=many, first=above[0]):
                            review = read([title, about, *ABOUT[language], rest, *above,
                                           *rows(language)])
                            self.assertEqual([len(x.questions) for x in review.instruments], [2, 4])
                            self.assertEqual([x.title for x in review.instruments], [about, rest])
                            self.assertEqual([t for _, t in review.asides], steps)
                            self.assertEqual(review.asides_after, (1,) * many)

    def test_questions_that_say_how_to_answer_them(self):
        questions = ["Jūsu dzimums (viena atbilde)", "Jūsu izglītība (viena atbilde)",
                     "Jūsu nodarbošanās (iespējamas vairākas atbildes)"]
        hints = ["Jūsu dzimums. Izvēlieties vienu atbildi", "Jūsu darbs. Izvēlieties vienu atbildi",
                 "Jūsu mājas. Izvēlieties vienu atbildi"]
        for name, texts, answers in (("in brackets", questions, []),
                                     ("with answers", hints, ["☐ pirmā", "☐ otrā"])):
            with self.subTest(name):
                lines = [line for n, text in enumerate(texts, 1)
                         for line in (f"{n}. {text}", *answers)]
                review = read(["1. daļa. Par Jums", *lines, "2. daļa. Jūsu atpūta", LEGEND["lv"],
                               *rows("lv")])
                self.assertEqual([len(x.questions) for x in review.instruments], [3, 4])
                self.assertEqual(review.asides, ())

    def test_the_part_that_a_line_in_no_form_stands_in(self):
        """The researcher can add it to that part."""
        about, rest = self.PARTS["lv"]
        missed = f"9. Es zvanu draugiem vakarā{CELLS}"
        without = [f"{text}{CELLS}" for text in ("Es lasu grāmatu gultā", "Es klausos mūziku",
                                                 "Es zvanu draugiem vakarā")]
        for name, before, after in (("a number that does not follow", [], [missed]),
                                    ("rows without numbers, before", without, []),
                                    ("rows without numbers, after", [], without)):
            with self.subTest(name):
                review = read([about, *ABOUT["lv"], rest, LEGEND["lv"], *before, *rows("lv"),
                               *after, "3. daļa. Jūsu diena", *ABOUT["lv"]])
                self.assertEqual([x.title for x in review.instruments],
                                 [about, rest, "3. daļa. Jūsu diena"])
                self.assertEqual(review.asides_after, (1,) * len([*before, *after]))


class WordTests(unittest.TestCase):
    def forms(self, *headings, style=True):
        """Questions, and a table whose rows have headings of their own."""
        document = docx.Document()
        document.add_heading("Aptauja par studentu dienām", 0)
        document.add_paragraph("Šī ir izdomāta aptauja.")
        for line in ([headings[0]] if headings else []) + ABOUT["lv"]:
            document.add_paragraph(line, style="Heading 1" if style and line in headings else None)
        if headings:
            document.add_paragraph(headings[1], style="Heading 1" if style else None)
        document.add_paragraph("Novērtējiet katru apgalvojumu.")
        table = document.add_table(rows=1, cols=6)
        for cell, text in zip(table.rows[0].cells,
                              ["Nr.", "Apgalvojums", "Nekad", "Reti", "Bieži", "Vienmēr"]):
            cell.text = text
        for number, text in enumerate(STATEMENTS["lv"], 1):
            if number in (1, 3):
                row = table.add_row().cells
                row[0].merge(row[-1]).text = {1: "Atpūta mājās", 3: "Atpūta ar citiem"}[number]
            for cell, value in zip(table.add_row().cells, [f"{number}.", text, "☐", "☐", "☐", "☐"]):
                cell.text = value
        out = io.BytesIO()
        document.save(out)
        session = ImportSession()
        session.open(out.getvalue(), "anketa.docx")
        return session

    def test_a_part_begins_with_its_own_heading(self):
        """It began under it, with the heading of the first rows: the name of
        the part and the head of its table went to the part before."""
        for style in (True, False):
            with self.subTest(style=style):
                forms = self.forms("1. daļa. Par Jums", "2. daļa. Par atpūtu", style=style)
                self.assertEqual([form.title for form in forms.instruments],
                                 ["1. daļa. Par Jums", "2. daļa. Par atpūtu"])
                self.assertEqual([row.question["section"] for row in forms.instruments[1].questions],
                                 ["Atpūta mājās"] * 2 + ["Atpūta ar citiem"] * 2)
                self.assertEqual(forms.instruments[1].schemes[0].labels,
                                 ("Nekad", "Reti", "Bieži", "Vienmēr"))

    def test_the_title_of_the_document_is_not_taken_for_a_later_part(self):
        titles = [form.title for form in self.forms().instruments]
        self.assertEqual(titles, ["Aptauja par studentu dienām", "anketa — part 2"])


class SavedReviewTests(unittest.TestCase):
    def test_a_review_from_before_the_heading_was_recognised(self):
        """The title is a part of what a saved review is known by. One that
        was kept under the name of the file goes on under the heading."""
        from import_review import form_fingerprint
        from workspace_harness import Workspace

        ws = Workspace(language="lv")
        self.addCleanup(ws.close)
        page = ws.app.pages["import"]
        document = docx.Document()
        for line in ("Vispārīga informācija", *ABOUT["lv"]):
            document.add_paragraph(line)
        out = io.BytesIO()
        document.save(out)
        ws.app.navigate("import")
        ws.run(page.open_bytes(out.getvalue(), "anketa.docx"))
        page.session.checks["rights"] = True
        page.selected = 0
        page._wording("Jūsu vecums")
        path = page.store.path(page.sha)
        former = replace(page.original.instruments[0], title="anketa")
        data = json.loads(path.read_text(encoding="utf-8"))
        data["forms"]["0"].update(title="anketa", fingerprint=form_fingerprint(former))
        path.write_text(json.dumps(data), encoding="utf-8")
        ws.run(page.open_bytes(out.getvalue(), "anketa.docx"))
        self.assertFalse(page.restore_partial)
        self.assertEqual(page.session.instrument.title, "Vispārīga informācija")
        self.assertEqual(page.session.instrument.questions[0].question["prompt"], "Jūsu vecums")
        self.assertTrue(page.session.checks["rights"])
        data["forms"]["0"]["fingerprint"] = "0" * 64
        path.write_text(json.dumps(data), encoding="utf-8")
        ws.run(page.open_bytes(out.getvalue(), "anketa.docx"))
        self.assertTrue(page.restore_partial, "another reading is not restored")


if __name__ == "__main__":
    unittest.main()
