"""*Plan the sample* in the workspace (docs D55B): usable before any data and
without a project, nothing proposed, typed text kept, a plan kept only with its
reasons, and the report that says it."""

from __future__ import annotations

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

from workspace_harness import Workspace  # noqa: E402
import planning_record as pr  # noqa: E402
import planning_text as pt  # noqa: E402
import sample_planning as sp  # noqa: E402


class Case(unittest.TestCase):
    def workspace(self, language="en", width=1440, **more) -> Workspace:
        ws = Workspace(width, language=language, **more)
        self.addCleanup(ws.close)
        return ws

    def planner(self, ws):
        ws.click("home-planner")
        self.assertEqual(ws.app.route, "planner")
        return ws.app.pages["planner"]

    def two_groups(self, ws, **typed):
        ws.choose("planner-design", "two_means")
        for name, value in {"difference": "5", "sd": "10", **typed}.items():
            ws.type(f"planner-{name}", value)
        ws.click("planner-calculate")

    def decide(self, ws, **changes):
        ws.choose("planner-source", changes.get("kind", "smallest"))
        ws.type("planner-source-text", changes.get("source", "Half a grade matters for this course."))
        ws.type("planner-people", changes.get("people", "160"))
        ws.type("planner-reason", changes.get("reason", "Eight more in case a class is cancelled."))


class AnswerTests(Case):
    def test_without_a_project_and_without_data(self):
        ws = self.workspace()
        page = self.planner(ws)
        self.assertFalse(ws.app.projects.active)
        self.assertFalse(ws.app.session.has_data)
        self.assertIsNotNone(ws.find("planner-waiting"))
        self.two_groups(ws, dropout="15")
        self.assertEqual((page.answer.groups, page.answer.recruit), ((64, 64), (76, 76)))
        self.assertIn("64 in each of 2 groups, 128 in all", ws.find("planner-answer-0").value)
        self.assertIn("152 in all", ws.find("planner-answer-1").value)
        self.assertTrue(ws.has_text("finds it in 80.1% of such studies"))
        self.assertTrue(ws.has_text("This is no promise."))
        self.assertTrue(ws.has_text("do not calculate the power from the effect you found"))
        self.assertIsNotNone(page.picture)

    def test_nothing_is_proposed_for_the_effect(self):
        ws = self.workspace()
        self.planner(ws)
        for design in sp.DESIGNS:
            ws.choose("planner-design", design)
            page = ws.app.pages["planner"]
            for name in page._effect_fields():
                self.assertEqual(ws.find(f"planner-{name}").value, "", (design, name))
            ws.click("planner-calculate")
            self.assertEqual(page.problem.key, "missing", design)
            self.assertIsNone(page.answer)
            self.assertEqual(ws.find(f"planner-{page.problem.field}").error, "Fill in this value.")

    def test_every_design_answers_every_question_it_offers(self):
        values = {"difference": "5", "sd": "10", "r": "0.3", "means": "50; 52; 57", "reference": "50",
                  "share": "65", "share2": "80", "gained": "30", "lost": "10", "n": "60"}
        ws = self.workspace()
        page = self.planner(ws)
        for question in sp.QUESTIONS:
            ws.click(f"planner-question-{question}")
            offered = [o.key for o in ws.find("planner-design").options]
            self.assertEqual(offered, [d for d in sp.DESIGNS if question != "width" or
                                       d not in sp.NO_WIDTH])
            for design in offered:
                with self.subTest(question=question, design=design):
                    ws.choose("planner-design", design)
                    for name in (*page._effect_fields(), *(["n"] if question == "detect" else [])):
                        ws.type(f"planner-{name}", values.get(name, ""))
                    if question == "width":
                        ws.type("planner-width", {"correlation": "0.1"}.get(design, "4"))
                    ws.click("planner-calculate")
                    self.assertIsNone(page.problem, page.problem)
                    self.assertEqual(page.answer.assumptions.design, design)
                    self.assertEqual(page.answer.power is None, question == "width")

    def test_a_decimal_comma_and_a_per_cent_sign_are_read(self):
        ws = self.workspace("ru")
        page = self.planner(ws)
        ws.choose("planner-design", "two_means")
        ws.choose("planner-way", "d")
        self.assertEqual(ws.find("planner-alpha").value, "0,05")
        for name, value in (("d", "−0,5"), ("alpha", "1%"), ("power", "90 %"), ("dropout", "12,5%")):
            ws.type(f"planner-{name}", value)
        ws.click("planner-calculate")
        a = page.answer.assumptions
        self.assertEqual((a.values, a.alpha, a.power, a.dropout), ({"d": -0.5}, 0.01, 0.9, 12.5))
        self.assertTrue(ws.has_text("d = 0,50"))
        self.assertFalse(ws.has_text("0.50"))

    def test_a_mistake_stands_beside_its_field(self):
        ws = self.workspace()
        page = self.planner(ws)
        self.two_groups(ws, sd="ten")
        self.assertEqual(ws.find("planner-sd").error, "This is not a number.")
        self.assertIsNone(ws.find("planner-difference").error)
        ws.type("planner-sd", "10")
        ws.type("planner-power", "30")
        ws.click("planner-calculate")
        self.assertEqual(ws.find("planner-power").error, "Enter a value from 50 to 99.9.")
        self.assertEqual(ws.find("planner-difference").value, "5", "what was typed is kept")
        self.assertIsNone(page.answer)

    def test_a_changed_value_makes_the_answer_old_without_drawing_the_page_again(self):
        ws = self.workspace()
        page = self.planner(ws)
        self.two_groups(ws)
        self.assertFalse(ws.find("planner-outdated").visible)
        field = ws.find("planner-difference")
        ws.type("planner-difference", "4")
        self.assertIs(ws.find("planner-difference"), field, "the page was not built again")
        self.assertTrue(ws.find("planner-outdated").visible)
        self.assertEqual(page.answer.total, 128, "the answer stays until it is calculated again")
        ws.click("planner-calculate")
        self.assertFalse(ws.find("planner-outdated").visible)
        self.assertEqual(page.answer.total, 200)

    def test_fisher_or_z(self):
        ws = self.workspace()
        page = self.planner(ws)
        ws.choose("planner-design", "two_proportions")
        ws.type("planner-share", "50")
        ws.type("planner-share2", "52")
        ws.click("planner-calculate")
        self.assertEqual(page.problem.key, "too_many")
        self.assertTrue(ws.has_text("Choose the z test"))
        ws.segment("planner-test", "z")
        ws.click("planner-calculate")
        self.assertGreater(page.answer.total, 18_000)


class DecisionTests(Case):
    def test_a_plan_needs_its_reasons(self):
        ws = self.workspace(root=self._folder())
        ws.run(ws.app.hub.binding.create("Fictional"))
        ws.app.navigate("home")
        self.planner(ws)
        self.two_groups(ws)
        self.assertEqual(ws.find("planner-people").value, "128")
        ws.click("planner-save")
        self.assertTrue(ws.has_text("Say where the assumption comes from"))
        self.assertEqual(ws.app.projects.project.sample_plans(), [])
        self.decide(ws)
        ws.click("planner-save")
        record, = ws.app.projects.project.sample_plans()
        self.assertEqual((record["decision"]["people"], record["source"]["kind"],
                          record["tests_before"]), (160, "smallest", 0))
        self.assertTrue(pr.same_again(record))

    def _folder(self) -> Path:
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        return Path(folder.name)

    def test_typed_without_a_project_and_saved_in_the_one_opened_for_it(self):
        ws = self.workspace(root=self._folder())
        page = self.planner(ws)
        self.two_groups(ws)
        self.assertEqual(ws.find_all("planner-save"), [])
        self.assertIsNotNone(ws.find("planner-no-project"))
        ws.app.hub.new_title = "Fictional"
        ws.run(ws.app.hub.create())
        self.assertEqual(ws.app.route, "project")
        self.assertIsNotNone(ws.find("planner-records"))
        ws.click("project-planner-open")
        self.assertEqual(ws.find("planner-difference").value, "5")
        self.decide(ws)
        ws.click("planner-save")
        self.assertEqual(len(ws.app.projects.project.sample_plans()), 1)
        # The next project starts empty.
        ws.app.hub.new_title = "Another"
        ws.run(ws.app.hub.create())
        self.assertIsNone(page.answer)
        self.assertEqual(ws.app.projects.project.sample_plans(), [])

    def test_a_saved_plan_opens_again_and_can_be_withdrawn(self):
        root = self._folder()
        ws = self.workspace(root=root)
        ws.run(ws.app.hub.binding.create("Fictional"))
        project = ws.app.projects.info().id
        ws.app.navigate("home")
        self.planner(ws)
        self.two_groups(ws, sd2="14", ratio="2", dropout="10")
        self.decide(ws)
        ws.click("planner-save")
        ws.app.projects.close()
        again = self.workspace("lv", root=root)
        again.app.projects.open(project)
        again.app.navigate("project")
        self.assertTrue(again.has_text("Plānots cilvēku skaits: 160"))
        again.click("planner-record-0-open")
        page = again.app.pages["planner"]
        self.assertEqual(again.app.route, "planner")
        self.assertEqual((again.find("planner-sd2").value, again.find("planner-ratio").value),
                         ("14", "2"))
        self.assertEqual(page.answer.assumptions.values, {"difference": 5, "sd": 10, "sd2": 14})
        self.assertFalse(page.outdated)
        again.click("planner-record-0-withdraw")
        self.assertEqual(again.app.projects.project.sample_plans(), [])
        withdrawn, = again.app.projects.project.sample_plans(withdrawn=True)
        self.assertTrue(withdrawn["withdrawn"])

    def test_the_report_has_the_plan_and_says_when_it_was_late(self):
        from report_docx import build_research_docx
        import research_report as rr

        ws = self.workspace(root=self._folder())
        ws.run(ws.app.hub.binding.create("Fictional"))
        ws.app.navigate("home")
        self.planner(ws)
        self.two_groups(ws, dropout="15")
        self.decide(ws)
        ws.click("planner-save")
        plan = rr.plan_report(ws.app.pages["reports"].report_inputs())
        section = plan.section("sample_plan")
        words = " ".join(item.text for item in section.items)
        self.assertIn("before any test in the project", words)
        self.assertIn("People to analyse: 64 in each of 2 groups, 128 in all.", words)
        self.assertIn("Planned to recruit: 160 people. Reason: Eight more", words)
        self.assertEqual(sum(item.kind == "figure" for item in section.items), 1)
        text = "\n".join(p.text for p in build_research_docx(plan).paragraphs)
        self.assertIn("Sample size", text)
        record, = ws.app.projects.project.sample_plans()
        late = pr.items({**record, "tests_before": 3}, "ru")
        self.assertEqual(late[0].kind, "warning")
        self.assertIn("Это не план, составленный до исследования", late[0].text)

    def test_a_word_file_without_a_project(self):
        from docx import Document

        folder = self._folder()
        ws = self.workspace("ru")
        self.planner(ws)
        self.two_groups(ws)
        self.decide(ws, source="Наименьшая разность, о которой стоит говорить: 0.5 балла.")
        ws.save_to = str(folder / "plan.docx")
        ws.click("planner-word")
        found = list(folder.glob("*.docx")) or list(Path(ws.app.last_folder or folder).glob("*.docx"))
        self.assertTrue(found, ws.app.pages["planner"].message)
        text = "\n".join(p.text for p in Document(found[0]).paragraphs)
        self.assertIn("Рассчитано", text)
        self.assertIn("о которой стоит говорить: 0.5 балла.", text, "the researcher's words stay")


class MinimumTests(Case):
    """docs D54 and D55B: the rule of a programme beside the calculation."""

    def test_a_minimum_stands_beside_the_answer_and_changes_nothing(self):
        import requirement_profiles as rp

        ws = self.workspace()
        page = self.planner(ws)
        self.two_groups(ws)
        self.assertEqual(ws.find_all("planner-minimum"), [])
        programme = next(p for p in rp.offered() if "per_group" in (p.value("minimum_sample") or {}))
        ws.app.session.update_report(programme=(programme.id, programme.read_on))
        ws.app.render()
        shown = ws.find("planner-minimum")
        self.assertIsNotNone(shown)
        least = programme.value("minimum_sample")["per_group"]
        self.assertTrue(ws.has_text(f"asks for at least {least} people in each group"))
        self.assertTrue(ws.has_text("Neither replaces the other"))
        self.assertEqual(page.answer.groups, (64, 64))
        self.decide(ws)
        record = page.record()
        self.assertIn(least, [rule["n"] for rule in record["minimum"]])
        self.assertEqual(record["answer"]["groups"], [64, 64])


class RecordTests(unittest.TestCase):
    def test_every_answer_comes_back_as_it_was(self):
        cases = (("two_means", "size", {"values": {"difference": 5, "sd": 8, "sd2": 14}, "ratio": 2.0}),
                 ("anova", "size", {"values": {"means": [50, 52, 57], "sd": 10}}),
                 ("one_proportion", "detect", {"values": {"reference": 50}, "n": 80}),
                 ("two_proportions", "width", {"values": {"share": 40, "share2": 60}, "width": 8}),
                 ("paired_proportions", "size", {"values": {"gained": 30, "lost": 10}}))
        import json

        for design, question, changes in cases:
            with self.subTest(design=design, question=question):
                planning = sp.plan(sp.Assumptions(design, question, **changes))
                record = json.loads(json.dumps(pr.make(
                    planning, source="other", source_text="A test.", people=100, reason="A test.")))
                self.assertEqual(pr.read(record), planning)
                self.assertTrue(pr.same_again(record))
                for language in pt.LANGS:
                    self.assertTrue(all(item.text or item.rows or item.image
                                        for item in pr.items(record, language)))

    def test_a_damaged_record_is_no_plan(self):
        record = pr.make(sp.plan(sp.Assumptions("one_mean", way="d", values={"d": 0.5})),
                         source="other", source_text="x", people=34, reason="x")
        for broken in ({}, {**record, "answer": {}}, {**record, "format": 9},
                       {**record, "assumptions": {**record["assumptions"], "alpha": 5}}):
            with self.assertRaises(pr.RecordError):
                pr.read(broken)
        for wrong in ({"source": ""}, {"source_text": " "}, {"reason": ""}, {"people": 0}):
            with self.assertRaises(pr.RecordError):
                pr.make(pr.read(record), **{"source": "other", "source_text": "x", "people": 34,
                                            "reason": "x", **wrong})


class TextTests(unittest.TestCase):
    def test_every_text_has_three_languages_and_the_same_fields(self):
        import re

        for key, row in pt.TEXTS.items():
            with self.subTest(key=key):
                self.assertEqual(len(row), 3)
                self.assertTrue(all(text.strip() for text in row))
                fields = [set(re.findall(r"\{(\w+)\}", text)) for text in row]
                self.assertEqual(fields[0], fields[1])
                self.assertEqual(fields[0], fields[2])

    def test_every_key_the_engine_can_give_has_a_text(self):
        for design in sp.DESIGNS:
            for way in sp.WAYS[design]:
                self.assertIn(f"planner.way.{way}", pt.TEXTS)
                for name in sp.FIELDS[design, way]:
                    self.assertIn(pt.field_key(sp.Assumptions(design, way=way), name), pt.TEXTS)
        for key in ("missing", "number", "range", "zero", "same", "sum", "means", "too_many",
                    "calculation", "question"):
            self.assertIn(f"planner.problem.{key}", pt.TEXTS)
        for source in sp.SOURCES:
            self.assertIn(f"planner.source.{source}", pt.TEXTS)

    def test_no_text_promises_or_names_a_right_effect(self):
        words = " ".join(row[0] for row in pt.TEXTS.values()).lower()
        for claim in ("guarantee", "will be significant", "medium effect", "recommended effect",
                      "observed power is"):
            self.assertNotIn(claim, words)


if __name__ == "__main__":
    unittest.main()
