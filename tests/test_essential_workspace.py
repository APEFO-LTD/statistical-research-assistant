"""The essential methods of docs D55 on the pages: the guided question, the
form of each method, what is typed, what is refused before a run, and what a
result keeps. Synthetic data only."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]

import flet as ft  # noqa: E402

from test_number_style import prepare  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
import workspace_methods as wm  # noqa: E402
from workspace_text import t  # noqa: E402

FACULTIES = ["Business", "Engineering", "Social sciences"]


class PageCase(unittest.TestCase):
    language = "en"

    def setUp(self):
        warnings.simplefilter("ignore")
        self.ws = Workspace(language=self.language)
        self.addCleanup(self.ws.close)
        self.session = prepare(self.ws.app.session)
        self.ws.app.navigate("analyze")
        self.page = self.ws.app.pages["analyze"]

    def guided(self, goal, **selection):
        if self.page.goal != goal:
            self.page._change_goal()
            self.ws.click(f"goal-{goal}")
        for role, value in selection.items():
            if isinstance(value, str):
                self.ws.choose(f"role-{role}", value)
            else:
                self.page._select(role, value)

    def form(self, key, **roles):
        self.page.mode = "all"
        self.page._open_method(key)
        for role, value in roles.items():
            if isinstance(value, str):
                self.ws.choose(f"form-{role}", value)
            else:
                self.page._form_set(role, value)

    def confirm(self, prefix="design"):
        for control in self.ws.find_all(f"{prefix}-confirm-"):
            if isinstance(control, ft.Checkbox) and not control.value:
                self.ws.check(control.data)

    def disabled(self, data) -> bool:
        return bool(self.ws.find(data).disabled)

    @property
    def last(self):
        return self.session.results[-1]


class GuidedTests(PageCase):
    def test_a_mean_against_a_known_value(self):
        self.guided("known", variable="exam_1")
        self.confirm()
        self.assertTrue(self.disabled("guided-run"), "no value is guessed")
        self.assertTrue(self.ws.has_text(t("en", "block.option_type",
                                           option=t("en", "option.reference"))))
        self.ws.type("guided-option-reference", "57,5")
        self.confirm()                      # the reference is confirmed as it stands
        self.assertFalse(self.disabled("guided-run"))
        self.ws.click("guided-run")
        self.assertEqual((self.last.method, self.last.options["reference"]), ("one_sample", "57.5"))
        self.assertEqual(self.last.run.result.inputs["reference"], 57.5)

    def test_another_value_is_confirmed_again(self):
        self.guided("known", variable="exam_1")
        self.ws.type("guided-option-reference", "50")
        self.confirm()
        self.assertFalse(self.disabled("guided-run"))
        self.ws.type("guided-option-reference", "60")
        self.ws.app.render()
        self.assertTrue(self.disabled("guided-run"))
        self.assertTrue(self.ws.has_text(t("en", "design.reconfirm")))

    def test_what_is_typed_and_is_no_number(self):
        self.guided("known", variable="exam_1")
        self.ws.type("guided-option-reference", "5")
        self.ws.type("guided-option-reference", "5x")
        self.assertTrue(self.ws.has_text("“5x” is not a number"))
        self.assertTrue(self.ws.find("guided-option-reference", ft.TextField).error)

    def test_another_variable_forgets_the_value(self):
        self.guided("known", variable="exam_1")
        self.ws.type("guided-option-reference", "50")
        self.ws.choose("role-variable", "exam_2")
        self.assertEqual(self.page.typed, {})
        self.assertEqual(self.ws.find("guided-option-reference", ft.TextField).value, "")

    def test_each_level_leads_to_its_question(self):
        for name, method in (("exam_1", "one_sample"), ("stress_1", "one_sample"),
                             ("works", "one_proportion"), ("faculty", "goodness_of_fit")):
            with self.subTest(name):
                self.guided("known", variable=name)
                self.assertEqual(self.page._guided_now()[0], method)
        self.guided("known", variable="stress_1")
        self.assertEqual(self.page._guided_now()[2]["method"], "sign")

    def test_the_alternative_says_what_it_asks_and_keeps_the_value(self):
        self.guided("known", variable="exam_1")
        self.ws.type("guided-option-reference", "55")
        self.ws.click("alt-one_sample-wilcoxon")
        self.assertEqual(self.ws.find("guided-option-reference", ft.TextField).value, "55")
        self.confirm()
        self.ws.click("guided-run")
        self.assertEqual(self.last.options["method"], "wilcoxon")

    def test_a_distribution_is_never_assumed(self):
        self.guided("known", variable="faculty")
        self.confirm()
        self.assertTrue(self.disabled("guided-run"))
        self.assertTrue(self.ws.has_text(t("en", "block.expected.kind")))
        self.ws.choose("guided-option-expected", "equal")
        self.confirm()
        self.ws.click("guided-run")
        self.assertEqual(json.loads(self.last.options["expected"]),
                         {"kind": "equal", "codes": FACULTIES})

    def test_own_shares_have_to_add_up(self):
        self.guided("known", variable="faculty")
        self.ws.choose("guided-option-expected", "share")
        for place, share in enumerate(("40", "35,5", "20")):
            self.ws.type(f"guided-option-expected-{place}", share)
        field = self.ws.find("guided-option-expected-2", ft.TextField)
        self.ws.dispatch(field.on_blur, None)
        self.assertTrue(self.ws.has_text("add up to 95.5"))
        self.assertTrue(self.ws.has_text("Sum: 95.5"))
        self.ws.type("guided-option-expected-2", "24.5")
        self.confirm()
        self.ws.click("guided-run")
        self.assertEqual(json.loads(self.last.options["expected"])["values"],
                         dict(zip(FACULTIES, (40.0, 35.5, 24.5))))

    def test_the_same_two_answers_twice(self):
        self.guided("change", measures=["works", "passed_first_try"])
        self.assertTrue(self.disabled("guided-run"))
        self.assertTrue(self.ws.has_text("higher percentage in passed_first_try than in works"))
        self.ws.choose("guided-option-category", "1")
        self.confirm()
        self.ws.click("guided-run")
        self.assertEqual((self.last.method, self.last.roles),
                         ("mcnemar", {"before": "works", "after": "passed_first_try"}))

    def test_more_than_two_repeated_categories_are_refused_with_the_reason(self):
        for names in (["works", "faculty"], ["works", "passed_first_try", "course_format"]):
            self.guided("change", measures=names)
            self.assertTrue(self.ws.has_text(t("en", "block.nominal_repeated")))

    def test_two_shares_are_offered_beside_the_chi_square(self):
        self.guided("compare", outcome=["passed_first_try"], group="course_format")
        self.assertEqual(self.page._guided_now()[0], "chi", "the recommendation stays")
        self.ws.click("alt-two_proportions-")
        self.assertTrue(self.ws.has_text("in “on site” than in “online”"))
        self.ws.choose("guided-option-category", "1")
        self.confirm()
        self.ws.click("guided-run")
        self.assertEqual(self.last.roles, {"outcome": "passed_first_try", "group": "course_format"})
        self.assertNotIn("method", self.last.options)

    def test_control_variables_make_the_correlation_partial(self):
        self.guided("relate", x="exam_1", y=["exam_2", "stress"], controls=["age", "works"])
        self.confirm()
        self.ws.click("guided-run")
        self.assertEqual(self.last.method, "partial_correlation")
        self.assertEqual(self.last.roles["controls"], ["age", "works"])
        self.assertEqual(self.last.run.result.inputs["method"], "pearson")

    def test_the_control_variables_are_folded_until_they_are_wanted(self):
        self.guided("relate", x="exam_1", y=["exam_2"])
        self.assertEqual(self.page._guided_now()[0], "correlation")
        self.assertEqual(self.ws.find_all("role-controls-age"), [])
        self.ws.expand("role-controls-fold")
        self.page._toggle("controls", "age", True)
        self.assertEqual(self.page._guided_now()[0], "partial_correlation")
        self.assertTrue(self.ws.has_text("age"))
        self.page._toggle("controls", "age", False)
        self.assertEqual(self.page._guided_now()[0], "correlation")

    def test_a_control_variable_with_three_categories_is_refused(self):
        self.guided("relate", x="exam_1", y=["exam_2"], controls=["faculty"])
        self.assertTrue(self.ws.has_text("faculty is nominal with more than two categories"))

    def test_an_analysis_opened_or_repeated_keeps_what_was_typed(self):
        self.guided("known", variable="works")
        self.ws.choose("guided-option-category", "1")
        self.ws.type("guided-option-reference", "40")
        self.confirm()
        self.ws.click("guided-run")
        entry = self.last
        self.ws.app.navigate("analyze")
        self.page._new_task()
        self.page._open_task(entry.task_id)
        self.assertEqual(self.page.typed, {"category": "1", "reference": "40",
                                           "alternative": "two-sided"})
        self.assertFalse(self.disabled("guided-run"), "confirmed for exactly this")
        self.page.repeat_result(entry)
        self.assertEqual(self.page.typed["reference"], "40")
        self.assertEqual(self.page.selection, {"variable": "works"})
        self.assertTrue(self.disabled("guided-run"), "a copy is confirmed again")

    def test_the_steps_wait_for_the_value(self):
        self.guided("known", variable="exam_1")
        self.ws.type("guided-option-reference", "50")
        self.confirm()
        step = {s.key: s.state for s in self.page.current_steps()}
        self.assertEqual(step["design"], "done")
        self.ws.type("guided-option-reference", "")
        step = {s.key: s.state for s in self.page.current_steps()}
        self.assertNotEqual(step["design"], "done")


class FormTests(PageCase):
    def test_every_new_method_runs_from_its_form(self):
        jobs = {
            "one_sample": ({"variable": "exam_1"}, {"reference": "50"}, {"method": "t"}),
            "one_proportion": ({"variable": "works"}, {}, {"category": "1"}),
            "goodness_of_fit": ({"variable": "faculty"}, {}, {"expected": "equal"}),
            "two_proportions": ({"outcome": "works", "group": "course_format"}, {},
                                {"category": "1", "test": "z"}),
            "mcnemar": ({"before": "works", "after": "passed_first_try"}, {},
                        {"category": "1", "test": "midp"}),
            "partial_correlation": ({"x": "exam_1", "ys": ["exam_2"], "controls": ["age"]}, {},
                                    {"method": "spearman"}),
        }
        for key, (roles, typed, chosen) in jobs.items():
            with self.subTest(key):
                self.form(key, **roles)
                self.assertTrue(self.disabled("form-run"))
                for name, value in chosen.items():
                    self.ws.choose(f"form-option-{name}", value)
                for name, value in typed.items():
                    self.ws.type(f"form-option-{name}", value)
                self.confirm("form")
                self.ws.click("form-run")
                self.assertEqual(self.last.method, key)
                self.assertTrue(self.last.run.png)
                self.ws.app.navigate("analyze")

    def test_the_question_stands_before_the_options(self):
        self.form("one_sample", variable="exam_1")
        asked = self.ws.find("form-asked")
        inside = [c.data for c in self.ws.controls(asked) if getattr(c, "data", None)]
        for name in ("method", "reference", "alternative"):
            self.assertIn(f"form-option-{name}", inside)

    def test_no_side_without_a_percentage_and_no_adjustment_of_one_test(self):
        self.form("one_proportion", variable="works")
        self.assertEqual(self.ws.find_all("form-option-alternative"), [])
        self.ws.type("form-option-reference", "50")
        self.ws.app.render()
        self.assertTrue(self.ws.find_all("form-option-alternative"))
        self.form("partial_correlation", x="exam_1", ys=["exam_2"], controls=["age"])
        self.assertEqual(self.ws.find_all("form-option-adjust"), [])
        self.page._form_set("ys", ["exam_2", "stress"])
        self.assertTrue(self.ws.find_all("form-option-adjust"))

    def test_a_percentage_outside_its_limits(self):
        self.form("one_proportion", variable="works")
        self.ws.choose("form-option-category", "1")
        self.ws.type("form-option-reference", "100")
        self.assertTrue(self.ws.has_text("above 0 and below 100"))
        self.assertTrue(self.disabled("form-run"))

    def test_a_category_that_has_a_label_and_nobody_has_is_offered(self):
        from dataclasses import replace

        info = self.session.variables["works"]
        self.session.variables["works"] = replace(
            info, value_labels=(("0", "No"), ("1", "Yes"), ("8", "Does not say"), ("9", "Missing")),
            missing_codes=("9",))
        option = wm.METHODS["one_proportion"].options[0]
        self.assertEqual(wm.option_categories(option, {"variable": "works"}, self.session),
                         {"0": "No", "1": "Yes", "8": "Does not say"})
        self.form("goodness_of_fit", variable="works")
        self.ws.choose("form-option-expected", "equal")
        self.assertTrue(self.ws.find("form-option-expected-0", ft.Checkbox).disabled,
                        "a category in the data cannot be expected never to occur")
        self.ws.check("form-option-expected-2", False)
        self.assertEqual(json.loads(self.page.form_options["expected"])["codes"], ["0", "1"])

    def test_the_groups_of_a_question_with_several_answers_can_be_compared(self):
        from test_number_style import JOBS

        roles, options = next((r, o) for k, r, o in JOBS
                              if k == "multiple_response" and "compare" in o)
        self.page.mode = "all"
        self.page._open_method("multiple_response")
        self.page.form_roles = {**roles, "asked": None}
        self.page.form_options = {**wm.default_options(wm.METHODS["multiple_response"]),
                                  "set": options["set"]}
        self.ws.app.render()
        self.assertEqual(self.ws.find_all("form-option-adjust"), [], "nothing is tested yet")
        self.ws.choose("form-option-compare", "permutation")
        self.assertTrue(self.ws.find_all("form-option-adjust"))
        self.confirm("form")
        self.ws.click("form-run")
        self.assertEqual(self.last.run.result.inputs["compare"], "permutation")

    def test_a_correlation_table_can_use_the_same_people_for_every_pair(self):
        self.form("correlation_table", items=["exam_1", "exam_2", "sleep_hours"])
        self.ws.choose("form-option-missing", "listwise")
        self.confirm("form")
        self.ws.click("form-run")
        self.assertEqual(self.last.run.result.inputs["missing"], "listwise")


class LanguageTests(unittest.TestCase):
    def test_no_page_of_a_new_method_is_left_in_english(self):
        from test_result_language import english_in

        for language in ("lv", "ru"):
            case = PageCase()
            case.language = language
            case.setUp()
            try:
                for key in ("one_sample", "one_proportion", "goodness_of_fit", "two_proportions",
                            "mcnemar", "partial_correlation"):
                    case.page.mode = "all"
                    case.page._open_method(key)
                    left = list(filter(None, map(english_in, case.ws.texts())))
                    labels = [getattr(c, "label", None) for c in case.ws.controls()]
                    left += list(filter(None, map(english_in, (
                        x for x in labels if isinstance(x, str)))))
                    self.assertEqual(left, [], (language, key))
            finally:
                case.doCleanups()


class RegistryTests(unittest.TestCase):
    def test_typed_numbers_are_kept_in_one_notation(self):
        spec = wm.METHODS["one_sample"]
        self.assertEqual(wm.settled_options(spec, {"reference": " 3,50 "})["reference"], "3.5")
        self.assertEqual(wm.settled_options(spec, {"reference": "x"})["reference"], "x")
        self.assertEqual(wm.settled_options(wm.METHODS["groups"], {"method": "welch"}),
                         {"method": "welch"})

    def test_every_kind_of_option_says_what_to_give(self):
        for spec in wm.METHODS.values():
            keys = {o.key for o in spec.options} | {r.key for r in spec.roles}
            for option in spec.options:
                with self.subTest(spec.key, option=option.key):
                    self.assertIn(option.kind, ("choice", "number", "category", "expected",
                                                "references", "variable"))
                    self.assertLessEqual({need.partition("=")[0] for need in wm.needs_of(option)},
                                         keys | {"averaged", "measured"})
                    self.assertTrue(set(option.of) <= {r.key for r in spec.roles})
                    if option.kind == "choice":
                        self.assertTrue(option.choices)
                        self.assertTrue(option.required
                                        or option.default in dict(option.choices))
                    elif option.required:
                        self.assertTrue(option.prompt)


if __name__ == "__main__":
    unittest.main()
