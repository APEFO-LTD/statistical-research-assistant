"""What can be recovered with the copy of a key, and what is refused (docs
D56B.1): everything that a copy says is protected together with the key, a
known collection is never given another one, a collection stands only under
the version that its participants answered, and what fails changes nothing.

The first three classes began as failing tests for the findings of the
review of ``d26cd61``.
"""

from __future__ import annotations

import copy as copies
import hashlib
import json
import random
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / "tests", ROOT / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import demonstration_study as demo  # noqa: E402
import questionnaire_file as qf  # noqa: E402
import respondent_cases as cases  # noqa: E402
import secret_store  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_keys as keys  # noqa: E402
import survey_responses as sr  # noqa: E402
import survey_storage as ss  # noqa: E402
from test_survey_keys import FakeStore  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"
PASSWORD = "four words in a row"
GIVEN = {"consent": True, "programme": "Business", "works": "No", "sources": ["None of these"], "calm_1": 4,
         "calm_2": "DK", "calm_3": 2, "sure": 6}


class Study(unittest.TestCase):
    """A published version with a collection whose key this computer keeps,
    three responses of its participants, and the copy of the key."""

    def setUp(self):
        self.store = FakeStore()
        # The least number of rounds that a copy may have: these tests open many.
        for patch in (mock.patch.object(secret_store, "_BACKEND", self.store),
                      mock.patch.object(keys, "ROUNDS", keys.ROUNDS_KNOWN[0])):
            patch.start()
            self.addCleanup(patch.stop)
        self.root = self.folder()
        self.survey = ss.create_survey(self.root, "An invented survey", "Invented answers only.", cases.every_kind())
        self.collection, self.key = sc.create(self.root, self.survey)
        keys.keep(self.collection.id, self.key)
        self.data = sc.copy_data(self.collection, self.key, PASSWORD, self.survey.title, "SAYVIQ 1")
        self.collection = sc.recover(self.root, self.plan(self.data))
        r = random.Random(561)
        self.answers = [(f"{n}.txt", cases.response_text(self.collection, GIVEN, cases.identifier(r)).encode())
                        for n in range(3)]

    def folder(self) -> Path:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        return Path(folder.name)

    @staticmethod
    def copy(data: dict) -> sc.KeyCopy:
        return sc.read_copy(json.dumps(data).encode())

    def plan(self, data: dict, password: str = PASSWORD, *, root=None, survey=None) -> sc.Recovery:
        return sc.recovery(root or self.root, survey or self.survey, self.copy(data), password)

    def same_version(self, root, *, version=1, identity=None, **changed) -> ss.SurveyDefinition:
        """A version with the same content on another computer."""
        return ss.create_survey(root, changed.get("title", self.survey.title), self.survey.description,
                                list(self.survey.questions),
                                about={"family": identity or self.survey.family, "version": version})

    def everything(self, root=None) -> tuple:
        """All that a failed recovery must leave as it is."""
        files = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in (root or self.root).iterdir()}
        return files, dict(self.store.kept)

    def refused(self, kind, reason: str, work, *, root=None) -> Exception:
        """``work`` is refused for this reason, and nothing has changed."""
        before = self.everything(root)
        with self.assertRaises(kind) as caught:
            work()
        self.assertEqual(caught.exception.reason, reason)
        self.assertEqual(self.everything(root), before)
        return caught.exception

    def opens(self, root=None, survey=None) -> int:
        """How many of the original responses the kept key opens."""
        return len(sr.examine(root or self.root, survey or self.survey, self.answers).new)


class ProtectedCopyTests(Study):
    """Finding 1: what stands beside the key was believed."""

    def changed(self, *place, value) -> dict:
        data = copies.deepcopy(self.data)
        part = data
        for name in place[:-1]:
            part = part[name]
        self.assertNotEqual(part[place[-1]], value)
        part[place[-1]] = value
        return data

    def test_no_part_of_the_definition_can_be_changed(self):
        other = keys.public_text(keys.new_key())
        for place, value in ((("collection", "id"), "f" * 32),
                             (("collection", "questionnaire", "identity"), "e" * 32),
                             (("collection", "questionnaire", "version"), 2),
                             (("collection", "questionnaire", "fingerprint"), "d" * 64),
                             (("collection", "created_on"), "2020-01-01"),
                             (("collection", "public_key"), other),
                             (("title",), "Another study")):
            with self.subTest(place=place):
                data = self.changed(*place, value=value)
                self.refused(keys.KeyProblem, "changed", lambda: self.copy(data).open(PASSWORD))
                self.refused(keys.KeyProblem, "changed", lambda: self.plan(data))

    def test_a_key_of_another_copy_cannot_be_put_into_it(self):
        other, key = sc.create(self.root, self.survey)
        theirs = sc.copy_data(other, key, PASSWORD, self.survey.title)
        self.refused(keys.KeyProblem, "changed", lambda: self.plan({**self.data, "key": theirs["key"]}))

    def test_it_cannot_be_passed_off_as_one_of_the_older_format(self):
        """There the definition was not protected: a changed copy must not
        get in by saying that it is old."""
        data = {**self.changed("collection", "questionnaire", "version", value=2), "format_version": 1}
        self.refused(keys.KeyProblem, "changed", lambda: self.plan(data))

    def test_what_is_protected_is_what_the_file_says(self):
        copy = self.copy(self.data)
        self.assertTrue(copy.protected)
        self.assertEqual((copy.parts["id"], copy.title), (self.collection.id, self.survey.title))
        inside = keys.unlock(self.data["key"], PASSWORD)
        self.assertEqual(inside.about, {name: value for name, value in self.data.items() if name != "key"})
        self.assertEqual(self.data["format_version"], 2)

    def test_a_wrong_password_and_a_damaged_copy(self):
        self.refused(keys.KeyProblem, "password", lambda: self.plan(self.data, "another password"))
        parts = self.data["key"].split(".")
        for place in range(1, 5):
            raw = bytearray(keys.from_text(parts[place]))
            raw[-1] ^= 1
            damaged = ".".join([*parts[:place], keys.to_text(bytes(raw)), *parts[place + 1:]])
            self.refused(keys.KeyProblem, "password", lambda: self.plan({**self.data, "key": damaged}))
        text = json.dumps(self.data).encode()
        for raw in (text[:-40], text[:200], b"", b"{}", b"\x00" * 50, text.replace(b"sayviq-key", b"another-one")):
            self.refused(keys.KeyProblem, "copy", lambda: sc.read_copy(raw))


class OlderCopyTests(Study):
    """A copy of format 1, as the demonstration of D56B had it: the password
    protects the key and the identifier of the collection, nothing else."""

    OLD_PASSWORD = "invented answers only"

    def setUp(self):
        super().setUp()
        self.old = json.loads((FIXTURES / "key_copy_format_1.json").read_text(encoding="utf-8"))
        self.elsewhere = self.folder()
        asks = self.old["collection"]["questionnaire"]
        self.demo = ss.create_survey(self.elsewhere, demo.TITLE, demo.ABOUT, demo.questions(),
                                     about={"family": asks["identity"], "version": asks["version"]})

    def older(self, data=None) -> sc.Recovery:
        return sc.recovery(self.elsewhere, self.demo, self.copy(data or self.old), self.OLD_PASSWORD)

    def test_it_still_opens_and_says_what_it_does_not_protect(self):
        self.assertFalse(self.copy(self.old).protected)
        plan = self.older()
        self.assertEqual((plan.action, plan.asks), ("attach", ("unprotected",)))
        self.refused(sc.CollectionError, "not_agreed", lambda: sc.recover(self.elsewhere, plan), root=self.elsewhere)
        made = sc.recover(self.elsewhere, plan, agreed={"unprotected"})
        self.assertTrue(made.ready and made.state["unprotected"])
        self.assertEqual(made.state["copy_format"], 1)

    def test_its_identifier_and_its_public_key_are_compared(self):
        for name, value in (("id", "f" * 32), ("public_key", keys.public_text(keys.new_key()))):
            data = copies.deepcopy(self.old)
            data["collection"][name] = value
            self.refused(keys.KeyProblem, "changed", lambda: self.older(data), root=self.elsewhere)

    def test_a_known_collection_vouches_for_it(self):
        """What the computer knows already is the measure, not the file."""
        known = sc.recover(self.elsewhere, self.older(), agreed={"unprotected"})
        self.assertEqual((self.older().action, self.older().asks), ("known", ()))
        changed = copies.deepcopy(self.old)
        changed["collection"]["questionnaire"]["version"] = 7
        self.refused(keys.KeyProblem, "conflict", lambda: self.older(changed), root=self.elsewhere)
        self.assertEqual(sc.of_survey(self.elsewhere, self.demo.survey_id), [known])

    def test_a_new_copy_protects_everything(self):
        made = sc.recover(self.elsewhere, self.older(), agreed={"unprotected"})
        fresh = sc.copy_data(made, keys.kept(made.id), PASSWORD, self.demo.title)
        plan = sc.recovery(self.elsewhere, self.demo, self.copy(fresh), PASSWORD)
        again = sc.recover(self.elsewhere, plan)
        self.assertEqual((plan.asks, again.state["copy_format"], again.state.get("unprotected")), ((), 2, None))


class KnownCollectionTests(Study):
    """Finding 2: a collection was recognised by its identifier alone."""

    def test_another_key_pair_with_the_same_identifier(self):
        stranger = keys.new_key()
        forged = sc.Collection(**{**self.collection.__dict__, "public_key": keys.public_text(stranger)})
        data = sc.copy_data(forged, stranger, "another password", self.survey.title)
        self.refused(keys.KeyProblem, "other_key", lambda: self.plan(data, "another password"))
        self.assertEqual(self.opens(), 3)

    def test_the_right_key_with_another_definition(self):
        for name, value in (("identity", "e" * 32), ("version", 2), ("fingerprint", "d" * 64),
                            ("created_on", "2020-01-01")):
            forged = sc.Collection(**{**self.collection.__dict__, name: value})
            data = sc.copy_data(forged, self.key, PASSWORD, self.survey.title)
            self.refused(keys.KeyProblem, "conflict", lambda: self.plan(data))
        self.assertEqual(self.opens(), 3)

    def test_a_working_key_is_not_written_again(self):
        with mock.patch.object(self.store, "set", side_effect=AssertionError("written")):
            sc.recover(self.root, self.plan(self.data))
        self.assertEqual(self.opens(), 3)

    def test_a_key_that_is_gone_or_broken_comes_back(self):
        target, = self.store.kept
        for broken in (None, "not a key", keys._scalar(keys.new_key())):
            self.store.kept.clear()
            if broken:
                self.store.kept[target] = broken
            self.assertEqual(self.opens(), 0)
            again = sc.recover(self.root, self.plan(self.data))
            self.assertEqual((again.id, self.opens()), (self.collection.id, 3))

    def test_a_kept_key_that_does_not_fit_is_no_key(self):
        """The build that the review looked at could replace a working key.
        Then its copy is asked for; the participants are not told to have
        sent changed files."""
        target, = self.store.kept
        self.store.kept[target] = keys._scalar(keys.new_key())
        reasons = {item.reason for item in sr.examine(self.root, self.survey, self.answers).items}
        self.assertEqual(reasons, {"no_key"})
        sc.recover(self.root, self.plan(self.data))
        self.assertEqual(self.opens(), 3)

    def test_a_collection_that_came_from_elsewhere_is_not_thrown_away(self):
        """Its participants may have files."""
        there = self.folder()
        survey = self.same_version(there)
        made = sc.recover(there, self.plan(self.data, root=there, survey=survey))
        self.refused(sc.CollectionError, "in_use", lambda: sc.discard(there, made), root=there)

    def test_the_same_copy_twice(self):
        for _ in range(2):
            plan = self.plan(self.data)
            self.assertEqual((plan.action, plan.asks), ("known", ()))
            sc.recover(self.root, plan)
        self.assertEqual(len(sc.of_survey(self.root, self.survey.survey_id)), 1)


class VersionTests(Study):
    """Finding 3: the same words were taken for the same version."""

    def setUp(self):
        super().setUp()
        self.elsewhere = self.folder()
        self.store.kept.clear()                              # another computer

    def there(self, survey, data=None) -> sc.Recovery:
        return self.plan(data or self.data, root=self.elsewhere, survey=survey)

    def test_the_same_version_under_another_local_number(self):
        survey = self.same_version(self.elsewhere)
        self.assertNotEqual(survey.survey_id, self.survey.survey_id)
        plan = self.there(survey)
        self.assertEqual((plan.action, plan.asks), ("attach", ()))
        made = sc.recover(self.elsewhere, plan)
        self.assertEqual((made.definition(), made.survey_id), (self.collection.definition(), survey.survey_id))
        self.assertEqual(sr.take(self.elsewhere, survey, sr.examine(self.elsewhere, survey, self.answers))["taken"], 3)

    def test_another_version_with_the_same_words_does_not_get_it(self):
        second = self.same_version(self.elsewhere, version=2)
        plan = self.there(second)
        self.assertEqual((plan.action, plan.asks), ("restore", ("restore",)))
        self.refused(sc.CollectionError, "not_agreed", lambda: sc.recover(self.elsewhere, plan), root=self.elsewhere)
        made = sc.recover(self.elsewhere, plan, agreed={"restore"})
        first = ss.get_survey(self.elsewhere, made.survey_id)
        self.assertNotEqual(first.survey_id, second.survey_id)
        self.assertEqual((first.family, first.version, first.questions, first.title),
                         (self.survey.family, 1, self.survey.questions, self.survey.title))
        self.assertEqual(first.about["restored"]["collection"], self.collection.id)
        self.assertEqual(sc.of_survey(self.elsewhere, second.survey_id), [])
        report = sr.examine(self.elsewhere, first, self.answers)
        self.assertEqual(sr.take(self.elsewhere, first, report)["taken"], 3)
        self.assertEqual(ss.response_count(self.elsewhere, second.survey_id), 0)
        self.assertEqual({one["questionnaire"]["version"] for one in
                          sc.origins(self.elsewhere, first.survey_id).values()}, {1})
        refused, *_ = sr.examine(self.elsewhere, second, self.answers).items
        self.assertEqual((refused.reason, refused.values), ("other_version", {"version": 1}))

    def test_a_version_that_was_put_back_says_so(self):
        """The day on which it was published is not known here."""
        second = self.same_version(self.elsewhere, version=2)
        made = sc.recover(self.elsewhere, self.there(second), agreed={"restore"})
        first = ss.get_survey(self.elsewhere, made.survey_id)
        self.assertEqual(first.about.get("published_at", ""), "")
        self.assertRegex(first.about["restored"]["on"], r"^\d{4}-\d\d-\d\d$")
        self.assertEqual(first.about["restored"]["words_of"], {"identity": second.family, "version": 2})
        self.assertNotIn("published_at", qf.of_survey(first)["questionnaire"])

    def test_one_version_that_stands_here_twice(self):
        """A project file brings the version with its collection beside the one
        that was put back: the copy works on the page of each."""
        first, second = self.same_version(self.elsewhere), self.same_version(self.elsewhere)
        for survey in (first, second):
            sc._insert(self.elsewhere, survey.survey_id, dict(self.copy(self.data).parts), {})
        for survey in (first, second):
            self.assertEqual(self.there(survey).action, "known")
            self.assertEqual(sc.recover(self.elsewhere, self.there(survey)).survey_id, survey.survey_id)

    def test_when_the_right_version_is_here_too(self):
        first, second = self.same_version(self.elsewhere), self.same_version(self.elsewhere, version=2)
        problem = self.refused(sc.CollectionError, "its_version", lambda: self.there(second), root=self.elsewhere)
        self.assertEqual(problem.values, {"title": self.survey.title, "version": 1})
        self.assertEqual(self.there(first).action, "attach")

    def test_an_independent_study_with_the_same_words_stays_apart(self):
        theirs = self.same_version(self.elsewhere, identity="9" * 32)
        ss.submit_response(self.elsewhere, theirs.survey_id, cases.typed(list(theirs.questions), GIVEN))
        before = self.everything(self.elsewhere)[0]
        made = sc.recover(self.elsewhere, self.there(theirs), agreed={"restore"})
        ours = ss.get_survey(self.elsewhere, made.survey_id)
        sr.take(self.elsewhere, ours, sr.examine(self.elsewhere, ours, self.answers))
        after = self.everything(self.elsewhere)[0]
        self.assertEqual({name: after[name] for name in before}, before)
        self.assertEqual([ss.response_count(self.elsewhere, s) for s in (theirs.survey_id, ours.survey_id)], [1, 3])

    def test_a_version_number_that_other_words_have(self):
        """Two versions 1 of one questionnaire cannot stand here."""
        ss.create_survey(self.elsewhere, "Other words", "", list(self.survey.questions),
                         about={"family": self.survey.family, "version": 1})
        second = self.same_version(self.elsewhere, version=2)
        self.refused(sc.CollectionError, "number_taken", lambda: self.there(second), root=self.elsewhere)

    def test_other_words_are_no_place_for_it(self):
        other = self.same_version(self.elsewhere, title="Another title")
        self.refused(sc.CollectionError, "other_content", lambda: self.there(other), root=self.elsewhere)

    def test_a_collection_that_a_trial_build_put_under_the_wrong_version(self):
        """Its responses stay, no more are taken, and the right place can
        still be made."""
        second = self.same_version(self.elsewhere, version=2)
        sc._insert(self.elsewhere, second.survey_id, dict(self.copy(self.data).parts), {"copy_checked_on": "2026-12-30"})
        keys.keep(self.collection.id, self.key)
        wrong, = sc.of_survey(self.elsewhere, second.survey_id)
        self.assertFalse(sc.belongs(wrong, second))
        items = sr.examine(self.elsewhere, second, self.answers).items
        self.assertEqual({(one.state, one.reason) for one in items}, {("refused", "misplaced")})
        made = sc.recover(self.elsewhere, self.there(second), agreed={"restore"})
        first = ss.get_survey(self.elsewhere, made.survey_id)
        self.assertEqual(len(sr.examine(self.elsewhere, first, self.answers).new), 3)


class NumberOfAVersionTests(Study):
    """The file of a published version, published again without a change, is
    the same version on every computer."""

    def published(self, root, version: int, title: str = "", imported=True) -> ss.SurveyDefinition:
        original = self.same_version(self.folder(), version=version)
        reading = qf.read(json.dumps(qf.of_survey(original)).encode())
        about = qf.draft_about(reading) if imported else {"family": original.family}
        title = title or reading.title
        return ss.create_survey(root, title, reading.description, reading.questions, about={
            "family": about["family"],
            "version": qf.number(root, title, reading.description, reading.questions, about)})

    def test_an_unchanged_file_keeps_its_number(self):
        there = self.folder()
        self.assertEqual(self.published(there, 3).version, 3)
        self.assertEqual(self.published(there, 1).version, 1)

    def test_a_changed_one_comes_after_it(self):
        """On a computer that has no version of it, a changed version 3 was
        called version 1, the number of other words where it comes from."""
        there = self.folder()
        self.assertEqual(self.published(there, 3, title="Changed words").version, 4)
        self.assertEqual(self.published(there, 2, title="Changed again").version, 5)

    def test_a_taken_number_is_the_next_version(self):
        there = self.folder()
        self.assertEqual([self.published(there, 2).version for _ in range(3)], [2, 3, 4])
        self.assertEqual(self.published(there, 9, imported=False).version, 5)


class InterruptedTests(Study):
    """Whatever stops a recovery, nothing of it stays."""

    def setUp(self):
        super().setUp()
        self.elsewhere = self.folder()
        self.store.kept.clear()
        self.second = self.same_version(self.elsewhere, version=2)
        self.plans = {
            "restore": (self.plan(self.data, root=self.elsewhere, survey=self.second), {"restore"}),
        }
        third = self.folder()
        self.homes = {"restore": self.elsewhere, "attach": third, "known": self.root}
        first = self.same_version(third)
        self.plans["attach"] = (self.plan(self.data, root=third, survey=first), set())
        self.plans["known"] = (self.plan(self.data), set())

    def test_the_program_is_stopped_while_the_key_is_stored(self):
        real = FakeStore.set

        def half(store, target, secret):
            real(store, target, secret)
            raise KeyboardInterrupt

        for name, (plan, agreed) in self.plans.items():
            with self.subTest(plan=name):
                home, before = self.homes[name], self.everything(self.homes[name])
                with mock.patch.object(FakeStore, "set", half), self.assertRaises(KeyboardInterrupt):
                    sc.recover(home, plan, agreed=agreed)
                self.assertEqual(self.everything(home), before)
                self.assertTrue(sc.recover(home, plan, agreed=agreed).ready)      # and then it can be done
                self.store.kept.clear()

    def test_the_database_is_busy(self):
        """Another window writes, or reads: then the last step fails, when the
        key is in the store already."""
        for name, busy in (("known", "BEGIN IMMEDIATE"), ("known", "BEGIN"), ("attach", "BEGIN IMMEDIATE"),
                           ("attach", "BEGIN")):
            plan, agreed = self.plans[name]
            home = self.homes[name]
            with self.subTest(plan=name, other=busy), closing(sc.sqlite3.connect(
                    ss._database(home, plan.survey.survey_id))) as other, mock.patch.object(sc, "WAIT", .05):
                other.execute(busy)
                other.execute("SELECT count(*) FROM responses").fetchone()
                before = self.everything(home)
                with self.assertRaises(sc.sqlite3.OperationalError):
                    sc.recover(home, plan, agreed=agreed)
                other.rollback()
                self.assertEqual(self.everything(home), before)

    def test_the_version_cannot_appear(self):
        """The key is in the store already when the last step fails."""
        plan, agreed = self.plans["restore"]
        before = self.everything(self.elsewhere)
        for name, target in (("replace", sc.os), ("create_survey", sc), ("_write", sc)):
            with self.subTest(name), mock.patch.object(target, name, side_effect=OSError("no space left")), \
                    self.assertRaises(OSError):
                sc.recover(self.elsewhere, plan, agreed=agreed)
            self.assertEqual(self.everything(self.elsewhere), before)
        self.assertTrue(sc.recover(self.elsewhere, plan, agreed=agreed).ready)


class NewCopyTests(Study):
    def test_a_later_copy_with_another_password(self):
        """A password can be forgotten while the computer still has the key."""
        again = sc.copy_data(self.collection, keys.kept(self.collection.id), "five other words entirely", self.survey.title)
        self.assertNotEqual(again["key"], self.data["key"])
        for data, password in ((again, "five other words entirely"), (self.data, PASSWORD)):
            self.assertTrue(keys.fits(self.copy(data).open(password), self.collection.public_key))


if __name__ == "__main__":
    unittest.main()
