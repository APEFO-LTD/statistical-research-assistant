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


class AcceptanceFilesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.read = {}
        cls.guides = {}
        for path in files.write(Path(cls.folder.name)):
            if path.suffix == ".csv":           # data (D55): StatisticsTests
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
        for name in files.FILES:
            self.assertIn(name, CHECKLIST)

    def test_the_names_in_it_are_those_on_the_screen(self):
        shown = {re.sub(r"\s*\(?\{\w+\}\)?", "", text[0]).strip(" :") for text in T.values()} | {*LABELS}
        named = {name for piece in re.findall(r"(?<![*\w])\*([^*|\n]+)\*(?!\*)", CHECKLIST)
                 for name in piece.split(" → ")}
        named = {re.sub(r"\s*\(\d+\)$", "", name) for name in named}
        self.assertGreater(len(named), 25)
        self.assertEqual(named - shown - {"n", "M", "SD", "2, 4", "p", "t", "d", "w", "r"}, set())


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
