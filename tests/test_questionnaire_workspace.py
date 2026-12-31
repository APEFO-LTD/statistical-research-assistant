"""The questionnaire workspace (docs D45): start or continue a questionnaire,
then build it, look at its rules, try it and collect answers.

What is written is a draft on this computer from the first letter, a
published version never changes, and nothing that a person types is lost.
Synthetic questionnaires only."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import flet as ft  # noqa: E402

import questionnaire_drafts as drafts  # noqa: E402
import survey_storage as store  # noqa: E402
from workspace_harness import Workspace  # noqa: E402

AGREE = {"1": "Disagree", "2": "Partly", "3": "Agree"}


def study() -> list[dict]:
    """A yes/no question, a rule on it, three items of one scale."""
    return [
        {"key": "works", "kind": "yes_no", "prompt": "Do you work (fictional)?", "required": True},
        {"key": "hours", "kind": "number", "prompt": "How many hours a week?",
         "condition": {"question": "works", "operator": "equals", "value": "Yes"}},
        *({"key": f"calm_{n}", "kind": "rating_scale", "prompt": f"Fictional calm statement {n}.",
           "section": "Calm", "scale_id": "calm", "value_labels": dict(AGREE)} for n in (1, 2, 3)),
    ]


class Base(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def workspace(self, width: int = 1440, language: str = "en") -> Workspace:
        """The program; called again, the program started again."""
        ws = Workspace(width, language=language, root=self.root)
        self.addCleanup(ws.close)
        ws.app.navigate("questionnaires")
        return ws

    def opened(self, questions=None, title="Fictional study", **more):
        ws = self.workspace(**more)
        page = ws.app.pages["questionnaires"]
        page.load_draft(study() if questions is None else questions, title=title)
        ws.app.render()
        return ws, page

    def saved(self) -> list[drafts.Draft]:
        return drafts.list_drafts(self.root / "surveys")[0]


class StartTests(Base):
    def test_a_new_questionnaire_is_a_draft_from_the_first_letter(self):
        ws = self.workspace()
        ws.click("q-new")
        self.assertEqual(self.saved(), [], "an empty page is not a draft")
        ws.type("q-title", "F")
        self.assertEqual([d.title for d in self.saved()], ["F"])
        ws.type("q-title", "Fictional study")
        ws.click("q-add")
        ws.type("editor-prompt", "How rested are you?")
        draft, = self.saved()
        self.assertEqual((draft.title, draft.questions[0]["prompt"]),
                         ("Fictional study", "How rested are you?"))
        self.assertTrue(ws.has_text(ws.app.t("q.state.saved")))

    def test_the_work_goes_on_where_it_was_after_a_restart(self):
        ws, page = self.opened()
        ws.click("q-item-3")
        ws.type("editor-prompt", "Reworded")
        ws.segment("q-mode", "logic")
        ws.close()
        ws = self.workspace(language="lv")
        page = ws.app.pages["questionnaires"]
        self.assertEqual((page.title, page.mode, page.selected), ("Fictional study", "logic", 3))
        self.assertEqual(page.draft[3]["prompt"], "Reworded")
        ws.segment("q-mode", "build")
        self.assertEqual(ws.find("editor-prompt").value, "Reworded")

    def test_drafts_are_continued_and_deleted_after_a_question(self):
        ws, page = self.opened(title="First")
        page.load_draft([], title="Second")
        ws.click("q-all")
        self.assertFalse(page.open)
        self.assertTrue(ws.has_text("First") and ws.has_text("Second"))
        ws.click("q-draft-delete-0")
        self.assertIsNotNone(ws.page.dialog)
        ws.click("q-draft-keep")
        self.assertEqual(len(self.saved()), 2)
        ws.click("q-draft-delete-0")
        ws.click("q-draft-delete-confirm")
        self.assertEqual([d.title for d in self.saved()], ["First"])
        ws.click("q-draft-open-0")
        self.assertEqual((page.title, len(page.draft)), ("First", 5))

    def test_a_draft_that_cannot_be_read_is_named_and_kept(self):
        folder = drafts.folder(self.root / "surveys")
        folder.mkdir(parents=True)
        broken = folder / ("0" * 32 + ".json")
        broken.write_text("{", encoding="utf-8")
        ws = self.workspace()
        self.assertTrue(ws.find("q-drafts-unread"))
        self.assertTrue(ws.has_text(broken.name))
        self.assertTrue(broken.is_file())

    def test_a_draft_that_cannot_be_saved_says_so(self):
        ws, page = self.opened()
        with mock.patch.object(drafts, "save", side_effect=OSError("disk full")):
            ws.type("q-title", "Fictional study 2")
            self.assertTrue(ws.has_text(ws.app.t("q.state.unsaved", error="disk full")))
            ws.click("q-all")
            self.assertTrue(page.open, "asked first")
            ws.click("q-leave-cancel")
        ws.type("q-title", "Fictional study 3")
        self.assertTrue(ws.has_text(ws.app.t("q.state.saved")))
        self.assertEqual(self.saved()[0].title, "Fictional study 3")


class ProjectTests(Base):
    def test_a_draft_belongs_to_the_project_it_was_written_in(self):
        ws = self.workspace()
        ws.app.projects.create("Fictional project A")
        page = ws.app.pages["questionnaires"]
        page.load_draft(study(), title="Of project A")
        ws.app.navigate("project")
        self.assertTrue(ws.has_text("Of project A"))
        ws.click("project-draft-open-0")
        self.assertEqual((ws.app.route, page.title), ("questionnaires", "Of project A"))
        first = ws.app.projects.info().id
        ws.app.hub.new_title = "Fictional project B"
        ws.run(ws.app.hub.create())
        self.assertFalse(page.open, "the questionnaire of project A is put away")
        ws.app.navigate("project")
        self.assertFalse(ws.has_text("Of project A"))
        ws.app.navigate("questionnaires")
        self.assertTrue(ws.find("q-start"))
        ws.run(ws.app.hub.open(first))
        ws.app.navigate("questionnaires")
        ws.click("q-draft-open-0")
        self.assertEqual(page.title, "Of project A")

    def test_a_draft_of_no_project_stays_and_joins_what_it_is_written_in(self):
        ws, page = self.opened(title="Of no project")
        ws.app.hub.new_title = "Fictional project"
        ws.run(ws.app.hub.create())
        self.assertTrue(page.open)
        self.assertEqual(page.project_drafts(), [])
        ws.app.navigate("questionnaires")
        ws.type("q-title", "Now of the project")
        self.assertEqual([d.title for d in page.project_drafts()], ["Now of the project"])

    def after_a_restart(self, *, last_of_the_project: bool):
        """One questionnaire of no project, one of a project; then the program
        starts again. A project is never opened without asking."""
        ws, page = self.opened(title="Of no project")
        ws.app.hub.new_title = "Fictional project"
        ws.run(ws.app.hub.create())
        self.project = ws.app.projects.info().id
        page.load_draft(study(), title="Of the project")
        if not last_of_the_project:
            other = next(d for d in self.saved() if d.title == "Of no project")
            drafts.save(self.root / "surveys", other)
        ws.close()
        ws = self.workspace()
        self.assertFalse(ws.app.projects.active)
        return ws, ws.app.pages["questionnaires"]

    def test_after_a_restart_no_older_questionnaire_stands_in_for_the_last_one(self):
        """Found by a journey on the installed program: without its project the
        last questionnaire was not there, and one from weeks ago was open."""
        ws, page = self.after_a_restart(last_of_the_project=True)
        self.assertFalse(page.open, f"open: {page.title}")
        self.assertTrue(ws.find("q-start"))
        ws.click("q-draft-open-0")
        self.assertEqual(page.title, "Of the project", "the last one is the first of the list")

    def test_after_a_restart_the_last_one_of_no_project_is_open(self):
        ws, page = self.after_a_restart(last_of_the_project=False)
        self.assertEqual((page.open, page.title), (True, "Of no project"))

    def test_with_its_project_the_last_questionnaire_is_open_again(self):
        ws, page = self.after_a_restart(last_of_the_project=True)
        ws.run(ws.app.hub.open(self.project))
        ws.app.navigate("questionnaires")
        self.assertEqual((page.open, page.title), (True, "Of the project"))
        ws.click("q-all")
        ws.click("q-draft-open-0")
        self.assertEqual(page.title, "Of the project", "what belongs to the open project comes first")


class BuildTests(Base):
    def test_a_rating_after_a_rating_has_the_same_answers(self):
        ws, page = self.opened()
        ws.click("q-item-4")
        ws.click("editor-add")
        made = page.draft[5]
        self.assertEqual((made["key"], made["kind"], made["section"], made["scale_id"]),
                         ("calm_4", "rating_scale", "Calm", "calm"))
        self.assertEqual(made["value_labels"], AGREE)
        self.assertEqual((page.selected, ws.find("editor-prompt").value), (5, ""))
        self.assertIsNot(made["value_labels"], page.draft[4]["value_labels"])
        ws.click("q-item-0")
        ws.click("editor-add")
        self.assertEqual((page.selected, page.draft[1]["kind"], page.draft[1].get("scale_id")),
                         (1, "likert5", None))

    def test_a_question_is_added_with_its_type(self):
        ws, page = self.opened()
        ws.click("q-item-4")
        ws.click("q-add-multiple_choice")
        made = page.draft[5]
        self.assertEqual((made["kind"], made["options"], page.selected),
                         ("multiple_choice", [], 5))
        self.assertNotIn("scale_id", made)
        self.assertFalse(made.get("value_labels"))
        # Of the kind there already is, it is another item of the same scale.
        ws.click("q-item-4")
        ws.click("q-add-rating_scale")
        self.assertEqual((page.draft[5]["key"], page.draft[5]["value_labels"]), ("calm_4", AGREE))
        ws.key("Enter", ctrl=True)
        self.assertEqual(len(page.draft), 7, "no key adds a question")

    def test_a_copy_has_a_name_of_its_own(self):
        ws, page = self.opened()
        ws.click("q-item-2")
        ws.click("editor-duplicate")
        self.assertEqual([q["key"] for q in page.draft],
                         ["works", "hours", "calm_1", "calm_4", "calm_2", "calm_3"])
        ws.type("editor-prompt", "Another")
        self.assertEqual(page.draft[2]["prompt"], "Fictional calm statement 1.")

    def test_a_deleted_question_comes_back_with_the_rules_that_used_it(self):
        ws, page = self.opened()
        before = json.dumps(page.draft)
        ws.click("q-item-0")
        ws.click("editor-delete")
        self.assertEqual([q["key"] for q in page.draft][:1], ["hours"])
        self.assertNotIn("condition", page.draft[0])
        self.assertTrue(ws.has_text(ws.app.t("q.deleted_rules", numbers="1")))
        self.assertEqual(len(self.saved()[0].questions), 4)
        ws.click("q-undo-button")
        self.assertEqual(json.dumps(page.draft), before)
        self.assertEqual(json.dumps(self.saved()[0].questions), before)
        self.assertFalse(ws.find_all("q-undo"))

    def test_questions_move_with_buttons_keys_and_the_mouse(self):
        ws, page = self.opened()
        keys = lambda: [q["key"] for q in page.draft]  # noqa: E731
        ws.click("q-item-3")
        ws.click("editor-up")
        self.assertEqual((keys()[2:], page.selected), (["calm_2", "calm_1", "calm_3"], 2))
        ws.key("Arrow Down", alt=True, shift=True)
        self.assertEqual((keys()[2:], page.selected), (["calm_1", "calm_2", "calm_3"], 3))
        ws.key("Arrow Down", alt=True)
        self.assertEqual(page.selected, 4)
        ws.key("Arrow Down", alt=True)
        self.assertEqual(page.selected, 4, "the last one")
        listing = ws.find("q-list")
        ws.dispatch(listing.on_reorder, SimpleNamespace(old_index=4, new_index=2))
        self.assertEqual((keys()[2:], page.selected), (["calm_3", "calm_1", "calm_2"], 2))
        ws.dispatch(ws.find("q-list").on_reorder, SimpleNamespace(old_index=2, new_index=5))
        self.assertEqual((keys()[2:], page.selected), (["calm_1", "calm_2", "calm_3"], 4))

    def test_a_question_moved_before_the_one_its_rule_needs_is_named(self):
        ws, page = self.opened()
        ws.click("q-item-1")
        ws.click("editor-up")
        self.assertIn("condition", page.draft[0], "the rule is not dropped")
        self.assertTrue(ws.find("editor-problems"))
        self.assertTrue(ws.find("q-problems"))
        ws.click("editor-down")
        self.assertFalse(ws.find_all("q-problems"))

    def test_the_rules_follow_a_new_variable_name(self):
        ws, page = self.opened()
        ws.click("q-item-0")
        ws.expand("editor-more")
        ws.type("editor-key", "job")
        self.assertEqual(page.draft[1]["condition"]["question"], "job")
        self.assertEqual(page.problems(), [])

    def test_sections_and_pages(self):
        ws, page = self.opened()
        ws.click("q-item-3")
        ws.expand("editor-more")
        ws.click("editor-new-section")
        name = ws.app.t("q.new_section_name")
        self.assertEqual([q.get("section") for q in page.draft], [None, None, "Calm", name, name])
        ws.type("editor-section", "Rest")
        self.assertEqual([q.get("section") for q in page.draft[2:]], ["Calm", "Rest", "Rest"])
        ws.click("editor-new-page")
        self.assertEqual([q.get("page", 1) for q in page.draft], [1, 1, 1, 2, 2])
        ws.type("editor-page-title", "Second")
        ws.dispatch(ws.find("editor-page-title").on_blur, None)
        self.assertEqual([q.get("page_title") or "" for q in page.draft][2:],
                         ["", "Second", "Second"])
        self.assertTrue(ws.has_text(f"{ws.app.t('q.page', number=2)} · Second"))
        # A question that moves to another page belongs to it.
        ws.click("editor-up")
        self.assertEqual([(q["key"], q.get("page", 1)) for q in page.draft][2:],
                         [("calm_2", 1), ("calm_1", 1), ("calm_3", 2)])
        ws.click("q-item-4")
        ws.click("editor-join-page")
        self.assertEqual({q.get("page", 1) for q in page.draft}, {1})

    def test_codes_and_labels(self):
        ws, page = self.opened()
        ws.click("q-item-2")
        ws.type("editor-code-0", "0")
        self.assertEqual(page.draft[2]["value_labels"], {"0": "Disagree", "2": "Partly",
                                                         "3": "Agree"})
        ws.type("editor-code-0", "2")              # as the second answer: no scale
        self.assertTrue(ws.find("editor-code-twice"))
        self.assertEqual(page.draft[2]["value_labels"]["0"], "Disagree", "the scale before it")
        self.assertEqual([ws.find(f"editor-label-{i}").value for i in range(3)],
                         ["Disagree", "Partly", "Agree"], "nothing that was typed is lost")
        ws.type("editor-code-0", "1")
        self.assertFalse(ws.find_all("editor-code-twice"))
        ws.click("editor-code-add")
        ws.type("editor-label-3", "Fully")
        self.assertEqual(page.draft[2]["value_labels"], {**AGREE, "4": "Fully"})
        ws.click("editor-code-remove-3")
        self.assertEqual(page.draft[2]["value_labels"], AGREE)

    def test_a_scale_is_reused_here_or_in_the_whole_section(self):
        ws, page = self.opened()
        ws.click("q-item-2")
        library = [o.key for o in ws.find("editor-scale").options]
        frequency = next(i for i in library if i not in ("draft_0", "draft_1"))
        ws.choose("editor-scale", frequency)
        ws.click("editor-scale-apply")
        changed = page.draft[2]["value_labels"]
        self.assertNotEqual(changed, AGREE)
        self.assertEqual(page.draft[3]["value_labels"], AGREE)
        ws.choose("editor-scale", frequency)
        ws.click("editor-scale-all")
        self.assertEqual([q["value_labels"] for q in page.draft[2:]], [changed] * 3)

    def test_find_and_only_what_is_not_complete(self):
        questions = [{"key": f"item_{n}", "kind": "likert5", "prompt": f"Fictional item {n}"}
                     for n in range(1, 21)]
        questions[6]["prompt"] = ""
        ws, page = self.opened(questions)
        rows = lambda: [c.data for c in ws.find_all("q-item-")]  # noqa: E731
        field = ws.find("q-find", ft.TextField)
        self.assertEqual([c.controls for c in ws.controls()
                          if isinstance(c, ft.Row) and field in c.controls], [[field]],
                         "a row of its own: beside a long button its label was broken into letters")
        ws.type("q-find", "item 12")
        self.assertEqual(rows(), ["q-item-start", "q-item-11"])
        ws.type("q-find", "")
        self.assertEqual(len(rows()), 21)
        ws.click("q-problems")
        self.assertEqual(page.selected, 6)
        ws.check("q-only-problems")
        self.assertEqual(rows(), ["q-item-start", "q-item-6"])
        ws.type("editor-prompt", "Written")
        self.assertEqual(rows(), ["q-item-start"], "nothing is left to correct")
        ws.check("q-only-problems", False)
        self.assertEqual(len(rows()), 21)

    def test_typing_draws_nothing_and_keeps_its_field(self):
        """Every letter is saved; the page is drawn again when the field is
        left, or when what stands beside it changes."""
        ws, page = self.opened()
        ws.click("q-item-3")
        field = ws.find("editor-prompt")
        with mock.patch.object(ws.app, "render", wraps=ws.app.render) as render:
            for end in range(2, 40):
                ws.type("editor-prompt", "Fictional calm statement, typed quickly by hand"[:end])
            self.assertEqual(render.call_count, 0)
            self.assertIs(ws.find("editor-prompt"), field)
            self.assertEqual(self.saved()[0].questions[3]["prompt"], field.value)
            ws.type("editor-prompt", "")
            self.assertEqual(render.call_count, 1, "it is not complete now: that is shown")
            ws.type("editor-prompt", "B")
            ws.type("editor-prompt", "Ba")
            self.assertEqual(render.call_count, 2)
            ws.dispatch(ws.find("editor-prompt").on_blur, None)
            self.assertEqual(render.call_count, 3)
        self.assertTrue(ws.has_text("Ba"), "the list has the text")


class LogicTests(Base):
    def test_a_rule_is_chosen_from_questions_and_answers(self):
        ws, page = self.opened()
        ws.segment("q-mode", "logic")
        text = ws.find("logic-text-1").value
        self.assertIn("1. Do you work (fictional)?", text)
        self.assertIn("= ", text)
        self.assertIn(ws.app.t("common.yes"), text)
        ws.choose("logic-add", "4")
        self.assertEqual(page.draft[4]["condition"],
                         {"question": "calm_2", "operator": "equals", "value": "1"})
        ws.choose("logic-condition-operator", "greater")
        ws.choose("logic-condition-value", "2")
        self.assertIn("4. Fictional calm statement 2.  >  2 (Partly)",
                      ws.find("logic-text-4").value)
        ws.click("logic-remove-4")
        self.assertNotIn("condition", page.draft[4])
        ws.click("logic-parent-1")
        self.assertEqual((page.mode, page.selected), ("build", 0))

    def test_a_rule_that_cannot_hold_is_named(self):
        questions = study()
        questions[1]["condition"]["value"] = "Maybe"
        questions.append({"key": "note", "kind": "short_text", "prompt": "Fictional note",
                          "condition": {"question": "gone", "operator": "equals", "value": "1"}})
        ws, page = self.opened(questions)
        ws.segment("q-mode", "logic")
        self.assertTrue(ws.find("logic-problem-1"))
        self.assertTrue(ws.find("logic-problem-5"))
        self.assertIn("gone", ws.find("logic-text-5").value)

    def test_a_question_nobody_can_see_is_named(self):
        """A scale from 1 to 3 has no answer above 3, and what depends on that
        question is not shown either."""
        questions = study()
        questions[3]["condition"] = {"question": "calm_1", "operator": "greater", "value": 3}
        questions[4]["condition"] = {"question": "calm_2", "operator": "equals", "value": 1}
        ws, page = self.opened(questions)
        self.assertEqual(page.problems(), [], "such a rule may be published")
        ws.segment("q-mode", "logic")
        self.assertEqual(ws.find("logic-problem-3").value, ws.app.t("q.logic.never"))
        self.assertEqual(ws.find("logic-problem-4").value,
                         ws.app.t("q.logic.never_after", number=4))


class PreviewTests(Base):
    def test_a_trial_keeps_every_answer_and_saves_nothing(self):
        ws, page = self.opened()
        ws.segment("q-mode", "preview")
        form = ws.find("q-preview-form")
        shown = lambda: [q["key"] for q in page.draft  # noqa: E731
                         if page._form[1].fields[q["key"]].visible]
        self.assertNotIn("hours", shown())
        group = next(c for c in ws.controls(form) if isinstance(c, ft.RadioGroup))
        ws.client_sets(group, value="Yes")
        ws.dispatch(group.on_change, SimpleNamespace(control=group))
        self.assertIn("hours", shown())
        self.assertIs(ws.find("q-preview-form"), form)
        self.assertEqual(page._form[1].answers, {"works": "Yes"})
        ws.segment("q-preview-width", "phone")
        self.assertEqual(ws.find("q-preview-pane").width, 390)
        ws.click("q-preview-again")
        self.assertEqual(page._form[1].answers, {})
        self.assertFalse(ws.find_all("collect-submit"))
        self.assertEqual(store.list_surveys(self.root / "surveys"), [])

    def test_a_questionnaire_that_is_not_complete_can_be_tried(self):
        questions = study()
        questions[0]["key"] = questions[2]["key"] = "same"
        questions[1]["condition"]["value"] = "Maybe"
        questions.append({"key": "", "kind": "single_choice", "prompt": "", "options": []})
        ws, page = self.opened(questions)
        ws.segment("q-mode", "preview")
        self.assertFalse(ws.has_text(ws.app.t("page.failed")))
        self.assertEqual(len(page._form[1].fields), 6)


class PublishTests(Base):
    def published(self) -> list[tuple]:
        return sorted((s.title, s.version, len(s.questions))
                      for s in store.list_surveys(self.root / "surveys"))

    def test_what_is_missing_is_shown_at_its_place(self):
        questions = study()
        questions[3]["prompt"] = ""
        ws, page = self.opened(questions)
        ws.segment("q-mode", "logic")
        ws.click("q-publish")
        self.assertIsNone(ws.page.dialog)
        self.assertEqual((page.mode, page.selected), ("build", 3))
        self.assertTrue(ws.find("editor-problems"))
        self.assertEqual(self.published(), [])

    def test_a_change_after_publishing_is_the_next_version(self):
        ws, page = self.opened()
        ws.click("q-publish")
        ws.click("q-publish-confirm")
        self.assertEqual(self.published(), [("Fictional study", 1, 5)])
        self.assertEqual((page.mode, self.saved()), ("responses", []))
        first, = store.list_surveys(self.root / "surveys")
        self.assertTrue(ws.find(f"collect-{first.survey_id}"))
        ws.segment("q-mode", "build")
        ws.click("q-item-4")
        ws.click("editor-delete")
        self.assertEqual(len(self.saved()), 1, "a draft again")
        page._publish()
        self.assertEqual(self.published(), [("Fictional study", 1, 5), ("Fictional study", 2, 4)])
        again = store.get_survey(self.root / "surveys", first.survey_id)
        self.assertEqual(again.questions, first.questions, "the first version is as it was")
        self.assertEqual({s.family for s in store.list_surveys(self.root / "surveys")},
                         {first.family})

    def test_a_new_version_from_the_list(self):
        ws, page = self.opened()
        survey = page._publish()
        ws.click("q-all")
        ws.click(f"new-version-{survey.survey_id}")
        self.assertEqual((page.title, len(page.draft), page.mode), ("Fictional study", 5, "build"))
        ws.click("q-item-1")
        ws.type("editor-prompt", "Hours a week, on average?")
        second = page._publish()
        self.assertEqual((second.version, second.family), (2, survey.family))
        self.assertEqual(second.about["based_on"], survey.survey_id)

    def test_the_versions_of_the_open_questionnaire_come_first(self):
        ws, page = self.opened(title="Another")
        page._publish()
        page.load_draft(study(), title="This one")
        ws.app.render()
        ws.segment("q-mode", "responses")
        self.assertTrue(ws.find("q-version-none"))
        page._publish()
        texts = ws.texts()
        self.assertLess(texts.index("This one"), texts.index("Another"))
        self.assertTrue(ws.has_text(ws.app.t("q.responses.body")))


if __name__ == "__main__":
    unittest.main()
