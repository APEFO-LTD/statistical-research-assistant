"""D38: the requirements of a programme, chosen by the researcher.

* The guides are data: every rule has its page, every value the program fills
  in is one the documents agree on, and only a guide that was read is offered.
* A choice fills in the settings of the report, and each stays changeable. It
  changes no result, option, confirmation or number, and blocks nothing.
* The list says what the report has beside what the guide asks for, and it
  never calls a thesis wrong or approved.
* The project keeps the values, so a report looks the same after a guide has
  been read again.

Synthetic data only.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
import datetime
from functools import lru_cache
from io import BytesIO
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
os.environ.setdefault("MPLBACKEND", "Agg")

from docx import Document  # noqa: E402
import flet as ft  # noqa: E402
import pandas as pd  # noqa: E402

import chart_studio as cs  # noqa: E402
import chart_views as cv  # noqa: E402
import project_store  # noqa: E402
from report_layout import ABOVE, APA7, BELOW, OWN, SIDES, THESIS, ReportLayout  # noqa: E402
import requirement_profiles as rp  # noqa: E402
import research_handbook as rh  # noqa: E402
from test_number_style import document_texts, prepare  # noqa: E402
from test_result_screen import add, jobs  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_state import ReportSettings  # noqa: E402
from workspace_text import t  # noqa: E402

BACHELOR, MASTER, DU = ("rsu-psychology-bachelor-2022", "rsu-psychology-master-2020",
                        "du-psychology-2023")
SETTINGS = {"page", "figure_title", "grey", "numbers", "decimals"}
OWN_NUMBERS = {"sample", "reliability", "distributions", "statistics", "ai", ""}
# What the page may never say of a thesis or of a university (design, principle 5).
CLAIMS = re.compile(r"\b(approved|compliant|accepted|official|not met|violat\w+|fail\w*|"
                    r"apstiprināt\w*|neatbilst\w*|oficiāl\w*|одобрен\w*|нарушен\w*|"
                    r"не соответству\w*|официальн\w*)\b", re.I)


@lru_cache(maxsize=1)
def every_job():
    return tuple(jobs())


def entry(method, n=1, **changes):
    key, roles, options, run = next(job for job in every_job() if job[0] == method)
    return SimpleNamespace(**{"id": n, "method": key, "roles": roles, "options": options,
                              "run": run, "charts": None, **changes})


def beside(programme_id, own, entries, ai=None):
    """What stands beside the rule about ``own``: {key: (values, look)}."""
    programme = rp.find(programme_id)
    rule = next(rule for rule in (*programme.rules(rp.CHECK), *programme.rules(rp.ALWAYS))
                if rule.own == own)
    return {o.key: (o.values, o.look) for o in rp.own_numbers(
        rule, programme, entries, title=lambda e: e.run.title, ai=ai)}


class DataTests(unittest.TestCase):
    def test_the_guides_of_psychology_are_offered(self):
        self.assertEqual([p.id for p in rp.offered()], [BACHELOR, MASTER, DU])
        for programme in rp.offered():
            guide = programme.documents[-1]
            self.assertEqual((guide["id"], guide["scope"]), (programme.id, "programme"))
            self.assertTrue(all(d["scope"] == "institution" and
                                d["university"] == guide["university"]
                                for d in programme.documents[:-1]))
            for language in rh.LANGS:
                self.assertRegex(programme.name(language), r"^(RSU|DU): \w")
        self.assertIsNone(rp.find("lu-psychology-2030"))
        self.assertIsNone(rp.find(None))

    def test_every_rule_has_a_page_and_one_thing_the_program_does_about_it(self):
        for programme in rp.offered():
            with self.subTest(programme=programme.id):
                guide = programme.documents[-1]
                self.assertTrue(all("program" in rule for rule in guide["rules"]))
                for program, known in ((rp.SETS, SETTINGS), (rp.CHECK, OWN_NUMBERS),
                                       (rp.ALWAYS, {"letters", ""})):
                    rules = programme.rules(program)
                    self.assertTrue(rules)
                    self.assertLessEqual({rule.own for rule in rules}, known)
                    for rule in rules:
                        self.assertRegex(rule.where["en"], r"^(PDF pp?\. \d|clause \d)")
                        for language in rh.LANGS:
                            self.assertTrue(rule.text[language].endswith("."))
                            self.assertEqual(re.findall(r"\d+", rule.where[language]),
                                             re.findall(r"\d+", rule.where["en"]))
                self.assertEqual({rule.own for rule in programme.rules(rp.SETS)}, SETTINGS)
                self.assertIn("letters", {rule.own for rule in programme.rules(rp.ALWAYS)})

    def test_the_documents_of_a_programme_agree_on_every_value(self):
        for programme in rp.offered():
            keys = {key for document in programme.documents for key in document["settings"]}
            for key in keys:
                self.assertIsNotNone(programme.value(key), (programme.id, key))

    def test_two_documents_that_differ_give_no_value(self):
        programme = rp.find(BACHELOR)
        university, guide = programme.documents
        other = {**university, "settings": {**university["settings"], "line_spacing": 2.0}}
        torn = rp.Programme(programme.id, programme.read_on, (other, guide))
        self.assertIsNone(torn.value("line_spacing"))
        self.assertEqual(torn.settings()["layout"].spacing, APA7.spacing, "the program's own")
        self.assertIsNone(torn.value("nothing said"))

    def test_what_is_filled_in_is_what_the_guides_say(self):
        """Read again from the sentences: 30 and 20 mm, 1.5, above or below."""
        expected = {BACHELOR: (30, 20, 20, 20, 1.5, ABOVE), MASTER: (30, 20, 20, 20, 1.5, ABOVE),
                    DU: (30, 15, 20, 20, 1.5, BELOW)}
        for programme in rp.offered():
            settings = programme.settings()
            self.assertEqual(settings["layout"], ReportLayout(*expected[programme.id]))
            self.assertEqual((settings["grey"], settings["numbers"]), (True, None))
            self.assertIsNone(settings["decimals"], "two, as every report has them (D40)")
            said = {rule.own: rule.text["en"] for rule in programme.rules(rp.SETS)}
            layout = settings["layout"]
            self.assertIn(f"line spacing {layout.spacing:g}; left margin {layout.left:g} mm",
                          said["page"])
            self.assertIn(f"{layout.right:g} mm", said["page"])
            self.assertIn({ABOVE: "above", BELOW: "below"}[layout.figure_title],
                          said["figure_title"])
            self.assertIn("black and white", said["grey"])
            self.assertIn("decimal comma", said["numbers"])
            self.assertTrue(said["decimals"].startswith("Two decimals"))

    def test_a_guide_that_wants_three_decimals_or_says_nothing(self):
        programme = rp.find(DU)
        for said, expected in (({"decimals": 3}, "calculated"), ({"decimals": 2}, None), ({}, None)):
            documents = [{**document, "settings": {
                **{key: value for key, value in document["settings"].items() if key != "decimals"},
                **said}} for document in programme.documents]
            guide = rp.Programme(programme.id, programme.read_on, tuple(documents))
            self.assertEqual(guide.settings()["decimals"], expected)

    def test_a_guide_grows_old(self):
        programme = rp.find(DU)
        read = datetime.date.fromisoformat(programme.read_on)
        self.assertFalse(programme.old(read + datetime.timedelta(days=365)))
        self.assertTrue(programme.old(read + datetime.timedelta(days=366)))


class FollowsTests(unittest.TestCase):
    def test_what_the_report_has_is_compared_setting_by_setting(self):
        programme = rp.find(DU)
        report = ReportSettings(**programme.settings())
        for setting in SETTINGS:
            self.assertTrue(programme.follows(setting, report, "lv"), setting)
        for setting, changed in (
                ("page", replace(report, layout=replace(report.layout, right=20))),
                ("page", replace(report, layout=replace(report.layout, spacing=2))),
                ("figure_title", replace(report, layout=replace(report.layout,
                                                                figure_title=ABOVE))),
                ("grey", replace(report, grey=False)), ("numbers", replace(report, numbers="point")),
                ("decimals", replace(report, decimals="calculated"))):
            self.assertEqual({s for s in SETTINGS if not programme.follows(s, changed, "lv")},
                             {setting})
        # The comma is asked for in Latvian; a report in English has a point.
        self.assertTrue(programme.follows("numbers", replace(report, numbers="point"), "en"))


class OwnNumbersTests(unittest.TestCase):
    """They come from what the engine has saved."""

    def test_the_sizes_of_the_groups(self):
        sizes = {"groups": [80, 76], "omnibus": [53, 51, 52], "posthoc": [53, 51, 52],
                 "ancova": [53, 51, 52], "batch_groups": [54, 52, 54, 53, 51, 52]}
        for method, expected in sizes.items():
            self.assertEqual(rp.group_sizes(entry(method)), expected, method)
        for method in ("correlation", "regression", "paired", "chi", "matrix", "one_sample",
                       "mcnemar", "goodness_of_fit"):
            self.assertEqual(rp.group_sizes(entry(method)), [], method)

    def test_two_shares_and_a_tested_question_have_groups_too(self):
        """docs D55: the groups of the new comparisons, and one question that is
        only described compares nobody."""
        shares = entry("two_proportions")
        self.assertEqual(rp.group_sizes(shares), [n for _, n in shares.run.result.inputs["counts"]])
        tested = next(job for job in every_job()
                      if job[0] == "multiple_response" and job[2].get("compare", "none") != "none")
        told = next(job for job in every_job()
                    if job[0] == "multiple_response" and job[2].get("compare", "none") == "none")
        made = [entry("multiple_response", roles=r, options=o, run=run) for _, r, o, run in (tested, told)]
        base = sum(rp.group_sizes(made[0]))
        self.assertEqual(base, next(q.value for q in made[0].run.result.diagnostics
                                    if q.key == "answered"))
        self.assertEqual(rp.group_sizes(made[1]), [])
        found = beside(BACHELOR, "sample", made)
        self.assertEqual(found["group"][0]["n"], min(rp.group_sizes(made[0])))

    def test_the_samples(self):
        for method, expected in (("correlation", [156]), ("regression", [156]), ("matrix", []),
                                 ("batch_correlation", [160, 156]),
                                 ("partial_correlation", [156]),
                                 ("correlation_table", [156, 160, 160, 156, 156, 160])):
            self.assertEqual(rp.sample_sizes(entry(method)), expected, method)

    def test_a_small_group_or_sample_is_worth_a_look(self):
        found = beside(BACHELOR, "sample", [entry("groups"), entry("omnibus"),
                                            entry("correlation"), entry("matrix")])
        self.assertEqual(found, {"group": ({"n": 51, "title": "ANOVA / Kruskal–Wallis"}, False),
                                 "pairs": ({"n": 156, "title": "Bivariate correlation"}, False)})
        small = entry("groups")
        small.run = SimpleNamespace(title="Small", report="a: n = 29, M = 1.0\nb: n = 30, M = 2.0",
                                    tables=(), result=None, evidence=lambda: None)
        self.assertEqual(beside(BACHELOR, "sample", [small]),
                         {"group": ({"n": 29, "title": "Small"}, True)})
        self.assertEqual(beside(BACHELOR, "sample", [entry("alpha")]), {"no_sample": ({}, False)})
        # The guide of DU speaks of a sample: at least 50.
        found = beside(DU, "sample", [entry("groups"), entry("alpha"), entry("descriptive")])
        self.assertEqual({key: (values["n"], look) for key, (values, look) in found.items()},
                         {"sample": (156, False), "group": (76, False)})

    def test_reliability_distributions_and_statistics(self):
        everything = [entry(m) for m in ("alpha", "item_diagnostics", "explore", "descriptive",
                                         "groups", "chi", "regression", "posthoc")]
        self.assertEqual(beside(BACHELOR, "reliability", everything),
                         {"reliability": ({"count": 2}, False)})
        self.assertEqual(beside(DU, "reliability", [entry("groups")]),
                         {"no_reliability": ({}, True)})
        self.assertEqual(beside(MASTER, "distributions", everything),
                         {"distributions": ({"count": 1}, False)})
        self.assertTrue(beside(MASTER, "distributions", [])["no_distributions"][1])
        self.assertEqual(beside(BACHELOR, "statistics", everything), {"statistics": (
            {"describe": 2, "differences": 2, "models": 2}, False)})

    def test_the_letters_of_the_programs_own_figures(self):
        """They were 5 to 7 points at the width of a page and the guides want
        10: the program draws them for the page now (D39)."""
        ten = {"letters": ({"size": "10"}, False)}
        self.assertEqual(beside(DU, "letters", [entry("groups")]), ten)
        self.assertEqual(beside(DU, "letters", [entry("correlation_table")]), {}, "no figure")

    def test_the_letters_of_a_figure_from_chart_studio(self):
        """One the researcher has given a size keeps it: its letters may be small."""
        def view(**size):
            source = cs.snapshot(pd.DataFrame({"a": [1.0, 2.0, 4.0], "b": [2.0, 3.0, 9.0]}),
                                 ("a", "b"), None)
            return cv.ChartState(source=source, report=0, views=[cs.ChartSpec(
                kind="scatter", variables=("a", "b"), **size)])

        for size, letters in (({}, None), ({"font_size": 12}, None), ({"font_size": 9}, "9"),
                              ({"width_in": 12.0}, "4.5"), ({"width_in": 6.0, "font_size": 11}, None),
                              ({"width_in": 5.0}, "9")):
            with self.subTest(**size):
                chosen = entry("groups", charts=view(**size))
                found = beside(DU, "letters", [chosen])
                if letters is None:
                    self.assertEqual(found, {"letters": ({"size": "10"}, False)})
                else:
                    self.assertEqual(found, {"small_letters": (
                        {"size": letters, "title": chosen.run.title}, True)})
        both = beside(DU, "letters", [entry("omega"), entry("groups", charts=view(font_size=8))])
        self.assertEqual({key: look for key, (_, look) in both.items()},
                         {"letters": False, "small_letters": True})

    def test_requests_to_an_ai_provider(self):
        self.assertEqual(beside(DU, "ai", [], ai=None), {}, "without a project nothing is known")
        self.assertEqual(beside(DU, "ai", [], ai=0), {"no_ai": ({}, False)})
        self.assertEqual(beside(BACHELOR, "ai", [], ai=3), {"ai": ({"count": 3}, True)})
        with TemporaryDirectory() as folder:
            store = project_store.ProjectStore(Path(folder))
            with store.open(store.create("AI").id) as project:
                self.assertEqual(project.ai_requests(), 0)
                project.log_ai_request("p", "m", ["result"], 10)
                project.log_ai_request("p", "m", ["result"], 10, outcome="timeout")
                self.assertEqual(project.ai_requests(), 1, "one was answered")


class Page(unittest.TestCase):
    """The Reports page with some results, and its list of requirements."""

    def workspace(self, language="lv", methods=("groups", "correlation_table"), root=None):
        ws = Workspace(1440, language=language, root=root)
        self.addCleanup(ws.close)
        if root is not None:
            ws.app.projects.create("Izdomāts darbs")
        session = prepare(ws.app.session)
        for method in methods:
            key, roles, options, run = next(job for job in every_job() if job[0] == method)
            session.toggle_report(add(session, key, roles, options, run).id)
        ws.app.navigate("reports")
        return ws

    def section(self, ws):
        return "\n".join(control.value for control in ws.controls(
            ws.find("reports-requirements", ft.ExpansionTile)) if isinstance(control, ft.Text))

    def looks(self, ws):
        return ws.find("reports-requirements", ft.ExpansionTile).subtitle.value


class PageTests(Page):
    def test_nothing_is_chosen_or_guessed(self):
        for language in rh.LANGS:
            ws = self.workspace(language)
            choice = ws.find("reports-programme", ft.Dropdown)
            self.assertEqual((choice.value, choice.options[0].text),
                             ("", t(language, "reports.programme.none")))
            self.assertEqual([o.text for o in choice.options[1:]],
                             [p.name(language) for p in rp.offered()])
            self.assertEqual(ws.app.session.report, ReportSettings())
            self.assertEqual(ws.find_all("reports-requirements"), [])

    def test_a_choice_fills_in_the_settings_and_opens_the_list(self):
        ws = self.workspace()
        ws.choose("reports-programme", DU)
        report = ws.app.session.report
        self.assertEqual(report.layout, ReportLayout(30, 15, 20, 20, 1.5, BELOW))
        self.assertEqual((report.grey, report.numbers, report.programme[0]), (True, None, DU))
        self.assertEqual(ws.find("reports-layout", ft.Dropdown).value, "guide")
        self.assertEqual(ws.find("reports-figures", ft.Dropdown).value, "grey")
        self.assertEqual(ws.find_all("reports-margin-left"), [], "no fields to fill in")
        text = self.section(ws)
        for rule in (*rp.find(DU).rules(rp.SETS), *rp.find(DU).rules(rp.CHECK),
                     *rp.find(DU).rules(rp.ALWAYS)):
            self.assertIn(rule.text["lv"], text)
            self.assertIn(rule.where["lv"], text)
        self.assertIn(t("lv", "reports.own.group", n=76, title="Divu neatkarīgu grupu salīdzinājums"),
                      text)
        for document in rp.find(DU).documents[1:]:
            self.assertIn(document["document"]["title"], text)
            self.assertEqual(ws.find(f"reports-req-source-{document['id']}").action.url,
                             document["document"]["url"])

    def test_every_setting_stays_the_researchers(self):
        ws = self.workspace()
        ws.choose("reports-programme", BACHELOR)
        self.assertNotIn(t("lv", "reports.req.differs"), self.section(ws))
        self.assertEqual(ws.find_all("reports-req-again"), [])
        ws.choose("reports-figures", "colour")
        ws.choose("reports-layout", "thesis")
        ws.choose("reports-decimals", "calculated")
        self.assertEqual((ws.app.session.report.grey, ws.app.session.report.layout),
                         (False, THESIS))
        self.assertEqual(self.section(ws).count(t("lv", "reports.req.differs")), 3,
                         "the title of a figure, the colours and the decimals; the margins are "
                         "the same")
        ws.click("reports-req-again")
        self.assertEqual(ws.app.session.report.layout, rp.find(BACHELOR).settings()["layout"])
        self.assertTrue(ws.app.session.report.grey)
        self.assertIsNone(ws.app.session.report.decimals)
        self.assertNotIn(t("lv", "reports.req.differs"), self.section(ws))
        # Without a programme the settings stay as they are.
        before = ws.app.session.report
        ws.choose("reports-programme", "")
        self.assertEqual((ws.app.session.report.layout, ws.app.session.report.grey,
                          ws.app.session.report.programme), (before.layout, before.grey, None))
        self.assertEqual(ws.find("reports-layout", ft.Dropdown).value, OWN)

    def test_ones_own_values_and_the_guides(self):
        ws = self.workspace()
        ws.choose("reports-layout", OWN)
        ws.type("reports-margin-left", "99")
        ws.choose("reports-programme", DU)
        page = ws.app.pages["reports"]
        self.assertEqual((page.own_layout, page._margins), (False, {}), "what was typed is over")
        ws.choose("reports-layout", OWN)
        self.assertEqual(ws.find("reports-margin-right", ft.TextField).value, "15")
        ws.choose("reports-layout", "guide")
        self.assertEqual(ws.find_all("reports-margin-right"), [])

    def test_the_word_says_how_many_things_are_worth_a_look(self):
        ws = self.workspace(methods=("correlation_table", "item_diagnostics"))
        for entry_ in ws.app.session.results:
            entry_.run = replace(entry_.run, png=None)
        ws.choose("reports-programme", BACHELOR)
        self.assertEqual(self.looks(ws), t("lv", "reports.req.fine"))
        ws.choose("reports-numbers", "point")
        self.assertEqual(self.looks(ws), t("lv", "reports.req.look", count=1))
        ws.choose("reports-language", "en")
        self.assertIn(t("lv", "reports.req.english"), self.section(ws))

    def test_the_page_never_judges(self):
        for language in rh.LANGS:
            ws = self.workspace(language, methods=("groups",))
            for programme in rp.offered():
                ws.choose("reports-programme", programme.id)
                self.assertIsNone(CLAIMS.search(self.section(ws)), (language, programme.id))
                hint = ws.find("reports-programme-hint", ft.Text).value
                self.assertIn(programme.read_on, hint)
                self.assertFalse(ws.find("reports-export-docx").disabled)

    def test_an_old_guide_and_one_that_was_read_again(self):
        ws = self.workspace()
        ws.choose("reports-programme", DU)
        with mock.patch.object(rp.Programme, "old", return_value=True):
            ws.app.render()
            self.assertIsNotNone(ws.find("reports-programme-old"))
        layout = ReportLayout(25, 15, 20, 20, 1.5, BELOW)       # what an earlier list had
        ws.app.session.update_report(programme=(DU, "2025-09-01"), layout=layout)
        ws.app.render()
        newer = t("lv", "reports.programme.newer", date=rp.find(DU).read_on, old="2025-09-01")
        self.assertTrue(ws.has_text(newer))
        self.assertEqual(ws.app.session.report.layout, layout, "the report stays as it was")
        self.assertIn(t("lv", "reports.req.differs"), self.section(ws))
        ws.click("reports-req-again")
        self.assertFalse(ws.has_text(newer))

    def test_the_page_lives_on_when_results_leave_the_report(self):
        """Issue #80 again: the preview is kept between renders. When a result
        was taken out, or one became outdated, it changed places in the page,
        was frozen with it, and the next letter of the title raised."""
        for change in ("remove", "outdated", "programme"):
            with self.subTest(change=change):
                ws = self.workspace(methods=("groups", "omnibus", "chi"))
                session, page = ws.app.session, ws.app.pages["reports"]
                if change == "remove":
                    page._remove(session.report_order[0])
                elif change == "outdated":
                    session.results[0].stale_reasons = ("the data changed",)
                    ws.app.render()
                else:
                    ws.choose("reports-programme", DU)
                ws.type("reports-study-title", "Izdomāts nosaukums")
                ws.choose("reports-numbers", "point")
                self.assertFalse(ws.has_text(t("lv", "page.failed")))
                self.assertIn("Izdomāts nosaukums", page._preview.value)
                self.assertFalse(getattr(page._preview, "_frozen", False))

    def test_the_handbook_is_one_click_away(self):
        ws = self.workspace()
        ws.click("reports-layout-requirements")
        handbook = ws.app.pages["handbook"]
        self.assertIn("university-requirements", (handbook.pane_article, handbook.article_id))


class AcceptanceTests(Page):
    """The conditions of the design (docs/ACADEMIC_REQUIREMENTS.md)."""

    @staticmethod
    def pages_of(ws):
        """The exported file itself: the next export may have the same name."""
        ws.click("reports-export-docx")
        return Path(ws.saved[-1]).read_bytes()

    def test_the_same_report_with_the_same_numbers(self):
        self.same_numbers(("alpha", "groups", "correlation_table", "regression", "ancova", "logistic"),
                          ("en", "lv"), rp.offered())

    def test_the_same_numbers_of_the_methods_of_d55(self):
        """A programme sets how a report looks, and never what was calculated."""
        self.same_numbers(("one_sample", "one_proportion", "goodness_of_fit", "two_proportions", "mcnemar",
                           "partial_correlation", "logistic_model", "factorial"), ("lv",), rp.offered()[:1])

    def same_numbers(self, methods, languages, programmes):
        for language in languages:
            ws = self.workspace(language, methods)
            plain = self.pages_of(ws)
            for programme in programmes:
                with self.subTest(language=language, programme=programme.id):
                    ws.choose("reports-programme", programme.id)
                    other = self.pages_of(ws)
                    self.assertNotEqual(plain, other)
                    words = [Counter(" ".join(document_texts(BytesIO(data)))
                                     .replace(".", " . ").split()) for data in (plain, other)]
                    # A title below its figure has a full stop after the number.
                    self.assertEqual({word for word in (words[0] - words[1]) + (words[1] - words[0])},
                                     {"."} if programme.id == DU else set())
                    cells = [[[c.text for r in table.rows for c in r.cells]
                              for table in Document(BytesIO(data)).tables]
                             for data in (plain, other)]
                    self.assertEqual(cells[0], cells[1])
                    self.assertEqual(round(Document(BytesIO(other)).sections[0].left_margin.mm), 30)

    def test_no_result_option_or_confirmation_changes(self):
        self.nothing_changes(("groups", "correlation_table"))

    def test_no_result_of_the_methods_of_d55_changes(self):
        self.nothing_changes(("one_sample", "goodness_of_fit", "mcnemar", "partial_correlation",
                              "logistic_model", "factorial"))

    def nothing_changes(self, methods):
        with TemporaryDirectory() as folder:
            ws = self.workspace(methods=methods, root=Path(folder))

            def kept():
                with sqlite3.connect(ws.app.projects.project.path / project_store.DB_NAME) as db:
                    return {table: db.execute(f"SELECT * FROM {table}").fetchall()
                            for table in ("runs", "datasets", "dataset_versions", "report_items",
                                          "research_tasks", "plan_versions")}

            before = kept()
            self.assertEqual(len(before["runs"]), len(methods))
            for programme in rp.offered():
                ws.choose("reports-programme", programme.id)
                self.assertEqual(kept(), before, programme.id)

    def test_the_project_keeps_the_choice_and_the_values(self):
        with TemporaryDirectory() as folder:
            ws = self.workspace(root=Path(folder))
            project = ws.app.projects.info().id
            self.assertNotIn("programme", ws.app.projects.project.report_settings())
            ws.choose("reports-programme", BACHELOR)
            saved = ws.app.projects.project.report_settings()
            self.assertEqual(saved["programme"], {"id": BACHELOR,
                                                  "read_on": rp.find(BACHELOR).read_on})
            self.assertEqual((saved["grey"], [saved["layout"][side] for side in SIDES]),
                             (True, [30, 20, 20, 20]))
            ws.close()
            again = Workspace(1440, language="lv", root=Path(folder))
            self.addCleanup(again.close)
            again.app.projects.open(project)
            again.app.navigate("reports")
            self.assertEqual(again.find("reports-programme", ft.Dropdown).value, BACHELOR)
            self.assertEqual(again.find_all("reports-req-own"), [], "folded until it is opened")
            self.assertEqual(again.find("reports-layout", ft.Dropdown).value, "guide")

    def test_what_a_project_of_another_version_says(self):
        for data in ({"programme": {"id": "tu-2031", "read_on": "2031-01-01"}},
                     {"programme": "x"}, {"programme": {}}, {"grey": "yes"}, {}):
            settings = ReportSettings.from_dict(json.loads(json.dumps(data)))
            self.assertFalse(settings.grey)
        kept = ReportSettings.from_dict({"programme": {"id": "tu-2031", "read_on": "2031-01-01"}})
        self.assertEqual(kept.to_dict()["programme"], {"id": "tu-2031", "read_on": "2031-01-01"})
        ws = self.workspace()
        ws.app.session.update_report(programme=("tu-2031", "2031-01-01"))
        ws.app.render()
        self.assertEqual(ws.find("reports-programme", ft.Dropdown).value, "")
        self.assertEqual(ws.find_all("reports-requirements"), [])


if __name__ == "__main__":
    unittest.main()
