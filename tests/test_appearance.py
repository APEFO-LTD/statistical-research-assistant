"""The view *Appearance* and the information for participants, as a researcher
uses them (docs D57 S1–S6, D56C C1): what is chosen is kept, reaches the page
that participants get, and never reaches the questions."""

from __future__ import annotations

import asyncio
import io
import json
from pathlib import Path
import re
import sys
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

import flet as ft  # noqa: E402

import questionnaire_theme as qt  # noqa: E402
import respondent_cases as cases  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_forms as sf  # noqa: E402
import survey_information as si  # noqa: E402
import survey_storage as store  # noqa: E402
from appearance_text import TEXTS  # noqa: E402
from test_given_out import Page  # noqa: E402

AGREE = dict(zip("12345", ("no", "rather no", "so-so", "rather yes", "yes")))
LONG = [{"key": f"calm_{n}", "prompt": f"Invented statement {n}.", "kind": "rating_scale", "value_labels": AGREE, "section": "Calm"} for n in range(1, 13)]


FIRST = [{"key": "works", "prompt": "Do you work?", "kind": "yes_no"}, {"key": "hours", "prompt": "How many hours a week?", "kind": "number",
                                                                      "condition": {"question": "works", "operator": "equals", "value": "Yes"}}]


def picture() -> bytes:
    from PIL import Image

    out = io.BytesIO()
    Image.new("RGB", (120, 60), "#336699").save(out, "PNG")
    return out.getvalue()


def study(page: str) -> dict:
    return json.loads(re.search(r'id="study">(.*?)</script>', page, re.S)[1])


class DraftTests(Page):
    """In the builder, before anything is published."""

    def setUp(self):
        super().setUp()
        self.builder = self.app.pages["questionnaires"]
        self.builder.load_draft([*FIRST, *LONG], title="A draft with a look", description="")
        self.app.render()
        self.w.segment("q-mode", "appearance")

    def test_a_way_is_kept_with_the_draft_and_changes_no_question(self):
        before = json.dumps(self.builder.draft)
        self.assertEqual(self.builder.look.look["presentation"]["way"], "section", "a new questionnaire is shown by section")
        self.w.segment("qlook-way", "single")
        self.assertIn("One question on a screen", self.words("qlook-way-body"))
        self.w.check("qlook-advance")
        self.w.check("qlook-progress-show", False)
        kept = json.loads(next((self.app.survey_root / "drafts").glob("*.json")).read_text(encoding="utf-8"))["about"]["appearance"]["presentation"]
        self.assertEqual((kept["way"], kept["auto_advance"], kept["progress"]), ("single", True, False))
        self.assertEqual(json.dumps(self.builder.draft), before)

    def test_no_heading_is_said_twice_and_every_row_of_choices_has_a_name(self):
        """What the heading right above says already is told to a screen reader only."""
        seen = [c.value for c in self.w.controls() if isinstance(c, ft.Text) and c.value]
        for key in ("qlook.way", "qlook.theme"):
            words = self.app.ui.t(key)
            self.assertEqual(seen.count(words), 1, words)
            self.assertIn(words, [c.label for c in self.w.controls() if isinstance(c, ft.Semantics)])

    def test_going_on_by_itself_is_offered_only_where_it_can_happen_and_is_off(self):
        self.assertFalse(self.there("qlook-advance"))
        self.w.segment("qlook-way", "single")
        self.assertFalse(self.w.find("qlook-advance", ft.Checkbox).value)

    def test_the_program_proposes_and_the_researcher_chooses(self):
        self.assertIn("Calm: 12 statements in a row", self.words("qlook-proposed"))
        self.assertEqual(self.builder.look.look["presentation"]["sections"], {}, "nothing was changed by the program")
        self.click("qlook-propose-calm_1")
        self.assertEqual(self.builder.look.look["presentation"]["sections"], {"calm_1": "compact"})
        self.assertFalse(self.w.has_text("statements in a row"))
        self.w.expand("qlook-sections")
        self.w.choose("qlook-section-calm_1", "")
        self.assertTrue(self.w.has_text("statements in a row"))

    def test_a_theme_is_taken_changed_kept_and_used_again(self):
        self.w.segment("qlook-theme", "built:modern")
        self.assertEqual(self.builder.look.look["theme"], qt.built_in("modern"))
        self.w.segment("qlook-scheme", "device")
        self.w.choose("qlook-shape-corners", "4")
        self.assertIn("Modern, changed", self.words("qlook-theme-changed"))
        self.click("qlook-theme-keep")
        self.type("qlook-name", "Our institute")
        self.click("qlook-name-keep")
        key, = qt.shelf(self.app.survey_root.parent / "themes")
        self.builder.load_draft(LONG, title="Another draft", description="")
        self.app.render()
        self.w.segment("q-mode", "appearance")
        self.assertEqual(self.builder.look.look["theme"]["name"], "SAYVIQ Default")
        self.w.segment("qlook-theme-own", f"own:{key}")
        self.assertEqual((self.builder.look.look["theme"]["name"], self.builder.look.look["theme"]["shape"]["corners"]), ("Our institute", 4))
        self.click("qlook-theme-drop")
        self.assertFalse(self.there("qlook-theme-own"))
        self.assertEqual(self.builder.look.look["theme"]["name"], "Our institute", "this draft keeps what it has")

    def test_a_theme_goes_into_a_file_and_comes_back(self):
        self.w.segment("qlook-theme", "built:academic")
        self.click("qlook-theme-write")
        path = self.w.saved[-1]
        self.assertEqual(path.name, "Academic.theme.json")
        self.w.segment("qlook-theme", "built:default")
        asyncio.run(self.app._on_theme_picked(SimpleNamespace(files=[SimpleNamespace(name=path.name, path=str(path), bytes=None)])))
        self.assertEqual(self.builder.look.look["theme"], qt.built_in("academic"))
        before = self.builder.look.look
        for wrong, said in ((b"{}", "not a theme file"), (json.dumps({**qt.built_in(), "css": "x"}).encode(), "does not know: css"),
                            (json.dumps({**qt.built_in(), "format_version": 2}).encode(), "newer version")):
            asyncio.run(self.app._on_theme_picked(SimpleNamespace(files=[SimpleNamespace(name="x", path=None, bytes=wrong)])))
            self.assertIn(said, self.words("qlook-said"))
        self.assertEqual(self.builder.look.look, before)

    def test_a_colour_decides_and_the_others_follow(self):
        renders = []
        render, self.app.render = self.app.render, lambda *a, **k: (renders.append(1), render(*a, **k))
        for text in ("#", "#7a", "#7a1f3"):
            self.type("qlook-colour-light-accent", text)
        self.assertEqual(renders, [], "a colour that is not written to its end draws nothing anew")
        self.type("qlook-colour-light-accent", "#7a1f3d")
        self.app.render = render
        light = self.builder.look.look["theme"]["light"]
        self.assertEqual((light["accent"], light["on"]), ("#7a1f3d", "#ffffff"))
        self.assertNotEqual(light["chosen"], qt.built_in()["light"]["chosen"])
        self.assertIn("contrast that WCAG 2.2 asks for", self.words("qlook-contrast"))

    def test_colours_that_cannot_be_read_are_named_and_mended(self):
        self.w.expand("qlook-colours-more")
        self.type("qlook-colour-light-muted", "#c8ccd2")
        said = self.words("qlook-contrast")
        self.assertIn("Hints on “Background”", said)
        self.assertIn("4.5\u00a0:\u00a01 is needed", said)
        self.click("qlook-mend")
        self.assertEqual(qt.contrast(self.builder.look.look["theme"]), [])

    def test_welcome_and_end_and_a_logo(self):
        self.type("qlook-welcome-heading", "Welcome")
        self.type("qlook-end-text", "Thank you.")
        asyncio.run(self.app._on_picture_picked(SimpleNamespace(files=[SimpleNamespace(name="institute.png", path=None, bytes=picture())]), "logo"))
        self.type("qlook-logo-says", "An invented institute")
        self.type("qlook-logo-allowed_by", "Its invented head")
        look = self.builder.look.look
        self.assertEqual((look["welcome"], look["end"]), ({"heading": "Welcome"}, {"text": "Thank you."}))
        self.assertEqual((look["theme"]["logo"]["says"], look["theme"]["logo"]["allowed_by"]), ("An invented institute", "Its invented head"))
        page = study(self.builder.look.made()[0])
        self.assertEqual((page["welcome"], page["logo"]["says"]), ({"heading": "Welcome"}, "An invented institute"))
        self.assertNotIn("Its invented head", self.builder.look.made()[0], "who allowed it is a note for the researcher")
        asyncio.run(self.app._on_picture_picked(SimpleNamespace(files=[SimpleNamespace(name="x.png", path=None, bytes=b"no picture")]), "logo"))
        self.assertIn("not a picture that the program can use", self.words("qlook-said"))
        self.click("qlook-logo-remove")
        self.assertIsNone(self.builder.look.look["theme"]["logo"])

    def test_the_rules_of_an_instrument(self):
        self.w.check("qlook-limits-has")
        self.w.check("qlook-limits-compact", False)
        self.w.check("qlook-limits-single", False)
        self.type("qlook-limits-source", "Invented manual, p. 12")
        buttons = [c.data for c in self.w.controls(self.w.find("qlook-way")) if isinstance(c, ft.Button)]
        self.assertEqual(buttons, ["section", "classic"], "what is not allowed is not offered")
        self.assertFalse(self.w.has_text("statements in a row"), "and not proposed")
        self.builder.look._presentation(way="compact")
        self.assertIn("goes beyond the rules of the instrument: the way of showing", self.words("qlook-beyond"))
        self.assertIn("no file for participants is made", self.words("qlook-beyond"))
        self.w.check("qlook-limits-opened")
        self.assertNotIn("no file for participants is made", self.words("qlook-beyond"))
        self.assertEqual(self.builder.look.look["presentation"]["limits"]["source"], "Invented manual, p. 12")

    def test_the_look_goes_with_the_version_that_is_published(self):
        self.w.segment("qlook-way", "compact")
        self.w.segment("qlook-theme", "built:minimal")
        survey = self.builder._publish()
        kept = sf.settings(self.app.survey_root, survey.survey_id)
        self.assertEqual((kept["presentation"]["way"], kept["theme"]["name"]), ("compact", "Minimal"))
        # A look is no new version: it changes the next file of this one.
        self.w.segment("q-mode", "appearance")
        self.w.segment("qlook-way", "single")
        self.assertEqual(self.builder.published, 1)
        self.assertEqual(sf.settings(self.app.survey_root, survey.survey_id)["presentation"]["way"], "single")
        self.assertEqual(list((self.app.survey_root / "drafts").glob("*.json")), [])
        self.builder._new_version(store.get_survey(self.app.survey_root, survey.survey_id))
        self.assertEqual((self.builder.look.look["presentation"]["way"], self.builder.look.look["theme"]["name"]), ("single", "Minimal"))

    def test_an_open_preview_follows(self):
        opened, shown = [], []
        with mock.patch("page_preview.open_address", side_effect=opened.append):
            self.click("qlook-preview")
        self.addCleanup(self.app.page_preview.stop)
        self.assertEqual(len(opened), 1)
        real = self.app.page_preview.show
        self.app.page_preview.show = lambda *a: (shown.append(a), real(*a))
        self.w.segment("qlook-theme", "built:contrast")
        self.type("qlook-welcome-text", "Hello")
        self.assertEqual((shown[0][1]["values"]["--accent"], study(shown[1][0])["welcome"]), ("#0a2a9c", {"text": "Hello"}))
        self.builder.draft[1]["prompt"] = ""
        self.type("qlook-welcome-text", "Hello again")
        self.assertIn("Hello again", shown[-1][0], "a question without words is left out of the preview, the others are shown")


class CompleteTests(unittest.TestCase):
    """What a preview shows of a questionnaire that is still being written."""

    def test_what_is_not_complete_is_left_out_with_the_rules_about_it(self):
        import questionnaire_logic as logic

        draft = [{"key": "a", "prompt": "First?", "kind": "yes_no"}, {"key": "b", "prompt": "", "kind": "yes_no", "page": 2},
                 {"key": "c", "prompt": "Third?", "kind": "number", "page": 3, "condition": {"question": "b", "operator": "equals", "value": "Yes"}},
                 {"key": "a", "prompt": "Named twice?", "kind": "number", "page": 3}, {"key": "d", "prompt": "Which?", "kind": "single_choice", "options": ["x"], "page": 3},
                 {"key": "e", "prompt": "Last?", "kind": "number", "page": 3, "condition": {"question": "a", "operator": "equals", "value": "Yes"}}]
        found = logic.complete(draft)
        self.assertEqual([(q["prompt"], q["page"], "condition" in q) for q in found], [("First?", 1, False), ("Third?", 2, False), ("Last?", 2, True)])
        self.assertEqual(len(store.validate_questions(found)), 3)
        self.assertEqual(logic.complete([]), [])

    def test_whatever_somebody_is_writing_can_be_shown(self):
        import random

        import questionnaire_logic as logic
        r = random.Random(3)
        for _ in range(200):
            draft = [dict(q) for q in cases.questionnaire(r, 8)]
            for q in r.sample(draft, min(len(draft), 3)):
                r.choice([lambda q: q.update(prompt=""), lambda q: q.update(options=["x"]), lambda q: q.update(key="9 x"), lambda q: q.update(page=r.randint(1, 9)),
                          lambda q: q.update(value_labels={"1": ""}), lambda q: q.pop("kind"), lambda q: q.update(kind="slider")])(q)
            found = logic.complete(draft)
            if found:
                store.validate_questions(found)


class VersionTests(Page):
    """On the page of a published version, with its key."""

    def test_the_look_of_a_version_from_before_is_what_it_was(self):
        self.view.visit(self.survey)
        self.assertEqual(self.view._look()["presentation"]["way"], "classic")
        self.assertIn("As written · SAYVIQ Default", self.words("qcol-look"))
        self.click("qcol-look-open")
        self.w.segment("qlook-way", "section")
        self.click("qlook-back")
        self.assertIn("By section", self.words("qcol-look"))

    def test_the_file_has_the_look_and_the_information_and_both_are_kept(self):
        collection = self.ready()
        self.tell()
        self.click("qinfo-add-quote")
        self.type("qinfo-choice-quote", "My words may be quoted.")
        self.click("qcol-look-open")
        self.w.segment("qlook-way", "single")
        self.w.segment("qlook-theme", "built:contrast")
        self.click("qlook-back")
        page = self.save_page()
        root, survey_id = self.app.survey_root, self.survey.survey_id
        form, = sf.kept(root, survey_id, "form")
        text, = sf.kept(root, survey_id, "information")
        made = study(page)
        self.assertEqual((made["form"], made["information"]["fingerprint"], made["presentation"]["way"]), (form.fingerprint, text.fingerprint, "single"))
        self.assertEqual(made["information"]["choices"], [{"id": "quote", "content": "My words may be quoted."}])
        self.assertIn("--accent:#0a2a9c", page)
        again, = sc.of_survey(root, survey_id)
        self.assertEqual((again.pages[-1]["form"], again.pages[-1]["information"]), (1, 1))
        self.assertEqual(self.survey.about["fingerprint"], collection.fingerprint, "the questionnaire is the same")
        # Another look, another file, another form. The first one stays.
        self.click("qcol-look-open")
        self.w.segment("qlook-way", "compact")
        self.click("qlook-back")
        self.click("qcol-page-again")
        self.save_page()
        self.assertEqual([one.content["presentation"]["way"] for one in sf.kept(root, survey_id, "form")], ["single", "compact"])
        self.assertEqual(len(sf.kept(root, survey_id, "information")), 1)

    def test_no_file_beyond_the_rules_of_an_instrument_or_in_colours_that_nobody_reads(self):
        self.ready()
        self.tell()
        self.w.check("qcol-rights")
        self.assertFalse(self.w.find("qcol-page-save").disabled)
        look = self.view.look
        look._presentation(way="single", limits={"ways": ["classic"]})
        self.assertTrue(self.w.find("qcol-page-save").disabled and self.there("qcol-beyond"))
        look._presentation(limits={"ways": ["classic"], "opened": True})
        self.assertFalse(self.w.find("qcol-page-save").disabled)
        look._theme("light", text="#f0f0f0")
        self.assertTrue(self.w.find("qcol-page-save").disabled and self.there("qcol-unreadable"))
        look._theme("light", text="#8a8a8a")
        self.assertTrue(self.there("qcol-contrast"))
        self.assertFalse(self.w.find("qcol-page-save").disabled, "said, and left to the researcher")


class InformationTests(Page):
    def test_step_by_step_until_nothing_is_missing(self):
        self.view.visit(self.survey)
        self.assertFalse(self.there("qinfo-responsible"), "first the key")
        self.ready()
        self.assertIn("Still missing: “Who is responsible”", self.words("qinfo-missing"))
        for name in si.NEEDED:
            self.type(f"qinfo-{name}", f"Invented {name}.")
        self.assertIn("Still missing: the last day on which the answers are kept.", self.words("qinfo-missing"))
        self.type("qinfo-kept_until", "31.12.2036")
        self.assertTrue(self.there("qinfo-missing"), "not a day as it is asked for")
        self.type("qinfo-kept_until", "2036-12-31")
        self.assertFalse(self.there("qinfo-missing"))
        self.assertIn("Left empty:", self.words("qinfo-empty"))
        self.click("qinfo-close")
        self.assertIn("Complete.", self.words("qinfo-step"))

    def test_what_is_written_is_kept_at_once(self):
        self.ready()
        self.type("qinfo-purpose", "To find out.")
        self.assertEqual(sf.settings(self.app.survey_root, self.survey.survey_id)["information"]["fields"], {"purpose": "To find out."})
        self.view.close()
        self.view.visit(self.survey)
        self.assertEqual(self.w.find("qinfo-purpose").value, "To find out.")

    def test_days_that_contradict_each_other(self):
        self.ready()
        self.tell()
        self.w.check("qinfo-withdraw-can")
        self.type("qinfo-withdraw_until", "9999-01-01")
        self.assertIn("not after the last day of keeping", self.words("qinfo-missing"))
        self.type("qinfo-withdraw_until", "2020-01-01")
        self.assertIn("a day for taking back that is not over", self.words("qinfo-missing"))
        self.w.check("qinfo-withdraw-can", False)
        self.assertFalse(self.there("qinfo-missing"))
        self.assertEqual(self.view.told.text["withdraw_until"], "")

    def test_a_choice_needs_words_of_the_researcher(self):
        """The program names what can be refused and writes no sentence."""
        self.ready()
        self.tell()
        self.click("qinfo-add-reuse")
        self.assertEqual(self.w.find("qinfo-choice-reuse").value, "")
        self.assertIn("words for each thing that can be refused", self.words("qinfo-missing"))
        self.type("qinfo-choice-reuse", "My answers may be kept.")
        self.assertFalse(self.there("qinfo-missing"))
        self.assertFalse(self.there("qinfo-add-reuse"), "once is enough")
        for _ in range(4):
            self.click("qinfo-add-own")
        self.assertFalse(self.there("qinfo-add-own"), f"at most {si.CHOICES_MOST}")
        self.click("qinfo-choice-own_2-remove")
        self.assertEqual([one["id"] for one in self.view.told.text["choices"]], ["reuse", "own_1", "own_3", "own_4"])

    def test_a_changed_text_gets_the_next_number_and_the_old_one_stays(self):
        self.ready()
        self.save_page()
        self.assertIn("Text no. 1 was given out", self.words("qinfo-step"))
        self.click("qinfo-edit")
        self.type("qinfo-contact", "another@example.org")
        self.click("qinfo-close")
        self.assertIn("after text no. 1 was given out", self.words("qinfo-step"))
        self.click("qcol-page-again")
        self.save_page()
        texts = sf.kept(self.app.survey_root, self.survey.survey_id, "information")
        self.assertEqual([one.content["fields"]["contact"] for one in texts], ["study@example.org", "another@example.org"])

    def test_the_next_version_begins_with_the_text_of_this_one(self):
        self.ready()
        self.tell()
        second = store.create_survey(self.app.survey_root, self.survey.title, "Changed.", cases.every_kind(), about={"family": self.survey.family, "version": 2})
        self.view.visit(second)
        self.assertEqual(self.view.told.now(second)["fields"]["contact"], "study@example.org")


class LatvianTests(Page):
    language = "lv"

    def test_nothing_is_left_in_english(self):
        builder = self.app.pages["questionnaires"]
        builder.load_draft(LONG, title="Melnraksts", description="")
        self.app.render()
        self.w.segment("q-mode", "appearance")
        self.w.check("qlook-limits-has")
        shown = " ".join(str(c.value) for c in self.w.controls() if isinstance(c, ft.Text) and c.value)
        self.ready()
        shown += " ".join(str(c.value) for c in self.w.controls() if isinstance(c, ft.Text) and c.value)
        for key, (english, latvian, _) in TEXTS.items():
            if english != latvian and "{" not in english and len(english) > 12:
                self.assertNotIn(english, shown, key)
        self.assertIn("Kā tiek rādīti jautājumi", shown)
        self.assertIn("Vēl trūkst: „Kas ir atbildīgs“", shown)


if __name__ == "__main__":
    unittest.main()
