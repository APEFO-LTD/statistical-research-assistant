"""A questionnaire as a file for participants, in the program itself (docs
D56B): from a published version over the key, its checked copy and the saved
page to the answers that came back and their analysis. Invented answers only.
"""

from __future__ import annotations

import asyncio
import json
import random
import re
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests"):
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

    def words(self, data: str) -> str:
        found = []
        from ux_inventory import walk

        walk(self.w.find(data), lambda c, d: found.append(c))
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

    def save_page(self) -> str:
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

    def test_the_right_to_give_it_out_is_the_researcher_s_to_state(self):
        self.ready()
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

    def test_a_key_of_the_same_questionnaire_that_was_published_twice(self):
        self.ready()
        copy = self.w.saved[-1]
        twin = store.create_survey(self.app.survey_root, self.survey.title, self.survey.description,
                                   list(self.survey.questions))
        self.view.visit(twin)
        self.assertFalse(asyncio.run(self.view._opened(str(copy), PASSWORD, None)))
        self.assertIn("“Fictional calm”, version 1", self.view.said["key"][0])

    def test_a_file_that_comes_when_the_page_is_closed(self):
        collection = self.ready()
        file = picked("a", cases.response_text(collection, self.person(), "8" * 32))
        self.view.close()
        self.view.key_picked(file)
        asyncio.run(self.view.files_picked([file]))
        self.assertIsNone(self.view.report)
        self.assertFalse(self.there("qcol-open-password"))

    def test_on_another_computer(self):
        """The questionnaire came there as a file and was published again; the
        copy of the key brings the collection."""
        collection = self.ready()
        copy = self.w.saved[-1]
        there = Workspace(1440, root=self.w.root / "other")
        self.addCleanup(there.close)
        same = store.create_survey(there.app.survey_root, self.survey.title, self.survey.description,
                                   list(self.survey.questions))
        view = there.app.pages["questionnaires"].given_out
        there.app.navigate("questionnaires")
        view.visit(same)
        self.assertTrue(asyncio.run(view._opened(str(copy), PASSWORD, None)))
        asyncio.run(view.files_picked([picked("a.txt", cases.response_text(collection, self.person(), "2" * 32))]))
        self.assertEqual(view.report.numbers()["taken"], 1)
        other = store.create_survey(there.app.survey_root, "Another", "", list(self.survey.questions))
        view.visit(other)
        self.assertFalse(asyncio.run(view._opened(str(copy), PASSWORD, None)))
        self.assertIn("questionnaire with other content", view.said["key"][0])

    def test_a_preview_opens_in_the_browser_and_can_save_nothing(self):
        opened = []
        with mock.patch("workspace_library.open_with_system", side_effect=opened.append):
            self.view.visit(self.survey)
            self.click("qcol-preview")
            self.assertEqual(len(opened), 1)
            page = opened[0].read_text(encoding="utf-8")
            self.assertIn('"preview":true', page)
            self.assertIn('"collection":null', page)
            self.view.close()
            # Also from the draft, as long as it is complete.
            builder = self.app.pages["questionnaires"]
            builder.load_draft(cases.every_kind()[:3], title="A draft", description="")
            builder._set_mode("preview")
            self.click("q-preview-browser")
            self.assertIn("A draft", opened[1].read_text(encoding="utf-8"))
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


if __name__ == "__main__":
    unittest.main()
