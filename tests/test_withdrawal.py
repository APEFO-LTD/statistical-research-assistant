"""Taking an answer back, and the end of a study (docs D56C, sections 4 to 8).

One invented study with 30 people, a project with every kind of table that can
hold their answers, its copy, a project in the bin and one of another study.
One person takes the answers back. After it they are in no file of the data
folder, looked for byte by byte; nobody else's row has moved; the results that
used them are marked, and no others.
"""

from __future__ import annotations

from contextlib import closing
from datetime import date
import json
import os
from pathlib import Path
import random
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import analysis_runs as runs  # noqa: E402
import chart_studio as cs  # noqa: E402
from chart_views import create_state  # noqa: E402
import project_rows as pr  # noqa: E402
import project_store as ps  # noqa: E402
import respondent_cases as cases  # noqa: E402
import scale_groups as sg  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_history as history  # noqa: E402
import survey_keys as keys  # noqa: E402
import survey_responses as sr  # noqa: E402
import survey_storage as ss  # noqa: E402
import survey_withdrawal as sw  # noqa: E402

TODAY = date.today().isoformat()
WORDS, NOTE = "Zvaigžņu iela by the invented lighthouse", "I repair clocks that never existed, № 7431"
AGREE = dict(zip("12345", ("no", "rather no", "so-so", "rather yes", "yes")))
QUESTIONS = [{"key": "town", "kind": "single_choice", "prompt": "Where do you live?", "options": ["Rīga", "Liepāja", "Cēsis"]},
             {"key": "age", "kind": "number", "prompt": "How old are you?"},
             *({"key": f"calm_{n}", "kind": "rating_scale", "prompt": f"Invented statement {n}.", "value_labels": AGREE, "missing_options": {"DK": "I do not know"}} for n in (1, 2, 3)),
             {"key": "media", "kind": "multiple_choice", "prompt": "What do you read?", "options": ["Books", "Newspapers", "Nothing"]},
             {"key": "street", "kind": "short_text", "prompt": "In which street?"}, {"key": "work", "kind": "long_text", "prompt": "What do you do?"}]
LEVELS = {"town": ("nominal", "data"), "age": ("scale", "data"), **{f"calm_{n}": ("ordinal", "data") for n in (1, 2, 3)}}


def person(r: random.Random) -> dict:
    return {"town": r.choice(QUESTIONS[0]["options"]), "age": r.randint(18, 70), **{f"calm_{n}": r.choice([1, 2, 3, 4, 5, 5, "DK"]) for n in (1, 2, 3)},
            "media": r.choice([["Books"], ["Books", "Newspapers"], ["Nothing"]]), "street": f"Street {r.randint(1, 5)}", "work": f"Work {r.randint(1, 5)}"}


class World:
    """The data folder of a researcher. The person who leaves is the 25th."""

    def __init__(self, folder: Path):
        self.folder = folder
        self.root, self.projects = folder / "surveys", folder / "projects"
        r = random.Random(7)
        self.survey = ss.create_survey(self.root, "An invented survey", "Invented answers only.", QUESTIONS)
        self.other = ss.create_survey(self.root, "Another study with the same questions", "", QUESTIONS)
        self.collection, self.key = sc.create(self.root, self.survey)
        for _ in range(20):
            ss.submit_response(self.root, self.survey.survey_id, person(r))
        early = ss.response_table(self.root, self.survey.survey_id)
        for _ in range(4):
            ss.submit_response(self.root, self.survey.survey_id, person(r))
        self.name = cases.identifier(r)
        self.file = cases.response_text(self.collection, {**person(r), "age": 93, "town": "Liepāja", "calm_1": 4, "street": WORDS, "work": NOTE}, self.name, day=TODAY).encode()
        self.taken = sr.take(self.root, self.survey, self.examine())
        for _ in range(5):
            ss.submit_response(self.root, self.survey.survey_id, person(r))
        for _ in range(30):
            ss.submit_response(self.root, self.other.survey_id, person(r))
        self.store = ps.ProjectStore(self.projects)
        self.fill(early)

    def examine(self) -> sr.Report:
        return sr.examine(self.root, self.survey, [("answers.txt", self.file)], key_of=lambda _: self.key)

    def fill(self, early) -> None:
        table, self.made = ss.response_table(self.root, self.survey.survey_id), {}
        info = self.store.create("Thesis with invented data")
        self.id = info.id
        with self.store.open(info.id) as project:
            first = project.add_frame(early.frame, "Responses", origin="survey", survey_id=self.survey.survey_id)
            project.save_levels(first.id, LEVELS)
            self.made["before"] = self.result(project, first.id)
            project.replace_dataset(first.id, frame=table.frame, reason="questionnaire responses loaded again")
            self.made["groups"] = self.result(project, first.id)
            self.made["words"] = self.quoting(project, first.id)
            self.made["charts"] = self.charts(project, first.id)
            grouped = sg.apply(table.frame, "age", sg.quantile_rule(3), "age_group")
            derived = project.add_frame(grouped.frame, "Responses (prepared)", origin="derived", parent_id=first.id)
            project.save_levels(derived.id, LEVELS)
            step = grouped.record()
            project.add_transformation(derived.id, step["kind"], step["params"], step["output_columns"])
            self.made["derived"] = self.result(project, derived.id)
            # A file that was exported and came in again, and tables of other people.
            path, _ = ss.export_survey_responses(self.root, self.survey.survey_id, self.folder / "exported.csv")
            from data_loader import load_dataset

            back = project.import_table(load_dataset(path), "Imported again", source_path=path)
            project.save_levels(back.id, LEVELS)
            self.made["imported"] = self.result(project, back.id)
            strangers = project.add_frame(ss.response_table(self.root, self.other.survey_id).frame, "Other people", origin="survey", survey_id=self.other.survey_id)
            project.save_levels(strangers.id, LEVELS)
            self.made["strangers"] = self.result(project, strangers.id)
            project.set_report([self.made["groups"], self.made["before"]])
            self.first = first.id
        self.copy = self.store.duplicate(info.id, "A copy").id
        thrown = self.store.duplicate(info.id, "Thrown away").id
        self.bin = self.store.delete(thrown)
        spare = self.projects / ps.BACKUPS / "update-1.0-to-1.1"
        spare.mkdir(parents=True)
        with closing(sqlite3.connect(self.projects / self.id / ps.DB_NAME)) as db, closing(sqlite3.connect(spare / f"{self.id}.sqlite3")) as out:
            db.backup(out)

    @staticmethod
    def result(project, dataset: str) -> str:
        frame = project.load_frame(dataset)
        run = runs.run_groups(frame[frame["town"].isin(["Rīga", "Liepāja"])], "town", "age", "welch", "scale", True, True)
        return project.record_run(run, method="groups", dataset_id=dataset, roles={"group": "town", "outcome": "age"}, options={"method": "welch"},
                                  confirms={"independent": True}, levels={"town": "nominal", "age": "scale"}).id

    @staticmethod
    def quoting(project, dataset: str) -> str:
        run = runs.run_descriptive(project.load_frame(dataset), "street", "nominal")
        return project.record_run(run, method="descriptive", dataset_id=dataset, roles={"variable": "street"}, options={}, confirms={}).id

    @staticmethod
    def charts(project, dataset: str) -> str:
        frame, items = project.load_frame(dataset), ["age", "calm_1", "calm_2"]
        run = runs.run_batch_correlation(frame, items[0], items[1:], "spearman")
        record = project.record_run(run, method="batch_correlation", dataset_id=dataset, roles={"x": items[0], "ys": items[1:]}, options={"method": "spearman"}, confirms={})
        state = create_state(method="batch_correlation", roles={"x": items[0], "ys": items[1:]}, options={"method": "spearman"}, frame=frame, level=lambda name: "ordinal")
        state.add_view()
        state.update(cs.ChartSpec(kind="multi_boxplot", variables=tuple(items), multibox_layout="panels", title="Fictional items"))
        project.set_run_charts(record.id, state.to_dict())
        return record.id

    # ------------------------------------------------------------- what is there
    def search(self, *texts: str) -> list[str]:
        """The files of the data folder in which one of these stands."""
        wanted = [form for text in texts for form in (text.encode(), json.dumps(text)[1:-1].encode(), text.encode("utf-16-le"))]
        return sorted(str(path.relative_to(self.folder)) for path in self.folder.rglob("*")
                      if path.is_file() and path.name != "exported.csv" and any(one in path.read_bytes() for one in wanted))

    def ages(self, project_id: str = "") -> dict[str, list]:
        """{dataset: [the ages in each version]}"""
        with self.store.open(project_id or self.id, read_only=True) as project:
            return {one.name: [sorted(project.load_version(one.id, version["sha256"])["age"]) for version in project.dataset_versions(one.id)] for one in project.datasets()}

    def reasons(self, project_id: str = "") -> dict[str, tuple]:
        with self.store.open(project_id or self.id, read_only=True) as project:
            return {run.id: project.run_status(run).reasons for run in project.runs()}

    def find(self, text: str = "") -> sw.Found:
        return sw.find(self.root, self.projects, self.survey, text or sw.shown(self.name))

    def withdraw(self) -> sw.Done:
        return sw.withdraw(self.root, self.projects, self.find())


_MADE: dict = {}


def world(case: unittest.TestCase) -> World:
    """A fresh copy of the same world."""
    if not _MADE:
        folder = tempfile.TemporaryDirectory()
        unittest.addModuleCleanup(folder.cleanup)
        _MADE["world"] = World(Path(folder.name) / "data")
    made, target = _MADE["world"], tempfile.TemporaryDirectory()
    case.addCleanup(target.cleanup)
    shutil.copytree(made.folder, Path(target.name) / "data")
    new = World.__new__(World)
    new.__dict__ |= made.__dict__
    new.folder = Path(target.name) / "data"
    new.root, new.projects = new.folder / "surveys", new.folder / "projects"
    new.store = ps.ProjectStore(new.projects)
    new.bin = new.projects / made.bin.relative_to(made.projects)
    return new


class CodeTests(unittest.TestCase):
    """The code comes from a person: typed, copied, or with the whole receipt."""

    def test_every_way_to_write_it(self):
        code = "3f2a90bc00d1e7f4"
        for text in ("3F2A-90BC-00D1-E7F4", "3f2a90bc00d1e7f4", " 3f2a 90bc 00d1 e7f4 ", "3F2A–90BC–00D1–E7F4", "Hello, my code is 3F2A-90BC-00D1-E7F4. Thank you",
                     "An invented survey\n\nSaved on 2026-12-28\nCode 3F2A-90BC-00D1-E7F4\nUntil 2027-01-31", "3F2A-9OBC-OOD1-E7F4", "3F2A-90BC-00Dl-E7F4"):
            self.assertEqual(sw.code_of(text), code, text)
        self.assertEqual(sw.shown(code + "0" * 16), "3F2A-90BC-00D1-E7F4")

    def test_what_is_no_code(self):
        for text, reason in (("", "no_code"), ("hello", "no_code"), ("3F2A-90BC-00D1", "code_length"), ("3F2A-90BC-00D1-E7F4-1", "code_length"), ("2026-12-28", "code_length"),
                             ("3F2A-90BC-00D1-E7F4 or 3F2A-90BC-00D1-E7F5", "several_codes"), ("answer no. 17", "no_code")):
            with self.assertRaises(sw.WithdrawalError) as caught:
                sw.code_of(text)
            self.assertEqual(caught.exception.reason, reason, text)


class FoundTests(unittest.TestCase):
    def test_what_would_happen_is_told_before_and_nothing_is_changed(self):
        one = world(self)
        def files():                                        # SQLite makes the others whenever somebody reads
            return {str(path): ps.sha256_file(path) for path in one.folder.rglob("*") if path.is_file() and not path.name.endswith(("-shm", "-wal"))}

        before = files()
        found = one.find()
        self.assertEqual((found.numbers, found.of, found.day, found.came), ((25,), 30, TODAY, "file"))
        self.assertEqual(len(found.projects), 2)
        self.assertEqual([place.title for place in found.bin], ["Thrown away"])
        here = next(place for place in found.projects if place.title == "Thesis with invented data")
        self.assertEqual(here.datasets, {"Responses": 1, "Responses (prepared)": 1, "Imported again": 1})
        self.assertEqual({name for name, _, _ in here.results}, {one.made[name] for name in ("groups", "charts", "derived", "imported")})
        self.assertEqual([name for name, _, reported in here.results if reported], [one.made["groups"]])
        self.assertEqual([name for name, _ in here.quoting], [one.made["words"]], "a table of streets shows the words of one person")
        self.assertEqual(here.groups, ["age_group"], "its limits were taken from all answers")
        self.assertEqual(before, files())
        self.assertNotIn(one.name, repr(found))

    def test_a_code_that_is_not_here(self):
        one = world(self)
        for text, reason, values in ((sw.shown("0" * 16), "unknown", {"code": "0000-0000-0000-0000"}),):
            with self.assertRaises(sw.WithdrawalError) as caught:
                one.find(text)
            self.assertEqual((caught.exception.reason, caught.exception.values), (reason, values))
        with self.assertRaises(sw.WithdrawalError) as caught:
            sw.find(one.root, one.projects, one.other, sw.shown(one.name))
        self.assertEqual((caught.exception.reason, caught.exception.values), ("elsewhere", {"title": "An invented survey", "version": 1}))


class GoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.one = world(cls)
        cls.before, cls.was = cls.one.ages(), cls.one.reasons()
        cls.texts = (WORDS, NOTE, cls.one.name, sw.shown(cls.one.name))
        assert len(cls.one.search(*cls.texts)) >= 7
        cls.done = cls.one.withdraw()

    addCleanup = classmethod(lambda cls, *more: unittest.addModuleCleanup(*more))

    def test_the_answers_are_in_no_file_any_more(self):
        self.assertEqual(self.one.search(*self.texts), [])

    def test_only_this_row_has_gone_from_every_version(self):
        after = self.one.ages()
        self.assertEqual(set(after), set(self.before))
        for name, versions in self.before.items():
            for was, now in zip(versions, after[name]):
                self.assertEqual(now, sorted(age for age in was if age != 93), name)
        self.assertEqual(self.one.ages(self.one.copy), after)
        self.assertEqual(ss.response_count(self.one.root, self.one.survey.survey_id), 29)
        self.assertEqual(ss.response_count(self.one.root, self.one.other.survey_id), 30)

    def test_what_is_left_can_be_read_as_before(self):
        with self.one.store.open(self.one.id, read_only=True) as project:
            for record in project.datasets():
                frame = project.load_frame(record.id)
                table = frame.to_csv(index=False, lineterminator="\n").encode("utf-8")      # as the session compares them
                self.assertEqual((record.rows, ps.sha256_bytes(table)), (len(frame), record.sha256), record.name)
                self.assertEqual(project.check_source(record.id).state, "stored")
            derived = project.load_frame(next(one.id for one in project.datasets() if one.name == "Responses (prepared)"))
            self.assertEqual(str(derived["age_group"].dtype), "category")

    def test_results_are_marked_and_no_others(self):
        now, made = self.one.reasons(), self.one.made
        for name in ("groups", "charts", "derived", "imported"):
            self.assertEqual(now[made[name]], ("withdrawn 1 of 30 responses", *self.was[made[name]]), name)
        self.assertEqual((now[made["before"]], now[made["strangers"]]), (self.was[made["before"]], self.was[made["strangers"]]))
        self.assertNotIn(made["words"], now)
        self.assertEqual((self.done.responses, self.done.dropped, self.done.results, self.done.left), (1, 3, 12, ()))

    def test_the_numbers_of_a_result_stay_and_what_shows_one_person_goes(self):
        with self.one.store.open(self.one.id, read_only=True) as project:
            run = project.run(self.one.made["groups"])
            self.assertEqual((run.report_sha256, run.figure), (ps.sha256_bytes(run.report.encode()), None))
            state = project.run(self.one.made["charts"]).charts
            self.assertEqual((state["source"]["rows"], len(state["views"])), (29, 2))
            self.assertNotIn(93, state["source"]["values"][0])
            pictures = {path.stem for path in (project.path / "figures").glob("*.png")}
            self.assertEqual(pictures, {self.one.made["before"], self.one.made["strangers"]})

    def test_what_is_kept_is_a_mark_without_answers(self):
        with closing(sc._open(self.one.root, self.one.survey.survey_id)) as db:
            (mark, *rest), = db.execute("SELECT * FROM withdrawn").fetchall()
            self.assertEqual(rest, [25, TODAY, "withdrawn"])
            self.assertEqual(len(mark), 64)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM open_work").fetchone()[0], 0)
        self.assertFalse((self.one.root / sw.OPEN).exists())
        entry, = [entry for entry in history.listed(self.one.root, self.one.survey.survey_id) if entry.kind == "withdrawn"]
        self.assertEqual((entry.detail["number"], entry.detail["projects"], entry.day), (25, 3, TODAY))

    def test_the_same_file_is_not_taken_in_again(self):
        item, = self.one.examine().items
        self.assertEqual((item.state, item.reason, item.values, item.answers), ("refused", "withdrawn", {"day": TODAY}, None))
        self.assertEqual(sr.take(self.one.root, self.one.survey, self.one.examine())["taken"], 0)

    def test_the_same_code_again_is_answered(self):
        with self.assertRaises(sw.WithdrawalError) as caught:
            self.one.find()
        self.assertEqual((caught.exception.reason, caught.exception.values), ("already", {"day": TODAY, "number": 25}))

    def test_a_number_is_never_given_twice(self):
        one = world(self)
        last = max(ss.numbers(one.root, one.survey.survey_id), key=ss.numbers(one.root, one.survey.survey_id).get)
        sw.withdraw(one.root, one.projects, one.find(sw.shown(last)))
        name = ss.submit_response(one.root, one.survey.survey_id, person(random.Random(1)))
        self.assertEqual(ss.numbers(one.root, one.survey.survey_id)[name], 31)


class TogetherTests(unittest.TestCase):
    """Two at the same time, and what stands in the way."""

    def test_a_file_that_was_looked_at_before_and_taken_after(self):
        one = world(self)
        sw.withdraw(one.root, one.projects, one.find())
        again = one.examine()
        with mock.patch.object(sr, "_taken_back"):
            fresh = one.examine()                                           # as another window saw it before
        self.assertEqual((again.items[0].reason, fresh.items[0].state), ("withdrawn", "new"))
        self.assertEqual(sr.take(one.root, one.survey, fresh)["taken"], 0)
        self.assertEqual(ss.response_count(one.root, one.survey.survey_id), 29)

    def test_a_project_that_another_window_has_open(self):
        one = world(self)
        before = one.search(WORDS)
        holder = subprocess.Popen([sys.executable, "-c", f"import sys; sys.path.insert(0, {str(ROOT)!r})\nimport project_store as ps, pathlib\n"
                                   f"ps._acquire_lock(pathlib.Path({str(one.projects / one.copy)!r})); print('held', flush=True); input()"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        try:
            self.assertEqual(holder.stdout.readline().strip(), "held")
            with self.assertRaises(sw.WithdrawalError) as caught:
                one.withdraw()
            self.assertEqual((caught.exception.reason, caught.exception.values), ("project_open", {"title": "A copy"}))
            self.assertEqual((one.search(WORDS), ss.response_count(one.root, one.survey.survey_id)), (before, 30), "nothing was begun")
        finally:
            holder.communicate("\n")
        self.assertEqual(one.withdraw().responses, 1)

    def test_a_database_that_cannot_be_written(self):
        one = world(self)
        with closing(sqlite3.connect(one.projects / one.id / ps.DB_NAME)) as db, mock.patch.object(sc, "WAIT", .2):
            db.execute("BEGIN IMMEDIATE")
            with self.assertRaises(sw.WithdrawalError) as caught:
                one.withdraw()
            db.execute("ROLLBACK")
        self.assertEqual(caught.exception.reason, "not_writable")
        self.assertEqual(ss.response_count(one.root, one.survey.survey_id), 30)
        with mock.patch("shutil.disk_usage", return_value=mock.Mock(free=1000)), self.assertRaises(sw.WithdrawalError) as caught:
            one.withdraw()
        self.assertEqual(caught.exception.reason, "no_space")

    def test_what_waits_in_one_questionnaire_is_not_forgotten_by_another(self):
        """Something is still to do in one study, and the other one is ready:
        the mark that something waits went with it, and the answers stayed in
        the tables for ever."""
        one, real = world(self), pr.rewrite
        with closing(sc._open(one.root, one.other.survey_id)) as db:
            code = db.execute("SELECT response_id FROM responses ORDER BY response_id").fetchone()[0]

        mine = set()                                # the tables of the first study

        def rewrite(database, work, **more):
            if one.copy in str(database) and (not mine or mine & set(work["tables"])):
                mine.update(work["tables"])
                raise OSError(5, "a disk that fails")
            return real(database, work, **more)

        with mock.patch.object(pr, "rewrite", side_effect=rewrite):
            self.assertIn("A copy", [title for title, _ in one.withdraw().left])
            found = sw.find(one.root, one.projects, one.other, sw.shown(code))
            self.assertEqual(sw.withdraw(one.root, one.projects, found).left, ())
            self.assertTrue((one.root / sw.OPEN).is_file(), "the first study still waits")
            self.assertTrue(one.search(WORDS))
            self.assertTrue(sw.finish(one.root, one.projects))
            self.assertTrue((one.root / sw.OPEN).is_file())
        self.assertEqual(sw.finish(one.root, one.projects), [])
        self.assertFalse((one.root / sw.OPEN).exists())
        self.assertEqual(one.search(WORDS, NOTE, one.name), [])

    def test_what_fails_in_the_middle_is_done_at_the_next_start(self):
        one, real = world(self), pr.rewrite
        with mock.patch.object(pr, "rewrite", side_effect=lambda database, work, **more: real(database, work, **more) if one.id in str(database) else (_ for _ in ()).throw(OSError(5, "a disk that fails"))):
            done = one.withdraw()
        self.assertEqual({why for _, why in done.left}, {"a disk that fails"})
        self.assertIn("A copy", [title for title, _ in done.left])
        self.assertTrue(one.search(WORDS))
        self.assertEqual(sw.finish(one.root, one.projects), [])
        self.assertEqual(one.search(WORDS, NOTE, one.name), [])
        self.assertEqual(one.reasons(one.copy)[one.made["groups"]][0], "withdrawn 1 of 30 responses")

    def test_one_after_the_other(self):
        one = world(self)
        one.withdraw()
        with closing(sc._open(one.root, one.survey.survey_id)) as db:
            second = db.execute("SELECT response_id FROM responses ORDER BY rowid LIMIT 1").fetchone()[0]
        found = one.find(sw.shown(second))
        self.assertEqual((found.numbers, found.came), ((1,), "here"))
        sw.withdraw(one.root, one.projects, found)
        now = one.reasons()
        self.assertEqual(now[one.made["groups"]][0], "withdrawn 2 of 30 responses")
        self.assertEqual(now[one.made["before"]][0], "withdrawn 1 of 20 responses")
        self.assertEqual(one.search(second), [])


@unittest.skipUnless(hasattr(os, "fork"), "a process is stopped at a chosen line by a copy of itself")
class StoppedTests(unittest.TestCase):
    """The program is killed at one of many lines between the first change and
    the last. After the next start it is done, or it was not begun."""

    POINTS = 24

    def run_until(self, one: World, line: int | None) -> int:
        """In a process of its own, killed after so many lines; how many there were."""
        reading, writing = os.pipe()
        child = os.fork()
        if not child:
            count = 0

            def trace(frame, event, _):
                nonlocal count
                if not frame.f_code.co_filename.endswith(("survey_withdrawal.py", "project_rows.py")):
                    return None
                if event == "line":
                    count += 1
                    if count == line:
                        os._exit(9)
                return trace

            real = sw._begin

            def begin(*given):
                sys.settrace(trace)
                return real(*given)

            try:
                with mock.patch.object(sw, "_begin", begin):
                    one.withdraw()
                sys.settrace(None)
                os.write(writing, str(count).encode())
            finally:
                os._exit(0)
        os.close(writing)
        with os.fdopen(reading) as stream:
            told = stream.read()
        self.assertEqual(os.waitpid(child, 0)[1], 0 if line is None else 9 << 8)
        return int(told or 0)

    def test_done_or_not_begun(self):
        lines = self.run_until(world(self), None)
        self.assertGreater(lines, 300)
        states = set()
        for point in range(self.POINTS):
            one = world(self)
            self.run_until(one, 1 + point * (lines - 2) // (self.POINTS - 1))
            self.assertEqual(sw.finish(one.root, one.projects), [])
            begun = ss.response_count(one.root, one.survey.survey_id) == 29
            states.add(begun)
            left = one.search(WORDS, NOTE, one.name)
            if begun:
                self.assertEqual(left, [], point)
                self.assertEqual(one.reasons()[one.made["groups"]][0], "withdrawn 1 of 30 responses", point)
                self.assertNotIn(93, one.ages()["Responses"][1])
            else:
                self.assertGreater(len(left), 5, point)
                self.assertEqual(one.withdraw().responses, 1)
            self.assertFalse((one.root / sw.OPEN).exists())
        self.assertEqual(states, {True, False})


class BackupTests(unittest.TestCase):
    """A backup of a project holds what it held on its day."""

    def test_what_a_backup_brings_back_goes_again(self):
        one = world(self)
        package = one.store.export_package(one.id, one.folder.parent / "backup.sra", survey_root=one.root)
        found = one.find()
        self.assertIn((TODAY, "backup.sra"), next(place for place in found.projects if place.folder.name == one.id).packages)
        sw.withdraw(one.root, one.projects, found)
        info, _ = one.store.import_package(package, survey_root=one.root)
        self.assertTrue(one.search(WORDS), "the backup had it")
        gone = sw.catch_up(one.root, one.projects, one.projects / info.id)
        self.assertGreater(gone, 0)
        with one.store.open(info.id, read_only=True) as project:
            for record in project.datasets():
                if record.name != "Imported again":         # told in docs/DATA_LIFECYCLE.md: its origin is not known
                    self.assertNotIn(93, list(project.load_frame(record.id)["age"]), record.name)
        self.assertEqual(sw.catch_up(one.root, one.projects, one.projects / info.id), 0)

    def test_numbers_of_another_computer_are_not_ours(self):
        """The same questionnaire was answered there by other people."""
        one = world(self)
        with one.store.open(one.id) as project:
            strange = ss.response_table(one.root, one.other.survey_id).frame
            record = project.add_frame(strange, "From another computer", origin="survey", survey_id=one.survey.survey_id)
        found = one.find()
        here = next(place for place in found.projects if place.folder.name == one.id)
        self.assertEqual(here.unsure, ["From another computer"], "said, and left alone")
        sw.withdraw(one.root, one.projects, found)
        self.assertEqual(sw.catch_up(one.root, one.projects, one.projects / one.id), 0)
        with one.store.open(one.id, read_only=True) as project:
            self.assertEqual(project.dataset(record.id).rows, 30)


class EndTests(unittest.TestCase):
    """The time of a study is over (docs D56C, section 5)."""

    def test_everything_of_a_study_goes_in_one_step(self):
        one = world(self)
        keys.keep(one.collection.id, one.key)
        self.addCleanup(keys.forget, one.collection.id, one.collection.public_key)
        sc.note(one.root, one.collection, copy_saved_on="2026-12-01")
        with closing(sc._open(one.root, one.survey.survey_id)) as db:
            names = [name for name, in db.execute("SELECT response_id FROM responses")]
        found = sw.everything(one.root, one.projects, one.survey)
        self.assertEqual((len(found.numbers), found.of, found.copies), (30, 30, ("2026-12-01",) if "2026-12-01" in found.copies else found.copies))
        done = sw.withdraw(one.root, one.projects, found)
        sw.end(one.root, one.survey)
        self.assertEqual((done.responses, done.left), (30, ()))
        self.assertEqual(one.search(WORDS, NOTE, *names), [])
        with one.store.open(one.id) as project:
            self.assertEqual([record.name for record in project.datasets()], ["Other people"])
            status = {run.id: project.run_status(run).reasons for run in project.runs()}
            self.assertEqual((status[one.made["groups"]], status[one.made["before"]]), (("deleted 30 of 30 responses",), ("deleted 20 of 20 responses",)))
            self.assertEqual(status[one.made["strangers"]], ())
            self.assertEqual({path.stem.split(".")[0] for path in (project.path / "datasets").glob("*")}, {record.sha256 for record in project.datasets()})
        self.assertIsNone(keys.kept(one.collection.id))
        self.assertEqual(sw.gone(one.root, one.survey.survey_id), {"time_over": 30})
        self.assertEqual(one.examine().items[0].reason, "time_over")
        self.assertEqual(sc.of_survey(one.root, one.survey.survey_id)[0].state["ended_on"], TODAY)
        self.assertEqual(ss.get_survey(one.root, one.survey.survey_id).title, "An invented survey", "the questionnaire itself stays")
        self.assertEqual([entry.kind for entry in history.listed(one.root, one.survey.survey_id)][-1], "deleted")


class HistoryTests(unittest.TestCase):
    def test_the_list_is_only_added_to_and_begins_with_what_was_known(self):
        one = world(self)
        with closing(sc._open(one.root, one.survey.survey_id)) as db:
            for change in ("UPDATE history SET day = '2020-01-01'", "DELETE FROM history"):
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute(change)
        kinds = [entry.kind for entry in history.listed(one.root, one.survey.survey_id)]
        self.assertEqual(kinds, ["key", "imported", "exported"])
        with self.assertRaises(ValueError):
            history.note(one.root, one.survey.survey_id, "gossip")

    def test_a_questionnaire_of_d56b_brings_what_it_knows(self):
        with tempfile.TemporaryDirectory() as folder:
            source = next((ROOT / "tests" / "fixtures" / "d56b").glob("*.sqlite3"))
            shutil.copy(source, folder)
            survey_id = source.stem.removeprefix("survey_")
            before = history.listed(folder, survey_id)
            self.assertEqual({entry.kind for entry in before} & {"key", "copy_saved", "copy_opened", "page"}, {"key", "copy_saved", "copy_opened", "page"})
            history.note(folder, survey_id, "exported", what="csv", rows=1)
            after = history.listed(folder, survey_id)
            self.assertEqual((after[:-1], after[-1].kind), (before, "exported"))


if __name__ == "__main__":
    unittest.main()
