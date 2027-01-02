"""Two recoveries at the same time (docs D56B.2, finding B).

Two copies name one collection and hold different, valid key pairs. Nothing
here knows the collection yet, so each recovery decides to take it in. Until
D56B.2 the first wrote its definition and its key, and the second, which had
decided before, put its own key over it: both reported success, and the kept
key did not open the answers any more.

The order of the steps is set by the tests, not left to chance: the second
recovery has looked and not written when the first one does its work. Where
only one may work at a time it waits, and the invariants have to hold all the
same. The same is done by separate processes with one store of keys in files.

Between threads the store is a stand-in. Between processes it is one too, but
on Windows: there the two programs share the real Credential Manager. The
keychains of other systems have not been tried. Synthetic data only.
"""

from __future__ import annotations

from contextlib import closing
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import secret_store  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_keys as keys  # noqa: E402
import survey_responses as sr  # noqa: E402
import survey_storage as ss  # noqa: E402
from test_key_recovery import PASSWORD, Study  # noqa: E402
from test_survey_keys import FakeStore  # noqa: E402


class AtOnce(Study):
    """Another computer (``self.there``) where nobody knows the collection,
    and two copies with its name: the right one, and one with another key."""

    def setUp(self):
        super().setUp()
        self.store.kept.clear()
        self.stranger = keys.new_key()
        forged = sc.Collection(**{**self.collection.__dict__, "public_key": keys.public_text(self.stranger)})
        self.forged = sc.copy_data(forged, self.stranger, PASSWORD, self.survey.title)
        self.there = self.folder()
        self.same = self.same_version(self.there)

    def versions(self, root) -> list[tuple[str, int]]:
        return sorted((one.family, one.version) for one in ss.list_surveys(root))

    @staticmethod
    def outcome(work):
        """What came of it: the collection, or the reason."""
        try:
            return work()
        except (keys.KeyProblem, sc.CollectionError) as error:
            return error.reason
        except BaseException as error:  # noqa: BLE001 - told to the test
            return type(error).__name__

    def interleaved(self, first, second, *, after=(sc, "_worked_out")) -> tuple:
        """``second`` has looked and not written yet when ``first`` works. The
        wait has an end: where only one may work at a time, ``first`` waits
        for ``second`` and not the other way round. ``after``: the look."""
        looked, done, found, real = threading.Event(), threading.Event(), {}, getattr(*after)

        def slow(*args):
            plan = real(*args)
            if threading.current_thread() is late:
                looked.set()
                done.wait(.4)
            return plan

        def work():
            found["second"] = self.outcome(second)

        late = threading.Thread(target=work)
        with mock.patch.object(*after, slow):
            late.start()
            self.assertTrue(looked.wait(10))
            found["first"] = self.outcome(first)
            done.set()
            late.join(30)
        self.assertFalse(late.is_alive())
        return found["first"], found["second"]

    def one_of_them(self, outcomes, reasons, *, root=None) -> None:
        """One did it, the other was refused, and the kept key is the key of
        the collection that stands here."""
        made = [one for one in outcomes if isinstance(one, sc.Collection)]
        self.assertEqual(len(made), 1, outcomes)
        self.assertIn(next(one for one in outcomes if one is not made[0]), reasons)
        self.whole(root or self.there)

    def whole(self, root) -> None:
        for survey in ss.list_surveys(root):
            for one in sc.of_survey(root, survey.survey_id):
                key = keys.kept(one.id)
                self.assertIsNotNone(key, "the key is gone")
                self.assertTrue(keys.fits(key, one.public_key), "the key of another pair was kept")


class ThreadTests(AtOnce):
    def attach(self, data, root=None):
        found = self.plan(data, root=root or self.there, survey=self.same)
        self.assertEqual(found.action, "attach")
        return lambda: sc.recover(root or self.there, found)

    def test_two_key_pairs_for_an_unknown_collection(self):
        """The reproduction of the review."""
        for first, second in ((self.data, self.forged), (self.forged, self.data)):
            with self.subTest(first="right" if first is self.data else "forged"):
                self.store.kept.clear()
                self.there = self.folder()
                self.same = self.same_version(self.there)
                self.one_of_them(self.interleaved(self.attach(first), self.attach(second)), {"other_key"})

    def test_the_same_copy_in_two_windows(self):
        """Both may say yes: it is one collection with one key."""
        outcomes = self.interleaved(self.attach(self.data), self.attach(self.data))
        self.assertTrue(all(isinstance(one, sc.Collection) for one in outcomes), outcomes)
        self.assertEqual(len(sc.of_survey(self.there, self.same.survey_id)), 1)
        self.whole(self.there)
        self.assertEqual(self.opens(self.there, self.same), 3)

    def test_two_versions_put_back_at_once(self):
        """Version 1 is not here, its words are in version 2."""
        for other, reasons in ((self.forged, {"other_key"}), (self.data, {"elsewhere"})):
            with self.subTest(other="forged" if other is self.forged else "same"):
                self.store.kept.clear()
                root = self.folder()
                second = self.same_version(root, version=2)
                plans = [self.plan(data, root=root, survey=second) for data in (self.data, other)]
                self.assertEqual({plan.action for plan in plans}, {"restore"})
                self.one_of_them(self.interleaved(*(
                    lambda plan=plan: sc.recover(root, plan, agreed={"restore"}) for plan in plans)),
                    reasons, root=root)
                self.assertEqual(self.versions(root), [(self.survey.family, 1), (self.survey.family, 2)])

    def test_a_version_is_put_back_while_it_is_published_here(self):
        root = self.folder()
        second = self.same_version(root, version=2)
        plan = self.plan(self.data, root=root, survey=second)

        def publish():
            with sc.alone():
                if any(one.version == 1 for one in ss.list_surveys(root)):
                    return "taken"
                return self.same_version(root)

        self.interleaved(publish, lambda: sc.recover(root, plan, agreed={"restore"}))
        self.assertEqual(self.versions(root), [(self.survey.family, 1), (self.survey.family, 2)])

    def test_a_recovery_that_fails_does_not_take_the_key_of_the_other(self):
        """It saw an empty store, failed, and put "nothing" back: over the
        key that the other recovery had stored in the meantime."""
        for other in (self.data, self.forged):
            with self.subTest(other="same" if other is self.data else "forged"):
                self.store.kept.clear()
                self.there = self.folder()
                self.same = self.same_version(self.there)
                real, failing = sc._write, []

                def broken(db, made):
                    if threading.current_thread() is not threading.main_thread():
                        failing.append(1)
                        raise OSError("no space left")
                    return real(db, made)

                with mock.patch.object(sc, "_write", broken):       # it has seen an empty store
                    first, second = self.interleaved(self.attach(self.data), self.attach(other),
                                                     after=(keys, "stored"))
                self.assertTrue(isinstance(first, sc.Collection), first)
                self.assertIn(second, {"OSError", "other_key"})
                self.whole(self.there)
                self.assertEqual(self.opens(self.there, self.same), 3)

    def test_a_key_that_is_stored_and_a_definition_that_is_not(self):
        """The writing of the key is the moment in which the other one works."""
        started, go = threading.Event(), threading.Event()
        real = FakeStore.set

        def slow(store, target, secret):
            if threading.current_thread() is not threading.main_thread():
                started.set()
                go.wait(.4)
            real(store, target, secret)

        found = {}
        work = self.attach(self.forged)
        with mock.patch.object(FakeStore, "set", slow):
            late = threading.Thread(target=lambda: found.update(second=self.outcome(work)))
            late.start()
            self.assertTrue(started.wait(10))
            found["first"] = self.outcome(self.attach(self.data))
            go.set()
            late.join(30)
        self.one_of_them((found["first"], found["second"]), {"other_key"})

    def test_many_at_once(self):
        """Eight windows, four with each copy: one pair of keys comes out."""
        for _ in range(5):
            self.store.kept.clear()
            self.there = self.folder()
            self.same = self.same_version(self.there)
            work = [self.attach(data) for data in (self.data, self.forged) * 4]
            gate, found = threading.Barrier(len(work)), []

            def run(one):
                gate.wait()
                found.append(self.outcome(one))

            threads = [threading.Thread(target=run, args=(one,)) for one in work]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(60)
            self.assertEqual(len([one for one in found if isinstance(one, sc.Collection)]), 4, found)
            self.assertEqual([one for one in found if not isinstance(one, sc.Collection)], ["other_key"] * 4)
            self.whole(self.there)


class OtherStepsTests(AtOnce):
    """What else can happen to a collection in another window meanwhile."""

    def test_a_collection_is_not_taken_back_after_a_file_was_made(self):
        """The window that takes it back read it before the file was there."""
        made, key = sc.create(self.root, self.survey)
        keys.keep(made.id, key)
        sc.note_page(self.root, made, "<html>an invented page</html>")
        with self.assertRaises(sc.CollectionError) as error:
            sc.discard(self.root, made)
        self.assertEqual(error.exception.reason, "in_use")
        self.assertIn(made.id, [one.id for one in sc.of_survey(self.root, self.survey.survey_id)])
        self.assertIsNotNone(keys.kept(made.id))

    def test_two_windows_make_a_file_and_both_are_known(self):
        for page in ("<html>one</html>", "<html>two</html>"):
            sc.note_page(self.root, self.collection, page, language="en")     # the same earlier reading
        found = sc.of_survey(self.root, self.survey.survey_id)[0]
        self.assertEqual(len(found.pages), 2)

    def test_taking_back_waits_for_a_recovery(self):
        """And the other way round: the collection and its key go together."""
        made, key = sc.create(self.root, self.survey)
        keys.keep(made.id, key)
        data = sc.copy_data(made, key, PASSWORD, self.survey.title)
        plan = self.plan(data)
        outcomes = self.interleaved(lambda: sc.discard(self.root, made), lambda: sc.recover(self.root, plan))
        there = [one for one in sc.of_survey(self.root, self.survey.survey_id) if one.id == made.id]
        self.assertEqual(bool(there), keys.kept(made.id) is not None, outcomes)

    def test_a_key_of_another_data_folder_is_not_replaced(self):
        """The store belongs to the person, not to a folder: here a collection
        of the same name works with another key."""
        sc.recover(self.there, self.plan(self.data, root=self.there, survey=self.same))
        elsewhere = self.folder()
        survey = self.same_version(elsewhere)
        self.refused(keys.KeyProblem, "other_key_here", lambda: sc.recover(
            elsewhere, self.plan(self.forged, root=elsewhere, survey=survey)), root=elsewhere)
        self.whole(self.there)
        self.assertEqual(self.opens(self.there, self.same), 3)

    def test_a_store_that_cannot_be_read_is_not_an_empty_one(self):
        """Its keys may all be there: nothing is written over them, and
        nothing is taken away."""
        sc.recover(self.there, self.plan(self.data, root=self.there, survey=self.same))
        before = dict(self.store.kept)
        with mock.patch.object(FakeStore, "get", side_effect=OSError("the store is locked")):
            self.assertEqual(keys.kept(self.collection.id), None)
            made = sc.recover(self.there, self.plan(self.data, root=self.there, survey=self.same))
            self.assertTrue(made.ready)
            with mock.patch.object(sc, "_write", side_effect=OSError("no space left")), self.assertRaises(OSError):
                sc.recover(self.there, self.plan(self.data, root=self.there, survey=self.same))
            self.assertFalse(keys.secure(self.collection.id, self.stranger, keys.public_text(self.stranger)))
        self.assertEqual(self.store.kept, before)
        self.assertEqual(self.opens(self.there, self.same), 3)

    def test_an_older_program_that_does_not_wait(self):
        """A window of the version before writes between the look and the
        write. The definition that stands here is the measure, not the plan."""
        plan = self.plan(self.forged, root=self.there, survey=self.same)
        right = self.plan(self.data, root=self.there, survey=self.same)
        real, entered = sc._worked_out, []

        def then_the_other(*args):
            found = real(*args)
            if not entered:
                entered.append(1)
                parts = right.copy.parts
                with closing(sc._open(self.there, self.same.survey_id)) as db, db:
                    sc.tables(db)
                    sc._write(db, sc.Collection(survey_id=self.same.survey_id, state={"copy_checked_on": "x"}, **parts))
                keys.keep(parts["id"], right.key)
            return found

        with mock.patch.object(sc, "_worked_out", then_the_other), self.assertRaises(keys.KeyProblem) as error:
            sc.recover(self.there, plan)
        self.assertEqual(error.exception.reason, "other_key")
        self.whole(self.there)

    def test_a_window_that_works_too_long(self):
        plan = self.plan(self.data, root=self.there, survey=self.same)
        started, go = threading.Event(), threading.Event()

        def hold():
            with sc.alone():
                started.set()
                go.wait(30)

        other = threading.Thread(target=hold)
        other.start()
        self.assertTrue(started.wait(10))
        before = self.everything(self.there)
        with mock.patch.object(sc, "ALONE_WAIT", .1), self.assertRaises(sc.CollectionError) as error:
            sc.recover(self.there, plan)
        self.assertEqual(error.exception.reason, "busy")
        self.assertEqual(self.everything(self.there), before)
        go.set()
        other.join(30)
        self.assertTrue(sc.recover(self.there, plan).ready)

    def test_what_a_stopped_recovery_left_is_cleared_by_the_next(self):
        left = self.there / ".restoring-0123456789abcdef"
        left.mkdir()
        (left / "survey_x.sqlite3").write_bytes(b"half")
        sc.recover(self.there, self.plan(self.data, root=self.there, survey=self.same))
        self.assertFalse(left.exists())


WORKER = r"""
import json, os, sys, time
from pathlib import Path
sys.path[:0] = [sys.argv[1]]
import secret_store, survey_collection as sc, survey_keys as keys, survey_storage as ss

class Files:
    '''A store of keys that several processes share.'''
    def __init__(self, folder): self.folder = Path(folder)
    def path(self, target): return self.folder / target.replace("/", "_")
    def set(self, target, secret):
        new = self.path(target).with_suffix(f".{os.getpid()}")
        new.write_text(secret); os.replace(new, self.path(target))
    def get(self, target):
        try: return self.path(target).read_text()
        except FileNotFoundError: return None
    def remove(self, target):
        try: self.path(target).unlink(); return True
        except FileNotFoundError: return False

if sys.argv[2]: secret_store._BACKEND = Files(sys.argv[2])         # without a folder: the store of the system
real = sc._worked_out
print("ready", flush=True)
for line in sys.stdin:
    told = json.loads(line)
    root, waits = Path(told["root"]), told.get("waits")
    def looked(*args):
        plan = real(*args)
        if waits:                       # the other process works now, if it is let to
            Path(waits + ".looked").write_text("")
            until = time.monotonic() + told.get("seconds", .4)
            while time.monotonic() < until and not Path(waits + ".done").exists(): time.sleep(.005)
        return plan
    try:
        plan = sc.recovery(root, ss.get_survey(root, told["survey"]), sc.read_copy(told["copy"]), told["password"])
        while time.time() < told.get("at", 0): pass
        sc._worked_out = looked
        said = sc.recover(root, plan, agreed=set(plan.asks)).public_key
    except (keys.KeyProblem, sc.CollectionError) as error:
        said = error.reason
    except Exception as error:
        said = f"{type(error).__name__}: {error}"
    finally:
        sc._worked_out = real
    print(json.dumps(said), flush=True)
"""


REAL = sys.platform == "win32"


class ProcessTests(AtOnce):
    """Two programs on one computer. On Windows their keys are in the real
    Credential Manager."""

    def setUp(self):
        super().setUp()
        self.keys_in = self.folder()
        self.addCleanup(self.forget)
        self.copies = {}
        for name, data in (("right", self.data), ("forged", self.forged)):
            self.copies[name] = self.folder() / f"{name}.key.json"
            self.copies[name].write_text(json.dumps(data), encoding="utf-8")
        self.workers = [subprocess.Popen(
            [sys.executable, "-W", "ignore", "-c", WORKER, str(ROOT), "" if REAL else str(self.keys_in)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) for _ in range(2)]
        self.addCleanup(self.stop)
        for worker in self.workers:
            self.assertEqual(worker.stdout.readline().strip(), "ready")

    def stop(self):
        for worker in self.workers:
            worker.kill()
            worker.wait(10)
            worker.stdin.close()
            worker.stdout.close()

    @property
    def target(self) -> str:
        return secret_store._collection(self.collection.id)

    def forget(self) -> None:
        if REAL:
            secret_store._WindowsCredentials().remove(self.target)
        else:
            for path in self.keys_in.iterdir():
                path.unlink()

    def stored(self) -> str | None:
        """What the store of the two programs holds now."""
        if REAL:
            return secret_store._WindowsCredentials().get(self.target)
        path = self.keys_in / self.target.replace("/", "_")
        return path.read_text() if path.exists() else None

    def tell(self, worker, copy: str, root, survey, **more):
        worker.stdin.write(json.dumps({"root": str(root), "copy": str(self.copies[copy]), "password": PASSWORD,
                                       "survey": survey.survey_id, **more}) + "\n")
        worker.stdin.flush()

    def fits(self, root, survey, public: str) -> None:
        """The definition and the key belong together, and to the success."""
        one, = sc.of_survey(root, survey.survey_id)
        self.assertEqual(one.public_key, public)
        self.assertEqual(keys.public_text(keys._from_scalar(self.stored())), public, "the store holds the key of the other copy")

    def test_the_second_process_decided_before_the_first_one_wrote(self):
        for first, second in (("right", "forged"), ("forged", "right")):
            with self.subTest(first=first):
                self.forget()
                root = self.folder()
                survey, mark = self.same_version(root), str(self.folder() / "mark")
                self.tell(self.workers[1], second, root, survey, waits=mark)
                until = time.monotonic() + 20
                while not Path(mark + ".looked").exists() and time.monotonic() < until:
                    time.sleep(.005)
                self.tell(self.workers[0], first, root, survey)
                said = [json.loads(self.workers[0].stdout.readline())]
                Path(mark + ".done").write_text("")
                said.append(json.loads(self.workers[1].stdout.readline()))
                public = [one for one in said if len(one) > 40]
                self.assertEqual((len(public), "other_key" in said), (1, True), said)
                self.fits(root, survey, public[0])

    def test_again_and_again_at_the_same_moment(self):
        """Nothing is held up here: both start at one time, 25 times."""
        for turn in range(25):
            self.forget()
            root = self.folder()
            survey, at = self.same_version(root), time.time() + .25
            order = ("right", "forged") if turn % 2 else ("forged", "right")
            for worker, copy in zip(self.workers, order):
                self.tell(worker, copy, root, survey, at=at)
            said = [json.loads(worker.stdout.readline()) for worker in self.workers]
            public = [one for one in said if len(one) > 40]
            self.assertEqual((len(public), "other_key" in said), (1, True), said)
            self.fits(root, survey, public[0])

    def test_a_process_that_is_killed_holds_up_nobody(self):
        root = self.folder()
        survey, mark = self.same_version(root), str(self.folder() / "mark")
        self.tell(self.workers[1], "right", root, survey, waits=mark, seconds=60)
        until = time.monotonic() + 20
        while not Path(mark + ".looked").exists() and time.monotonic() < until:
            time.sleep(.005)
        self.workers[1].kill()
        self.workers[1].wait(10)
        self.assertEqual(sc.of_survey(root, survey.survey_id), [])
        started = time.monotonic()
        self.tell(self.workers[0], "right", root, survey)
        said = json.loads(self.workers[0].stdout.readline())
        self.assertLess(time.monotonic() - started, 5)
        self.fits(root, survey, said)


class ImportWhileRecoveringTests(AtOnce):
    def test_the_answers_of_the_earlier_owner_are_untouched(self):
        """Responses that are here stay as they are, whoever wins."""
        sc.recover(self.there, self.plan(self.data, root=self.there, survey=self.same))
        sr.take(self.there, self.same, sr.examine(self.there, self.same, self.answers))
        before = ss.responses_dataframe(self.there, self.same.survey_id)
        plan = self.plan(self.data, root=self.there, survey=self.same)
        self.interleaved(lambda: sc.recover(self.there, plan), lambda: sc.recover(self.there, plan))
        self.assertTrue(ss.responses_dataframe(self.there, self.same.survey_id).equals(before))
        self.assertEqual(self.outcome(lambda: self.plan(self.forged, root=self.there, survey=self.same)), "other_key")
        self.whole(self.there)


if __name__ == "__main__":
    unittest.main()
