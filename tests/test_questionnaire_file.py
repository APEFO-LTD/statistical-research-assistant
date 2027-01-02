"""A questionnaire as a file (docs D46): what it holds and what it never
holds, the way there and back, and files that are damaged, newer, foreign or
hostile. Synthetic questionnaires only."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import random
import re
import sqlite3
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import flet as ft  # noqa: E402

import questionnaire_file as qf  # noqa: E402
import survey_storage as store  # noqa: E402
from test_questionnaire_drafts import questionnaire as every_kind  # noqa: E402
from workspace_harness import Workspace  # noqa: E402

LONG = "Ļoti gara atbilde ar garumzīmēm un komatiem, kas stāv vienā rindā: " + "vārds " * 8


def academic() -> list[dict]:
    """Two scales with codes of their own, reverse-scored items, two pages."""
    codes = {"0": "Never", "1": "Seldom", "2": "Sometimes", "3": "Often", "4": "Always"}
    items = [{"key": f"{scale}_{n}", "kind": "rating_scale", "prompt": f"Fictional {scale} item {n}.",
              "value_labels": dict(codes), "scale_id": scale, "section": f"The {scale} scale",
              "reverse_scored": n % 3 == 0, "required": True, "page": page,
              "page_title": f"Part {page}", "missing_options": {"PNA": "I prefer not to answer"}}
             for page, scale in ((1, "strain"), (2, "rest")) for n in range(1, 7)]
    return [{"key": "consent", "kind": "consent", "prompt": "I take part in this fictional study.",
             "required": True, "page_title": "Part 1"}, *items]


def social() -> list[dict]:
    """In Latvian: a rule on a choice, several answers, long labels."""
    return [
        {"key": "dzive", "kind": "single_choice", "prompt": "Kur jūs dzīvojat (izdomāts jautājums)?",
         "options": ["Rīgā", "Citā pilsētā", "Laukos", LONG[:118]], "required": True},
        {"key": "attalums", "kind": "number", "prompt": "Cik kilometru līdz tuvākajai skolai?",
         "condition": {"question": "dzive", "operator": "not_equals", "value": "Rīgā"}},
        {"key": "avoti", "kind": "multiple_choice", "prompt": "No kurienes uzzināt jaunumus?",
         "options": ["Radio", "Tīmeklis", "Kaimiņi", "Ne no viena"], "none_option": "Ne no viena"},
        {"key": "piezimes", "kind": "long_text", "prompt": "Vai vēlaties ko piebilst?"},
    ]


def marketing() -> list[dict]:
    """In Russian: agreement from 1 to 7 with named ends, a date, yes or no."""
    return [
        {"key": "kupil", "kind": "yes_no", "prompt": "Вы уже покупали у нас (вымышленный вопрос)?"},
        {"key": "ocenka", "kind": "likert7", "prompt": "Насколько вы довольны покупкой?",
         "min_label": "Совсем нет", "max_label": "Полностью",
         "condition": {"question": "kupil", "operator": "equals", "value": "Yes"}},
        {"key": "sovet", "kind": "likert5", "prompt": "Посоветуете ли вы нас знакомым?",
         "condition": {"question": "ocenka", "operator": "greater", "value": 4}},
        {"key": "kogda", "kind": "date", "prompt": "Когда вы были у нас в последний раз?"},
    ]


MADE = {"Fictional strain and rest": academic, "Izdomāta dzīves vietas aptauja": social,
        "Вымышленный опрос покупателей": marketing, "Every kind of question": every_kind}


class Base(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def data(self, questions=None, title="Fictional study", **more) -> dict:
        return qf.contents(title, "", academic() if questions is None else questions, **more)

    def file(self, data: dict) -> Path:
        return qf.write(self.root / "a.questionnaire.json", data)

    def spoilt(self, change, *, seal=True) -> bytes:
        """A file in which ``change`` changed something, sealed again."""
        data = self.data()
        change(data)
        if seal:
            data["fingerprint"] = qf._seal(data)
        return json.dumps(data, ensure_ascii=False).encode("utf-8")

    def refused(self, source, key: str) -> dict:
        with self.assertRaises(qf.QuestionnaireFileError) as caught:
            qf.read(source)
        self.assertEqual(caught.exception.key, key)
        return caught.exception.values


class RoundTripTests(Base):
    def test_a_published_questionnaire_comes_back_as_it_was(self):
        """Every part of the definition, in three languages, and the file made
        from what was read is the same file."""
        for title, questions in MADE.items():
            with self.subTest(title=title):
                survey = store.create_survey(self.root / "a", title, "Izdomāta informācija.",
                                             questions())
                reading = qf.read(self.file(qf.of_survey(survey, language="lv", rights="own")))
                self.assertEqual((reading.left_out, reading.problems(), reading.intact),
                                 ([], [], True))
                self.assertEqual(store.validate_questions(reading.questions),
                                 list(survey.questions))
                again = store.create_survey(self.root / "b", reading.title, reading.description,
                                            reading.questions, about=qf.draft_about(reading))
                self.assertEqual(again.about["fingerprint"], survey.about["fingerprint"])
                self.assertEqual(again.family, survey.family)
                self.assertEqual((reading.version, reading.language), (1, "lv"))
                first, second = (qf.of_survey(s)["questions"] for s in (survey, again))
                self.assertEqual(first, second)

    def test_random_questionnaires_lose_nothing(self):
        """300 questionnaires of 1 to 12 questions, also unfinished ones."""
        chance = random.Random(46)
        pool = [q for made in MADE.values() for q in made()]
        for _ in range(300):
            questions = [copy.deepcopy(chance.choice(pool)) for _ in range(chance.randint(1, 12))]
            for number, question in enumerate(questions):
                question["key"] = chance.choice([question["key"], f"q{number}", ""])
                question["required"] = chance.choice([True, False])
            reading = qf.read(json.dumps(self.data(questions)).encode())
            self.assertEqual(reading.left_out, [])
            keep = [{name: value for name, value in q.items()
                     if value not in (None, "", [], {}, False) or name in ("key", "prompt", "kind")}
                    for q in questions]
            self.assertEqual(reading.questions, keep)

    def test_a_questionnaire_from_before_versions(self):
        """Published before D45: its storage has no table about versions."""
        survey = store.create_survey(self.root, "Fictional old study", "", academic())
        with sqlite3.connect(self.root / f"survey_{survey.survey_id}.sqlite3") as db:
            db.execute("DROP TABLE about")
        old = store.get_survey(self.root, survey.survey_id)
        reading = qf.read(self.file(qf.of_survey(old)))
        self.assertEqual((reading.version, reading.identity), (1, survey.survey_id))
        self.assertEqual(store.validate_questions(reading.questions), list(survey.questions))

    def test_a_draft_may_be_unfinished(self):
        questions = academic()
        questions[3]["prompt"] = ""
        questions[4]["key"] = questions[2]["key"]                # the same name twice
        reading = qf.read(self.file(self.data(questions, title="")))
        self.assertEqual({(p.index, p.key) for p in reading.problems()} & {
            (None, "title_short"), (3, "prompt_short"), (4, "key_taken")},
            {(None, "title_short"), (3, "prompt_short"), (4, "key_taken")})


class ContentTests(Base):
    def test_only_the_definition_is_in_the_file(self):
        """Answers, paths, names of files and projects, keys: none of it, also
        where the program keeps it beside the questionnaire."""
        survey = store.create_survey(
            self.root, "Fictional study", "", marketing(), about={
                "family": "a" * 32, "version": 3, "project": "SECRET-project",
                "origin": "C:\\Users\\SECRET-name\\thesis.pdf", "api_key": "SECRET-key",
                "source": {"instrument": "Fictional instrument", "file": "SECRET-name.pdf",
                           "sha256": "b" * 64, "path": "/home/SECRET-name/x.pdf",
                           "confirmed": ["rights"]},
                "imported": {"rights": {"note": "SECRET-note"}}})
        store.submit_response(self.root, survey.survey_id, {"kupil": "Yes", "ocenka": "7",
                                                            "kogda": "2026-12-01"})
        text = self.file(qf.of_survey(survey, rights="permission", note="CC BY 4.0",
                                      program="SAYVIQ 1.0.0")).read_text(encoding="utf-8")
        self.assertNotIn("SECRET", text)
        self.assertNotIn("2026-12-01", text)
        self.assertNotIn("response", text)
        data = json.loads(text)
        self.assertEqual(set(data), {"format", "format_version", "made_with", "saved_at",
                                     "questionnaire", "rights", "source", "questions",
                                     "fingerprint"})
        self.assertEqual(data["source"], {"instrument": "Fictional instrument",
                                          "confirmed": ["rights"], "document_sha256": "b" * 64})
        self.assertEqual(data["rights"], {"statement": "permission", "note": "CC BY 4.0"})
        self.assertEqual((data["questionnaire"]["version"], data["questionnaire"]["identity"]),
                         (3, "a" * 32))

    def test_nothing_the_sender_confirmed_counts_as_confirmed(self):
        reading = qf.read(self.file(self.data(about={"source": {
            "instrument": "Fictional", "confirmed": ["items", "rights", "version"]}})))
        about = qf.draft_about(reading)
        self.assertEqual(about["to_confirm"], ["version", "scoring", "rights"])
        self.assertNotIn("confirmed", about["source"])
        self.assertEqual(about["imported"]["confirmed_by_sender"], ["items", "rights", "version"])
        plain = qf.draft_about(qf.read(self.file(self.data(social()))))
        self.assertEqual(plain["to_confirm"], ["version", "rights"], "there is nothing to score")

    def test_the_name_of_the_file_is_one_that_windows_accepts(self):
        self.assertEqual(qf.file_name("Kā: jūs? / atpūšaties <2>", 2),
                         "Kā_jūs_atpūšaties_2_v2.questionnaire.json")
        self.assertEqual(qf.file_name("???"), "questionnaire.questionnaire.json")
        self.assertLess(len(qf.file_name("x" * 200, 12)), 90)


class DocumentTests(unittest.TestCase):
    def test_the_document_describes_the_format_as_it_is(self):
        text = (ROOT / "docs" / "QUESTIONNAIRE_EXCHANGE.md").read_text(encoding="utf-8")
        parts = dict(zip(("before", "file", "question"), text.split("\n## ")[1:4]))
        named = lambda part: {name for line in parts[part].splitlines()  # noqa: E731
                              if line.startswith("| `") for name in
                              re.findall(r"`([a-z_0-9]+)`", line.split("|")[1])}
        self.assertEqual(named("question"), set(qf.FIELDS))
        self.assertEqual(named("file"), {"format", "format_version", "made_with", "saved_at",
                                         "questionnaire", "rights", "source", "questions",
                                         "fingerprint"})
        rows = {line.split("|")[1].strip(" `"): line for line in parts["file"].splitlines()
                if line.startswith("| `")}
        for name, known in (("questionnaire", qf.ABOUT), ("source", qf.SOURCE)):
            self.assertEqual(set(re.findall(r"`([a-z_0-9]+)`", rows[name].split("|")[2])),
                             set(known))
        for value in (*qf.RIGHTS, qf.FORMAT, *store.ALLOWED_TYPES, *store.CONDITION_OPS):
            self.assertIn(f"`{value}`", text)


class UntrustedTests(Base):
    def test_files_that_are_something_else(self):
        for raw, key in ((b"", "json"), (b"{", "json"), (b"\xff\xfe\x00", "json"), (b"[1]", "other"),
                         (b'{"format": "another"}', "other"), (b"[" * 200_000, "json"),
                         (b'{"format": "sayviq-questionnaire", "x": NaN}', "json"),
                         (b" " * (qf.MOST_BYTES + 1), "size")):
            with self.subTest(raw=raw[:30]):
                self.refused(raw, key)
        large = self.root / "large.json"
        large.write_bytes(b" " * (qf.MOST_BYTES + 1))
        self.refused(large, "size")

    def test_a_newer_format_is_not_guessed_at(self):
        values = self.refused(self.spoilt(lambda d: d.update(format_version=2, made_with="SAYVIQ 9")),
                              "version_newer")
        self.assertEqual(values, {"version": 2, "known": 1, "program": "SAYVIQ 9"})
        for version in (0, -1, "1", 1.5, True, None):
            self.refused(self.spoilt(lambda d: d.update(format_version=version)), "version_unknown")

    def test_a_name_that_stands_twice_is_refused(self):
        text = json.dumps(self.data()).replace('"prompt":', '"kind": "yes_no", "prompt":', 1)
        self.assertEqual(self.refused(text.encode(), "twice"), {"name": "kind"})

    def test_fields_of_a_wrong_type_stop_the_reading(self):
        for change in (lambda d: d.update(questions={}), lambda d: d.update(questions=[])):
            self.refused(self.spoilt(change), "empty")
        for name, value in (("prompt", 5), ("page", "1"), ("page", True), ("options", "A, B"),
                            ("options", [["A"]]), ("value_labels", ["A"]), ("required", "yes"),
                            ("value_labels", {"1": {"x": 1}}), ("condition", "works = Yes"),
                            ("prompt", "x" * (qf.MOST_TEXT + 1))):
            with self.subTest(name=name):
                values = self.refused(self.spoilt(
                    lambda d: d["questions"][2].update({name: value})), "shape")
                self.assertEqual(values["part"], f"question 3: {name}")
        self.refused(self.spoilt(lambda d: d.update(questions=[5])), "shape")
        self.refused(self.spoilt(lambda d: d.update(questions=d["questions"] * 200)), "many")

    def test_what_this_version_does_not_know_is_named(self):
        def change(data):
            data["theme"] = "dark"
            data["questionnaire"]["mood"] = "calm"
            data["questions"][1]["script"] = "import os; os.remove('x')"
            data["questions"][2]["kind"] = "slider"
            data["questions"][3]["condition"] = {"question": "consent", "operator": "equals",
                                                 "value": "Yes", "and": "x"}
            data["questions"][5]["condition"] = {"question": "strain_1"}

        reading = qf.read(self.spoilt(change))
        self.assertEqual(sorted(reading.left_out, key=str), sorted([
            ("field", None, "theme"), ("field", None, "mood"), ("field", 1, "script"),
            ("question", 3, "slider"), ("field", 2, "condition.and"), ("rule", 4, "")], key=str))
        self.assertEqual(len(reading.questions), 12, "the slider cannot be asked here")
        self.assertNotIn("script", reading.questions[1])
        problems = {p.index for p in reading.problems()}
        self.assertIn(4, problems, "the rule without its value has to be written again")
        self.assertIn(2, problems, "a consent question cannot be looked at by a rule")

    def test_rules_that_name_nothing_are_problems_not_code(self):
        def change(data):
            for place, rule in ((2, ("gone", "equals", "1")), (3, ("strain_4", "equals", 1)),
                                (4, ("strain_1", "__import__('os')", 1)),
                                (5, ("strain_1", "equals", "9"))):
                data["questions"][place]["condition"] = dict(zip(qf.RULE, rule))

        reading = qf.read(self.spoilt(change))
        self.assertEqual({p.index for p in reading.problems()}, {2, 3, 4, 5})
        with self.assertRaises(ValueError):
            store.create_survey(self.root, "Fictional", "", reading.questions)

    def test_a_changed_file_says_so(self):
        self.assertTrue(qf.read(self.spoilt(lambda d: None)).intact)
        changed = qf.read(self.spoilt(lambda d: d["questions"][1].update(prompt="Other wording"),
                                      seal=False))
        self.assertIs(changed.intact, False)
        self.assertIsNone(qf.read(self.spoilt(lambda d: d.pop("fingerprint"), seal=False)).intact)

    def test_an_identity_or_statement_that_is_none_is_left_out(self):
        def change(data):
            data["questionnaire"].update(identity="../../x", version=0, status="published")
            data["rights"]["statement"] = "free for all"
            data["source"] = {"document_sha256": "no"}

        reading = qf.read(self.spoilt(change))
        self.assertEqual((reading.identity, reading.version, reading.rights, reading.source),
                         ("", None, {}, {}))


class StandingTests(Base):
    def test_what_this_computer_has_of_the_same_questionnaire(self):
        survey = store.create_survey(self.root, "Fictional study", "", social())
        about = {"family": survey.family}
        here = lambda questions, version: qf.standing(self.root, qf.read(self.file(  # noqa: E731
            self.data(questions, about=about, version=version))))
        self.assertEqual(here(social(), 1), ("same", {"versions": "1", "next": 2, "version": 1}))
        changed = social()
        changed[0]["prompt"] = "Kur jūs dzīvojat tagad?"
        self.assertEqual(here(changed, 1), ("other", {"versions": "1", "next": 2, "version": 1}))
        # An unchanged file of a published version keeps its number (docs D56B.1).
        self.assertEqual(here(changed, 4), ("family", {"versions": "1", "next": 4}))
        self.assertEqual(qf.standing(self.root, qf.read(self.file(self.data(changed)))),
                         ("new", {}))


class ExchangePageTests(Base):
    """From one program to another, through the page."""

    def workspace(self, name: str, language: str = "en"):
        ws = Workspace(root=self.root / name, language=language)
        self.addCleanup(ws.close)
        ws.app.navigate("questionnaires")
        return ws, ws.app.pages["questionnaires"]

    def choose_rights(self, ws, value: str) -> None:
        group = ws.find("qfile-rights")
        ws.client_sets(group, value=value)
        ws.dispatch(group.on_change, SimpleNamespace(control=group, data=value))

    def saved(self, ws, *, rights="own") -> Path:
        self.choose_rights(ws, rights)
        ws.click("qfile-save")
        return ws.saved[-1]

    def test_the_way_from_one_computer_to_another(self):
        ws, page = self.workspace("a")
        page.load_draft(academic(), title="Fictional strain and rest")
        survey = page._publish()
        ws.click(f"save-file-{survey.survey_id}")
        self.assertTrue(ws.find("qfile-save").disabled, "whether it may be passed on is asked")
        path = self.saved(ws)
        self.assertIn(str(path), page.feedback[0])
        self.assertEqual(path.name, "Fictional_strain_and_rest_v1.questionnaire.json")

        other, builder = self.workspace("b", "lv")
        builder.files.open(str(path), path.name)
        self.assertIn("apgriezti vērtējamie: 4", other.find("qfile-parts").value)
        self.assertEqual(store.list_surveys(self.root / "b" / "surveys"), [])
        other.click("qfile-open-cancel")
        self.assertFalse(builder.open, "nothing was opened")
        builder.files.open(str(path), path.name)
        other.click("qfile-open")
        self.assertEqual((builder.selected, len(builder.draft)), (None, 13))
        other.click("q-publish")
        self.assertIsNone(other.page.dialog, "three confirmations come first")
        for key in ("version", "scoring"):
            other.check(f"qfile-confirm-{key}")
        self.assertTrue(builder.problems())
        other.check("qfile-confirm-rights")
        self.assertEqual(builder.problems(), [])
        other.check("qfile-confirm-scoring", False)
        self.assertTrue(builder.problems(), "a confirmation can be taken back")
        other.check("qfile-confirm-scoring")
        other.click("q-publish")
        other.click("q-publish-confirm")
        copy_, = store.list_surveys(self.root / "b" / "surveys")
        self.assertEqual(copy_.questions, survey.questions)
        self.assertEqual((copy_.family, copy_.version), (survey.family, 1))
        self.assertEqual(sorted(copy_.about["imported"]["confirmed"]),
                         ["rights", "scoring", "version"])

    def test_a_permission_has_to_be_named(self):
        ws, page = self.workspace("a")
        page.load_draft(social(), title="Izdomāta aptauja")
        ws.app.render()
        ws.click("q-save-file")
        self.choose_rights(ws, "permission")
        self.assertTrue(ws.find("qfile-save").disabled)
        ws.type("qfile-note", "CC BY 4.0")
        self.assertFalse(ws.find("qfile-save").disabled)
        ws.click("qfile-save")
        data = json.loads(ws.saved[-1].read_text(encoding="utf-8"))
        self.assertEqual(data["rights"], {"statement": "permission", "note": "CC BY 4.0"})
        self.assertEqual(data["questionnaire"]["identity"], page.about["family"])
        self.assertEqual(data["questionnaire"]["status"], "draft")

    def test_the_own_questionnaires_and_answers_stay(self):
        """The same questionnaire is here, published and with an answer, and a
        draft is open: the file opens beside them."""
        ws, page = self.workspace("a")
        page.load_draft(marketing(), title="Fictional customers")
        survey = page._publish()
        root = self.root / "a" / "surveys"
        store.submit_response(root, survey.survey_id, {"kupil": "No"})
        before = store.get_survey(root, survey.survey_id)
        ws.click(f"save-file-{survey.survey_id}")
        path = self.saved(ws)
        page.load_draft(social(), title="Another draft")
        ws.app.render()
        data = json.loads(path.read_text(encoding="utf-8"))
        data["questions"][0]["prompt"] = "Changed by hand (fictional)?"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        page.files.open(str(path), path.name)
        self.assertEqual(ws.find("qfile-intact").content.controls[1].controls[-1].value,
                         ws.app.t("qfile.intact.no"))
        self.assertTrue(ws.find("qfile-standing"))
        ws.click("qfile-open")
        self.assertEqual(store.get_survey(root, survey.survey_id), before)
        self.assertEqual(store.response_count(root, survey.survey_id), 1)
        ws.click("q-all")
        self.assertTrue(ws.has_text("Another draft") and ws.has_text("Fictional customers"))
        ws.click("q-draft-open-0")
        for key in ("version", "rights"):
            ws.check(f"qfile-confirm-{key}")
        page._publish()
        self.assertEqual(sorted(s.version for s in store.list_surveys(root)), [1, 2])

    def test_a_file_that_is_refused_says_why(self):
        for language in ("en", "lv", "ru"):
            ws, page = self.workspace(language, language)
            for raw, key in ((b"{", "json"), (b"{}", "other")):
                page.files.open(raw, "x.json")
                self.assertIsNone(ws.page.dialog)
                self.assertTrue(ws.find("q-feedback"))
                self.assertIn(ws.app.t(f"qfile.error.{key}", detail="").split("(")[0].rstrip(". "),
                              page.feedback[0])

    def test_a_file_with_much_to_say_is_summed_up(self):
        questions = academic()
        for question in questions[1:]:
            question["prompt"] = ""
        data = self.data(questions)
        data["questions"][1]["colour"] = "red"
        ws, page = self.workspace("a")
        page.files.open(json.dumps(data).encode(), "x.json")
        texts = "\n".join(ws.texts())
        self.assertIn("“colour”", texts)
        self.assertIn(ws.app.t("qfile.left_more", count=6), texts, "twelve, of which six are named")
        self.assertTrue([c for c in ws.controls() if isinstance(c, ft.AlertDialog)] or
                        ws.page.dialog)


if __name__ == "__main__":
    unittest.main()
