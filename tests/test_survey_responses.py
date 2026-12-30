"""Responses that come back as files (docs D56B): what is taken is what was
sent, the same response counts once, everything else is refused with its
reason, and an import is stored whole or not at all.
"""

from __future__ import annotations

import json
import os
import random
import shutil
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / "tests"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import respondent_cases as cases  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_keys as keys  # noqa: E402
import survey_responses as sr  # noqa: E402
import survey_storage as ss  # noqa: E402

GIVEN = {"consent": True, "programme": "Mākslas", "works": "Yes", "hours": 25, "tired": "Long days\nand nights 😀",
         "sources": ["University library", "Open-access journals"], "calm_1": 4, "calm_2": "DK", "calm_3": 2,
         "examined": "2026-12-18", "sure": 6}
TODAY = date.today().isoformat()


class Study(unittest.TestCase):
    """A published questionnaire with a collection, in a folder of its own."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.survey = ss.create_survey(self.root, "An invented survey", "Invented answers only.",
                                       cases.every_kind())
        self.collection, self.key = sc.create(self.root, self.survey)
        self.r = random.Random(56)

    def text(self, given=GIVEN, name="", **changed) -> bytes:
        return cases.response_text(self.collection, given, name or cases.identifier(self.r),
                                   **{"day": TODAY, **changed}).encode()

    def examine(self, *sources, survey=None, key_of=None) -> sr.Report:
        return sr.examine(self.root, survey or self.survey, [(f"file {n}.txt", s) for n, s in enumerate(sources)],
                          key_of=key_of or (lambda _: self.key))

    def refusal(self, source, **more) -> tuple[str, dict]:
        item, = self.examine(source, **more).items
        self.assertEqual((item.state, item.answers), ("refused", None))
        return item.reason, item.values

    def rows(self) -> int:
        return ss.response_count(self.root, self.survey.survey_id)


class TakenTests(Study):
    def test_a_response_is_stored_as_it_was_sent(self):
        name = cases.identifier(self.r)
        report = self.examine(self.text(name=name))
        self.assertEqual(self.rows(), 0)                       # looking at it stores nothing
        self.assertEqual(sr.take(self.root, self.survey, report),
                         {"received": 1, "taken": 1, "known": 0, "twice": 0, "refused": {}})
        with closing(sqlite3.connect(ss._database(self.root, self.survey.survey_id))) as db:
            (stored, day, answers), = db.execute("SELECT * FROM responses").fetchall()
        self.assertEqual((stored, day), (name, TODAY))
        kept = json.loads(answers)
        self.assertEqual({k: v for k, v in kept.items() if v is not None}, {**GIVEN, "consent": 1})
        self.assertEqual(sc.origins(self.root, self.survey.survey_id), {name: {
            "came": "file", "collection": self.collection.id, "day": TODAY, "imported_on": TODAY, "page": 1}})
        self.assertEqual(sc.imports(self.root, self.survey.survey_id), [{
            "collection": self.collection.id, "on": TODAY, "received": 1, "taken": 1, "known": 0, "twice": 0,
            "refused": {}}])

    def test_the_same_file_again_is_no_second_respondent(self):
        file = self.text()
        sr.take(self.root, self.survey, self.examine(file))
        for again in (self.examine(file), self.examine(file, file)):
            self.assertEqual({item.state for item in again.items}, {"known"})
            self.assertEqual(sr.take(self.root, self.survey, again)["taken"], 0)
        self.assertEqual(self.rows(), 1)
        first = self.examine(new := self.text(), new)
        self.assertEqual([item.state for item in first.items], ["new", "twice"])
        sr.take(self.root, self.survey, first)
        sr.take(self.root, self.survey, first)                 # the button pressed twice
        self.assertEqual(self.rows(), 2)

    def test_two_windows_at_once(self):
        one, other = self.examine(file := self.text()), self.examine(file)
        self.assertEqual(sr.take(self.root, self.survey, one)["taken"], 1)
        self.assertEqual(sr.take(self.root, self.survey, other), {
            "received": 1, "taken": 0, "known": 1, "twice": 0, "refused": {}})
        self.assertEqual(self.rows(), 1)

    def test_all_or_nothing(self):
        report = self.examine(*[self.text() for _ in range(20)])
        with closing(sqlite3.connect(ss._database(self.root, self.survey.survey_id))) as db, db:
            db.execute("CREATE TRIGGER full BEFORE INSERT ON responses WHEN (SELECT COUNT(*) FROM responses) = 12 "
                       "BEGIN SELECT RAISE(ABORT, 'disk is full'); END")
        with self.assertRaises(sqlite3.DatabaseError):
            sr.take(self.root, self.survey, report)
        self.assertEqual((self.rows(), sc.origins(self.root, self.survey.survey_id),
                          sc.imports(self.root, self.survey.survey_id)), (0, {}, []))
        with closing(sqlite3.connect(ss._database(self.root, self.survey.survey_id))) as db, db:
            db.execute("DROP TRIGGER full")
        self.assertEqual(sr.take(self.root, self.survey, report)["taken"], 20)
        self.assertEqual(self.rows(), 20)

    def test_the_order_of_the_files_says_nothing(self):
        names = [cases.identifier(self.r) for _ in range(12)]
        files = [self.text(name=name) for name in names]
        sr.take(self.root, self.survey, self.examine(*files))
        frame = ss.responses_dataframe(self.root, self.survey.survey_id)
        self.assertEqual(list(frame["response_id"]), sorted(names))

    def test_a_mail_may_break_the_lines(self):
        text = self.text().decode()
        wrapped = "\r\n".join(text[at:at + 76] for at in range(0, len(text), 76))
        for source in (wrapped.encode(), b"\xef\xbb\xbf" + text.encode() + b"\n", ("  " + text + "\t").encode()):
            self.assertEqual(self.examine(source).items[0].state, "new")

    def test_a_path_is_read_and_left_as_it_is(self):
        path = self.root / "answers.txt"
        path.write_bytes(content := self.text())
        report = sr.examine(self.root, self.survey, [(path.name, str(path))], key_of=lambda _: self.key)
        sr.take(self.root, self.survey, report)
        self.assertEqual((self.rows(), path.read_bytes()), (1, content))

    def test_an_odd_day_is_told_and_taken(self):
        long_ago, later = "2001-01-01", (date.today() + timedelta(days=5)).isoformat()
        report = self.examine(self.text(day=long_ago), self.text(day=later), self.text(),
                              self.text(day=(date.today() + timedelta(days=1)).isoformat()))
        self.assertEqual([item.warnings for item in report.items], [["day_before"], ["day_after"], [], []])
        self.assertEqual({item.state for item in report.items}, {"new"})


class RefusedTests(Study):
    def test_what_is_no_response_file(self):
        page = b"<!doctype html><html><body>...</body><script>{\"format\":\"sayviq-collection\"}</script></html>"
        for source, reason in ((b"", "empty"), (b" \n", "empty"), (b"PK\x03\x04rest", "archive"),
                               (b"\x89PNG\r\n\x1a\n\x00\xff", "other"), ("Mans fails".encode(), "other"),
                               (b"{\"format\": \"sayviq-questionnaire\"}", "other"), (page, "page"),
                               (self.root / "gone.txt", "unreadable"), (self.root, "unreadable"),
                               (b"x" * (sr.MOST_BYTES + 1), "too_large"),
                               (self.text().replace(b"response.1.", b"response.2."), "newer"),
                               (self.text()[:60], "damaged"), (b"sayviq-response.1.xyz.AAAA", "damaged")):
            self.assertEqual(self.refusal(source)[0], reason, str(source)[:60])
        big = self.root / "big.txt"
        big.write_bytes(b"x" * (sr.MOST_BYTES + 1))
        self.assertEqual(self.refusal(big)[0], "too_large")

    def test_a_changed_character_anywhere(self):
        text = self.text()
        prefix = len(f"sayviq-response.1.{self.collection.id}.")
        for place in [*range(prefix), *range(prefix, len(text), 7), len(text) - 1]:
            other = b"A" if text[place:place + 1] != b"A" else b"B"
            item, = self.examine(text[:place] + other + text[place + 1:]).items
            self.assertEqual(item.state, "refused", place)
            self.assertIn(item.reason, {"other", "damaged", "newer", "unknown_collection", "sealed"}, place)
        for source in (text[:-3], text + b"AAAA", text[:prefix] + b"AAAA"):
            self.assertIn(self.refusal(source)[0], {"sealed", "damaged"})

    def test_sealed_for_somebody_else(self):
        self.assertEqual(self.refusal(self.text(key=keys.public_text(keys.new_key())))[0], "sealed")
        self.assertEqual(self.refusal(self.text(bound=keys.info(self.collection.id, "0" * 64)))[0], "sealed")
        self.assertEqual(self.refusal(self.text(bound=b""))[0], "sealed")
        self.assertEqual(self.refusal(self.text(), key_of=lambda _: keys.new_key())[0], "sealed")
        self.assertEqual(self.refusal(self.text(), key_of=lambda _: None)[0], "no_key")

    def test_another_version_and_another_questionnaire(self):
        questions = [dict(q) for q in self.survey.questions]
        questions[1]["options"] = [*questions[1]["options"], "Law"]
        second = ss.create_survey(self.root, self.survey.title, "", questions,
                                  about={"family": self.survey.family, "version": 2})
        sc.create(self.root, second)
        self.assertEqual(self.refusal(self.text(), survey=second), ("other_version", {"version": 1}))
        stranger = ss.create_survey(self.root, "Another study", "", questions[:3])
        self.assertEqual(self.refusal(self.text(), survey=stranger),
                         ("other_questionnaire", {"title": "An invented survey", "version": 1}))
        unknown = sc.Collection(**{**self.collection.__dict__, "id": "f" * 32})
        self.assertEqual(self.refusal(cases.response_text(unknown, GIVEN, "0" * 32).encode())[0],
                         "unknown_collection")
        # Made by hand: sealed for this collection, and naming another version inside.
        for wrong in ({"version": 2}, {"fingerprint": "0" * 64}, {"identity": "0" * 32}):
            asked = {**self.collection.questionnaire, **wrong}
            self.assertEqual(self.refusal(self.text(questionnaire=asked))[0], "version", str(wrong))
        self.assertEqual(self.refusal(self.text(questionnaire="2"))[0], "version")

    def test_what_stands_inside_is_checked_part_by_part(self):
        for changed, reason, part in (
                ({"format": "x"}, "inside", "format"), ({"format_version": 2}, "newer", None),
                ({"format_version": "1"}, "newer", None), ({"format_version": True}, "newer", None),
                ({"collection": "0" * 32}, "inside", "collection"), ({"response_id": "x"}, "inside", "response_id"),
                ({"response_id": 5}, "inside", "response_id"), ({"completed_on": "2026-13-01"}, "inside", "completed_on"),
                ({"completed_on": "2026-12-30T10:00"}, "inside", "completed_on"), ({"page": 0}, "inside", "page"),
                ({"page": True}, "inside", "page"), ({"answers": []}, "inside", "answers"),
                ({"answers": ...}, "inside", "answers"), ({"note": "hello"}, "inside", "note")):
            found, values = self.refusal(self.text(**changed))
            self.assertEqual((found, values.get("part")), (reason, part), str(changed))
        for plain in (b"{", b"[]", b"{\"a\":1,\"a\":2}", b"{\"x\":NaN}", b"[" * 100_000, b"\xff\xfe", b"null"):
            self.assertEqual(self.refusal(cases.sealed_text(self.collection, plain).encode())[0], "inside",
                             plain[:20])

    def test_every_rule_of_the_questionnaire_holds(self):
        for changed, reason, question in (
                ({"consent": None}, "required", "consent"), ({"consent": 1}, "consent", "consent"),
                ({"programme": "Law"}, "option", "programme"), ({"works": "yes"}, "option", "works"),
                ({"calm_1": 9}, "code", "calm_1"), ({"calm_1": "4"}, "form", "calm_1"),
                ({"calm_1": "XX"}, "code", "calm_1"), ({"works": "No"}, "not_asked", "hours"),
                ({"other": "x"}, "not_asked", "other"), ({"hours": "25"}, "form", "hours"),
                ({"hours": 1e13}, "number", "hours"), ({"hours": 10 ** 400}, "number", "hours"),
                ({"tired": "x" * 2001}, "text", "tired"), ({"tired": " x"}, "form", "tired"),
                ({"tired": "a\x00b"}, "form", "tired"),
                ({"examined": "30.12.2026"}, "date", "examined"), ({"sources": ["None of these", "x"]}, "option",
                                                                  "sources"),
                ({"sources": ["Open-access journals", "University library"]}, "form", "sources"),
                ({"sources": "University library"}, "distinct", "sources"), ({"admin": 1}, "unknown", "admin")):
            answers = {k: v for k, v in {**GIVEN, **changed}.items() if v is not None}
            self.assertEqual(self.refusal(self.text(answers)), (f"answer.{reason}", {"question": question}),
                             str(changed)[:60])
        half = {**GIVEN, "tired": "a\ud800"}               # half a character, written in two ways
        self.assertEqual(self.refusal(self.text(half, plain_letters=True))[0], "answer.form")
        self.assertEqual(self.refusal(self.text(half))[0], "inside")
        self.assertEqual(self.rows(), 0)

    def test_one_identifier_with_two_contents_is_not_settled_by_the_program(self):
        name = cases.identifier(self.r)
        one, other = self.text(name=name), self.text({**GIVEN, "sure": 1}, name=name)
        self.assertEqual({item.reason for item in self.examine(one, other).items}, {"conflict"})
        sr.take(self.root, self.survey, self.examine(one))
        self.assertEqual(self.refusal(other)[0], "conflict")
        self.assertEqual(self.examine(one).items[0].state, "known")
        self.assertEqual(self.rows(), 1)

    def test_a_mixed_heap(self):
        good = [self.text() for _ in range(5)]
        report = self.examine(good[0], b"no", good[1], good[1], self.text({**GIVEN, "sure": 9}), *good[2:])
        numbers = sr.take(self.root, self.survey, report)
        self.assertEqual(numbers, {"received": 8, "taken": 5, "known": 0, "twice": 1,
                                   "refused": {"other": 1, "answer.code": 1}})
        by_collection = {one["collection"]: one for one in sc.imports(self.root, self.survey.survey_id)}
        self.assertEqual(by_collection[""]["refused"], {"other": 1})
        self.assertEqual(by_collection[self.collection.id]["received"], 7)
        self.assertNotIn("file 1.txt", json.dumps(sc.imports(self.root, self.survey.survey_id)))


class CollectionTests(Study):
    PASSWORD = "four words in a row"

    def test_its_definition_never_changes_and_what_happens_is_kept(self):
        self.assertFalse(self.collection.ready)
        before = self.collection.definition()
        later = sc.note(self.root, self.collection, copy_checked_on=TODAY)
        sc.note_page(self.root, later, "<html>1</html>", language="lv")
        sc.note_page(self.root, later, "<html>1</html>", language="lv")
        again, = sc.of_survey(self.root, self.survey.survey_id)
        self.assertTrue(again.ready)
        self.assertEqual((again.definition(), len(again.pages), again.pages[0]["language"]), (before, 1, "lv"))
        self.assertEqual(before["questionnaire"]["fingerprint"], self.survey.about["fingerprint"])

    def test_the_private_key_is_nowhere_in_the_database(self):
        sr.take(self.root, self.survey, self.examine(self.text()))
        whole = ss._database(self.root, self.survey.survey_id).read_bytes()
        scalar = keys._scalar(self.key)
        self.assertNotIn(scalar.encode(), whole)
        self.assertNotIn(keys.from_text(scalar), whole)
        self.assertIn(self.collection.public_key.encode(), whole)

    def test_only_an_unused_one_can_be_taken_back(self):
        used = sc.note_page(self.root, self.collection, "<html>")
        with self.assertRaises(sc.CollectionError):
            sc.discard(self.root, used)
        fresh, _ = sc.create(self.root, self.survey)
        sc.discard(self.root, fresh)
        self.assertEqual([c.id for c in sc.of_survey(self.root, self.survey.survey_id)], [self.collection.id])

    def test_a_questionnaire_from_before_is_read_and_can_have_one(self):
        old = ss.create_survey(self.root, "From before", "", cases.every_kind()[:2])
        with closing(sqlite3.connect(ss._database(self.root, old.survey_id))) as db, db:
            db.execute("DROP TABLE about")
        old = ss.get_survey(self.root, old.survey_id)
        self.assertEqual((sc.of_survey(self.root, old.survey_id), sc.origins(self.root, old.survey_id),
                          sc.imports(self.root, old.survey_id)), ([], {}, []))
        made, _ = sc.create(self.root, old)
        self.assertEqual((made.identity, made.version), (old.survey_id, 1))

    def test_the_copy_brings_it_back_on_another_computer(self):
        file = self.root / "copy.key.json"
        sc.write_copy(file, sc.copy_data(self.collection, self.key, self.PASSWORD, self.survey.title, "SAYVIQ"))
        self.assertNotIn(keys._scalar(self.key), file.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as other:
            # There the questionnaire came as a file and was published again: version 1, another number.
            there = ss.create_survey(other, self.survey.title, self.survey.description, list(self.survey.questions))
            copy = sc.read_copy(file)
            self.assertEqual(copy.title, self.survey.title)
            key = copy.open(self.PASSWORD)
            attached = sc.attach(other, there, copy)
            self.assertEqual((attached.id, attached.ready), (self.collection.id, True))
            self.assertEqual(sc.attach(other, there, copy).id, attached.id)
            report = sr.examine(other, there, [("a", self.text())], key_of=lambda _: key)
            self.assertEqual(sr.take(other, there, report)["taken"], 1)
            changed = ss.create_survey(other, self.survey.title + "!", "", list(self.survey.questions))
            with self.assertRaises(sc.CollectionError) as caught:
                sc.attach(other, changed, copy)
            self.assertEqual(caught.exception.reason, "other_content")

    def test_a_copy_that_does_not_fit_or_is_damaged(self):
        data = sc.copy_data(self.collection, self.key, self.PASSWORD, "x")
        for password in ("wrong password", ""):
            with self.assertRaises(keys.KeyProblem) as caught:
                sc.read_copy(json.dumps(data).encode()).open(password)
            self.assertEqual(caught.exception.reason, "password")
        stranger, _ = sc.create(self.root, self.survey)
        mixed = {**data, "collection": stranger.definition()}
        with self.assertRaises(keys.KeyProblem) as caught:
            sc.read_copy(json.dumps(mixed).encode()).open(self.PASSWORD)
        self.assertEqual(caught.exception.reason, "other")
        for wrong, reason in (({"format": "x"}, "copy"), ({"format_version": 2}, "newer"), ({"key": 5}, "copy"),
                              ({"collection": {}}, "copy"), ({"collection": None}, "copy")):
            with self.assertRaises(keys.KeyProblem, msg=str(wrong)) as caught:
                sc.read_copy(json.dumps({**data, **wrong}).encode())
            self.assertEqual(caught.exception.reason, reason, str(wrong))
        for raw in (b"", b"{", b"[]", os.urandom(300), b"x" * 200_000):
            with self.assertRaises(keys.KeyProblem):
                sc.read_copy(raw)


if __name__ == "__main__":
    unittest.main()
