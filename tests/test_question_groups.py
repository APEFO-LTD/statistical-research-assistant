"""Several questions of a draft at once (docs D53): one scale for all, the
name of their scale, reverse-keyed or not, another page, copies, out."""

from __future__ import annotations

import copy
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import flet as ft  # noqa: E402

import question_groups as groups  # noqa: E402
import questionnaire_drafts as drafts  # noqa: E402
import questionnaire_logic as logic  # noqa: E402
from survey_storage import create_survey, list_surveys, validate_questions  # noqa: E402
from workspace_harness import Workspace  # noqa: E402

LANGUAGES = ("en", "lv", "ru")
OFTEN = {"kind": "rating_scale", "value_labels": {"0": "Never", "1": "Sometimes", "2": "Always"}}
AGREE = {str(n): f"Step {n}" for n in range(1, 6)}


def draft() -> list[dict]:
    """Two questions about the person, eight statements, one about the day."""
    found = [{"key": "town", "kind": "single_choice", "options": ["Riga", "Elsewhere"],
              "prompt": "Where do you live?", "page": 1, "section": "You"},
             {"key": "years", "kind": "number", "prompt": "For how many years?", "page": 1,
              "section": "You",
              "condition": {"question": "town", "operator": "equals", "value": "Riga"}}]
    found += [{"key": f"calm_{n}", "kind": "likert5", "prompt": f"Statement {n} of this form",
               "page": 2, "page_title": "Your days", "section": "Days", "scale_id": "calm",
               "reverse_scored": n in (2, 5), "value_labels": dict(AGREE)} for n in range(1, 9)]
    found += [{"key": "day", "kind": "yes_no", "prompt": "Was today an ordinary day?", "page": 3,
               "section": "Today"},
              {"key": "why", "kind": "long_text", "prompt": "What was special about it?",
               "page": 3, "section": "Today",
               "condition": {"question": "day", "operator": "equals", "value": "No"}}]
    return [{"required": False, **q} for q in found]


def names(questions) -> list[str]:
    return [q["key"] for q in questions]


def new_name(questions):
    """What the page does: a name that no question has."""
    def name(base: str) -> str:
        n = 2
        while f"{base}_{n}" in names(questions):
            n += 1
        return f"{base}_{n}"
    return name


class GroupTests(unittest.TestCase):
    def setUp(self):
        self.draft, self.before = draft(), draft()
        validate_questions(copy.deepcopy(self.draft))

    def test_one_scale_for_the_chosen_rating_questions_only(self):
        self.assertEqual(groups.set_scale(self.draft, {0, 2, 3, 10}, OFTEN), 2)
        self.assertEqual([q["kind"] for q in self.draft[:4]],
                         ["single_choice", "number", "rating_scale", "rating_scale"])
        self.assertEqual(self.draft[2]["value_labels"], OFTEN["value_labels"])
        self.assertIsNot(self.draft[2]["value_labels"], self.draft[3]["value_labels"],
                         "the labels of one question can be changed without the others")
        self.assertEqual([self.draft[0], self.draft[1], *self.draft[4:]],
                         [self.before[0], self.before[1], *self.before[4:]])
        self.assertTrue(self.draft[3]["reverse_scored"], "what is reverse-keyed stays so")
        self.assertEqual(groups.set_scale(self.draft, {2, 3}, OFTEN), 0, "nothing was changed")

    def test_reverse_keyed_and_the_name_of_the_scale(self):
        self.assertEqual(groups.set_reverse(self.draft, {1, 2, 3, 4}, True), 2)
        self.assertEqual(groups.scales(self.draft), [("calm", list(range(2, 10)), [2, 3, 4, 6])])
        self.assertNotIn("reverse_scored", self.draft[1])
        self.assertEqual(groups.set_reverse(self.draft, {6}, False), 1)
        self.assertEqual(groups.set_scale_name(self.draft, {8, 9}, " rest "), 2)
        self.assertEqual([s.name for s in groups.scales(self.draft)], ["calm", "rest"])

    def test_a_reverse_keyed_item_of_no_scale_is_not_left_out_of_the_look(self):
        self.draft[2]["scale_id"], self.draft[2]["reverse_scored"] = "", True
        self.assertEqual(groups.scales(self.draft)[0], ("", [2], [2]))

    def test_to_the_end_of_another_page(self):
        self.assertEqual(groups.to_page(self.draft, {3, 5}, 1), {2, 3})
        self.assertEqual(names(self.draft)[:5], ["town", "years", "calm_2", "calm_4", "calm_1"])
        self.assertEqual([q["page"] for q in self.draft], [1] * 4 + [2] * 6 + [3] * 2)
        self.assertEqual([q.get("page_title", "") for q in self.draft[2:5]], ["", "", "Your days"])
        self.assertEqual({q["section"] for q in self.draft[2:4]}, {"Days"})
        validate_questions(self.draft)

    def test_to_a_later_page_and_to_a_new_one(self):
        self.assertEqual(groups.to_page(self.draft, {2, 9}, 3), {10, 11})
        self.assertEqual(names(self.draft)[-4:], ["day", "why", "calm_1", "calm_8"])
        self.assertEqual(groups.to_page(self.draft, {10, 11}, None), {10, 11})
        self.assertEqual([q["page"] for q in self.draft[-4:]], [3, 3, 4, 4])
        validate_questions(self.draft)

    def test_a_page_that_became_empty_is_none(self):
        self.assertEqual(groups.to_page(self.draft, range(2, 10), 1), set(range(2, 10)))
        self.assertEqual([q["page"] for q in self.draft], [1] * 10 + [2] * 2)
        same = copy.deepcopy(self.draft)
        groups.to_page(self.draft, {10, 11}, None)
        self.assertEqual(self.draft, same, "the only questions of the last page: it is a new page")

    def test_copies_with_a_rule_of_their_own(self):
        places = groups.duplicate(self.draft, {0, 1, 11}, new_name(self.draft))
        self.assertEqual(places, {12, 13, 14})
        town, years, why = self.draft[12:]
        self.assertEqual(years["condition"]["question"], town["key"])
        self.assertEqual(why["condition"]["question"], "day", "the question itself was not copied")
        self.assertEqual([q["page"] for q in self.draft[12:]], [3, 3, 3])
        self.assertEqual(self.draft[:12], self.before)
        self.assertEqual(len(set(names(self.draft))), 15)
        validate_questions(self.draft)

    def test_what_is_deleted_takes_the_rules_about_it_along(self):
        self.assertEqual(groups.delete(self.draft, {0, *range(2, 10)}), [0])
        self.assertEqual(names(self.draft), ["years", "day", "why"])
        self.assertNotIn("condition", self.draft[0])
        self.assertIn("condition", self.draft[2])
        self.assertEqual([q["page"] for q in self.draft], [1, 2, 2])
        validate_questions(self.draft)

    def test_the_numbers_of_the_list(self):
        for places, said in ((set(), ""), ({0}, "1"), ({3, 0}, "1, 4"), ({0, 1}, "1, 2"),
                             ({8, 1, 2, 3}, "2–4, 9")):
            self.assertEqual(groups.numbers(places), said)

    def test_any_order_of_steps_keeps_the_questions(self):
        """300 invented researchers: names stay unique, every wording stays,
        pages follow one another, and a rule is broken only by a move, which
        the checks then name."""
        for seed in range(300):
            chance = random.Random(seed)
            questions = draft()
            texts = {q["prompt"] for q in questions}
            for _ in range(8):
                chosen = set(chance.sample(range(len(questions)),
                                           chance.randint(1, len(questions))))
                step = chance.randrange(5)
                known = [copy.deepcopy(questions[i]) for i in sorted(chosen)]
                if step == 0:
                    places = groups.to_page(questions, chosen, chance.choice(
                        [None, *groups.pages(questions)]))
                    moved = [questions[i] for i in sorted(places)]
                    self.assertEqual(names(moved), names(known), "in their order")
                elif step == 1 and len(questions) < 60:
                    places = groups.duplicate(questions, chosen, new_name(questions))
                    self.assertEqual([questions[i]["prompt"] for i in sorted(places)],
                                     [q["prompt"] for q in known])
                elif step == 2 and len(chosen) < len(questions):
                    gone = {q["key"] for q in known}
                    groups.delete(questions, chosen)
                    self.assertFalse(gone & set(names(questions)))
                    texts = {q["prompt"] for q in questions}
                elif step == 3:
                    groups.set_scale(questions, chosen, OFTEN)
                else:
                    groups.set_reverse(questions, chosen, chance.random() < 0.5)
                numbers = [q["page"] for q in questions]
                self.assertEqual(numbers, sorted(numbers), (seed, step))
                self.assertEqual(set(numbers), set(range(1, max(numbers) + 1)), (seed, step))
                self.assertEqual(len(set(names(questions))), len(questions), (seed, step))
                self.assertEqual({q["prompt"] for q in questions}, texts, (seed, step))
                left = {p.key for p in logic.problems(questions, "A title")}
                self.assertLessEqual(left, {"rule_parent"}, (seed, step))


class PageTests(unittest.TestCase):
    def open(self, language: str = "en", width: int = 1366) -> Workspace:
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        ws = Workspace(root=Path(folder.name), language=language)
        self.addCleanup(ws.close)
        ws.page.width, ws.page.height = width, 800
        self.page = ws.app.pages["questionnaires"]
        self.page.load_draft(draft(), title="Invented days")
        ws.app.navigate("questionnaires")
        return ws

    def saved(self, ws) -> list[dict]:
        return drafts.load(ws.app.survey_root, self.page.draft_id).questions

    def pick(self, ws, *places: int) -> None:
        for i in places:
            ws.click(f"q-item-{i}")

    def test_scale_reverse_page_copy_delete_and_back(self):
        for language in LANGUAGES:
            with self.subTest(language=language):
                ws = self.open(language)
                t = ws.app.t
                ws.click("q-several")
                self.assertFalse(ws.find_all("q-item-start"))
                self.pick(ws, 0, 2, 3)
                self.assertTrue(ws.has_text(t("q.several.title", count=3, total=12)))
                self.assertTrue(ws.has_text(t("q.several.others", count=1)))
                library = {o.key for o in ws.find("several-scale").options}
                ws.choose("several-scale", next(k for k in library if k.startswith("frequency-likert7")))
                ws.click("several-scale-apply")
                self.assertEqual([q["kind"] for q in self.saved(ws)[:5]],
                                 ["single_choice", "number", "likert7", "likert7", "likert5"])
                self.assertTrue(ws.find("q-undo"))
                ws.click("q-undo-button")
                self.assertEqual(self.saved(ws), draft())
                self.assertEqual(self.page.chosen, {0, 2, 3}, "they are still chosen")
                self.pick(ws, 0)
                ws.click("several-reverse")
                self.assertTrue(ws.has_text(t("q.several.reverse_now", numbers="3, 4")))
                self.assertIn(t("q.several.scale_line", name="calm", items="3–10",
                                reverse="3, 4, 7"), ws.texts())
                ws.choose("several-page", "1")
                ws.click("several-page-apply")
                self.assertEqual(names(self.saved(ws))[:5],
                                 ["town", "years", "calm_1", "calm_2", "calm_3"])
                self.assertEqual([q["page"] for q in self.saved(ws)[:5]], [1, 1, 1, 1, 2])
                ws.click("several-copy")
                self.assertEqual(self.page.chosen, {4, 5})
                self.assertEqual(len(self.saved(ws)), 14)
                ws.click("several-delete")
                self.assertEqual(len(self.saved(ws)), 12)
                self.assertEqual(self.page.chosen, set())
                ws.click("q-undo-button")
                self.assertEqual((len(self.saved(ws)), self.page.chosen), (14, {4, 5}))
                ws.click("q-several-done")
                self.assertIsNone(self.page.chosen)
                self.assertTrue(ws.find("q-item-start"))

    def test_the_search_narrows_what_all_shown_takes(self):
        ws = self.open()
        ws.click("q-several")
        ws.type("q-find", "Today")                      # the name of a section
        ws.click("q-several-all")
        self.assertEqual(self.page.chosen, {10, 11})
        ws.type("q-find", "")
        self.assertEqual(self.page.chosen, {10, 11})
        ws.click("q-several-all")
        self.assertEqual(self.page.chosen, set(range(12)))
        ws.click("q-several-all")
        self.assertEqual(self.page.chosen, set(), "the second time takes them back")

    def test_the_name_of_the_scale_for_the_chosen(self):
        ws = self.open()
        ws.click("q-several")
        self.pick(ws, 8, 9)
        ws.type("several-scale-name", "rest")
        ws.click("several-scale-name-apply")
        self.assertEqual([q.get("scale_id") for q in self.saved(ws)[7:10]], ["calm", "rest", "rest"])
        ws.click("several-scale-name-apply")
        self.assertIn("Nothing to change", ws.app.status_text.value)
        self.assertTrue(ws.find("q-undo"), "the step before can still be undone")

    def test_a_scale_of_the_draft_is_the_same_one_after_the_draft_has_changed(self):
        """The first scale of the draft goes when no question has it any more;
        the one that was chosen as the second must not become another."""
        questions = draft()
        questions[2]["value_labels"] = {str(n): f"First {n}" for n in range(1, 6)}
        questions[9]["value_labels"] = {str(n): f"Third {n}" for n in range(1, 6)}
        ws = self.open()
        self.page.load_draft(questions, title="Invented days")
        ws.app.render()
        ws.click("q-several")
        self.pick(ws, 2)
        chosen = next(o.key for o in ws.find("several-scale").options if "Step 1" in o.text)
        ws.choose("several-scale", chosen)
        ws.click("several-scale-apply")
        self.pick(ws, 2, 9)
        self.assertEqual(ws.find("several-scale").value, chosen)
        ws.click("several-scale-apply")
        self.assertEqual([q["value_labels"] for q in self.saved(ws)[2:10]], [AGREE] * 8)

    def test_a_scale_for_the_whole_section_can_be_undone(self):
        """It takes the place of labels that someone may have typed."""
        ws = self.open()
        ws.click("q-item-3")
        ws.choose("editor-scale", next(o.key for o in ws.find("editor-scale").options
                                       if o.key.startswith("quality-likert5")))
        ws.click("editor-scale-all")
        self.assertNotEqual(self.saved(ws)[2]["value_labels"], AGREE)
        ws.click("q-undo-button")
        self.assertEqual(self.saved(ws), draft())

    def test_a_box_is_a_box_for_a_screen_reader_and_the_keys_do_not_leave(self):
        ws = self.open()
        ws.click("q-several")
        self.pick(ws, 4)
        rows = [c for c in ws.controls() if isinstance(c, ft.Semantics) and c.checked is not None]
        self.assertEqual([i for i, c in enumerate(rows) if c.checked], [4])
        self.assertEqual(len(rows), 12)
        ws.key("ARROW DOWN", alt=True)
        self.assertEqual(self.page.chosen, {4})

    def test_a_narrow_window_shows_the_list_and_the_actions_in_turn(self):
        ws = self.open(width=900)
        ws.click("q-show-list")
        ws.click("q-several")
        self.assertTrue(ws.find("q-several-actions").disabled)
        self.pick(ws, 2, 3)
        self.assertFalse(ws.find_all("q-several-pane"))
        ws.click("q-several-actions")
        self.assertTrue(ws.find("q-several-pane"))
        ws.click("several-reverse")
        self.assertTrue(self.saved(ws)[2]["reverse_scored"])
        ws.click("q-show-list")
        self.assertTrue(ws.find("q-list-pane"))

    def test_a_published_version_does_not_change(self):
        ws = self.open()
        made = create_survey(ws.app.survey_root, "Invented days", "", draft())
        published = list_surveys(ws.app.survey_root)[0]
        ws.click("q-several")
        ws.click("q-several-all")
        ws.click("several-delete")
        self.assertEqual(self.page.draft, [])
        after = list_surveys(ws.app.survey_root)[0]
        self.assertEqual((after.survey_id, after.questions), (made.survey_id, published.questions))

    def test_going_elsewhere_ends_it(self):
        ws = self.open()
        ws.click("q-several")
        self.pick(ws, 1)
        ws.segment("q-mode", "preview")
        self.assertIsNone(self.page.chosen)
        ws.segment("q-mode", "build")
        self.assertTrue(ws.find("q-editor-pane"))


if __name__ == "__main__":
    unittest.main()
