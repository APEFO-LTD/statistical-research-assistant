"""A questionnaire as a file for participants, in the program itself (docs
D56B): from a published version over the key, its checked copy and the saved
page to the answers that came back and their analysis. Invented answers only.
"""

from __future__ import annotations

import asyncio
from contextlib import closing
import json
import random
import re
import sqlite3
import sys
import unittest
import urllib.request
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests", ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import flet as ft  # noqa: E402

import collection_text  # noqa: E402
import respondent_cases as cases  # noqa: E402
import secret_store  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_keys as keys  # noqa: E402
import survey_storage as store  # noqa: E402
from test_survey_keys import FakeStore  # noqa: E402
from workspace_harness import Workspace  # noqa: E402

PASSWORD = "four words in a row"


def picked(name: str, content: bytes | str) -> SimpleNamespace:
    return SimpleNamespace(name=name, path=None, bytes=content.encode() if isinstance(content, str) else content)


class Page(unittest.TestCase):
    language = "en"

    def setUp(self):
        self.kept = FakeStore()
        patch = mock.patch.object(secret_store, "_BACKEND", self.kept)
        patch.start()
        self.addCleanup(patch.stop)
        self.w = Workspace(1440, language=self.language)
        self.addCleanup(self.w.close)
        self.app, self.r = self.w.app, random.Random(5)
        self.survey = store.create_survey(self.app.survey_root, "Fictional calm", "Invented.", cases.every_kind(),
                                          about={"language": "lv"})
        self.app.navigate("questionnaires")
        self.view = self.app.pages["questionnaires"].given_out

    # ------------------------------------------------------------ what a person does
    def click(self, data: str) -> None:
        self.w.click(data)

    def type(self, data: str, value: str) -> None:
        self.w.type(data, value)

    def there(self, data: str) -> bool:
        return any(getattr(c, "data", None) == data for c in self.w.controls())

    def words(self, data: str, w=None) -> str:
        found = []
        from ux_inventory import walk

        walk((w or self.w).find(data), lambda c, d: found.append(c))
        return " ".join(str(c.value) for c in found if isinstance(c, ft.Text) and c.value)

    def create(self, password: str = PASSWORD) -> sc.Collection:
        self.view.visit(self.survey)
        self.click("qcol-key-create")
        self.type("qcol-password-one", password)
        self.type("qcol-password-two", password)
        self.click("qcol-password-save")
        collection, = sc.of_survey(self.app.survey_root, self.survey.survey_id)
        return collection

    def ready(self) -> sc.Collection:
        self.create()
        self.type("qcol-check-password", PASSWORD)
        self.click("qcol-check")
        collection, = sc.of_survey(self.app.survey_root, self.survey.survey_id)
        self.assertTrue(collection.ready)
        return collection

    def tell(self) -> None:
        """Write what participants are told, field by field."""
        for name in ("responsible", "contact", "purpose", "asked", "kept", "withdraw"):
            self.type(f"qinfo-{name}", cases.INFORMATION["fields"][name])
        self.type("qinfo-kept_until", "9998-12-31")

    def save_page(self) -> str:
        if self.view.told.missing(self.view._survey()):
            self.tell()
        self.w.check("qcol-rights")
        self.click("qcol-page-save")
        return self.w.saved[-1].read_text(encoding="utf-8")

    def person(self) -> dict:
        return cases.person(self.r, list(self.survey.questions))


class WayTests(Page):
    def test_from_the_list_of_versions_to_the_analysis(self):
        self.click(f"give-out-{self.survey.survey_id}")
        self.assertTrue(self.there("qcol-experimental") and self.there("qcol-notice"))
        self.assertTrue(self.there("qcol-step-page") and not self.there("qcol-page-save"))
        collection = self.ready()
        self.assertFalse(self.there("qcol-page-save"), "first what participants are told")
        self.tell()
        self.assertEqual(list(self.kept.kept), [f"StatisticalResearchAssistant/collection/{collection.id}"])
        self.type("qcol-returns", "Send it to anna@example.org")
        page = self.save_page()
        self.assertEqual(self.w.saved[-1].name, "Fictional_calm_v1.html")
        study = json.loads(re.search(r'id="study">(.*?)</script>', page, re.S)[1])
        self.assertEqual((study["collection"], study["returns"], study["language"], study["preview"]),
                         (collection.definition(), "Send it to anna@example.org", "lv", False))
        self.assertIn('<html lang="lv"', page)               # the questionnaire is known to be in Latvian

        people = [self.person() for _ in range(12)]
        files = [picked(f"sayviq-answers-{n}.txt", cases.response_text(collection, given, cases.identifier(self.r)))
                 for n, given in enumerate(people)]
        asyncio.run(self.view.files_picked([*files, files[0], picked("photo.png", b"\x89PNG\xff"),
                                            picked("Fictional_calm_v1.html", page)]))
        self.assertEqual([self.words(f"qcol-n-{n}") for n in ("received", "new", "twice", "refused")],
                         ["Files: 15", "New: 12", "Twice among these: 1", "Refused: 2"])
        self.assertIn("photo.png — This is no file of answers.", self.words("qcol-refused"))
        self.assertIn("This is the questionnaire itself", self.words("qcol-refused"))
        self.assertEqual(store.response_count(self.app.survey_root, self.survey.survey_id), 0)
        self.click("qcol-take")
        self.assertEqual(store.response_count(self.app.survey_root, self.survey.survey_id), 12)
        self.assertEqual(self.words("qcol-count"), "12 (0 typed here, 12 from files)")
        self.click("qcol-analyze")
        self.assertEqual((self.app.route, len(self.app.session.df)), ("data", 12))
        self.assertEqual(self.app.session.dataset_survey_id, self.survey.survey_id)

    def test_the_password_has_to_be_long_and_typed_twice(self):
        self.view.visit(self.survey)
        self.click("qcol-key-create")
        for one, two, said in (("short", "", "5 of 12 characters"), ("aaaaaaaaaaaaaa", "", "Too simple"),
                               (PASSWORD, PASSWORD[:-1], "not the same yet"), (PASSWORD, PASSWORD, "✓")):
            self.type("qcol-password-one", one)
            self.type("qcol-password-two", two)
            self.assertIn(said, self.words("qcol-password-left"))
            self.assertEqual(self.w.find("qcol-password-save").disabled, said != "✓", one)
        self.assertEqual(sc.of_survey(self.app.survey_root, self.survey.survey_id), [])

    def test_without_a_saved_copy_nothing_stays(self):
        async def cancelled(*args):
            return None

        self.app.save_dialog = cancelled
        with self.assertRaises(ValueError):                 # there is no collection to unpack
            self.create()
        self.assertEqual((sc.of_survey(self.app.survey_root, self.survey.survey_id), self.kept.kept), ([], {}))
        self.assertTrue(self.there("qcol-key-create"))

    def test_the_copy_is_opened_before_anything_is_given_out(self):
        collection = self.create()
        self.assertFalse(collection.ready)
        self.assertFalse(self.there("qcol-page-save") or self.there("qcol-import-choose"))
        self.type("qcol-check-password", "another password")
        self.click("qcol-check")
        self.assertIn("does not open the copy", self.words("qcol-said-key"))
        self.w.saved[-1].write_text("{}", encoding="utf-8")            # damaged in the meantime
        self.type("qcol-check-password", PASSWORD)
        self.click("qcol-check")
        self.assertIn("or it is damaged", self.words("qcol-said-key"))
        self.click("qcol-start-again")
        self.assertEqual((sc.of_survey(self.app.survey_root, self.survey.survey_id), self.kept.kept), ([], {}))
        self.assertTrue(self.ready().ready)

    def test_the_limits_stand_before_the_button(self):
        """Not in a fold, and not only after the file is out."""
        self.ready()
        self.tell()
        shown = self.w.controls()
        order = [getattr(c, "data", None) for c in shown]
        self.assertLess(order.index("qcol-limits"), order.index("qcol-page-save"))
        words = self.words("qcol-limits")
        for piece in ("people with a computer", "iPhone or iPad", "No real phone, Windows computer or Mac has been tried yet", "no online survey",
                      "you cannot see who has begun or finished"):
            self.assertIn(piece, words)
        self.assertIn("did not give it back is not known here", self.words("qcol-step-import"))

    def test_the_language_of_the_questions_is_not_that_of_the_buttons(self):
        self.ready()
        self.tell()
        self.assertEqual((self.w.find("qcol-asks-in").value, self.w.find("qcol-language").value), ("lv", "lv"))
        self.w.choose("qcol-asks-in", "de")
        self.w.choose("qcol-language", "en")
        page = self.save_page()
        study = json.loads(re.search(r'id="study">(.*?)</script>', page, re.S)[1])
        self.assertEqual((study["language"], study["questions"][0]["prompt"]),
                         ("de", self.survey.questions[0]["prompt"]))
        self.assertIn('<html lang="en"', page)
        made, = sc.of_survey(self.app.survey_root, self.survey.survey_id)
        self.assertEqual((made.pages[-1]["language"], made.pages[-1]["asks_in"]), ("en", "de"))
        self.w.click("qcol-page-again")
        self.w.choose("qcol-asks-in", "")
        self.assertIn('"language":""', self.save_page())

    def test_the_right_to_give_it_out_is_the_researcher_s_to_state(self):
        self.ready()
        self.tell()
        self.assertTrue(self.w.find("qcol-page-save").disabled)
        self.type("qcol-returns", "x" * 501)
        self.assertTrue(self.there("qcol-returns-long"))
        self.type("qcol-returns", "")
        self.assertIn('"returns":""', self.save_page())

    def test_the_key_is_gone_and_its_copy_brings_it_back(self):
        collection = self.ready()
        copy = next(p for p in self.w.saved if p.name.endswith(sc.COPY_SUFFIX))
        self.kept.kept.clear()
        self.view.opened_keys.clear()
        self.app.render()
        self.assertIn("The key is not on this computer", self.words("qcol-step-key"))
        file = picked("a.txt", cases.response_text(collection, self.person(), "1" * 32))
        asyncio.run(self.view.files_picked([file]))
        self.assertIn("Its key is not on this computer", self.words("qcol-refused"))
        self.view.key_picked(SimpleNamespace(name=copy.name, path=str(copy), bytes=None))
        self.type("qcol-open-password", PASSWORD)
        self.click("qcol-open")
        self.assertIn("its key fits", self.words("qcol-said-key"))
        self.assertEqual(len(self.kept.kept), 1)
        asyncio.run(self.view.files_picked([file]))
        self.assertEqual(self.words("qcol-n-new"), "New: 1")

    def test_a_project_s_file_takes_the_collection_along_but_not_the_key(self):
        """The questionnaire is linked to the open project; its file (.sra)
        has the collection, how each response came, and no private key."""
        import zipfile

        app = self.app
        app.projects.create("Invented project")
        app.projects.link_questionnaire(self.survey.survey_id, self.survey.title)
        collection = self.ready()
        self.save_page()
        asyncio.run(self.view.files_picked([picked("a", cases.response_text(collection, self.person(), "7" * 32))]))
        self.click("qcol-take")
        secret = keys._scalar(self.view.key_of(collection.id))
        saved = self.w.root / "project.sra"
        app.projects.store.export_package(app.projects.info().id, saved, survey_root=app.survey_root)
        with zipfile.ZipFile(saved) as package:
            whole = b"".join(package.read(name) for name in package.namelist())
        self.assertIn(collection.id.encode(), whole)
        for form_of_it in (secret.encode(), keys.from_text(secret), keys.from_text(secret).hex().encode()):
            self.assertNotIn(form_of_it, whole)
        there = self.w.root / "restored"
        app.projects.store.import_package(saved, survey_root=there)
        again, = sc.of_survey(there, self.survey.survey_id)
        self.assertEqual((again, sc.origins(there, self.survey.survey_id)),
                         (sc.of_survey(app.survey_root, self.survey.survey_id)[0],
                          sc.origins(app.survey_root, self.survey.survey_id)))
        self.assertEqual(store.response_count(there, self.survey.survey_id), 1)
        # The key comes with its copy: the collection is known there.
        self.kept.kept.clear()
        survey = store.get_survey(there, self.survey.survey_id)
        copy = next(p for p in self.w.saved if p.name.endswith(sc.COPY_SUFFIX))
        plan = sc.recovery(there, survey, sc.read_copy(copy), PASSWORD)
        self.assertEqual((plan.action, plan.asks), ("known", ()))
        self.assertEqual(sc.recover(there, plan).definition(), collection.definition())
        self.assertEqual(len(self.kept.kept), 1)

    def test_a_key_of_the_same_questionnaire_that_was_published_twice(self):
        self.ready()
        copy = self.w.saved[-1]
        twin = store.create_survey(self.app.survey_root, self.survey.title, self.survey.description,
                                   list(self.survey.questions))
        self.view.visit(twin)
        self.recover(copy)
        self.assertIn("“Fictional calm”, version 1", self.view.said["key"][0])

    def test_a_file_that_comes_when_the_page_is_closed(self):
        collection = self.ready()
        file = picked("a", cases.response_text(collection, self.person(), "8" * 32))
        self.view.close()
        self.view.key_picked(file)
        asyncio.run(self.view.files_picked([file]))
        self.assertIsNone(self.view.report)
        self.assertFalse(self.there("qcol-open-password"))

    def recover(self, data: dict | Path, password: str = PASSWORD, *, w=None) -> None:
        """Choose a copy of a key and type its password, as a person does."""
        w = w or self.w
        view = w.app.pages["questionnaires"].given_out
        content = data.read_bytes() if isinstance(data, Path) else json.dumps(data).encode()
        view.key_picked(SimpleNamespace(name="copy.key.json", path=None, bytes=content))
        w.type("qcol-open-password", password)
        w.click("qcol-open")

    def another_computer(self, *, version: int = 1, identity: str = "") -> tuple[Workspace, store.SurveyDefinition]:
        """The same words were published there, under a number of their own."""
        there = Workspace(1440, root=self.w.root / "other", language=self.language)
        self.addCleanup(there.close)
        self.kept.kept.clear()
        same = store.create_survey(there.app.survey_root, self.survey.title, self.survey.description,
                                   list(self.survey.questions), about={"family": identity or self.survey.family,
                                                                       "version": version})
        there.app.navigate("questionnaires")
        there.app.pages["questionnaires"].given_out.visit(same)
        return there, same

    def test_on_another_computer(self):
        """The version came there with the file of the questionnaire; the copy
        of the key brings the collection."""
        collection = self.ready()
        copy = self.w.saved[-1]
        there, same = self.another_computer()
        self.recover(copy, w=there)
        view = there.app.pages["questionnaires"].given_out
        self.assertIn("The key fits", view.said["key"][0])
        asyncio.run(view.files_picked([picked("a.txt", cases.response_text(collection, self.person(), "2" * 32))]))
        self.assertEqual(view.report.numbers()["taken"], 1)
        other = store.create_survey(there.app.survey_root, "Another", "", list(self.survey.questions))
        view.visit(other)
        self.recover(copy, w=there)
        self.assertIn("is already here, with the questionnaire “Fictional calm”, version 1", view.said["key"][0])

    def test_a_copy_of_another_version_is_asked_about(self):
        """The same words are not the same version: the version that the
        participants answered is put back beside this one, when the
        researcher says so."""
        collection = self.ready()
        copy = self.w.saved[-1]
        there, second = self.another_computer(version=2)
        root, view = there.app.survey_root, there.app.pages["questionnaires"].given_out
        there.app.projects.create("Invented project")
        there.app.projects.link_questionnaire(second.survey_id, second.title)
        self.recover(copy, w=there)
        words = " ".join(there.texts())
        self.assertIn("“Fictional calm”, version 1", words)
        self.assertIn("they are two versions", words)
        self.assertIn("Nothing in it was changed after it was saved with this password", words)
        there.click("qcol-recover-cancel")
        self.assertEqual((sc.of_survey(root, second.survey_id), self.kept.kept, len(store.list_surveys(root))),
                         ([], {}, 1))
        self.recover(copy, w=there)
        there.click("qcol-recover-yes")
        first, = [one for one in store.list_surveys(root) if one.survey_id != second.survey_id]
        self.assertEqual((view.survey_id, first.family, first.version), (first.survey_id, self.survey.family, 1))
        self.assertIn("Version 1 is here again", view.said["key"][0])
        self.assertIn(first.survey_id, there.app.projects.questionnaire_ids())
        asyncio.run(view.files_picked([picked("a.txt", cases.response_text(collection, self.person(), "2" * 32))]))
        there.click("qcol-take")
        self.assertEqual([store.response_count(root, one.survey_id) for one in (first, second)], [1, 0])
        view.close()
        facts = there.find(f"survey-facts-{first.survey_id}").value
        self.assertRegex(facts, r"^Version 1 · put back from the copy of its key on \d{4}-\d\d-\d\d · ")

    def test_the_words_of_an_independent_study_are_asked_about_too(self):
        self.ready()
        copy = self.w.saved[-1]
        there, _ = self.another_computer(identity="9" * 32)
        self.recover(copy, w=there)
        self.assertIn("they can be two studies", " ".join(there.texts()))

    def test_a_copy_with_another_key_changes_nothing(self):
        """Finding 2 of the review of D56B: the working key was replaced."""
        collection = self.ready()
        stranger, before = keys.new_key(), dict(self.kept.kept)
        forged = sc.Collection(**{**collection.__dict__, "public_key": keys.public_text(stranger)})
        self.view.opened_keys.clear()
        self.recover(sc.copy_data(forged, stranger, PASSWORD, "Fictional calm"))
        self.assertIn("holds another key", self.words("qcol-said-key"))
        self.assertEqual(self.kept.kept, before)
        asyncio.run(self.view.files_picked([picked("a", cases.response_text(collection, self.person(), "5" * 32))]))
        self.assertEqual(self.words("qcol-n-new"), "New: 1")

    def test_a_changed_copy_is_told_as_such(self):
        """Finding 1: the identifier outside was believed."""
        self.ready()
        data = json.loads(self.w.saved[-1].read_text(encoding="utf-8"))
        data["collection"]["id"] = "f" * 32
        self.recover(data)
        self.assertIn("This file was changed after it was saved", self.words("qcol-said-key"))

    def test_a_copy_of_the_trial_version(self):
        """Of format 1: used after a yes, and never called verified."""
        import demonstration_study as demo

        asks = json.loads((ROOT / "tests" / "fixtures" / "key_copy_format_1.json").read_text(encoding="utf-8"))
        root = self.app.survey_root
        survey = store.create_survey(root, demo.TITLE, demo.ABOUT, demo.questions(), about={
            "family": demo.IDENTITY, "version": 1})
        self.view.visit(survey)
        self.recover(asks, demo.PASSWORD)
        words = " ".join(self.w.texts())
        self.assertIn("does not protect the title, the questionnaire, the version", words)
        self.assertNotIn("Nothing in it was changed", words)
        self.click("qcol-recover-yes")
        self.assertTrue(self.there("qcol-unprotected"))
        self.assertTrue(self.there("qcol-copy-again"))
        made, = sc.of_survey(root, survey.survey_id)
        self.assertEqual((made.ready, made.state["unprotected"]), (True, True))
        # Another copy protects everything, once it was opened.
        self.click("qcol-copy-again")
        self.type("qcol-password-one", PASSWORD)
        self.type("qcol-password-two", PASSWORD)
        self.click("qcol-password-save")
        self.assertTrue(self.there("qcol-copy-waits") and self.there("qinfo-responsible"))
        self.type("qcol-check-password", PASSWORD)
        self.click("qcol-check")
        self.assertFalse(self.there("qcol-unprotected") or self.there("qcol-copy-waits"))

    def test_a_key_whose_only_copy_is_of_the_trial_version(self):
        """Made here by the trial build: the collection is known, but the copy
        on the disk still protects the key only, and nothing said so."""
        collection = self.ready()
        self.assertFalse(self.there("qcol-unprotected"))
        root, key = self.app.survey_root, self.view.key_of(collection.id)
        older = {**sc.copy_data(collection, key, PASSWORD, "Fictional calm"), "format_version": 1,
                 "key": keys.lock(key, PASSWORD, collection.id)}
        with closing(sqlite3.connect(store._database(root, self.survey.survey_id))) as db, db:
            db.execute("UPDATE collections SET state = ?", (json.dumps({"copy_checked_on": "2026-12-30"}),))
        self.app.render()
        self.assertTrue(self.there("qcol-unprotected"))
        self.click("qcol-copy-again")
        for name in ("one", "two"):
            self.type(f"qcol-password-{name}", PASSWORD)
        self.click("qcol-password-save")
        self.type("qcol-check-password", PASSWORD)
        self.click("qcol-check")
        self.assertFalse(self.there("qcol-unprotected"))
        self.recover(older)                          # it still opens, and the better copy is not forgotten
        self.assertIn("its key fits", self.words("qcol-said-key"))
        self.assertFalse(self.there("qcol-unprotected"))

    def test_another_copy_when_the_password_is_forgotten(self):
        collection = self.ready()
        first = self.w.saved[-1]
        self.click("qcol-copy-again")
        for name in ("one", "two"):
            self.type(f"qcol-password-{name}", "five other words entirely new")
        self.click("qcol-password-save")
        second = self.w.saved[-1]
        self.assertNotEqual(first, second, "the copy that is known to open is not written over")
        self.assertTrue(first.is_file() and second.is_file())
        again, = sc.of_survey(self.app.survey_root, self.survey.survey_id)
        self.assertTrue(again.ready and again.state["copy_waits"])
        self.type("qcol-check-password", "five other words entirely new")
        self.click("qcol-check")
        again, = sc.of_survey(self.app.survey_root, self.survey.survey_id)
        self.assertEqual((again.id, again.state.get("copy_waits")), (collection.id, None))

    def test_a_key_under_the_wrong_version_is_told(self):
        """As the trial build of D56B could leave it behind."""
        collection = self.ready()
        copy = self.w.saved[-1]
        there, second = self.another_computer(version=2)
        sc._insert(there.app.survey_root, second.survey_id, dict(sc.read_copy(copy).parts), {"copy_checked_on": "2026-12-30"})
        view = there.app.pages["questionnaires"].given_out
        view.visit(second)
        data = {getattr(c, "data", None) for c in there.controls()}
        self.assertIn("qcol-misplaced", data)
        self.assertNotIn("qcol-page-save", data)
        said = self.words("qcol-misplaced", there)
        self.assertIn("Open the copy of that key to put version 1 back", said)
        self.assertNotIn("Responses to version 1 in this table", said)
        # Two answers that came in that way stay where they are, and are counted.
        with closing(sqlite3.connect(store._database(there.app.survey_root, second.survey_id))) as db, db:
            for n in "78":
                db.execute("INSERT INTO responses VALUES (?, ?, ?)", (n * 32, "2026-12-30T00:00:00", "{}"))
                db.execute("INSERT INTO origins VALUES (?, ?)", (n * 32, json.dumps(
                    {"came": "file", "collection": collection.id, "day": "2026-12-30"})))
        there.app.render()
        said = self.words("qcol-misplaced", there)
        self.assertIn("Responses to version 1 in this table: 2", said)
        self.recover(copy, w=there)
        there.click("qcol-recover-yes")
        first = view.survey_id
        view.visit(second)
        said = self.words("qcol-misplaced", there)
        self.assertIn("which is here too", said)
        self.assertNotIn("Open the copy", said)
        with closing(sqlite3.connect(store._database(there.app.survey_root, second.survey_id))) as db, db:
            db.execute("DELETE FROM origins")
        there.app.render()
        self.assertNotIn("qcol-misplaced", {getattr(c, "data", None) for c in there.controls()})
        view.visit(store.get_survey(there.app.survey_root, first))
        asyncio.run(view.files_picked([picked("a", cases.response_text(collection, self.person(), "6" * 32))]))
        self.assertEqual(view.report.numbers()["taken"], 1)

    def test_a_preview_opens_in_the_browser_and_can_save_nothing(self):
        opened = []
        self.addCleanup(lambda: self.app.page_preview and self.app.page_preview.stop())

        def page() -> str:
            with urllib.request.urlopen(f"{opened[-1]}page", timeout=10) as answer:
                return answer.read().decode()

        with mock.patch("page_preview.open_address", side_effect=opened.append):
            self.view.visit(self.survey)
            self.click("qcol-preview")
            self.assertEqual(len(opened), 1)
            self.assertIn('"preview":true', page())
            self.assertIn('"collection":null', page())
            self.view.close()
            # Also from the draft, as long as it is complete.
            builder = self.app.pages["questionnaires"]
            builder.load_draft(cases.every_kind()[:3], title="A draft", description="")
            builder._set_mode("preview")
            self.click("q-preview-browser")
            self.assertIn("A draft", page())
            builder.draft[1]["prompt"] = ""
            builder._set_mode("preview")
            self.click("q-preview-browser")
            self.assertEqual((len(opened), builder.mode, builder.selected), (2, "build", 1))

    def test_many_refused_files_are_counted(self):
        self.ready()
        asyncio.run(self.view.files_picked([picked(f"file {n}.txt", b"no") for n in range(30)]))
        self.assertIn("… and 22 more", self.words("qcol-refused"))
        self.click("qcol-refused-all")
        self.assertIn("file 29.txt", self.words("qcol-refused"))
        self.assertFalse(self.there("qcol-take"))
        self.assertIn("nothing new", self.words("qcol-not-stored"))

    def test_when_it_cannot_be_stored(self):
        collection = self.ready()
        asyncio.run(self.view.files_picked([picked("a", cases.response_text(collection, self.person(), "3" * 32))]))
        with mock.patch("survey_responses.take", side_effect=OSError("disk is full")):
            self.click("qcol-take")
        self.assertIn("Nothing was stored: disk is full", self.words("qcol-said-import"))
        self.click("qcol-take")                             # the report is still there
        self.assertEqual(store.response_count(self.app.survey_root, self.survey.survey_id), 1)


class HarmlessTests(Page):
    """What a stranger writes into a text goes as a text into everything that
    the program writes from it: a spreadsheet runs no formula, a document has
    no markup, and nothing is lost."""

    WORDS = ('=HYPERLINK("http://example.org","x")', "+1+1", "-2+3", "@SUM(A1:A9)", "=cmd|'/c calc'!A1", "<b>bold</b>",
             "</w:t><w:br/>", "&amp; <script>alert(1)</script>", "שלום \u202e dlrow", "😀 'quoted' \"twice\"; a, b",
             "\ttab first", "Ā" * 500)

    def test_texts_of_strangers_in_tables_and_reports(self):
        from docx import Document
        from openpyxl import load_workbook

        from data_loader import load_dataset_with_report

        collection = self.ready()
        base = {"consent": True, "programme": "Something else", "works": "No", "sources": ["None of these"],
                "calm_1": 1, "calm_2": 2, "calm_3": 3, "sure": 4}
        words = [text.strip() for text in self.WORDS]          # the page takes the spaces around a text away
        files = [picked(f"{n}", cases.response_text(collection, {**base, "other": text}, f"{n:032x}"))
                 for n, text in enumerate(words)]
        asyncio.run(self.view.files_picked(files))
        self.assertEqual(self.words("qcol-n-new"), f"New: {len(words)}")
        self.click("qcol-take")
        # The table with its codebook, for a spreadsheet and back.
        self.click("qcol-export")
        written = self.w.saved[-1]
        for line in written.read_text(encoding="utf-8-sig").splitlines()[1:]:
            self.assertNotRegex(line, r'(^|,)"?[=+@-](?!\d+(\.\d+)?(,|$))')
        back, _ = load_dataset_with_report(written)
        self.assertEqual(sorted(back["other"]), sorted(words))
        # In the program, as a result, in Word and in Excel.
        self.click("qcol-analyze")
        session = self.app.session
        self.assertEqual(sorted(session.df["other"]), sorted(words))
        session.confirm_level("other", "nominal")
        page = self.app.pages["analyze"]
        page._set_goal("describe")
        page.selection = {"variable": "other"}
        self.app.navigate("analyze")
        asyncio.run(page._run_guided())
        entry = session.results[-1]
        session.toggle_report(entry.id)
        self.app.navigate("reports")
        self.click("reports-export-docx")
        document = Document(str(self.w.saved[-1]))
        whole = "\n".join([p.text for p in document.paragraphs] + [c.text for t in document.tables for r in t.rows
                                                                    for c in r.cells])
        for text in words[:8]:
            self.assertIn(text, whole)
        import data_export as de

        path = self.w.root / "answers.xlsx"
        de.write_xlsx(path, [], data=session.df)
        cells = [cell for row in load_workbook(path).active.iter_rows() for cell in row]
        self.assertFalse([cell.value for cell in cells if cell.data_type == "f"])
        self.assertLessEqual(set(words), {cell.value for cell in cells})


class LatvianTests(Page):
    language = "lv"

    def test_the_way_in_latvian(self):
        collection = self.ready()
        self.assertIn('<html lang="lv"', self.save_page())
        asyncio.run(self.view.files_picked([picked("a", cases.response_text(collection, {"consent": True}, "4" * 32))]))
        self.assertIn("obligāti jāatbild", self.words("qcol-refused"))


class TextTests(unittest.TestCase):
    def test_every_reason_has_its_words(self):
        sources = {name: (ROOT / name).read_text(encoding="utf-8") for name in (
            "survey_responses.py", "survey_collection.py", "survey_keys.py", "survey_rules.py")}
        texts = collection_text.TEXTS
        for reason in re.findall(r'Refused\(\s*"(\w+)"', sources["survey_responses.py"]):
            self.assertIn(f"qcol.refused.{reason}", texts)
        for reason in re.findall(r'AnswerError\(.*?, "(\w+)"\)', sources["survey_rules.py"], re.S):
            self.assertIn(f"qcol.refused.answer.{reason}", texts)
        for reason in re.findall(r'CollectionError\("(\w+)"', sources["survey_collection.py"]):
            self.assertIn(f"qcol.error.{reason}", texts)
        for reason in re.findall(r'KeyProblem\("(\w+)"\)', sources["survey_collection.py"] + sources["survey_keys.py"]):
            self.assertIn(f"qcol.key.error.{reason}", texts)
        for name in ("day_after", "day_before"):
            self.assertIn(f"qcol.warning.{name}", texts)

    def test_nothing_is_promised_that_is_not_so(self):
        """No word of an online survey that there is, of anonymous answers,
        and of a security that somebody has confirmed."""
        for name, row in collection_text.TEXTS.items():
            for text in row:
                self.assertNotRegex(text, r"(?i)anonym|анонимн|guarantee|garant[ēi]|гарант|100 ?%|GDPR|VDAR", name)
        for text in collection_text.TEXTS["qcol.notice"]:
            self.assertRegex(text, r"no online survey|Tā nav tiešsaistes aptauja|не онлайн-опрос")
            self.assertRegex(text, r"No independent security specialist has approved|"
                                   r"Neatkarīgs drošības speciālists to vēl nav apstiprinājis|"
                                   r"Независимый специалист по безопасности это ещё не одобрил")

    def test_where_it_opens_says_what_was_tried(self):
        """A test is no person, an engine is not the browser itself, and what
        others report of Android is not our trial (docs D56B.1)."""
        for name, tried, not_tried in (
                ("qcol.page.where.1", ("Automatic tests have filled it in with Edge on Windows", "Automātiskās pārbaudēs tas ir aizpildīts pārlūkprogrammā Edge",
                                       "Автоматические проверки заполняли его в Edge на Windows"),
                 ("Nobody has tried Safari itself on a Mac yet", "Pašā Safari Mac datorā tas vēl nav izmēģināts",
                  "В самом Safari на Mac его ещё никто не пробовал")),
                ("qcol.page.where.2", ("others report", "ziņo citi", "по сообщениям других"),
                 ("no real phone", "Īstā tālrunī", "На настоящем телефоне"))):
            for text, yes, no in zip(collection_text.TEXTS[name], tried, not_tried, strict=True):
                self.assertIn(yes, text)
                self.assertIn(no, text)
        articles = [(ROOT / "handbook" / language / "questionnaire-file.md").read_text(encoding="utf-8")
                    for language in ("en", "lv", "ru")]
        for text, said in zip(articles, ("Safari itself on a Mac has not been tried yet", "pašā Safari Mac datorā tas vēl nav izmēģināts",
                                         "в самом Safari на Mac его ещё не пробовали"), strict=True):
            self.assertIn(said, text)

    def test_nobody_says_that_a_length_tells_nothing(self):
        """The filling makes it coarser and does not take it away; the test of
        it is in test_respondent_journey."""
        for path in [*(ROOT / "docs").rglob("*.md"), *(ROOT / "handbook").rglob("*.md"),
                     *(ROOT / "respondent").iterdir(), *ROOT.glob("survey_*.py"), ROOT / "README.md"]:
            text = " ".join(path.read_text(encoding="utf-8").split())
            self.assertNotRegex(text, r"(?i)length (says|tells) nothing", path.name)


if __name__ == "__main__":
    unittest.main()
