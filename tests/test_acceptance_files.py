"""The documents and data of the owner's checklist show what the checklist says
(docs/OWNER_ACCEPTANCE.md, D53 to D55)."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

import acceptance_files as files  # noqa: E402
import table_questionnaires as tq  # noqa: E402
from import_session import ImportSession  # noqa: E402
from item_levels import numbers_text, shown_number  # noqa: E402
from workspace_text import LABELS, T  # noqa: E402

CHECKLIST = (ROOT / "docs" / "OWNER_ACCEPTANCE.md").read_text(encoding="utf-8")
ANSWERS = ("Open-access journals",)              # an answer in the demonstration, no button


class AcceptanceFilesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.read = {}
        cls.guides = {}
        for path in files.write(Path(cls.folder.name)):
            # Data (D55): StatisticsTests; 12 to 15 (D56B): GivenOutTests.
            if path.suffix == ".csv" or path.name not in files.FILES:
                continue
            if path.name[0] >= "6":             # requirements (D54), no questionnaire
                cls.guides[path.name] = path.read_bytes()
                continue
            session = ImportSession()
            session.open(path.read_bytes(), path.name)
            cls.read[path.name] = session

    def sizes(self, name: str) -> list[int]:
        return [len(form.questions) for form in self.read[name].instruments]

    def test_a_table_without_numbers(self):
        for kind in ("pdf", "docx"):
            name = f"1_table_without_numbers_ru.{kind}"
            with self.subTest(name):
                self.assertEqual(self.sizes(name), [9])
                self.assertEqual([x.text for x in self.read[name].review.plain], list(tq.ASKED["ru"]))
                self.assertIn(tq.THANKS["ru"], self.read[name].instrument.questions[-1].question["prompt"])

    def test_two_items_without_a_number(self):
        name = "2_two_items_without_a_number_en.pdf"
        self.assertEqual(self.sizes(name), [26])
        self.assertEqual(self.read[name].instrument.evidence.missing_items, (9, 21))

    def test_three_parts(self):
        self.assertEqual(self.sizes("3_three_parts_en.pdf"), [3, 12, 2])

    def test_reverse_keyed_items(self):
        form = self.read["4_reverse_keyed_items_lv.docx"].instrument
        self.assertEqual(len(form.questions), 12)
        self.assertEqual(numbers_text(form.questions, form.schemes[0].reverse_items), "2, 4")
        self.assertEqual(len(form.evidence.scoring_statements), 2)

    def test_numbers_of_two_levels(self):
        name = "5_numbers_of_two_levels_ru.docx"
        self.assertEqual(self.sizes(name), [8])
        self.assertEqual([shown_number(row) for row in self.read[name].instrument.questions],
                         ["1.1", "1.2", *(f"2.{k}" for k in range(1, 7))])

    def test_the_guides_of_a_faculty_and_a_journal(self):
        """Scenarios 14, 17, 21 and 22 (D54)."""
        import requirement_apply as ra
        import requirement_store as store
        from requirement_rules import CONFIRMED, PROPOSED, Profile

        profile = Profile(name="Fictional")
        faculty = store.add_document(profile, store.read_document("6.pdf", self.guides["6_guide_of_a_faculty_ru.pdf"]))
        self.assertEqual((len(profile.rules), {r.state for r in profile.rules}), (26, {PROPOSED}))
        self.assertEqual({r.kind: r.value for r in profile.rules if r.kind in ("margin_left", "margin_right")},
                         {"margin_left": 30, "margin_right": 15})
        for rule in profile.rules:
            rule.decide(CONFIRMED)
        store.add_document(profile, store.read_document("7.pdf", self.guides["7_instructions_of_a_journal_en.pdf"]))
        self.assertEqual(len(ra.conflicts(profile)), 5)
        newer = store.read_document("9.pdf", self.guides["9_newer_guide_of_the_faculty_ru.pdf"])
        self.assertEqual(store.replace_document(profile, faculty, newer), {"same": 24, "changed": 1, "new": 1, "gone": 1})
        self.assertEqual({r.state for r in profile.active}, {PROPOSED})

    def test_a_scan_has_no_text_of_its_own(self):
        import requirement_store as store
        from research_library import LibraryError, ocr_available

        data = self.guides["8_scanned_guide_lv.pdf"]
        with self.assertRaises(LibraryError):
            store.read_document("8.pdf", data)
        ready, languages = ocr_available()
        if not ready or "lav" not in languages:
            self.skipTest("Latvian OCR is not installed here")
        self.assertGreaterEqual(len(store.read_document("8.pdf", data, ocr=True, ocr_language="lav").rules), 8)

    def test_the_checklist_names_every_file(self):
        for name in (*files.FILES, *files.demo.files()):
            named = name.split("/")[0].replace("_en.html", "_lv.html").replace("_ru.html", "_lv.html")
            self.assertIn(named, CHECKLIST)

    def test_the_names_in_it_are_those_on_the_screen(self):
        shown = {re.sub(r"\s*\(?\{\w+\}\)?", "", text[0]).strip(" :") for text in T.values()} | {*LABELS}
        named = {name for piece in re.findall(r"(?<![*\w])\*([^*|\n]+)\*(?!\*)", CHECKLIST)
                 for name in piece.split(" → ")}
        named = {re.sub(r"\s*\(\d+\)$", "", name) for name in named}
        self.assertGreater(len(named), 25)
        named = {re.sub(r"(^Add) \d+ |: \d+$", lambda m: f"{m[1] or ''}{' ' * bool(m[1])}", name) for name in named}
        shown |= {re.sub(r"\s*\{\w+\}", "", text[0]).strip(" :") for text in T.values()}
        self.assertEqual(named - shown - {"n", "M", "SD", "2, 4", "p", "t", "d", "w", "r"} - set(ANSWERS), set())


class GivenOutTests(unittest.TestCase):
    """Scenarios 43 to 51 (D56B): the demonstration in the program, from the
    questionnaire's file to the analysis, with the numbers of the checklist."""

    def row(self, number: int) -> str:
        row, = re.findall(rf"^\| \*\*{number}\. .*$", CHECKLIST, re.M)
        return row.replace("*", "")

    def test_the_demonstration(self):
        import asyncio
        from types import SimpleNamespace
        from unittest import mock

        import numpy as np

        import respondent_cases as cases
        import secret_store
        import survey_collection as sc
        import survey_storage as store
        from test_survey_keys import FakeStore
        from workspace_harness import Workspace

        demo, made = files.demo, files.demo.files()
        patch = mock.patch.object(secret_store, "_BACKEND", FakeStore())
        patch.start()
        self.addCleanup(patch.stop)
        ws = Workspace(1440)
        self.addCleanup(ws.close)
        app, page = ws.app, ws.app.pages["questionnaires"]
        view = page.given_out
        app.navigate("questionnaires")
        page.files.open(made["12_demo_questionnaire.questionnaire.json"], "12_demo_questionnaire.questionnaire.json")
        ws.click("qfile-open")
        ws.click("q-publish")
        for name in ("version", "scoring", "rights"):
            ws.check(f"qfile-confirm-{name}")
        ws.click("q-publish")
        ws.click("q-publish-confirm")
        survey, = store.list_surveys(app.survey_root)
        self.assertEqual((survey.family, sc.content_fingerprint(survey)),
                         (demo.IDENTITY, demo.collection().fingerprint))

        def words(data):
            return " ".join(str(c.value) for c in ws.controls(ws.find(data)) if getattr(c, "value", None))

        def chosen(only="") -> dict:
            asyncio.run(view.files_picked([
                SimpleNamespace(name=name.split("/")[1], path=None, bytes=content) for name, content in made.items()
                if name.startswith(demo.ANSWERS) and only in name]))
            return view.report.numbers()

        with self.subTest(number=44):
            ws.click(f"give-out-{survey.survey_id}")
            view.key_picked(SimpleNamespace(name="13_demo_key.key.json", path=None, bytes=made["13_demo_key.key.json"]))
            self.assertIn(f"`{demo.PASSWORD}`", self.row(44))
            ws.type("qcol-open-password", demo.PASSWORD)
            ws.click("qcol-open")
            numbers = chosen()
            self.assertEqual(len(numbers["refused"]), 5)            # five different reasons
            for name in ("received", "new", "twice", "refused"):
                self.assertIn(words(f"qcol-n-{name}"), self.row(44))
        with self.subTest(number=45):
            ws.click("qcol-take")
            self.assertEqual(store.response_count(app.survey_root, survey.survey_id), demo.PEOPLE)
            chosen()
            self.assertFalse([c for c in ws.controls() if getattr(c, "data", None) == "qcol-take"])
            for name in ("new", "known"):
                self.assertIn(words(f"qcol-n-{name}"), self.row(45))
        with self.subTest(number=46):
            given = [answers for _, _, answers in demo.people()]
            hours = np.array([one["hours"] for one in given if "hours" in one])
            for text in (f"n = {len(hours)}", f"M = {hours.mean():.2f}", f"SD = {hours.std(ddof=1):.2f}",
                         f"the other {demo.PEOPLE - len(hours)} ",
                         f"{sum('Open-access journals' in one['sources'] for one in given)} of {demo.PEOPLE}"):
                self.assertIn(text, self.row(46))
            ws.click("qcol-analyze")
            from workspace_methods import run_method

            app.session.accept_suggestions()
            told = run_method("descriptive", app.session, {"variable": "hours"}, {}, {}).summary
            for text in ("N = 27", "Mean = 18.09", "SD = 9.09"):
                self.assertIn(text, told)
            self.assertEqual(int(app.session.df["sources_3"].sum()), 23)
        with self.subTest(number=65):
            import survey_withdrawal as withdrawal

            letter = "16_mail_of_somebody_who_withdraws.txt"
            self.assertIn(f"`{letter}`", self.row(65))
            app.navigate("questionnaires")
            view.visit(survey)
            ws.click("qcare-back")
            ws.type("qcare-code", made[letter].decode())
            ws.click("qcare-code-look")
            code = demo.people()[demo.WITHDRAWS][0]
            self.assertIn("Response no.", words("qcare-found"))
            ws.click("qcare-do")
            self.assertEqual(store.response_count(app.survey_root, survey.survey_id), demo.PEOPLE - 1)
            with self.assertRaises(withdrawal.WithdrawalError):
                withdrawal.find(app.survey_root, app.project_root, survey, withdrawal.shown(code))
        with self.subTest(number=50):
            second = store.create_survey(app.survey_root, survey.title, survey.description + " Second version.",
                                         list(survey.questions), about={"family": survey.family, "version": 2})
            collection, key = sc.create(app.survey_root, second)
            view.opened_keys[collection.id] = key
            sc.note(app.survey_root, collection, copy_checked_on="2026-12-30")
            app.navigate("questionnaires")
            view.visit(second)
            code = demo.people()[7][0][:8]
            self.assertEqual(chosen(code)["refused"], {"other_version": 1})
            self.assertIn("version 1", words("qcol-refused"))

    def test_the_same_people_at_every_run(self):
        demo = files.demo
        first = demo.people()
        demo.people.cache_clear()
        self.assertEqual(first, demo.people())
        self.assertEqual(len({code for code, _, _ in first}), demo.PEOPLE)
        self.assertEqual(demo.collection().definition(), demo.collection().definition())


class StatisticsTests(unittest.TestCase):
    """Scenarios 26 to 37 (D55): the guide leads to the method that is meant,
    and every number of the checklist is the one that the program writes."""

    @classmethod
    def setUpClass(cls):
        from data_loader import load_dataset
        from workspace_state import ResearchSession

        def opened(path: Path) -> ResearchSession:
            session = ResearchSession()
            session.set_dataset(load_dataset(path), path.name)
            session.accept_suggestions()
            return session

        with tempfile.TemporaryDirectory() as folder:
            for part, name in (("course", "10_nobody_failed_in_one_course.csv"),
                               ("years", "11_a_copy_and_a_year.csv")):
                (Path(folder) / name).write_bytes(files.FILES[name]())
                setattr(cls, part, opened(Path(folder) / name))
        cls.workshop = opened(ROOT / "examples" / "sample_workshop.csv")
        cls.study = opened(ROOT / "examples" / "handbook_study.csv")

    def scenario(self, number: int, session, goal: str, selection: dict, options: dict, *numbers: str,
                 method: str | None = None):
        """What the program writes has ``numbers``, and so has the scenario."""
        from workspace_methods import METHODS, advise, default_options, required_confirmations, run_method

        advice = advise(goal, selection, session)
        roles, chosen = advice.roles, {**advice.options, **options}
        if method:
            other, = (one for one in advice.alternatives if one.method == method)
            roles, chosen = other.roles or roles, {**other.options, **options}
        name = method or advice.method
        asked = required_confirmations(METHODS[name], {**default_options(METHODS[name]), **chosen})
        run = run_method(name, session, roles, chosen, {one.key: True for one in asked})
        row, = re.findall(rf"^\| \*\*{number}\. .*$", CHECKLIST, re.M)
        plain = row.replace("*", "").replace("−", "-").replace("’", "'")
        for text in numbers:
            with self.subTest(number=number, text=text):
                self.assertIn(text, run.summary)
                self.assertIn(text.replace("95% CI ", "") if text not in plain else text, plain)
        return run

    def test_one_group_against_a_known_value(self):
        self.scenario(26, self.workshop, "known", {"variable": "sleep_hours"}, {"reference": "7.5"},
                      "n = 117", "M = 7.26", "SD = 0.88", "t(116) = -2.93", "p = .004", "[-0.40, -0.08]",
                      "= -0.27", "[-0.45, -0.09]")
        self.scenario(27, self.workshop, "known", {"variable": "would_recommend"},
                      {"category": "yes", "reference": "70"}, "93 of 114 people", "81.6%", "[73.5, 87.6]",
                      "p = .006")
        shares = {"Business": "40", "Engineering": "35", "Social sciences": "25"}
        self.scenario(28, self.workshop, "known", {"variable": "programme"},
                      {"expected": json.dumps({"kind": "share", "values": shares})},
                      "χ²(2, N = 120) = 1.61", "p = .448", "= 0.12", "[0.00, 0.27]")

    def test_changes_groups_and_relationships(self):
        self.scenario(29, self.workshop, "change", {"measures": ["ready_before", "ready_after"]},
                      {"category": "yes"}, "40.7%", "65.3%", "118 people", "[13.9, 34.3]", "p < .001")
        self.scenario(30, self.workshop, "compare", {"outcome": ["would_recommend"], "group": "format"},
                      {"category": "yes"}, "72.6% in evening", "92.3% in weekend", "-19.7", "[-32.8, -5.6]",
                      "p = .008", method="two_proportions")
        self.scenario(31, self.workshop, "relate", {"x": "practice_hours", "y": ["test_score"],
                                                    "controls": ["prior_score"]}, {},
                      "r(113) = 0.24", "[0.06, 0.41]", "p = .009", "r = 0.34")

    def test_models(self):
        self.scenario(35, self.study, "predict",
                      {"outcome": "passed_first_try", "predictors": ["study_hours", "faculty", "course_format"]},
                      {"event": "1", "references": json.dumps({"faculty": "Business", "course_format": "on site"})},
                      "101", "1.16", "[1.06, 1.26]", "0.82", "[0.33, 2.04]", "[0.51, 2.64]", "1.08",
                      "[0.54, 2.16]", "χ²(2) = 0.61", "p = .736")
        for kind, numbers in (("III", ("F(2, 150) = 3.39", "F(1, 150) = 7.83", "F(2, 150) = 1.93", "p = .149")),
                              ("II", ("4.10", "8.24", "1.93"))):
            self.scenario(36, self.study, "compare", {"outcome": ["exam_2"], "group": "faculty",
                                                      "second": "course_format"}, {"squares": kind}, *numbers)

    def test_the_data_that_have_no_estimate(self):
        with self.assertRaisesRegex(ValueError, "no finite estimate: course = C"):
            self.scenario(37, self.course, "predict", {"outcome": "passed", "predictors": ["hours", "course"]},
                          {"event": "yes", "references": json.dumps({"course": "A"})})

    def test_a_copy_and_a_calendar_year(self):
        """D55D; the numbers are those of R's ``lm`` and ``glm``."""
        with self.assertRaisesRegex(ValueError, "perfectly collinear.*: minutes"):
            self.scenario(41, self.years, "predict", {"outcome": "score", "predictors": ["hours", "minutes"]}, {})
        model = self.scenario(41, self.years, "predict", {"outcome": "score", "predictors": ["hours"]}, {})
        _, hours = model.result.coefficients
        self.assertEqual([f"{value:.2f}" for value in (hours.b, hours.ci_low, hours.ci_high)],
                         ["2.89", "2.63", "3.16"])
        self.assertRegex(CHECKLIST, r"41\..*2\.89 points more \[2\.63, 3\.16\]")
        self.scenario(42, self.years, "predict", {"outcome": "passed", "predictors": ["year"]},
                      {"event": "yes"}, "1.32", "[1.11, 1.58]", "p = .002")

    def test_the_plan_without_data(self):
        from planning_text import headline, smallest, table
        from sample_planning import Assumptions, plan

        row = {n: re.findall(rf"^\| \*\*{n}\. .*$", CHECKLIST, re.M)[0] for n in (32, 33)}
        size = plan(Assumptions("two_means", dropout=15, values={"difference": 5, "sd": 10}))
        for (_, text), number in zip(headline("en", size), ("64", "76")):
            self.assertIn(number, text)
            self.assertIn(text, row[32])
        power = {line[0].split()[0]: line[1] for line in table("en", size)[1]}["4"]
        self.assertIn(power, row[32], "the power when the difference is 4 and not 5")
        self.assertIn("0.57", smallest("en", plan(Assumptions("two_means", "detect", way="d", n=50))))
        self.assertIn("0.57", row[33])


if __name__ == "__main__":
    unittest.main()
