"""From a document to a questionnaire: every item is accounted for (docs D53).

Three ordinary questions without numbers and eight statements in a table, with
a line that the program takes for a ninth: the questionnaire has exactly the
eleven, and every place that counts them says the same. That the program has
no note on an item is never shown as a check. Invented wording only.
"""

from __future__ import annotations

import json
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import flet as ft  # noqa: E402
import questionnaire_drafts as drafts  # noqa: E402
import questionnaire_file as qf  # noqa: E402
import survey_storage as store  # noqa: E402
import table_questionnaires as tq  # noqa: E402
from added_items import add_item, add_plain, is_added, missing_numbers, plain_left, remove_item  # noqa: E402
from dropped_items import drop_item, put_back  # noqa: E402
from import_session import ImportSession  # noqa: E402
from item_levels import (  # noqa: E402
    NO_NUMBER, in_words, missing_name, numbers_from, numbers_text, shown_number,
)
from plain_questions import option_line, printed_choices, questions_of  # noqa: E402
from scientific_survey_import import parse_scientific_lines  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_text import T, t  # noqa: E402

ASKED = {"en": ("Your age: ______ years", "Your gender: □ female □ male □ other",
                "What do you study? ____________"),
         "lv": ("Jūsu vecums: ______ gadi", "Jūsu dzimums: □ sieviete □ vīrietis □ cits",
                "Kurā fakultātē Jūs studējat? ____________"),
         "ru": ("Ваш возраст: ______ лет", "Ваш пол: □ женский □ мужской □ другой",
                "На каком факультете Вы учитесь? ____________")}
THANKS = {"en": "Thank you all very much", "lv": "Liels paldies par Jūsu laiku",
          "ru": "Большое спасибо за Ваше время"}
CELLS = "   1   2   3   4"


def form(language: str, *, numbers: bool = False) -> list[tq.Block]:
    """Three questions without numbers, and a table of eight statements whose
    last row is none."""
    return [tq.Block("title", tq.TITLES[language]), *(tq.Block("text", x) for x in ASKED[language]),
            tq.table(language, rows=[*tq.STATEMENTS[language][:8], THANKS[language]], numbers=numbers)]


def intended(language: str) -> list[tuple[str, tuple[str, ...]]]:
    """The wording of the eleven questions and their answers."""
    gender, *options = [x.strip() for x in ASKED[language][1].split("□")]
    return [(ASKED[language][0], ()), (gender, tuple(options)), (ASKED[language][2], ()),
            *((text, tq.LABELS[language]) for text in tq.STATEMENTS[language][:8])]


def answers(question: dict) -> tuple[str, ...]:
    return tuple(question.get("options") or (question.get("value_labels") or {}).values())


class Page(unittest.TestCase):
    language = "ru"

    def start(self, language: str | None = None) -> Workspace:
        self.ws = Workspace(language=language or self.language)
        self.addCleanup(self.ws.close)
        self.page = self.ws.app.pages["import"]
        self.ws.app.navigate("import")
        return self.ws

    def open(self, binary: bytes, name: str) -> None:
        self.ws.run(self.page.open_bytes(binary, name))

    def said(self, data: str, ws: Workspace | None = None) -> str:
        ws = ws or self.ws
        return " ".join(c.value for c in ws.controls(ws.find(data))
                        if isinstance(c, ft.Text) and isinstance(c.value, str)).strip()

    def shown(self) -> list[str]:
        """The rows of the list as they stand on the screen."""
        return [c.data for c in self.ws.controls() if isinstance(getattr(c, "data", None), str)
                and c.data.rpartition("-")[0] in ("imp-item", "imp-plain", "imp-gap", "imp-dropped")]

    def summed(self) -> dict[str, int]:
        """The counts on the confirmation, by their names."""
        found = {}
        for control in self.ws.controls():
            data = getattr(control, "data", None)
            if isinstance(data, str) and data.startswith("imp-sum-"):
                found[data.removeprefix("imp-sum-")] = next(
                    int(x.value) for x in self.ws.controls(control)
                    if isinstance(x, ft.Text) and str(x.value).isdigit())
        return found


class ElevenQuestionsTests(Page):
    def journey(self, language: str, binary: bytes, name: str, *, numbers: bool) -> None:
        """All the way: what is read, taken, left out, confirmed, drafted,
        saved, published, sent as a file and opened on another computer."""
        ws = self.start(language)
        page = self.page
        self.open(binary, name)
        session = page.session
        self.assertEqual([len(x.questions) for x in session.instruments], [9])
        self.assertEqual(session.instrument.title, tq.TITLES[language], "and none of them is its title")
        self.assertEqual([x.text for x in session.review.plain], list(ASKED[language]),
                         "no question of the document is lost without a word")
        ws.click("imp-plain-all-0")
        self.assertEqual(page.step, "items")
        ws.click("imp-item-11")
        self.assertIn(THANKS[language], session.instrument.questions[page.selected].question["prompt"])
        ws.click("imp-drop")
        rows = session.instrument.questions
        self.assertEqual([(r.question["prompt"], answers(r.question)) for r in rows], intended(language))
        self.assertEqual([shown_number(r) for r in rows],
                         [*[NO_NUMBER] * 3, *map(str, range(1, 9))] if numbers else
                         [str(k) for k in range(1, 12)])
        page.apply_scale("s1")
        ws.click("imp-step-confirm")
        self.assertEqual(self.summed(), {
            "read": 9, "left_out": 1, "added": 3, "taken": 11, "compared": 0, "not_compared": 11,
            "to_check": 3})
        self.assertIn(ASKED[language][0], self.said("imp-ends-first-0"))
        self.assertIn(tq.STATEMENTS[language][7], self.said("imp-ends-last-0"))
        for key in ("version", "rights", "items"):
            ws.check(f"imp-check-{key}")
        for index in range(5):                  # three that were added, and two others
            session.mark_reviewed(index)
        page._changed()
        self.assertEqual({k: v for k, v in self.summed().items() if k in ("compared", "not_compared")},
                         {"compared": 5, "not_compared": 6})
        ws.click("imp-create-draft")

        builder = ws.app.pages["questionnaires"]
        record = {"read": 9, "left_out": 1, "added": 3, "taken": 11, "compared": 5, "not_compared": 6,
                  "absent": 0, "not_taken": 0}
        self.assertEqual([(q["prompt"], answers(q)) for q in builder.draft], intended(language))
        self.assertEqual(builder.about["source"]["items"], record)
        builder.selected = None
        ws.app.render()
        self.assertEqual(self.said("q-origin-items"), t(language, "q.origin.items", **{
            name: record[name] for name in ("read", "left_out", "added", "taken", "compared")}))
        kept = drafts.load(ws.app.survey_root, builder.draft_id)
        self.assertEqual((len(kept.questions), kept.about["source"]["items"]), (11, record))
        survey = builder._publish()
        self.assertEqual((len(survey.questions), survey.about["source"]["items"]), (11, record))
        again = store.get_survey(ws.app.survey_root, survey.survey_id)
        self.assertEqual((again.questions, again.about["source"]["items"]), (survey.questions, record))
        file = qf.contents(again.title, again.description, list(again.questions), about=again.about,
                           version=again.version)
        reading = qf.read(json.dumps(file, ensure_ascii=False).encode("utf-8"))
        self.assertEqual((len(reading.questions), reading.source["items"], reading.left_out, reading.intact),
                         (11, record, [], True))
        self.assertEqual([(q["prompt"], answers(q)) for q in reading.questions], intended(language))
        self.assertEqual(qf.draft_about(reading)["source"]["items"], record)

    def test_word_in_three_languages(self):
        for language in ("en", "lv", "ru"):
            with self.subTest(language):
                self.journey(language, tq.as_docx(form(language)), "form.docx", numbers=False)

    def test_pdf_in_three_languages(self):
        for language in ("en", "lv", "ru"):
            with self.subTest(language):
                self.journey(language, tq.as_pdf(form(language)), "form.pdf", numbers=False)

    def test_a_table_with_numbers(self):
        """The statements keep their numbers 1 to 8; the questions before them
        have none, and take none away."""
        for name, make in (("form.docx", tq.as_docx), ("form.pdf", tq.as_pdf)):
            with self.subTest(name):
                self.journey("en", make(form("en", numbers=True)), name, numbers=True)


class ListTests(Page):
    """The lines without a number stand at their places in the list."""

    def open_lines(self, *lines: str) -> None:
        self.start()
        self.open(tq.as_docx([tq.Block("title", "Survey of days"), *(
            tq.Block("text", line) for line in lines)]), "form.docx")

    def test_one_by_one_and_back(self):
        said = tq.STATEMENTS["en"]
        self.open_lines("Your age: ______", *(f"{k}. {x}{CELLS}" for k, x in enumerate(said[:4], 1)),
                        "Your town: ______", *(f"{k}. {x}{CELLS}" for k, x in enumerate(said[4:8], 5)),
                        "Do you work? □ yes □ no")
        ws, page = self.ws, self.page
        ws.click("imp-step-items")
        self.assertEqual(self.shown(), [
            "imp-plain-0", *(f"imp-item-{k}" for k in range(4)), "imp-plain-1",
            *(f"imp-item-{k}" for k in range(4, 8)), "imp-plain-2"])
        page.apply_scale("s1", structure=False)
        self.assertEqual(page.session.instrument.schemes[0].items, tuple(range(1, 9)))
        for which in (2, 0, 1):                 # in any order
            ws.click(f"imp-plain-take-{which}")
        rows = page.session.instrument.questions
        self.assertEqual([shown_number(r) for r in rows], ["–", "1", "2", "3", "4", "–", "5", "6", "7", "8", "–"])
        self.assertEqual([r.question["prompt"] for r in rows if shown_number(r) == "–"],
                         ["Your age: ______", "Your town: ______", "Do you work?"])
        self.assertEqual({r.number for r in rows if r.scheme_id}, set(page.session.instrument.schemes[0].items))
        ws.click("imp-item-5")
        ws.click("imp-take-out")
        self.assertIn("imp-plain-1", self.shown(), "it stands there again, and can be taken again")
        self.assertEqual([shown_number(r) for r in page.session.instrument.questions],
                         ["–", *map(str, range(1, 9)), "–"])

    def test_it_is_there_after_a_restart(self):
        binary = tq.as_docx(form("ru"))
        ws = self.start()
        self.open(binary, "form.docx")
        ws.click("imp-step-items")
        ws.click("imp-plain-take-1")
        ws.click("imp-item-9")
        ws.click("imp-drop")
        before = self.page.session.instrument
        self.open(binary, "form.docx")
        self.assertFalse(self.page.restore_partial)
        self.assertEqual(self.page.session.instrument.questions, before.questions)
        self.assertEqual([k for k, _ in self.page.session.plain_left()], [0, 2])

    def test_answers_under_a_question_without_a_number_are_its_own(self):
        """They were given to the statement above it."""
        self.open_lines(f"1. I walk to work{CELLS}", f"2. I drink tea in the morning{CELLS}",
                        f"3. I look out of the window{CELLS}", "Your gender:", "□ female", "□ male",
                        "4. What do you like?", "Please tick one box:", "□ tea", "□ milk")
        rows = self.page.session.instrument.questions
        self.assertEqual([(r.question["prompt"], r.question.get("options")) for r in rows[2:]],
                         [("I look out of the window", None), ("What do you like?", ["tea", "milk"])])
        plain, = self.page.session.review.plain
        self.assertEqual((plain.prompt, plain.options, plain.before), ("Your gender:", ("female", "male"), 3))

    def test_an_answer_that_is_also_a_label_of_the_table(self):
        """"Rarely" stands over a column too; it was lost from the answers."""
        self.start("en")
        self.open(tq.as_docx([tq.Block("title", "Survey of days"), *(tq.Block("text", x) for x in (
            "How often do you travel?", "□ every week", "□ every month", "□ rarely")), tq.table("en")]), "form.docx")
        plain, = self.page.session.review.plain
        self.assertEqual(plain.options, ("every week", "every month", "rarely"))

    def test_only_questions_without_numbers(self):
        """Such a document was refused; its questions are a form now, and each
        has to be compared before the draft."""
        self.open_lines("Your age: ______", "Your gender:", "□ female", "□ male", "What do you study? ______",
                        "Thank you for your time.")
        session = self.page.session
        self.assertEqual([(r.question["prompt"], answers(r.question)) for r in session.instrument.questions],
                         [("Your age: ______", ()), ("Your gender:", ("female", "male")),
                          ("What do you study? ______", ())])
        self.assertTrue(session.instrument.evidence.by_order)
        self.assertEqual(session.low_confidence(), [0, 1, 2])
        self.assertIn("unreviewed", dict(session.blocker_keys()))


class NoFalseChecksTests(Page):
    def test_no_note_is_no_check(self):
        """A form without a single note: nothing says that it was checked,
        until the researcher has done or confirmed it."""
        ws = self.start("en")
        self.open(tq.as_docx([tq.Block("title", "Survey of days"), *(
            tq.Block("text", f"{k}. {x}") for k, x in enumerate(tq.STATEMENTS["en"][:4], 1))]), "form.docx")
        page = self.page
        self.assertEqual((page._status()["attention"], page._status()["missing"]), (0, 0))
        self.assertIn("compared: 0 of 4", page._step_label("items", page._status()))
        self.assertFalse(page._status()["items"], "the step is not done")
        ws.click("imp-step-items")
        ws.click("imp-item-0")
        for left in (3, 2, 1):
            ws.click("imp-check-next")
            self.assertIn(f"Not compared with the source yet: {left}.", ws.app.status_text.value)
        self.assertEqual(page.selected, 3, "it goes on with what was not compared")
        ws.click("imp-check-next")
        self.assertEqual(ws.app.status_text.value, "Every item is compared with the source.")
        self.assertTrue(page._status()["items"])

    def test_no_text_says_so_in_any_language(self):
        for key, texts in T.items():
            if key.startswith(("imp.", "impnote.", "impblock.")):
                for text in texts:
                    self.assertNotRegex(text.casefold(), "nothing left to check|nekas nav jāpārbauda|"
                                                         "проверять больше нечего", key)

    def test_the_confirmation_is_about_the_list_as_it_is(self):
        """Number and order were confirmed for nine items, not for eight."""
        ws = self.start("en")
        self.open(tq.as_docx(form("en")), "form.docx")
        ws.click("imp-step-confirm")
        for key in ("version", "rights", "items"):
            ws.check(f"imp-check-{key}")
        self.assertTrue(self.page._confirmed("items"))
        ws.click("imp-step-items")
        ws.click("imp-item-8")
        ws.click("imp-drop")
        checks = self.page.session.checks
        self.assertEqual((checks["version"], checks["rights"], checks["items"]), (True, True, False))
        ws.click("imp-put-back-0")
        self.assertFalse(checks["items"])


class RecognizedTests(unittest.TestCase):
    def test_answers_in_the_line_of_the_question(self):
        for text, found in {
            "Your gender: □ female □ male □ other": ("Your gender:", ("female", "male", "other")),
            "Dzimums: sieviete □ vīrietis □": ("Dzimums:", ("sieviete", "vīrietis")),
            "Ваш пол: а) женский б) мужской": ("Ваш пол:", ("женский", "мужской")),
            "Do you work? [ ] yes [ ] no": ("Do you work?", ("yes", "no")),
            "Age: ☐ 18–25 ☐ 26–35 ☐ other: ______": ("Age:", ("18–25", "26–35", "other:")),
            "I sleep well □ □ □ □": None, "I sleep well ○ 1 ○ 2 ○ 3 ○ 4": None, "□ yes □ no": None,
            "See (a) and b)": None, "Work: □ a □ a": None,
        }.items():
            self.assertEqual(printed_choices(text), found, text)
        self.assertEqual((option_line("□ female"), option_line("a) male"), option_line("Your age")),
                         ("female", "male", None))

    def test_a_numbered_question_gets_them_too(self):
        form, = parse_scientific_lines([(1, x) for x in (
            "1. Your age: ______", "2. Do you work?  □ yes  □ no", "3. What do you like about it?")], "f.pdf").instruments
        question = form.questions[1]
        self.assertEqual((question.question["prompt"], question.question["options"], question.excerpt),
                         ("Do you work?", ["yes", "no"], "2. Do you work? □ yes □ no"))

    def test_lines_that_ask_nothing(self):
        lines = ["Introduction ........... 3", "Signature: __________", "Thank you for your time.",
                 "Why is this study done?", "We ask how people spend their days.", "What will happen to my data?",
                 "They are kept for one year.", "Please mark one box □ in every row", "______"]
        self.assertEqual(questions_of([(1, x) for x in lines], lambda k: False), [])

    def test_a_scan_has_no_boxes(self):
        """OCR reads a box as "[]" or "0" and a line to write on as nothing:
        there a line that asks is enough, beside the items of a form."""
        lines = [(1, x) for x in ("Survey of days", "Your age: years", "Your gender: [] female 1) male",
                                  "Instructions: read every line.", *(f"{k}. {x}{CELLS}" for k, x in enumerate(
                                      tq.STATEMENTS["en"][:3], 1)))]
        found = [x.text for x in parse_scientific_lines(lines, "f.pdf", ocr_pages=(1,)).plain]
        self.assertEqual(found, ["Your age: years", "Your gender: [] female 1) male"])
        self.assertEqual(parse_scientific_lines(lines, "f.pdf").plain, (), "a text says what it has")

    def test_two_questions_in_one_line(self):
        found = questions_of([(1, "Age: ____ Faculty: ______")], lambda k: False)
        self.assertEqual([x[3] for x in found], ["Age: ____", "Faculty: ______"])

    def test_a_question_after_a_statement_is_not_its_end(self):
        review = parse_scientific_lines([(1, x) for x in (
            f"1. I walk to work{CELLS}", f"2. I drink tea in the morning{CELLS}",
            "Do you drive? □ yes □ no", f"3. I look out of the window{CELLS}")], "f.pdf")
        self.assertEqual([r.question["prompt"] for r in review.instruments[0].questions],
                         ["I walk to work", "I drink tea in the morning", "I look out of the window"])
        self.assertEqual([(x.prompt, x.options, x.before) for x in review.plain], [("Do you drive?", ("yes", "no"), 2)])


class NumbersOfTheSourceTests(unittest.TestCase):
    def rows(self):
        form, = parse_scientific_lines([(1, x) for x in (
            "Survey of days", "1.1. Your age: ____", "1.2. Your town: ____", "2.1. I walk to work" + CELLS,
            "2.2. I drink tea in the morning" + CELLS, "2.3. I look out of the window" + CELLS,
            "Items 2.1 and 2.3 are reverse scored.", "Rest (items 2.2, 2.3): mean")], "f.pdf").instruments
        return form

    def test_scoring_speaks_of_the_numbers_of_the_source(self):
        form = self.rows()
        self.assertEqual(form.schemes[0].reverse_items, (3, 5))
        self.assertEqual([(g.name, g.items) for g in form.evidence.scoring_groups], [("Rest", (4, 5))])
        self.assertEqual(numbers_text(form.questions, (3, 5)), "2.1, 2.3")
        self.assertEqual(numbers_from(form.questions, " 2.1; 2.3. "), [3, 5])
        with self.assertRaisesRegex(ValueError, "No item of this form has the number 3."):
            numbers_from(form.questions, "3")

    def test_notes_name_them(self):
        rows, words = self.rows().questions, lambda text: text.replace("Question", "Jautājums")
        self.assertEqual(in_words(rows, "Question 5 has only one detected option.", words),
                         "Jautājums 2.3 has only one detected option.")
        self.assertEqual(in_words(rows, "5 item(s) stay text; Item 9 is no item.", words),
                         "5 item(s) stay text; Item 9 is no item.")


class RandomWorkTests(unittest.TestCase):
    """Whatever a researcher does and undoes: the order is that of the source,
    every item keeps its number and its scale, and in the end it is as read."""

    def check(self, review, place: dict[str, int], names: dict[str, str]) -> None:
        form = review.instruments[0]
        text = {x.prompt: x.text for x in review.plain}
        known = [(place[text.get(p, p)], r) for r in form.questions if (p := r.question["prompt"]) != "MISSED"]
        self.assertEqual([x for x, _ in known], sorted(x for x, _ in known))
        self.assertEqual([r.number for r in form.questions], sorted({r.number for r in form.questions}))
        for _, row in known:
            if name := names.get(row.question["prompt"]):
                self.assertEqual(shown_number(row), name)
        self.assertEqual({r.number for r in form.questions if r.scheme_id}, set(form.schemes[0].items))

    def state(self, review):
        form = review.instruments[0]
        return ([(r.number, r.source_number, r.read_as, r.question) for r in form.questions],
                [(x.items, x.reverse_items) for x in form.schemes], form.evidence.missing_items)

    def test_in_every_order(self):
        rng = random.Random(53)
        for turn in range(60):
            levels, said = turn % 3 == 1, rng.sample(tq.STATEMENTS["en"], 6)
            numbers = ["1.1", "1.2", "1.3", "2.1", "2.2", "2.3"] if levels else [1, 2, 4, 5, 6, 7]
            asked = rng.sample(["Your age: ______", "Do you drive? □ yes □ no", "Your town: ______"], 3)
            lines, names = ["Survey of days"], {}
            for number, text in zip(numbers, said):
                if asked and rng.random() < .5:
                    lines.append(asked.pop())
                lines.append(f"{number}. {text}{CELLS}")
                names[text] = str(number)
            lines += asked
            review = parse_scientific_lines([(1, x) for x in lines], "form.pdf")
            place = {name: k for k, line in enumerate(lines) for name in (line, *(
                text for text in said if text in line))}
            first, steps = self.state(review), []
            for _ in range(8):
                form = review.instruments[0]
                own = [k for k, r in enumerate(form.questions) if is_added(r)]
                read = [k for k in range(len(form.questions)) if k not in own]
                what = rng.choice(("plain", "plain", "drop", "back", "remove", "gap"))
                if what == "plain" and (left := plain_left(review, 0)):
                    review = add_plain(review, rng.choice(left)[0])[0]
                elif what == "drop" and len(read) > 2:
                    review = drop_item(review, 0, rng.choice(read))[0]
                elif what == "back" and form.evidence.dropped:
                    review = put_back(review, 0, rng.randrange(len(form.evidence.dropped)))[0]
                elif what == "remove" and own:
                    review = remove_item(review, 0, rng.choice(own))
                elif what == "gap" and (gone := missing_numbers(form)):
                    self.assertEqual(missing_name(form.questions, gone[0]), "3")
                    review = add_item(review, 0, gone[0], "MISSED")[0]
                steps.append(what)
                with self.subTest(turn=turn, steps=steps):
                    self.check(review, place, names)
            while True:
                form = review.instruments[0]
                own = [k for k, r in enumerate(form.questions) if is_added(r)]
                if own:
                    review = remove_item(review, 0, own[0])
                elif form.evidence.dropped:
                    review = put_back(review, 0, 0)[0]
                else:
                    break
            with self.subTest(turn=turn, steps=steps):
                self.assertEqual(self.state(review), first)


if __name__ == "__main__":
    unittest.main()
