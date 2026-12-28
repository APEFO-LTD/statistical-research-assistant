"""The parts of a document as one questionnaire (docs D52). Every text is
invented."""

from dataclasses import replace
from functools import lru_cache
import io
import json
from pathlib import Path
import re
import sys
from types import SimpleNamespace
import unittest
from unittest import mock

import docx
import flet as ft

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from import_session import ImportSession  # noqa: E402
import joined_parts  # noqa: E402
import synthetic_documents as sd  # noqa: E402
from workspace_harness import Workspace  # noqa: E402

TITLE = "Aptauja par studentu dienām"
ABOUT = ["Jūsu vecums pilnos gados: ______", "Vai Jūs strādājat studiju laikā?"]
STATEMENTS = ["Es labi guļu pirms eksāmena", "Draugi jautā, kā man klājas",
              "Es plānoju nedēļu svētdien", "Es eju mājās kājām"]
DAY = ["Kad Jūs parasti sākat mācīties?", "Kas Jums palīdz atpūsties?"]
SCALE = "1 = nekad   2 = reti   3 = bieži   4 = vienmēr"
CELLS = "   1   2   3   4"
HEADINGS = ("1. daļa. Par Jums", "2. daļa. Par atpūtu", "3. daļa. Par dienu")


@lru_cache(maxsize=None)
def word(*lines) -> bytes:
    """A document of these lines. The same lines are the same bytes: a Word
    file has the time in it, and a review is found by what the file holds."""
    document = docx.Document()
    for line in lines:
        document.add_paragraph(line)
    out = io.BytesIO()
    document.save(out)
    return out.getvalue()


def three_parts(skipped: int | None = None) -> bytes:
    """Questions about the respondent, a scale and questions about the day,
    each numbered from 1; ``skipped``: a statement that is not there."""
    numbered = lambda texts, tail="": [f"{n}. {text}{tail}" for n, text in enumerate(texts, 1)
                                       if n != skipped or not tail]
    return word(TITLE, "Šī ir izdomāta aptauja.", HEADINGS[0], *numbered(ABOUT), HEADINGS[1],
                SCALE, *numbered(STATEMENTS, CELLS), HEADINGS[2], *numbered(DAY))


def opened(binary: bytes, name: str = "anketa.docx") -> ImportSession:
    session = ImportSession()
    session.open(binary, name)
    return session


def confirm_scales(session, places, **how) -> None:
    for place in places:
        session.instrument_index = place
        for scheme in session.instrument.schemes:
            session.review_scale(scheme.id, labels=list(scheme.labels), codes=list(scheme.codes),
                                 **{"reverse_items": [], "structure": True, "numeric": True,
                                    "reverse": False, **how})


class JoinTests(unittest.TestCase):
    def draft(self, places=(0, 1, 2), **how):
        session = opened(three_parts())
        confirm_scales(session, places, **how)
        session.together = tuple(places)
        return session.joined_draft()

    def test_each_part_is_a_page_with_its_heading(self):
        questions = self.draft()
        self.assertEqual([(q["page"], q["page_title"]) for q in questions],
                         [(1, HEADINGS[0])] * 2 + [(2, HEADINGS[1])] * 4 + [(3, HEADINGS[2])] * 2)
        self.assertEqual([q["prompt"].rstrip(": _") for q in questions],
                         [ABOUT[0].rstrip(": _"), ABOUT[1], *STATEMENTS, *DAY])
        self.assertEqual({q["section"] for q in questions}, {""},
                         "the heading of the page says what the questions are about")

    def test_every_part_counts_from_1_and_the_names_differ(self):
        questions = self.draft(reverse_items=[1], reverse=True)
        self.assertEqual([q["key"] for q in questions], [
            "import_p1_q001", "import_p1_q002", "import_p2_q001", "import_p2_q002",
            "import_p2_q003", "import_p2_q004", "import_p3_q001", "import_p3_q002"])
        self.assertEqual({q["scale_id"] for q in questions[2:6]}, {"import_p2_s1"})
        self.assertEqual([q["key"] for q in questions if q["reverse_scored"]], ["import_p2_q001"],
                         "item 1 of the scale, not the first question of another part")

    def test_two_of_three(self):
        questions = self.draft((0, 2))
        self.assertEqual([(q["page"], q["page_title"], q["key"]) for q in questions[1:3]],
                         [(1, HEADINGS[0], "import_p1_q002"), (2, HEADINGS[2], "import_p2_q001")])

    def test_two_scales_stay_two(self):
        scale = lambda key: {"key": key, "prompt": "I rest", "kind": "rating_scale",
                             "scale_id": "import_s1", "value_labels": {"1": "no", "2": "yes"}}
        questions = joined_parts.join([("A", [scale("import_q001")]), ("B", [scale("import_q001")])])
        self.assertEqual([q["scale_id"] for q in questions], ["import_p1_s1", "import_p2_s1"])

    def test_a_rule_follows_its_question(self):
        asked = {"key": "import_q001", "prompt": "Do you work?", "kind": "yes_no"}
        then = {"key": "import_q002", "prompt": "How long?", "kind": "number",
                "condition": {"question": "import_q001", "operator": "equals", "value": "Yes"}}
        questions = joined_parts.join([("A", [asked]), ("B", [asked, then])])
        self.assertEqual(questions[2]["condition"]["question"], "import_p2_q001")

    def test_a_part_without_a_heading_of_its_own(self):
        """The name of the file, or the title of the questionnaire, is not
        shown to the respondents as the heading of a page."""
        form = lambda title: SimpleNamespace(title=title)
        heading = lambda title: joined_parts.heading_of(form(title), "anketa.docx", TITLE)
        self.assertEqual([heading(t) for t in ("anketa", "anketa — part 2", TITLE, HEADINGS[0])],
                         ["", "", "", HEADINGS[0]])

    def test_what_a_questionnaire_can_hold(self):
        self.assertIsNone(joined_parts.too_many([100, 100]))
        self.assertEqual(joined_parts.too_many([100, 101]),
                         ("too_many", {"count": 201, "most": 200}))
        self.assertIsNone(joined_parts.too_many([1] * 20))
        self.assertEqual(joined_parts.too_many([1] * 21)[0], "too_many_parts")
        many = [("", [{"key": "import_q001", "prompt": "Do you rest?", "kind": "yes_no"}])] * 20
        self.assertEqual(joined_parts.join(many)[-1]["page"], 20)

    def test_the_draft_can_be_published_and_passed_on(self):
        from tempfile import TemporaryDirectory

        import questionnaire_file as qf
        from survey_storage import create_survey

        questions = self.draft()
        with TemporaryDirectory() as root:
            survey = create_survey(root, TITLE, "", questions)
        self.assertEqual([q["key"] for q in survey.questions], [q["key"] for q in questions])
        passed = qf.read(json.dumps(qf.contents(TITLE, "", questions), ensure_ascii=False).encode())
        self.assertEqual([(q["key"], q["page"], q["page_title"]) for q in passed.questions],
                         [(q["key"], q["page"], q["page_title"]) for q in questions])


class VersionTests(unittest.TestCase):
    def form(self, texts):
        return SimpleNamespace(questions=[SimpleNamespace(question={"prompt": t}) for t in texts])

    def test_two_versions_of_one_instrument(self):
        texts = ["look for help from my friends", "make a plan and follow it", "wait for a while",
                 "talk about what I feel", "try to see it in another way", "turn to my work"]
        general = self.form([f"In general I {t}" for t in texts])
        now = self.form([f"This time I {t}" for t in reversed(texts)])
        self.assertTrue(joined_parts.are_versions(general, now), "in any order")
        self.assertFalse(joined_parts.are_versions(general, self.form(texts[:3])))

    def test_parts_of_a_questionnaire(self):
        forms = opened(three_parts()).instruments
        self.assertFalse(joined_parts.versions_among(forms))
        self.assertFalse(joined_parts.are_versions(self.form(STATEMENTS + ABOUT),
                                                   self.form(sd.strain_statements(6))))


class CountTests(unittest.TestCase):
    def found(self, stated: int, together=()) -> tuple:
        session = opened(word(f"Aptaujā ir {stated} jautājumi.", HEADINGS[0],
                              *[f"{n}. {t}" for n, t in enumerate(ABOUT, 1)], HEADINGS[1], SCALE,
                              *[f"{n}. {t}{CELLS}" for n, t in enumerate(STATEMENTS, 1)]))
        session.together = together
        session.count_again()
        return next((key, values["found"]) for key, values in session.facts if "count" in key)

    def test_the_number_can_be_of_a_part_or_of_all_together(self):
        self.assertEqual(self.found(6), ("count_match", 6))
        self.assertEqual(self.found(6, (0, 1)), ("count_match", 6))
        self.assertEqual(self.found(4, (0, 1)), ("count_match", 4))
        self.assertEqual(self.found(5, (0, 1)), ("count_mismatch", 4))


class Page(unittest.TestCase):
    language = "ru"

    def setUp(self):
        self.ws = Workspace(language=self.language)
        self.addCleanup(self.ws.close)
        self.page = self.ws.app.pages["import"]
        self.ws.app.navigate("import")

    def open(self, binary: bytes | None = None, name: str = "anketa.docx"):
        self.ws.run(self.page.open_bytes(binary or three_parts(), name))

    def has(self, data: str) -> bool:
        return any(getattr(control, "data", None) == data for control in self.ws.controls())

    def said(self, data: str) -> str:
        return " ".join(c.value for c in self.ws.controls(self.ws.find(data))
                        if isinstance(c, ft.Text) and isinstance(c.value, str))

    def shown(self, pattern: str = r"imp-(?:part|item)-\d+") -> list[str]:
        return [c.data for c in self.ws.controls()
                if re.fullmatch(pattern, str(getattr(c, "data", "")))]

    def key(self, name: str, *, alt=False, shift=False):
        self.assertTrue(self.page.shortcut(SimpleNamespace(key=name, alt=alt, shift=shift,
                                                           ctrl=False)))

    def confirm(self):
        for key in ("version", "rights", "items"):
            self.ws.check(f"imp-check-{key}")


class TogetherTests(Page):
    def test_from_the_document_to_one_draft(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        self.assertEqual((page.parts, page.step, page.chosen), ([0, 1, 2], "scale", 1),
                         "the part with a scale that is not confirmed")
        step = ws.find("imp-step-source")
        self.assertEqual(step.content, "1. Источник · частей: 3")
        self.assertIn("частей: 3 · 8 вопросов", step.tooltip)
        page.apply_scale("s1", numeric=True)
        ws.click("imp-step-items")
        self.assertEqual(self.shown(), ["imp-part-0", "imp-item-0", "imp-item-1", "imp-part-1",
                                        "imp-part-2"])
        ws.click("imp-part-1")
        self.assertEqual(self.shown(), ["imp-part-0", "imp-part-1", "imp-item-0", "imp-item-1",
                                        "imp-item-2", "imp-item-3", "imp-part-2"])
        ws.click("imp-step-confirm")
        self.assertEqual([self.said(f"imp-part-taken-{i}").split("  ")[0] for i in range(3)], [
            f"Страница {n} · {title} {count}" for n, (title, count) in enumerate(
                zip(HEADINGS, ("2 пункта", "4 пункта", "2 пункта")), 1)])
        self.confirm()
        ws.click("imp-create-draft")
        builder = ws.app.pages["questionnaires"]
        self.assertEqual((ws.app.route, builder.title, len(builder.draft)),
                         ("questionnaires", TITLE, 8))
        self.assertEqual([q["page_title"] for q in builder.draft][1:3], [HEADINGS[0], HEADINGS[1]])
        source = builder.about["source"]
        self.assertEqual((source["instrument"], source["parts"], source["confirmed"]),
                         (TITLE, list(HEADINGS), ["items", "rights", "version"]))
        self.assertIsNone(page.store.load(page.sha), "the review is finished")

    def test_the_respondent_sees_three_pages(self):
        self.open()
        self.ws.click("imp-parts-all")
        self.page.apply_scale("s1", numeric=True)
        for key in ("version", "rights", "items"):
            self.page._check(key, True)
        self.page.create_draft()
        self.ws.app.navigate("questionnaires")
        self.ws.segment("q-mode", "preview")
        texts = [c.value for c in self.ws.controls() if isinstance(c, ft.Text)]
        for number, heading in enumerate(HEADINGS, 1):
            self.assertIn(f"Страница {number} · {heading}", texts)

    def test_one_form_is_as_before(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-instrument-use-1")
        self.assertEqual((page.parts, page.session.together), ([1], (1,)))
        page.apply_scale("s1", numeric=True)
        ws.click("imp-step-items")
        self.assertEqual(self.shown(), [f"imp-item-{i}" for i in range(4)], "no other parts")
        for key in ("version", "rights", "items"):
            page._check(key, True)
        questions = page.create_draft()
        self.assertEqual((questions[0]["key"], questions[0]["page"]), ("import_q001", 1))
        self.assertEqual(ws.app.pages["questionnaires"].title, HEADINGS[1])
        self.assertNotIn("parts", ws.app.pages["questionnaires"].about["source"])

    def test_a_part_is_left_out_and_taken_again(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        ws.click("imp-step-source")
        ws.click("imp-part-out-1")
        self.assertEqual((page.parts, page.chosen), ([0, 2], 0))
        self.assertFalse(self.has("imp-part-out-1"))
        self.assertEqual(ws.app.status_text.value, "В одной анкете: частей 2, вопросов 4.")
        self.assertTrue(self.has("imp-parts-all"))
        ws.click("imp-part-add-1")
        self.assertEqual(page.parts, [0, 1, 2], "in the order of the document")

    def test_from_one_form_to_two(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-instrument-use-2")
        ws.click("imp-step-source")
        ws.click("imp-part-add-0")
        self.assertEqual((page.parts, page.chosen), ([0, 2], 2))
        ws.click("imp-part-out-0")
        self.assertEqual(page.parts, [2])
        self.assertFalse(self.has("imp-part-out-2"), "one form is always taken")

    def test_a_part_that_is_added_later_is_confirmed_too(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-instrument-use-0")
        ws.click("imp-step-confirm")
        self.confirm()
        self.assertTrue(page._status()["ready"])
        ws.click("imp-step-source")
        ws.click("imp-part-add-2")
        self.assertEqual([key for key, _ in page._blockers()], ["version", "rights", "items"])
        ws.click("imp-step-confirm")
        self.assertFalse(ws.find("imp-check-rights", ft.Checkbox).value)
        self.confirm()
        self.assertEqual([q["key"] for q in page.create_draft()],
                         ["import_p1_q001", "import_p1_q002", "import_p2_q001", "import_p2_q002"])


class EachPartHasItsReviewTests(Page):
    def test_what_is_typed_stays_with_its_part(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        ws.client_sets(ws.find("scale-s1-label-0", ft.TextField), value="nemaz")
        ws.dispatch(ws.find("scale-s1-label-0", ft.TextField).on_change,
                    SimpleNamespace(control=ws.find("scale-s1-label-0", ft.TextField), data="nemaz"))
        ws.click("imp-step-items")
        ws.click("imp-item-1")
        ws.type("imp-wording", "Vai Jūs strādājat?")
        ws.click("imp-part-1")
        self.assertIsNone(page.selected)
        ws.click("imp-part-0")
        ws.click("imp-item-1")
        self.assertEqual(ws.find("imp-wording", ft.TextField).value, "Vai Jūs strādājat?")
        ws.click("imp-step-scale")
        self.assertEqual((page.chosen, ws.find("scale-s1-label-0", ft.TextField).value),
                         (1, "nemaz"))

    def test_a_line_that_is_no_item_in_one_part(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        ws.click("imp-step-items")
        ws.click("imp-part-1")
        ws.click("imp-item-3")
        ws.click("imp-drop")
        self.assertEqual([len(form.questions) for form in page.session.instruments], [2, 3, 2])
        ws.click("imp-part-2")
        self.assertFalse(self.has("imp-dropped-0"))
        ws.click("imp-step-confirm")
        self.assertEqual(self.said("imp-sum-read").split()[0], "8")
        self.assertIn("− 1 ", self.said("imp-sum-left_out"))
        self.assertIn("= 7 ", self.said("imp-sum-taken"))
        self.assertIn("3 пункта", self.said("imp-part-taken-1"))

    def test_a_line_that_the_import_missed_is_added_to_its_part(self):
        ws, page = self.ws, self.page
        missed = "Es zvanu draugiem vakarā"
        self.open(word(HEADINGS[0], *[f"{n}. {t}" for n, t in enumerate(ABOUT, 1)], HEADINGS[1],
                       SCALE, *[f"{n}. {t}{CELLS}" for n, t in enumerate(STATEMENTS, 1)],
                       f"9. {missed}{CELLS}", HEADINGS[2],
                       *[f"{n}. {t}" for n, t in enumerate(DAY, 1)]))
        ws.click("imp-parts-all")
        for others in ([], [1]):                # with its part, and without
            with self.subTest(left_out=others):
                for part in others:
                    page._leave(part)
                page._switch(2)
                page.opened.add("imp-asides")
                ws.click("imp-step-source")
                ws.click("imp-aside-add-0")
                self.assertEqual((page.step, page.chosen), ("items", 0 if others else 1))
                self.assertTrue(ws.find("imp-add-wording", ft.TextField).value.startswith(missed))

    def test_a_missing_item_is_named_with_its_part(self):
        ws, page = self.ws, self.page
        self.open(three_parts(skipped=3))
        ws.click("imp-parts-all")
        ws.click("imp-step-items")
        self.assertEqual(page.chosen, 1, "the part in which something is open")
        self.assertIn("не хватает: 1", self.said("imp-part-1"))
        ws.click("imp-step-confirm")
        self.assertTrue(self.said("imp-missing-items-1").startswith(HEADINGS[1]))
        page._switch(0)
        ws.app.render()
        ws.click("imp-missing-add-1-3")
        self.assertEqual((page.chosen, page.adding["number"]), (1, 3))
        ws.type("imp-add-wording", STATEMENTS[2])
        ws.click("imp-add-do")
        self.assertEqual([row.number for row in page.session.instruments[1].questions], [1, 2, 3, 4])

    def test_what_is_open_names_the_part(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        self.assertEqual(page._blockers()[0], ("scale", {"part": 1}))
        self.assertTrue(page.blocker_text(*page._blockers()[0]).startswith(f"{HEADINGS[1]}: "))
        with self.assertRaisesRegex(ValueError, re.escape(HEADINGS[1])):
            page.create_draft()
        ws.click("imp-step-confirm")
        ws.click("imp-part-open-1")
        self.assertEqual((page.step, page.chosen), ("scale", 1))
        self.assertFalse(self.has("imp-part-open-1"))

    def test_a_part_opens_where_it_has_something(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        for part, step in ((0, "items"), (1, "scale"), (2, "items")):
            ws.click("imp-step-source")
            ws.click(f"imp-instrument-use-{part}")
            self.assertEqual((page.chosen, page.step), (part, step))

    def test_the_last_step_and_back(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        ws.click("imp-step-items")
        ws.click("imp-part-2")
        ws.click("imp-item-1")
        ws.click("imp-step-confirm")
        ws.click("imp-step-items")
        self.assertEqual((page.chosen, page.selected), (2, 1), "where the researcher was")


class KeysTests(Page):
    def test_past_the_last_item_of_a_part(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        ws.click("imp-step-items")
        seen = []
        with mock.patch.object(ws.app, "reveal") as reveal:
            for _ in range(9):
                self.key("ARROW DOWN", alt=True)
                seen.append((page.chosen, page.selected))
                if page.selected == 0:          # the first item with the part's heading
                    reveal.assert_called_with(f"imp-part-{page.chosen}")
                    if page.chosen:
                        self.assertEqual(ws.app.status_text.value, HEADINGS[page.chosen])
                else:
                    reveal.assert_called_with(f"imp-row-{page.selected}")
        self.assertEqual(seen, [(0, 0), (0, 1), (1, 0), (1, 1), (1, 2), (1, 3), (2, 0), (2, 1),
                                (2, 1)])
        for _ in range(3):
            self.key("ARROW UP", alt=True)
        self.assertEqual((page.chosen, page.selected), (1, 2))

    def unsure(self, *places) -> None:
        """All parts, with items that need attention."""
        self.open()
        self.ws.click("imp-parts-all")
        review = self.page.session.review
        forms = list(review.instruments)
        for part, index in places:
            rows = list(forms[part].questions)
            rows[index] = replace(rows[index], confidence="low")
            forms[part] = replace(forms[part], questions=tuple(rows))
        self.page.session.review = replace(review, instruments=tuple(forms))
        self.ws.click("imp-step-items")

    def test_the_list_of_what_needs_attention_goes_on_in_the_next_part(self):
        ws, page = self.ws, self.page
        self.unsure((0, 0), (0, 1), (2, 1))
        ws.segment("imp-filter", "attention")
        spots = []
        for key in ("DOWN", "DOWN", "DOWN", "DOWN", "UP", "UP"):
            self.key(f"ARROW {key}", alt=True)
            spots.append((page.chosen, page.selected))
        self.assertEqual(spots, [(0, 0), (0, 1), (2, 1), (2, 1), (0, 1), (0, 0)],
                         "a part without such items is passed over")
        self.key("F8")
        self.key("F8")
        self.assertEqual((page.chosen, page.selected, page.filter), (2, 1, "attention"))
        self.assertEqual([c.content for c in ws.controls(ws.find("imp-filter"))
                          if isinstance(c, ft.Button)], ["Все (8)", "Требуют внимания (3)"],
                         "in all parts")
        ws.click("imp-part-0")
        self.assertEqual(self.shown(r"imp-item-\d+"), ["imp-item-0", "imp-item-1"])
        self.assertEqual(page.filter, "attention", "two of its items need attention")
        ws.click("imp-part-1")
        self.assertEqual(page.filter, "all", "nothing in it needs attention")
        self.assertEqual(len(self.shown(r"imp-item-\d+")), 4)

    def test_the_next_item_that_needs_attention_in_any_part(self):
        ws, page = self.ws, self.page
        self.unsure((0, 1), (2, 0))
        spots = []
        for shift in (False, False, False, True):
            self.key("F8", shift=shift)
            spots.append((page.chosen, page.selected))
        self.assertEqual(spots, [(0, 1), (2, 0), (0, 1), (2, 0)], "after the last one the first")
        self.key("F9")
        self.assertEqual((page.chosen, page.selected), (0, 1))
        self.key("F9")
        self.assertEqual(ws.app.status_text.value, ws.app.t("imp.notes_done", count=6),
                         "six of the eight items have no note, and nobody has compared them")
        self.assertEqual(page._status()["attention"], 0)


class SavedTests(Page):
    def test_the_parts_are_back_after_a_restart(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        page.apply_scale("s1", numeric=True)
        ws.click("imp-step-items")
        ws.click("imp-part-2")
        ws.click("imp-item-1")
        ws.check("imp-item-reviewed")
        page._check("version", True)
        self.open()
        self.assertFalse(page.restore_partial)
        self.assertEqual((page.parts, page.chosen, page.selected, page.step),
                         ([0, 1, 2], 2, 1, "items"))
        self.assertEqual(page.restored, (1, 8), "of everything that is taken")
        self.assertTrue(page._confirmed("version"))
        self.assertEqual(page._status()["confirmed"], 1)
        record = page.store.load(page.sha)
        self.assertEqual((record.checked, record.total), (1, 8))

    def test_a_part_that_reads_differently_now_is_open_again(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        page.apply_scale("s1", numeric=True)
        for key in ("version", "rights", "items"):
            page._check(key, True)
        self.assertTrue(page._status()["ready"])
        path = page.store.path(page.sha)
        saved = json.loads(path.read_text(encoding="utf-8"))
        for part, chosen in (("2", 1), ("1", 0)):       # not on the page, and on it
            with self.subTest(part=part):
                data = json.loads(json.dumps(saved))
                data["forms"][part]["fingerprint"] = "of another reading"
                path.write_text(json.dumps(data), encoding="utf-8")
                self.open()
                self.assertEqual((page.parts, page.chosen), ([0, 1, 2], chosen))
                self.assertTrue(page.restore_partial)
                self.assertIn("version", [key for key, _ in page._blockers()],
                              "to be confirmed once more")
                self.assertEqual(page._status()["confirmed"], 1 if part == "2" else 0)
                self.assertTrue(self.has("imp-status-partial"))

    def test_a_program_from_before_opens_the_one_on_screen(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        page._open_part(2, "items")
        path = page.store.path(page.sha)
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual((data["together"], data["chosen"]), ([0, 1, 2], 2))
        del data["together"]                    # what that program reads
        path.write_text(json.dumps(data), encoding="utf-8")
        self.open()
        self.assertEqual((page.parts, page.chosen), ([2], 2))

    def test_what_is_wrong_in_a_saved_choice_is_left_out(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        path = page.store.path(page.sha)
        data = json.loads(path.read_text(encoding="utf-8"))
        for wrong, parts in (([0, 1, 7, "x", True], [0, 1]), ([0, 2], [1]), ("all", [1])):
            with self.subTest(wrong=wrong):
                path.write_text(json.dumps({**data, "together": wrong}), encoding="utf-8")
                self.open()
                self.assertEqual((page.parts, page.chosen), (parts, 1))

    def test_discarded(self):
        ws, page = self.ws, self.page
        self.open()
        ws.click("imp-parts-all")
        page._check("version", True)
        page._discard()
        self.assertEqual((page.parts, page.chosen, page.session.together, page.step),
                         ([], None, (), "source"))
        self.assertTrue(self.has("imp-parts-all"))


class WhatIsOfferedTests(Page):
    language = "lv"

    def test_the_parts_are_offered_and_nothing_is_chosen(self):
        self.open()
        self.assertIsNone(self.page.chosen)
        self.assertEqual(self.ws.find("imp-parts-all").content, "Ņemt visas daļas vienā anketā")
        self.assertFalse(self.has("imp-parts-versions"))
        self.assertIn("vienu formu vai visas daļas kopā", self.ws.find("imp-create-draft").tooltip)

    def test_two_versions_of_one_instrument_are_pointed_out(self):
        lines = [f"{n}. Kopumā {text[0].lower()}{text[1:]}{CELLS}" for n, text in
                 enumerate(STATEMENTS + ["Es lasu grāmatu vakarā"], 1)]
        self.open(word("PIRMĀ IZDOMĀTĀ FORMA", SCALE, *lines, "OTRĀ IZDOMĀTĀ FORMA", SCALE,
                       *[line.replace("Kopumā", "Šonedēļ") for line in lines]))
        self.assertEqual(len(self.page.session.instruments), 2)
        self.assertIn("divās versijās", self.said("imp-parts-versions"))

    def test_a_scale_without_words_is_named_by_its_codes(self):
        """A broken word in the head of a table: "/ / /" said nothing."""
        lines = ["PAR MANU ATPŪTU", *[f"{n}. {t}{CELLS}" for n, t in enumerate(STATEMENTS, 1)]]
        self.open(sd.text_pdf([[(0.1, 0.9 - k * 0.04, line) for k, line in enumerate(lines)]]),
                  "rest.pdf")
        self.assertEqual(self.page.session.instrument.schemes[0].labels, ("",) * 4)
        self.assertIn("1 / 2 / 3 / 4", self.said("imp-instrument-0"))
        self.ws.click("imp-step-scale")
        self.assertIn("1 / 2 / 3 / 4", self.said("scale-s1"))

    def test_too_many_questions_for_one_questionnaire(self):
        ws, page = self.ws, self.page
        self.open()
        with mock.patch.object(joined_parts, "MOST_QUESTIONS", 7):
            ws.click("imp-parts-all")
            self.assertEqual(page._blockers()[0], ("too_many", {"count": 8, "most": 7}))
            self.assertIn("ne vairāk kā 7", ws.find("imp-create-draft").tooltip)
            ws.click("imp-step-source")
            ws.click("imp-part-out-0")
            self.assertNotEqual(page._blockers()[0][0], "too_many")

    def test_one_form_offers_nothing(self):
        self.open(sd.numbered_items_pdf(12), "one.pdf")
        self.assertEqual((self.page.parts, self.page.chosen), ([0], 0))
        self.assertFalse(self.has("imp-parts-all"))


if __name__ == "__main__":
    unittest.main()
