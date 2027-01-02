"""What a document says about scoring is shown where the scale is confirmed
(docs D53). The items that it names as reverse-keyed are proposed, never
applied: the researcher confirms them. Invented wording only."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import flet as ft  # noqa: E402

import table_questionnaires as tq  # noqa: E402
from import_session import ImportSession, flags_of  # noqa: E402
from item_levels import numbers_text  # noqa: E402
from scoring_evidence import reverse_items_said  # noqa: E402
from workspace_harness import Workspace  # noqa: E402

SAID = {
    "en": ("Reverse-scored items: 2, 4", "Reverse items: 2 and 4", "Reverse-keyed: 2, 4.",
           "Items to be reversed: 2; 4", "Items 2 and 4 are reverse-scored.",
           "Items 2 and 4 are scored in reverse.", "Reverse-coded items (R): 2, 4"),
    "lv": ("Apgriezti vērtējamie jautājumi: 2, 4", "Apgrieztie jautājumi: 2 un 4",
           "2. un 4. jautājums tiek vērtēts apgriezti.", "Jautājumus 2 un 4 vērtē apgriezti.",
           "Apgalvojumi 2 un 4 ir apgriezti."),
    "ru": ("Обратные пункты: 2, 4", "Обратные вопросы: 2 и 4", "Пункты 2 и 4 – обратные.",
           "Пункты 2 и 4 оцениваются в обратном порядке.", "2-й и 4-й вопросы обратные.",
           "Обратный подсчёт баллов: 2, 4"),
}
OTHER = ("Items 2 and 4 are not reverse-scored.", "Пункты 2 и 4 не обратные.",
         "Jautājumi 2 un 4 nav apgriezti.", "Обратная сторона листа: 2",
         "Fill in the reverse side of sheet 2.", "Ответы на обратной стороне, страница 4",
         "Lapas otrā pusē ir 4 jautājumi.", "I walk to work", "Calm: items 2, 4", "",
         "Items 2 and 4 are answered on the reverse of the page 7, please turn it over now")


class SentenceTests(unittest.TestCase):
    def test_the_items_that_a_sentence_names(self):
        for language, lines in SAID.items():
            for line in lines:
                with self.subTest(line):
                    self.assertEqual(reverse_items_said(line), (2, 4))
        self.assertEqual(reverse_items_said("Reverse-scored items: 2, 5-7 and 11"), (2, 5, 6, 7, 11))
        self.assertEqual(reverse_items_said("Обратные пункты: № 3–5."), (3, 4, 5))

    def test_a_line_that_names_none(self):
        for line in OTHER:
            with self.subTest(line):
                self.assertEqual(reverse_items_said(line), ())


class DocumentTests(unittest.TestCase):
    def open(self, language: str, *lines: str, make=tq.as_docx, name="form.docx", numbers=True):
        session = ImportSession()
        session.open(make([tq.Block("title", tq.TITLES[language]),
                           tq.table(language, numbers=numbers),
                           *(tq.Block("text", line) for line in lines)]), name)
        return session

    def test_they_are_proposed_and_not_applied(self):
        for language, lines in SAID.items():
            for line, make, name in ((lines[0], tq.as_docx, "form.docx"),
                                     (lines[-1], tq.as_pdf, "form.pdf")):
                with self.subTest(line=line, name=name):
                    session = self.open(language, line, make=make, name=name)
                    form = session.instrument
                    self.assertEqual(len(form.questions), 12)
                    self.assertEqual(form.schemes[0].reverse_items, (2, 4))
                    self.assertIn(line.rstrip("."), form.schemes[0].reverse_evidence)
                    self.assertFalse(form.schemes[0].reverse_confirmed)
                    self.assertFalse([q for q in form.questions if q.question.get("reverse_scored")])

    def test_numbers_of_two_levels_as_the_document_has_them(self):
        for language, line in (("en", "Reverse-scored items: 1.2, 2.1"),
                               ("lv", "Apgrieztie jautājumi: 1.2 un 2.1"),
                               ("ru", "Пункты 1.2 и 2.1 обратные.")):
            texts, session = tq.STATEMENTS[language], ImportSession()
            session.open(tq.as_docx([tq.Block("title", tq.TITLES[language]), *(
                tq.Block("text", f"{1 + k // 4}.{1 + k % 4}. {texts[k]}   1   2   3   4")
                for k in range(8)), tq.Block("text", line)]), "form.docx")
            form = session.instrument
            with self.subTest(line):
                self.assertEqual(numbers_text(form.questions, form.schemes[0].reverse_items),
                                 "1.2, 2.1")

    def test_items_that_the_form_does_not_have_are_not_proposed(self):
        form = self.open("ru", "Обратные пункты: 2, 40").instrument
        self.assertEqual(form.schemes[0].reverse_items, ())

    def test_the_sentence_is_no_item_and_no_part_of_one(self):
        for language, line in (("lv", SAID["lv"][2]), ("ru", SAID["ru"][0]), ("en", SAID["en"][0])):
            with self.subTest(line):
                form = self.open(language, line, make=tq.as_pdf, name="form.pdf").instrument
                self.assertEqual([q.question["prompt"] for q in form.questions],
                                 list(tq.STATEMENTS[language]))
                self.assertEqual(flags_of(form), [], "the program knows what the line is")


class PageTests(unittest.TestCase):
    def page(self, language: str, *lines: str) -> Workspace:
        ws = Workspace(language=language)
        self.addCleanup(ws.close)
        page = ws.app.pages["import"]
        ws.app.navigate("import")
        ws.run(page.open_bytes(tq.as_pdf([tq.Block("title", tq.TITLES[language]),
                                          tq.table(language, numbers=True),
                                          *(tq.Block("text", line) for line in lines)]), "form.pdf"))
        ws.click("imp-step-scale")
        return ws

    def said(self, ws) -> list[str]:
        return [c.value for c in ws.controls(ws.find("imp-scoring"))
                if isinstance(c, ft.Text) and c.value]

    def test_what_the_document_says_stands_over_the_scale(self):
        extra = {"en": "Calm (items 1, 3 and 5, mean of the 3 marked codes)",
                 "lv": "Kopvērtējumu iegūst, saskaitot visus punktus.",
                 "ru": "Общий балл равен сумме баллов по всем пунктам."}
        for language in SAID:
            with self.subTest(language):
                ws = self.page(language, SAID[language][0], extra[language])
                texts = self.said(ws)
                self.assertTrue(any(SAID[language][0] in x for x in texts), texts)
                self.assertTrue(any(extra[language] in x for x in texts), texts)
                self.assertIn(ws.app.t("imp.scoring.hint"), texts)
                field = next(c for c in ws.controls() if isinstance(c, ft.TextField)
                             and c.label == ws.app.t("imp.reverse_items"))
                self.assertEqual(field.value, "2, 4")

    def test_a_document_that_says_nothing_has_no_such_card(self):
        ws = self.page("en")
        self.assertFalse(ws.find_all("imp-scoring"))

    def test_only_the_confirmation_makes_them_reverse_keyed(self):
        ws = self.page("ru", SAID["ru"][0])
        page = ws.app.pages["import"]
        ws.click("imp-step-confirm")
        for key in ("version", "rights", "items"):
            ws.check(f"imp-check-{key}")
        for confirmed, marked in ((False, []), (True, [2, 4])):
            page.apply_scale("s1", numeric=True, reverse=confirmed)
            draft = page.session.draft()
            self.assertEqual([n for n, q in enumerate(draft, 1) if q["reverse_scored"]], marked)

    def test_a_line_leads_to_its_page(self):
        ws = self.page("en", SAID["en"][0])
        page = ws.app.pages["import"]
        page.page_number = 1
        ws.click("imp-scoring-0")
        self.assertEqual(page.page_number, page.session.instrument.evidence.scoring_statements[0].page)


if __name__ == "__main__":
    unittest.main()
