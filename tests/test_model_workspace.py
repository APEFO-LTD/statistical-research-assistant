"""The models with categories (docs D55C) on the pages: what the guided
question and the forms ask for, what is refused before a run, and what a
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

import research_report as rr  # noqa: E402
import research_workflow as rw  # noqa: E402
from test_essential_workspace import PageCase  # noqa: E402
import workspace_components as wc  # noqa: E402
import workspace_methods as wm  # noqa: E402
from workspace_text import t  # noqa: E402

OUTCOME = "passed_first_try"


class GuidedTests(PageCase):
    def answers(self, prefix="guided", **chosen):
        for key, value in chosen.items():
            self.ws.choose(f"{prefix}-option-{key.replace('__', '-')}", value)

    def test_an_outcome_with_two_categories_and_a_category_among_the_predictors(self):
        self.guided("predict", outcome=OUTCOME, predictors=["study_hours", "faculty"])
        self.assertEqual(self.page._guided_now()[0], "logistic_model")
        self.confirm()
        self.assertTrue(self.disabled("guided-run"))
        self.assertTrue(self.ws.has_text(t("en", "block.reference", name="faculty")),
                        "no reference category is chosen for the researcher")
        self.answers(event="1", references__0="Business")
        self.confirm()                      # they are confirmed as they stand
        self.assertFalse(self.disabled("guided-run"))
        self.ws.click("guided-run")
        self.assertEqual((self.last.method, self.last.roles), (
            "logistic_model", {"outcome": OUTCOME, "predictors": ["study_hours"],
                               "factors": ["faculty"]}))
        self.assertEqual(json.loads(self.last.options["references"]), {"faculty": "Business"})
        self.assertEqual(self.last.run.result.inputs["event"], "1")

    def test_one_more_predictor_keeps_what_was_chosen_for_the_others(self):
        self.guided("predict", outcome=OUTCOME, predictors=["faculty"])
        self.answers(event="1", references__0="Business")
        self.page._toggle("predictors", "course_format", True)
        self.assertEqual(self.page.typed["event"], "1")
        self.assertEqual(wm.read_references(self.page.typed["references"]), {"faculty": "Business"})
        self.assertTrue(self.ws.has_text(t("en", "block.reference", name="course_format")))
        self.assertFalse(self.ws.has_text(t("en", "block.reference", name="faculty")))

    def test_the_event_of_another_outcome_is_asked_again(self):
        self.guided("predict", outcome=OUTCOME, predictors=["faculty"])
        self.answers(event="1", references__0="Business")
        self.ws.choose("role-outcome", "works")
        self.assertNotIn("event", self.page.typed, "the 1 of one variable is not the 1 of another")
        self.assertIn("references", self.page.typed)
        self.assertIsNone(self.ws.find("guided-option-event", ft.Dropdown).value)

    def test_how_to_average_is_asked_only_where_there_is_something_to_average(self):
        self.guided("predict", outcome=OUTCOME, predictors=["faculty", "course_format"])
        self.answers(event="1", references__0="Business", references__1="on site")
        self.assertEqual(self.ws.find_all("guided-option-weights"), [])
        self.answers(compare="faculty")
        self.confirm()
        self.assertTrue(self.disabled("guided-run"))
        self.assertTrue(self.ws.has_text(t("en", "option.weights")))
        self.answers(weights="equal")
        self.confirm()
        self.assertFalse(self.disabled("guided-run"))
        self.ws.click("guided-run")
        self.assertEqual(self.last.run.result.inputs["weights"], "equal")
        self.assertTrue(any(table.title.startswith("Adjusted percentages") for table in self.last.run.tables))

    def test_numbers_alone_keep_the_method_they_had(self):
        self.guided("predict", outcome=OUTCOME, predictors=["study_hours", "sleep_hours"])
        self.assertEqual(self.page._guided_now()[0], "logistic")
        self.ws.click("alt-logistic_model-")
        self.assertEqual(self.page._guided_now()[0], "logistic_model")

    def test_two_grouping_variables_make_a_two_way_anova(self):
        self.guided("compare", outcome=["exam_2"], group="faculty")
        self.assertEqual(self.page._guided_now()[0], "omnibus")
        self.ws.choose("role-second", "course_format")
        self.assertEqual(self.page._guided_now()[0], "factorial")
        self.confirm()
        self.assertTrue(self.disabled("guided-run"))
        self.assertTrue(self.ws.has_text(t("en", "block.choose_option", option=t("en", "option.squares"))),
                        "the kind of the sums of squares is the researcher's")
        self.answers(squares="II")
        self.confirm()
        self.ws.click("guided-run")
        self.assertEqual((self.last.method, self.last.roles), (
            "factorial", {"outcome": "exam_2", "a": "faculty", "b": "course_format"}))
        self.assertIn("Type II sums of squares", self.last.run.tables[0].title)
        self.assertTrue(self.last.run.png)

    def test_what_two_grouping_variables_cannot_do_is_said(self):
        for key, selection in (
                ("block.factorial_one_outcome", {"outcome": ["exam_1", "exam_2"]}),
                ("block.factorial_covariates", {"outcome": ["exam_2"], "covariates": ["exam_1"]}),
                ("block.factorial_outcome", {"outcome": ["stress_1"]})):
            with self.subTest(key):
                advice = wm.advise("compare", {"group": "faculty", "second": "course_format", **selection},
                                   self.session)
                self.assertIn(key, [name for name, _ in advice.blockers])

    def test_two_categorical_predictors_of_a_number_offer_the_two_way_anova(self):
        self.guided("predict", outcome="exam_2", predictors=["faculty", "course_format"])
        self.assertEqual(self.page._guided_now()[0], "linear_model", "the recommendation stays")
        self.ws.click("alt-factorial-")
        self.answers(squares="III", compare="simple", focus="course_format")
        self.assertEqual(self.ws.find_all("guided-option-weights"), [], "nothing is averaged")
        self.confirm()
        self.ws.click("guided-run")
        self.assertEqual(self.last.run.result.inputs["focus"], "course_format")

    def test_a_repeated_analysis_brings_everything_back(self):
        self.guided("compare", outcome=["exam_2"], group="faculty", second="course_format")
        self.answers(squares="III", compare="marginal", focus="faculty", weights="proportional")
        self.confirm()
        self.ws.click("guided-run")
        entry = self.last
        self.ws.app.navigate("analyze")
        self.page.repeat_result(entry)
        self.assertEqual(self.page.selection, {"outcome": ["exam_2"], "group": "faculty",
                                               "second": "course_format"})
        self.assertEqual({k: self.page.typed[k] for k in ("squares", "compare", "focus", "weights")},
                         {"squares": "III", "compare": "marginal", "focus": "faculty",
                          "weights": "proportional"})
        self.assertTrue(self.disabled("guided-run"), "a copy is confirmed again")


class FormTests(PageCase):
    def test_a_logistic_model_with_a_product(self):
        self.form("logistic_model", outcome=OUTCOME, predictors=["study_hours"], factors=["faculty"],
                  product_a="faculty", product_b="study_hours")
        self.ws.choose("form-option-event", "1")
        self.ws.choose("form-option-references-0", "Engineering")
        self.ws.choose("form-option-compare", "faculty")
        self.assertEqual(self.ws.find_all("form-option-weights"), [], "one category variable only")
        self.confirm("form")
        self.ws.click("form-run")
        result = self.last.run.result
        self.assertEqual(result.inputs["product"], ["faculty", "study_hours"])
        self.assertEqual(result.inputs["references"], {"faculty": "Engineering"})
        where = {row[0] for table in self.last.run.tables if table.columns[0] == "Where" for row in table.rows}
        self.assertEqual(where, {"study_hours = mean − 1 SD", "study_hours = mean",
                                 "study_hours = mean + 1 SD"})
        self.ws.app.navigate("results")
        shown = "\n".join(c.value for c in self.ws.controls(self.ws.find("result-estimates"))
                          if isinstance(c, ft.Text) and c.value)
        self.assertIn("faculty × study_hours: χ²", shown)
        self.assertNotIn("Odds ratio", shown, "each of them holds at one value of the other predictor only")

    def test_centring_is_offered_where_a_product_has_a_number(self):
        self.form("logistic_model", outcome=OUTCOME, predictors=["study_hours"],
                  factors=["faculty", "course_format"])
        offered = lambda: bool(self.ws.find_all("form-option-center"))  # noqa: E731
        self.assertFalse(offered(), "no product")
        self.ws.choose("form-product_a", "faculty")
        self.ws.choose("form-product_b", "course_format")
        self.assertFalse(offered(), "two category variables")
        self.ws.choose("form-product_b", "study_hours")
        self.assertTrue(offered())
        for name, value in (("event", "1"), ("references-0", "Business"), ("references-1", "on site"),
                            ("center", "yes")):
            self.ws.choose(f"form-option-{name}", value)
        self.confirm("form")
        self.ws.click("form-run")
        self.assertEqual(list(self.last.run.result.inputs["centred"]), ["study_hours"])
        self.assertIn("Mean-centre the quantitative predictors of the product term = Yes",
                      rr.calculation("en", "logistic_model", self.last.options))

    def test_an_outcome_with_three_categories_is_refused_before_the_run(self):
        self.form("logistic_model", outcome="faculty", predictors=["study_hours"])
        self.assertTrue(self.ws.has_text(t("en", "block.two_categories", name="faculty", count=3)))
        self.assertTrue(self.disabled("form-run"))

    def test_a_product_of_what_is_not_in_the_model(self):
        self.form("logistic_model", outcome=OUTCOME, predictors=["study_hours"], product_a="study_hours",
                  product_b="faculty")
        self.assertTrue(self.ws.has_text(t("en", "block.product_not_in_model", name="faculty")))

    def test_a_predictor_that_the_product_names_stays_in_its_list(self):
        """It was listed as not offered, and once unticked it could not be ticked again."""
        for key in ("logistic_model", "linear_model"):
            with self.subTest(key):
                self.form(key, predictors=["study_hours", "age"], factors=["faculty"],
                          product_a="study_hours", product_b="faculty")
                for part in ("product_a", "product_b"):
                    self.assertFalse(self.ws.has_text(t("en", f"vars.role.{part}")), part)
                self.ws.check("form-predictors-study_hours", False)
                self.assertEqual(self.page.form_roles["predictors"], ["age"])
                self.ws.check("form-predictors-study_hours")
                self.assertEqual(sorted(self.page.form_roles["predictors"]), ["age", "study_hours"])
                called = "a categorical predictor" if key == "logistic_model" else "a categorical covariate"
                self.assertTrue(self.ws.has_text(f"faculty — already {called}"))

    def test_no_label_of_the_form_breaks_in_two(self):
        """The column that holds a field and its hint had a width of its own."""
        for language in ("en", "lv", "ru"):
            self.ws.app.set_language(language)
            self.form("logistic_model", outcome=OUTCOME, predictors=["study_hours"], factors=["faculty"],
                      product_a="faculty", product_b="study_hours")
            held = {id(field): column for column in self.ws.controls()
                    if isinstance(column, ft.Column) and column.width for field in column.controls}
            for field in self.ws.controls():
                if isinstance(field, (ft.Dropdown, ft.TextField)) and field.width:
                    with self.subTest(language, label=field.label):
                        needed = wc.fitting(self.ws.app.ui, field.label, 1)
                        self.assertGreaterEqual(field.width, needed)
                        if id(field) in held:
                            self.assertGreaterEqual(held[id(field)].width, needed)

    def test_the_event_goes_with_its_variable(self):
        self.form("logistic_model", outcome=OUTCOME, factors=["faculty"])
        self.ws.choose("form-option-event", "1")
        self.ws.choose("form-option-references-0", "Business")
        self.ws.choose("form-option-compare", "faculty")
        self.ws.choose("form-outcome", "works")
        self.assertFalse(self.page.form_options.get("event"))
        self.assertIn("Business", self.page.form_options["references"])
        self.page._form_set("factors", ["course_format"])
        self.assertFalse(self.page.form_options.get("compare"), "that variable has left the model")
        self.ws.choose("form-option-event", "1")
        self.ws.choose("form-option-references-0", "online")
        self.confirm("form")
        self.ws.click("form-run")
        self.assertEqual(json.loads(self.last.options["references"]), {"course_format": "online"},
                         "a reference category of a variable outside the model is not kept")

    def test_only_an_event_that_occurs_is_offered(self):
        from dataclasses import replace

        info = self.session.variables["works"]
        self.session.variables["works"] = replace(
            info, value_labels=(("0", "No"), ("1", "Yes"), ("8", "Does not say")))
        self.form("logistic_model", outcome="works", predictors=["age"])
        choices = {o.key: o.text for o in self.ws.find("form-option-event", ft.Dropdown).options}
        self.assertEqual(choices, {"0": "No", "1": "Yes"})
        self.ws.choose("form-option-event", "1")
        self.confirm("form")
        self.ws.click("form-run")
        self.assertIn("“Yes”", self.last.run.title)

    def test_a_grouping_variable_with_too_many_categories(self):
        problems = dict(wm.role_problems(wm.METHODS["factorial"], {
            "outcome": "exam_2", "a": "faculty", "b": "course_format"}, self.session))
        self.assertEqual(problems, {})
        self.session.df["many"] = [str(k % 7) for k in range(len(self.session.df))]
        self.session.set_dataset(self.session.df, "study.csv")
        for name, level in (("exam_2", "scale"), ("faculty", "nominal"), ("many", "nominal")):
            self.session.confirm_level(name, level)
        self.assertIn(("block.group_count_factorial", {"name": "many", "count": 7}),
                      wm.role_problems(wm.METHODS["factorial"], {"outcome": "exam_2", "a": "faculty",
                                                                 "b": "many"}, self.session))

    def test_a_split_that_no_model_can_estimate_says_why(self):
        df = self.session.df
        df["group"] = ["c" if (k % 5 == 0 and passed == 1) else "ab"[k % 2]
                       for k, passed in enumerate(df[OUTCOME])]
        self.session.set_dataset(df, "study.csv")
        for name in (OUTCOME, "group"):
            self.session.confirm_level(name, "nominal")
        self.form("logistic_model", outcome=OUTCOME, factors=["group"])
        self.ws.choose("form-option-event", "1")
        self.ws.choose("form-option-references-0", "a")
        self.confirm("form")
        before = len(self.session.results)
        self.ws.click("form-run")
        self.assertEqual(len(self.session.results), before, "no plausible number instead")
        self.assertTrue(self.ws.has_text("Quasi-complete separation"))
        self.assertTrue(self.ws.has_text("group = c (vs a)"))


class RecordTests(PageCase):
    """What a report and the checks of a hypothesis read from these runs."""

    def test_the_method_is_written_with_every_choice(self):
        options = {"event": "1", "references": '{"faculty": "Business"}', "compare": "faculty",
                   "weights": "equal", "adjust": "holm"}
        self.assertEqual(
            rr.calculation("en", "logistic_model", options),
            "Logistic regression with categorical predictors; Event: the category that is explained = 1; "
            "Reference categories: faculty = Business; Adjusted percentages of (optional) = faculty; How "
            "the other categories are averaged = Every combination counts the same; correction: Holm "
            "(familywise error)")
        plain = rr.calculation("en", "logistic_model", {"event": "1", "references": "", "compare": "",
                                                        "weights": "", "adjust": "holm"})
        self.assertEqual(plain, "Logistic regression with categorical predictors; Event: the category that "
                                "is explained = 1")
        self.assertEqual(
            rr.calculation("en", "factorial", {"squares": "III", "compare": "none", "adjust": "holm"}),
            "Two grouping variables (two-way ANOVA); Sums of squares = Type III: with the interaction, "
            "every combination alike")

    def test_one_comparison_is_no_family(self):
        self.form("factorial", outcome="exam_2", a="faculty", b="course_format")
        for name, value in (("squares", "III"), ("compare", "marginal"), ("focus", "course_format"),
                            ("weights", "equal")):
            self.ws.choose(f"form-option-{name}", value)
        self.confirm("form")
        self.ws.click("form-run")
        table = self.last.run.tables[-1]
        self.assertEqual(table.columns[-2:], ("95% CI", "p"))
        self.assertNotIn("(adjusted)", self.last.run.interpretation)
        self.assertNotIn("adjust", rr.result_info(self.last).options)
        self.ws.app.navigate("analyze")
        self.form("factorial", outcome="exam_2", a="faculty", b="course_format")
        for name, value in (("squares", "III"), ("compare", "marginal"), ("focus", "faculty"),
                            ("weights", "equal")):
            self.ws.choose(f"form-option-{name}", value)
        self.confirm("form")
        self.ws.click("form-run")
        self.assertEqual(self.last.run.tables[-1].columns[-2:], ("p (unadjusted)", "p (Holm)"))
        self.assertEqual(rr.result_info(self.last).options["adjust"], "holm")

    def test_a_direction_of_more_than_two_groups_has_no_test(self):
        facts = rw.AnalysisFacts("t", "", "compare", "factorial", {}, {}, 1, 3, ())
        self.assertTrue(rw._is_omnibus(facts))
        self.assertFalse(rw._is_omnibus(rw.AnalysisFacts("t", "", "compare", "factorial", {}, {}, 1, 2, ())))


class LanguageTests(unittest.TestCase):
    def test_no_page_of_a_model_is_left_in_english(self):
        from test_result_language import english_in

        forms = {"logistic_model": ({"outcome": OUTCOME, "predictors": ["study_hours"],
                                     "factors": ["faculty", "course_format"]}, {"compare": "faculty"}),
                 "factorial": ({"outcome": "exam_2", "a": "faculty", "b": "course_format"},
                               {"compare": "marginal"})}
        for language in ("lv", "ru"):
            case = PageCase()
            case.language = language
            case.setUp()
            try:
                for key, (roles, chosen) in forms.items():
                    case.form(key, **roles)
                    for name, value in chosen.items():
                        case.ws.choose(f"form-option-{name}", value)
                    left = list(filter(None, map(english_in, case.ws.texts())))
                    labels = [getattr(c, "label", None) for c in case.ws.controls()]
                    left += list(filter(None, map(english_in, (x for x in labels if isinstance(x, str)))))
                    self.assertEqual([x for x in left if "on site" not in x], [], (language, key))
            finally:
                case.doCleanups()


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    unittest.main()
