"""The research validation lab in the test suite: a part of every method and
family is carried through, what is written down fits what is there, and the
lab notices faults that are put into the program on purpose."""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import sys
import unittest
from unittest import mock
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from validation_lab import analyses, designs, forms, invariants, laboratory, manifest, program, questionnaires  # noqa: E402


class SmokeTests(unittest.TestCase):
    """The fast part of the lab; the whole of it is ``python tools/lab.py regression``."""

    def told(self, records: list) -> None:
        bad = [(r["id"], r["classification"], r["said"], r["wrong"][:2]) for r in records if r["classification"] not in laboratory.GOOD]
        self.assertEqual(bad, [])

    def test_a_part_of_every_method(self):
        records = laboratory.statistics("smoke")
        self.told(records)
        from workspace_methods import METHODS

        self.assertEqual({r["method"] for r in records if r["expected"]["outcome"] == "result"}, {*METHODS, "planner"})

    def test_relations_that_have_to_hold(self):
        self.told(invariants.records("smoke"))

    def test_questionnaires_on_every_road(self):
        import shutil

        if not shutil.which("node"):
            self.skipTest("the participant's page needs node")
        self.told(questionnaires.records("smoke"))


class RecordTests(unittest.TestCase):
    """What the repository says of the lab is what is in it."""

    @classmethod
    def setUpClass(cls):
        cls.scenarios = analyses.scenarios()
        cls.data = json.loads(laboratory.MANIFEST.read_text(encoding="utf-8"))
        cls.records = {r["id"]: r for r in cls.data["scenarios"]}

    def test_the_manifest_holds_every_scenario_and_no_other(self):
        there = {r["id"] for r in self.data["scenarios"] if r["kind"] == "statistics"}
        self.assertEqual(there, {s.id for s in self.scenarios})
        self.assertEqual({r["id"] for r in self.data["scenarios"] if r["kind"] == "questionnaire"}, {f"form/{f.id}" for f in forms.forms()})
        self.assertEqual({r["id"] for r in self.data["scenarios"] if r["kind"] == "invalid questionnaire"}, {f"invalid/{name}" for name, *_ in forms.wrong_definitions()})

    def test_every_scenario_ended_as_it_should(self):
        self.assertEqual({r["classification"] for r in self.records.values()} - set(laboratory.GOOD), set())
        self.assertEqual(self.data["numbers"]["unexpected failures"], 0)

    def test_every_record_says_what_was_asked_for(self):
        for r in self.records.values():
            for field in ("id", "design", "data", "questionnaire", "method", "options", "expected", "reference", "metrics", "tolerance", "classification", "seconds", "limits"):
                self.assertIn(field, r, r["id"])

    def test_scenarios_differ_in_more_than_their_seed(self):
        same = [ids for ids in Counter(s.configuration for s in self.scenarios).values() if ids > 1]
        self.assertEqual(same, [])
        self.assertGreater(self.data["numbers"]["distinct statistical configurations"], 500)

    def test_a_reference_belongs_to_its_data(self):
        told = {row["scenario"]: row["sha256"] for row in laboratory._rows(laboratory.DATA)}
        results = [s for s in self.scenarios if s.expect == "result" and s.maker]
        self.assertEqual([s.id for s in results if s.id not in told], [])
        for s in results[::9]:
            self.assertEqual(program.fingerprint(program.made(s)), told[s.id], s.id)

    def test_every_option_of_every_method_is_reached(self):
        found = json.loads(manifest.INVENTORY.read_text(encoding="utf-8"))["methods"]
        self.assertEqual([(method, option) for method, m in found.items() for option, ids in m["options"].items() if not ids], [])
        for method, m in found.items():
            self.assertTrue(m["results"], method)

    def test_the_report_is_the_one_of_this_manifest(self):
        text = laboratory.REPORT.read_text(encoding="utf-8")
        for name, value in self.data["numbers"].items():
            self.assertIn(f"| {name[0].upper()}{name[1:]} | {value:,} |", text)
        self.assertIn("nobody outside the project has reviewed it", text)


class HonestyTests(unittest.TestCase):
    """A fault that is put into the program on purpose is noticed."""

    def wrong(self, *names: str) -> int:
        warnings.simplefilter("ignore")
        count = 0
        for form in forms.forms():
            if form.id in names:
                try:
                    count += bool(questionnaires._go(form)["wrong"])
                except Exception:  # noqa: BLE001 - the fault stopped the program
                    count += 1
        return count

    def test_a_rule_that_opens_one_too_early(self):
        import survey_rules

        real = survey_rules.question_is_visible

        def at_least(question, answers):
            rule = question.get("condition")
            if rule and rule["operator"] == "greater":
                there = answers.get(rule["question"])
                return isinstance(there, (int, float)) and there >= rule["value"]
            return real(question, answers)

        self.assertEqual(self.wrong("education/exam-week", "demographic/household"), 0)
        with mock.patch.object(survey_rules, "question_is_visible", at_least):
            self.assertGreater(self.wrong("education/exam-week", "demographic/household"), 0)

    def test_an_item_that_is_turned_round_wrongly(self):
        import data_preparation

        real = data_preparation.reverse_item
        with mock.patch.object(data_preparation, "reverse_item", lambda df, a, b, low, high: real(df, a, b, low, high + 1)):
            self.assertEqual(self.wrong("ux/ten-items"), 1)

    def test_a_number_that_is_a_little_off(self):
        scenario = next(s for s in analyses.scenarios() if s.method == "groups" and s.expect == "result")
        table = program.made(scenario)
        found, data = program.run(scenario, table), {row["scenario"]: row for row in laboratory._rows(laboratory.DATA)}
        values: dict = {}
        for row in laboratory._rows(laboratory.VALUES):
            values.setdefault(row["scenario"], {})[row["quantity"]] = row
        seen = laboratory.judge(scenario, found, program.fingerprint(table), values, data)
        self.assertEqual(seen["classification"], laboratory.AGREES)
        name = next(iter(found["numbers"]))
        found["numbers"][name] *= 1 + 1e-5
        self.assertEqual(laboratory.judge(scenario, found, program.fingerprint(table), values, data)["classification"], "differs from the reference")

    def test_a_refusal_never_counts_as_a_result(self):
        scenario = next(s for s in analyses.scenarios() if s.expect == "result")
        refused = {"numbers": {}, "warnings": [], "notes": [], "refused": "Something", "broken": "", "seconds": 0}
        self.assertEqual(laboratory.judge(scenario, refused, "", {}, {})["classification"], "a refusal where a result was expected")


class GeneratorTests(unittest.TestCase):
    def test_the_same_seed_gives_the_same_data(self):
        self.assertEqual(designs.groups(7, [5, 5]), designs.groups(7, [5, 5]))
        self.assertNotEqual(designs.groups(7, [5, 5]), designs.groups(8, [5, 5]))

    def test_the_oracle_does_not_ask_the_program(self):
        text = (ROOT / "tools" / "validation_lab" / "forms.py").read_text(encoding="utf-8")
        for module in ("survey_rules", "survey_storage", "response_sets", "questionnaire_logic", "data_preparation", "scale_register"):
            self.assertNotIn(f"import {module}", text)
            self.assertNotIn(f"from {module}", text)


if __name__ == "__main__":
    unittest.main()
