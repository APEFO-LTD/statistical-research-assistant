"""The Research Handbook on screen (SAI, D29).

Beside the page itself (contents, search, articles, the way back) these
tests check two promises of the text: that the link beside a page's title
opens the article about what is on screen, and that each tutorial, done step
by step with the controls it names, shows the numbers it prints.
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
import re
import sys
from types import SimpleNamespace
import unittest
from unittest import mock
import warnings

import flet as ft

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT, ROOT / "tests"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import research_handbook as rh  # noqa: E402
import workspace_handbook  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_text import T, t  # noqa: E402

SAMPLE = "handbook_study.csv"
WIDE, NARROW = 1440, 1200          # with and without room beside the page (sidebar open)


class _Case(unittest.TestCase):
    def workspace(self, width: int = WIDE, language: str = "en") -> Workspace:
        ws = Workspace(width, language=language)
        self.addCleanup(ws.close)
        return ws

    @staticmethod
    def label(ws: Workspace, data: str) -> str:
        return ws.find(data).content

    @staticmethod
    def link_text(ws: Workspace, article: str) -> str:
        language = ws.app.session.language
        return t(language, "handbook.link", title=rh.article_title(article, language))

    def open_study(self, ws: Workspace) -> None:
        """Tutorial 1, parts 1 and 2: the sample and its confirmed levels."""
        ws.run(ws.app.load_sample(SAMPLE))
        ws.check("data-accept-confirm")
        ws.click("data-accept")


class ContentsTests(_Case):
    def test_help_leads_with_the_handbook(self):
        ws = self.workspace()
        ws.key("F1")
        self.assertEqual(ws.app.route, "help")
        cards = [c.data for c in ws.controls() if getattr(c, "data", None) in
                 ("help-handbook-card", "help-shortcuts")]
        self.assertEqual(cards, ["help-handbook-card", "help-shortcuts"], "the Handbook is first")
        ws.click("help-handbook")
        self.assertEqual(ws.app.route, "handbook")
        self.assertEqual(ws.app.area, "help", "part of Help, not a page of the sidebar")
        self.assertEqual(ws.app.focused, "handbook-search", "typing searches at once")

    def test_the_contents_list_every_article_under_its_part(self):
        for language in rh.LANGS:
            ws = self.workspace(language=language)
            ws.app.pages["handbook"].read()
            book = rh.load(language)
            shown = [c.data.removeprefix("handbook-open-") for c in ws.find_all("handbook-open-")]
            self.assertEqual(shown, book.order(), language)
            for article in book.articles.values():
                self.assertEqual(self.label(ws, f"handbook-open-{article.id}"), article.title)
            draft = [c for c in ws.find_all("handbook-draft")]
            self.assertEqual(bool(draft), language in rh.DRAFT_LANGUAGES,
                             "a translation nobody reviewed says so")

    def test_every_article_opens_in_every_language_and_width(self):
        for language, width in (("en", WIDE), ("lv", 1000), ("ru", 640)):
            ws = self.workspace(width, language)
            handbook = ws.app.pages["handbook"]
            for article in handbook.book().order():
                with self.subTest(language=language, article=article):
                    handbook.read(article)
                    self.assertEqual(ws.find("handbook-title").value,
                                     rh.article_title(article, language))
                    self.assertFalse(ws.has_text(t(language, "page.failed")))

    def test_the_search_answers_enter_and_the_button(self):
        ws = self.workspace()
        ws.app.pages["handbook"].read()
        ws.type("handbook-search", "  reverse   items ")
        field = ws.find("handbook-search")
        ws.dispatch(field.on_submit, SimpleNamespace(control=field, data=None))
        hits = rh.load("en").search("reverse items")
        self.assertIn("reverse items", ws.find("handbook-found").value)
        self.assertEqual(self.label(ws, "handbook-hit-1"), hits[0].article.title)
        self.assertEqual(ws.find("handbook-search").value, "reverse items", "the query stays")
        ws.type("handbook-search", "")
        ws.click("handbook-search-run")
        self.assertTrue(ws.find_all("handbook-part-"), "an empty search shows the contents")
        ws.type("handbook-search", "xylophone")
        ws.click("handbook-search-run")
        self.assertTrue(ws.find("handbook-none"))
        ws.click("handbook-search-clear")
        self.assertTrue(ws.find_all("handbook-part-"))

    def test_a_hit_opens_the_article_at_the_place_found(self):
        ws = self.workspace()
        handbook = ws.app.pages["handbook"]
        handbook.read(query="spss por")
        hits = rh.load("en").search("spss por")
        number = next(n for n, hit in enumerate(hits, start=1) if hit.heading is not None)
        hit = hits[number - 1]
        with mock.patch.object(ws.app, "scroll_to_key") as scrolled:
            ws.click(f"handbook-hit-{number}")
        self.assertEqual(handbook.article_id, hit.article.id)
        key = f"handbook-{hit.heading.anchor}"
        scrolled.assert_called_once_with(key)
        keys = [getattr(c.key, "value", None) for c in ws.controls()
                if isinstance(getattr(c, "key", None), ft.ScrollKey)]
        self.assertIn(key, keys, "the heading can be scrolled to")

    def test_typing_does_not_build_the_page_again(self):
        ws = self.workspace()
        ws.app.pages["handbook"].read()
        with mock.patch.object(ws.app, "render") as render:
            ws.type("handbook-search", "medi")
        render.assert_not_called()


class ArticleTests(_Case):
    def test_back_goes_the_way_the_reader_came(self):
        ws = self.workspace(NARROW)
        self.open_study(ws)
        ws.app.navigate("reports")
        ws.click("handbook-link")
        handbook = ws.app.pages["handbook"]
        self.assertEqual((ws.app.route, handbook.article_id), ("handbook", "report-structure"))
        self.assertEqual(self.label(ws, "handbook-back"), "Back: Reports")
        ws.click("handbook-next")
        ws.click("handbook-contents")
        self.assertEqual(self.label(ws, "handbook-back"),
                         f"Back: {rh.article_title('reporting-checklist', 'en')}")
        ws.click("handbook-back")
        ws.click("handbook-back")
        self.assertEqual(handbook.article_id, "report-structure")
        ws.click("handbook-back")
        self.assertEqual(ws.app.route, "reports")

    def test_every_link_in_the_text_is_also_a_button(self):
        """A link inside selectable text takes no keyboard focus in Flutter."""
        ws = self.workspace()
        handbook = ws.app.pages["handbook"]
        for article_id in ("two-groups", "about-handbook", "university-requirements"):
            handbook.read(article_id)
            article = rh.load("en").article(article_id)
            shown = {c.data.removeprefix("handbook-see-") for c in ws.find_all("handbook-see-")
                     if isinstance(c, ft.TextButton)}
            self.assertEqual(shown, set(article.links()))
            web = {c.action.url for c in ws.find_all("handbook-link-")}
            self.assertEqual(web, {u for _, u in workspace_handbook.outside_links(article)})
            sources = {c.action.url for c in ws.find_all("handbook-source-")}
            self.assertEqual(sources, {rh.load("en").sources[k].url for k in article.sources})

    def test_the_references_stand_as_apa_writes_them(self):
        """D41: the entry with its italics, and the address in full."""
        ws = self.workspace()
        ws.app.pages["handbook"].read("two-groups")
        book = rh.load("en")
        shown = {c.semantics_label: c for c in ws.controls() if isinstance(c, ft.Text) and c.spans}
        for number, key in enumerate(book.article("two-groups").sources, start=1):
            source = book.sources[key]
            with self.subTest(source=key):
                entry = shown[source.label]
                self.assertEqual([s.text for s in entry.spans if s.style and s.style.italic],
                                 [s.text for s in source.spans if s.italic])
                self.assertEqual(self.label(ws, f"handbook-source-{number}"), source.url)
        text = " ".join(shown)
        self.assertIn("(Delacre et al., 2017)", text)

    def test_the_contents_say_what_nobody_has_reviewed_yet(self):
        for language, native in (("en", False), ("lv", True), ("ru", True)):
            ws = self.workspace(language=language)
            ws.app.navigate("handbook")
            with self.subTest(language=language):
                self.assertEqual(ws.find("handbook-review").value,
                                 T["handbook.review"][rh.LANGS.index(language)])
                self.assertEqual(bool(ws.find_all("handbook-draft")), native)

    def test_a_worked_example_opens_its_data_and_stays_beside_them(self):
        ws = self.workspace()
        handbook = ws.app.pages["handbook"]
        handbook.read("two-groups")
        self.assertEqual(ws.find("handbook-sample-note").value, T["handbook.sample_note"][0])
        ws.click("handbook-sample")
        self.assertEqual((ws.app.route, ws.app.session.source_name), ("data", "handbook_study.csv"))
        self.assertEqual(handbook.pane_article, "two-groups")

    def test_a_link_in_the_text_opens_its_article(self):
        ws = self.workspace()
        handbook = ws.app.pages["handbook"]
        handbook.read("two-groups")
        span = next(s for c in ws.controls() if isinstance(c, ft.Text) for s in (c.spans or [])
                    if s.on_click is not None)
        ws.dispatch(span.on_click, SimpleNamespace(control=span, data=None))
        self.assertEqual(handbook.article_id, "normality")

    def test_the_text_is_announced_as_it_reads(self):
        """Flutter leaves selectable text out of the accessibility tree
        unless it has a label."""
        ws = self.workspace()
        ws.app.pages["handbook"].read("two-groups")
        texts = [c for c in ws.controls() if isinstance(c, ft.Text) and c.selectable and c.spans]
        self.assertGreater(len(texts), 10)
        for text in texts:
            self.assertEqual(text.semantics_label, "".join(s.text for s in text.spans))
        headers = [c for c in ws.controls() if isinstance(c, ft.Semantics) and c.header]
        self.assertGreaterEqual(len(headers), 5)

    def test_wording_is_copied_without_marks(self):
        ws = self.workspace()
        ws.app.pages["handbook"].read("two-groups")
        button = ws.find("handbook-copy-1")
        quote = next(b for b in rh.load("en").article("two-groups").blocks if b.kind == "quote")
        self.assertIsInstance(button.action, ft.CopyToClipboard)
        self.assertEqual(button.action.args["data"], quote.text)
        self.assertNotIn("*", quote.text)
        ws.click("handbook-copy-1")
        self.assertEqual(ws.app.status_text.value, T["handbook.copied"][0])

    def test_a_narrow_place_stacks_a_table_with_its_column_names(self):
        ws = self.workspace(640)
        ws.app.pages["handbook"].read("effect-sizes")
        block = next(b for b in rh.load("en").article("effect-sizes").blocks if b.kind == "table")
        name = rh.plain(block.rows[0][1])
        value = rh.plain(block.rows[1][1])
        labels = [c.semantics_label for c in ws.controls() if isinstance(c, ft.Text)]
        self.assertIn(f"{name}: {value}", labels)


class ContextTests(_Case):
    """The link beside a page's title (never a guess: no article, no link)."""

    def test_each_page_links_to_the_article_about_it(self):
        places = json.loads((rh.FOLDER / "manifest.json").read_text(encoding="utf-8"))["places"]
        seen = set()
        ws = self.workspace()
        for page in ("home", "data", "questionnaires", "import", "planner", "analyze", "results",
                     "reports", "charts", "review", "requirements"):
            ws.app.navigate(page)
            place = "data/empty" if page == "data" else page
            self.assertEqual(self.label(ws, "handbook-link"), self.link_text(ws, places[place]))
            seen.add(place)
        # A published questionnaire as a file for participants (D56B).
        from survey_storage import create_survey

        survey = create_survey(ws.app.survey_root, "Fictional", "", [
            {"key": "a", "kind": "yes_no", "prompt": "Synthetic?"}])
        ws.app.navigate("questionnaires")
        ws.app.pages["questionnaires"].given_out.visit(survey)
        self.assertEqual(self.label(ws, "handbook-link"), self.link_text(ws, places["questionnaires/file"]))
        ws.click("qcol-back")
        self.assertEqual(self.label(ws, "handbook-link"), self.link_text(ws, places["questionnaires"]))
        seen.add("questionnaires/file")
        # How a questionnaire looks (D57).
        builder = ws.app.pages["questionnaires"]
        builder.load_draft([{"key": "a", "kind": "yes_no", "prompt": "Synthetic?"}], title="A draft", description="")
        ws.app.render()
        ws.segment("q-mode", "appearance")
        self.assertEqual(self.label(ws, "handbook-link"), self.link_text(ws, places["questionnaires/appearance"]))
        seen.add("questionnaires/appearance")
        ws.app.projects.create("Fictional study")
        ws.app.navigate("project")
        self.assertEqual(self.label(ws, "handbook-link"), self.link_text(ws, places["project"]))
        seen.add("project")
        self.open_study(ws)
        for view in ws.app.pages["data"].VIEWS:
            ws.segment("data-view", f"data-view-{view}")
            self.assertEqual(self.label(ws, "handbook-link"),
                             self.link_text(ws, places[f"data/{view}"]))
            seen.add(f"data/{view}")
        self.assertEqual(set(places) - seen, {"data"}, "every place is reached")

    def test_every_method_form_links_to_its_article(self):
        from workspace_methods import METHODS

        ws = self.workspace()
        self.open_study(ws)
        analyze = ws.app.pages["analyze"]
        ws.app.navigate("analyze")
        self.assertEqual(self.label(ws, "handbook-link"), self.link_text(ws, "choose-method"))
        ws.segment("analyze-mode", "all")
        for method in METHODS:
            with self.subTest(method=method):
                analyze._open_method(method)
                self.assertEqual(self.label(ws, "handbook-link"),
                                 self.link_text(ws, rh.article_for(method=method)))

    def test_help_offers_the_article_of_the_page_it_was_opened_from(self):
        ws = self.workspace()
        ws.app.navigate("reports")
        ws.key("F1")
        self.assertEqual(self.label(ws, "help-handbook-article"),
                         self.link_text(ws, "report-structure"))

    def test_the_command_palette_finds_articles_once_something_is_typed(self):
        ws = self.workspace()
        palette = ws.app.palette
        palette.open()
        self.assertFalse(ws.find_all("palette-item-handbook-"), "the list opens without them")
        self.assertTrue(ws.find("palette-item-page-handbook"))
        ws.type("palette-field", "cronbach")
        self.assertTrue(ws.find("palette-item-handbook-reliability"), "found by a keyword")
        found = [c.data for c in ws.find_all("palette-item-")]
        self.assertLessEqual(len([d for d in found if d.startswith("palette-item-handbook-")]),
                             palette.MAX_ARTICLES)
        ws.click("palette-item-handbook-reliability")
        self.assertEqual((ws.app.route, ws.app.pages["handbook"].article_id),
                         ("handbook", "reliability"))


class BesideTests(_Case):
    """The article beside the work (a window with room for both)."""

    def comparison(self, ws: Workspace) -> None:
        self.open_study(ws)
        ws.app.navigate("analyze")
        ws.click("goal-compare")
        ws.check("role-outcome-exam_2")
        ws.choose("role-group", "course_format")

    def test_the_article_opens_beside_the_analysis_and_leaves_it_as_it_is(self):
        ws = self.workspace()
        self.comparison(ws)
        before = ws.app.content_width
        ws.click("handbook-link")
        self.assertEqual(ws.app.route, "analyze")
        self.assertEqual(ws.find("handbook-pane-title").value, "Two independent groups")
        self.assertTrue(ws.find("handbook-pane-close").autofocus, "the focus goes with the reader")
        width = ws.app.pages["handbook"].PANE_WIDTH
        self.assertEqual(ws.app.content_width, before - width)
        self.assertTrue(ws.find("role-outcome-exam_2").value)
        ws.check("design-confirm-independent")
        ws.click("handbook-pane-close")
        self.assertFalse(ws.app.pane_host.visible)
        self.assertEqual(ws.app.content_width, before)
        self.assertEqual(ws.app.focused, "handbook-link", "the focus returns to the link")
        self.assertTrue(ws.find("design-confirm-independent").value)

    def test_the_article_stays_where_it_was_read_while_the_work_goes_on(self):
        ws = self.workspace()
        self.comparison(ws)
        ws.click("handbook-link")
        shown = ws.app.pane_host.content
        ws.check("design-confirm-independent")
        ws.app.navigate("data")
        ws.app.navigate("analyze")
        self.assertIs(ws.app.pane_host.content, shown, "not built again: its scroll stays")
        ws.run(ws.app.set_language("lv"))
        self.assertIsNot(ws.app.pane_host.content, shown)
        self.assertEqual(ws.find("handbook-pane-title").value,
                         rh.article_title("two-groups", "lv"))

    def test_links_inside_it_stay_beside_the_work(self):
        ws = self.workspace()
        self.comparison(ws)
        ws.click("handbook-link")
        ws.click("handbook-pane-see-normality")
        self.assertEqual(ws.app.route, "analyze")
        self.assertEqual(ws.find("handbook-pane-title").value, "Distributions and normality")
        ws.click("handbook-pane-back")
        self.assertEqual(ws.find("handbook-pane-title").value, "Two independent groups")
        ws.click("handbook-pane-page")
        self.assertEqual((ws.app.route, ws.app.pages["handbook"].article_id),
                         ("handbook", "two-groups"))
        self.assertFalse(ws.app.pane_host.visible, "never the page and the pane at once")
        ws.click("handbook-beside")
        self.assertEqual(ws.app.route, "analyze")
        self.assertTrue(ws.app.pane_host.visible)

    def test_a_page_beside_it_is_laid_out_for_the_width_it_has(self):
        """Flet chooses a ResponsiveRow's columns by the window's width."""
        ws = self.workspace()
        normal = {c.data: dict(c.breakpoints) for c in ws.controls()
                  if isinstance(c, ft.ResponsiveRow)}
        ws.click("handbook-link")
        pane = ws.app.pages["handbook"].PANE_WIDTH
        rows = [c for c in ws.controls() if isinstance(c, ft.ResponsiveRow)]
        self.assertTrue(rows)
        for row in rows:
            for name, limit in normal[row.data].items():
                self.assertEqual(row.breakpoints[name], limit + pane if limit else limit)
        self.assertTrue(ws.app.compact)

    def test_a_window_without_room_shows_it_as_a_page(self):
        ws = self.workspace(NARROW)
        self.comparison(ws)
        ws.check("design-confirm-independent")
        ws.click("handbook-link")
        self.assertEqual((ws.app.route, ws.app.pages["handbook"].article_id),
                         ("handbook", "two-groups"))
        self.assertFalse(ws.find_all("handbook-beside"))
        ws.click("handbook-back")
        self.assertEqual(ws.app.route, "analyze")
        self.assertTrue(ws.find("role-outcome-exam_2").value, "the analysis is as it was left")
        self.assertTrue(ws.find("design-confirm-independent").value)

    def test_a_window_made_narrow_gives_the_page_its_place_back(self):
        ws = self.workspace()
        self.comparison(ws)
        ws.click("handbook-link")
        ws.page.width = 1300
        ws.app._on_resize()
        self.assertFalse(ws.app.pane_host.visible)
        self.assertEqual(ws.app.pane_width, 0)
        ws.page.width = WIDE
        ws.app._on_resize()
        self.assertTrue(ws.app.pane_host.visible, "and it is there again in a wide one")


class ManualTests(_Case):
    def test_the_manual_opens_in_the_systems_viewer_from_a_copy(self):
        import workspace_library

        for language in rh.LANGS:
            ws = self.workspace(language=language)
            ws.app.pages["handbook"].read()
            with mock.patch.object(workspace_library, "open_with_system") as opened:
                ws.click("handbook-pdf")
            path = Path(opened.call_args.args[0])
            self.assertEqual(path.read_bytes(), rh.pdf_path(language).read_bytes())
            self.assertNotIn(ROOT, path.parents,
                             "a viewer that keeps the file never blocks an update")
            self.assertIn(rh.pdf_name(language), ws.app.status_text.value)

    def test_a_copy_is_saved_where_the_reader_chooses(self):
        ws = self.workspace()
        ws.app.pages["handbook"].read()
        ws.click("handbook-pdf-save")
        self.assertEqual(ws.saved[-1].name, "Research-Handbook-EN.pdf")
        self.assertEqual(ws.saved[-1].read_bytes(), rh.pdf_path("en").read_bytes())

    def test_a_missing_manual_is_said_plainly(self):
        ws = self.workspace()
        ws.app.pages["handbook"].read()
        with mock.patch.object(rh, "pdf_path", lambda language: ws.root / "none.pdf"):
            ws.click("handbook-pdf")
            self.assertEqual(ws.app.status_text.value, T["handbook.pdf_missing"][0])
            ws.click("handbook-pdf-save")
            self.assertEqual(ws.app.status_text.value, T["handbook.pdf_missing"][0])


class TutorialTests(_Case):
    """Each tutorial, step by step, shows the numbers it prints."""

    # The interface texts each tutorial names, by key: a relabelled button is
    # noticed here, in every language.
    LABELS = {
        "tutorial-first-look": (
            "handbook.sample_open", "nav.data", "data.sample_pick", "data.sample",
            "data.accept_confirm", "data.accept_suggestions", "nav.analyze", "analyze.mode.all"),
        "tutorial-scales": (
            "data.view.scales", "scales.add", "scales.reverse", "scales.method.mean",
            "scales.score_all", "scales.check_all", "nav.results"),
        "tutorial-compare-groups": ("nav.analyze", "analyze.mode.guided", "goal.compare",
                                    "results.view.tables", "results.posthoc", "nav.data",
                                    "data.view.export"),
        "tutorial-regression": ("analyze.mode.guided", "goal.predict"),
        "tutorial-report": (
            "nav.home", "project.create", "nav.project", "goal.compare",
            ("next.add_hypothesis_button", {"q": 1}), "plan.save",
            ("next.create_analysis_button", {"h": 1}), "results.view.checks",
            "results.add_report", "nav.reports", "reports.export_docx", "project.backup"),
        "build-questionnaire": (
            "nav.questionnaires", "q.mode.build", "q.mode.logic", "q.mode.preview",
            "q.mode.responses", "q.find", "q.publish", "q.new_version", "qfile.save"),
        "several-answers": ("answers.by_groups",),
    }

    @classmethod
    def setUpClass(cls):
        cls.values = json.loads((rh.FOLDER / "values.json").read_text(encoding="utf-8"))["values"]

    def value(self, key: str) -> str:
        number, kind = self.values[key]
        return rh.format_value(number, kind)

    def report(self, entry) -> str:
        """The result's own text with the Handbook's minus sign."""
        run = entry.run
        text = "\n".join([run.report or "", run.summary or "", run.interpretation or ""])
        return re.sub(r"(?<![\w.])-(?=[\d.])", "−", text)

    def assertPrinted(self, entry, *fragments: str) -> None:
        text = self.report(entry)
        for fragment in fragments:
            self.assertIn(fragment, text)

    def catalog(self, ws: Workspace, method: str) -> None:
        ws.app.navigate("analyze")
        ws.segment("analyze-mode", "all")
        if ws.app.pages["analyze"].method:
            back = next(c for c in ws.controls() if isinstance(c, ft.TextButton)
                        and c.content == T["form.back"][0])
            ws.dispatch(back.on_click, SimpleNamespace(control=back, data=None))
        ws.click(f"method-{method}")

    def run_quietly(self, ws: Workspace, data: str):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ws.click(data)
        return ws.app.session.results[-1]

    def score_scales(self, ws: Workspace) -> None:
        """Tutorial 2, parts 1 to 3."""
        self.open_study(ws)
        ws.segment("data-view", "data-view-scales")
        ws.click("scales-add")
        ws.type("scales-name", "stress")
        ws.click("scales-items:group:stress_")
        ws.check("scales-reverse-stress_4")
        ws.type("scales-low", "1")
        ws.type("scales-high", "5")
        ws.segment("scales-method", "mean")
        ws.type("scales-min", "5")
        ws.check("scales-confirm-one_construct")
        ws.click("scales-add")
        ws.type("scales-name", "engagement")
        ws.click("scales-items:group:engagement_")
        ws.segment("scales-method", "mean")
        ws.type("scales-min", "4")
        ws.check("scales-confirm-one_construct")
        ws.click("scales-score-all")
        ws.click("scales-levels")

    def test_the_tutorials_name_the_labels_on_screen(self):
        for number, language in enumerate(rh.LANGS):
            for article, keys in self.LABELS.items():
                text = (rh.FOLDER / language / f"{article}.md").read_text(encoding="utf-8")
                for key in keys:
                    key, values = key if isinstance(key, tuple) else (key, {})
                    label = T[key][number].format_map({"count": "", **values})
                    label = re.sub(r" \(\)$", "", label).rstrip("…")
                    with self.subTest(language=language, article=article, key=key):
                        self.assertRegex(text, r"[*→] ?" + re.escape(label) + r"(\*| →)")

    def test_the_sample_opens_with_the_tutorial_beside_it(self):
        ws = self.workspace()
        ws.app.pages["handbook"].read("tutorial-first-look")
        self.assertEqual(ws.find("handbook-sample-note").value, T["handbook.sample_note"][0])
        ws.click("handbook-sample")
        self.assertEqual(ws.app.route, "data")
        self.assertEqual((len(ws.app.session.df), len(ws.app.session.df.columns)),
                         (self.values["study.rows"][0], self.values["study.columns"][0]))
        self.assertEqual(ws.find("handbook-pane-title").value,
                         rh.article_title("tutorial-first-look", "en"))
        narrow = self.workspace(NARROW)
        narrow.app.pages["handbook"].read("tutorial-first-look")
        narrow.click("handbook-sample")
        self.assertEqual(narrow.app.status_text.value, T["handbook.sample_back"][0])
        narrow.key("F1")
        narrow.click("help-handbook")
        self.assertEqual(narrow.app.route, "handbook")

    def test_the_sample_says_what_it_does_to_the_data_now_open(self):
        ws = self.workspace()
        ws.run(ws.app.load_sample("sample_scale.csv"))
        ws.app.pages["handbook"].read("tutorial-first-look")
        self.assertIn("sample_scale.csv", ws.find("handbook-sample-note").value)
        ws.app.projects.create("Fictional thesis")
        ws.app.pages["handbook"].read("tutorial-scales")
        self.assertIn("Fictional thesis", ws.find("handbook-sample-note").value)

    def test_tutorial_1(self):
        ws = self.workspace()
        self.open_study(ws)
        session = ws.app.session
        self.assertEqual(session.level("student_id"), "id")
        self.assertEqual(session.level("works"), "nominal")
        self.assertEqual({session.level(f"stress_{n}") for n in range(1, 7)}, {"ordinal"})
        self.catalog(ws, "descriptives_many")
        for name in ("age", "sleep_hours", "study_hours", "exam_1", "exam_2"):
            ws.check(f"form-variables-{name}")
        entry = self.run_quietly(ws, "form-run")
        table = entry.run.tables[0]
        rows = {row[0]: dict(zip(table.columns, row)) for row in table.rows}
        sleep = rows["sleep_hours"]
        self.assertEqual((sleep["N"], sleep["Missing"], sleep["M"], sleep["SD"]),
                         tuple(self.value(f"sleep.{k}") for k in ("n", "missing", "mean", "sd")))
        self.assertEqual(float(rows["study_hours"]["Max"]), float(self.value("hours.max")))
        self.assertEqual(rows["study_hours"]["M"], self.value("hours.mean"))
        self.assertEqual((rows["age"]["Min"], rows["age"]["Max"]),
                         (f"{self.value('age.min')}.00", f"{self.value('age.max')}.00"))
        self.catalog(ws, "explore")
        ws.choose("form-variable", "study_hours")
        self.assertEqual(self.run_quietly(ws, "form-run").method, "explore")

    def test_tutorial_2(self):
        ws = self.workspace()
        self.score_scales(ws)
        frame = ws.app.session.df
        self.assertIn("stress_4_reverse", frame.columns, "the name the tutorial gives")
        self.assertEqual(f"{frame['stress'].mean():.2f}", self.value("stress.mean"))
        self.assertEqual(f"{frame['stress'].std():.2f}", self.value("stress.sd"))
        self.run_quietly(ws, "scales-check-all")
        stress, engagement = ws.app.session.results[-2:]
        # This analysis writes the zero before the point: 0.84 for .84.
        self.assertPrinted(stress, f"α = 0{self.value('alpha.value')}",
                           f"= 0{self.value('omega.value')}, 95% CI")
        self.assertPrinted(engagement, f"α = 0{self.value('alpha_eng.value')}")
        # The mistake on purpose: stress_4 as it was answered.
        self.catalog(ws, "item_diagnostics")
        ws.click("form-items:group:stress_")
        chosen = ws.app.pages["analyze"].form_roles["items"]
        for name in [n for n in chosen if n == "stress_4_reverse"]:
            ws.check(f"form-items-{name}", False)
        self.assertEqual(ws.app.pages["analyze"].form_roles["items"],
                         [f"stress_{n}" for n in range(1, 7)])
        for box in ws.find_all("form-confirm-"):
            ws.check(box.data)
        wrong = self.run_quietly(ws, "form-run")
        self.assertPrinted(wrong, f"α = 0{self.value('alpha_raw.value')}")
        table = next(x for x in wrong.run.tables if any(r[0] == "stress_4" for r in x.rows))
        row = next(r for r in table.rows if r[0] == "stress_4")
        self.assertIn(self.value("item.raw4"), [cell.replace("-", "−") for cell in row])

    def test_tutorial_3(self):
        ws = self.workspace()
        self.open_study(ws)
        ws.app.navigate("analyze")
        ws.click("goal-compare")
        ws.check("role-outcome-exam_2")
        ws.choose("role-group", "course_format")
        self.assertIn("Welch", ws.find("guided-method").value, "the recommendation")
        ws.check("design-confirm-independent")
        ws.check("design-confirm-assumptions")
        entry = self.run_quietly(ws, "guided-run")
        self.assertPrinted(
            entry, f"t({self.value('welch.df')}) = {self.value('welch.t')}, p {self.value('welch.p')}",
            f"= {self.value('welch.diff')}, 95% CI [{self.value('welch.low')}, "
            f"{self.value('welch.high')}]", f"= {self.value('welch.g')}")
        ws.app.navigate("analyze")
        ws.check("role-outcome-exam_2", False)
        ws.check("role-outcome-study_hours")
        ws.choose("role-group", "faculty")
        for box in ws.find_all("design-confirm-"):
            ws.check(box.data)
        entry = self.run_quietly(ws, "guided-run")
        self.assertPrinted(entry, f"F({self.value('anova.df1')}, {self.value('anova.df2')}) = "
                                  f"{self.value('anova.f')}  |  p {self.value('anova.p')}")
        ws.segment("result-view", "result-view-tables")
        entry = self.run_quietly(ws, "result-posthoc")
        self.assertEqual(entry.method, "posthoc")
        table = entry.run.tables[0]
        pairs = {row[0]: " ".join(row) for row in table.rows}
        other = next(text for name, text in pairs.items() if "Engineering" not in name)
        self.assertIn(self.value("gh.bs_p").removeprefix("= "), other)
        self.assertEqual(sum("< .001" in text for text in pairs.values()), 2)

    def test_tutorial_3_without_the_unusual_value(self):
        """The last part: the exported workbook, one row deleted in it with a
        spreadsheet program, opened again with the confirmed levels."""
        import openpyxl

        ws = self.workspace()
        self.open_study(ws)
        ws.app.navigate("data")
        ws.segment("data-view", "data-view-export")
        self.assertEqual(ws.find("export-format-data").value, "xlsx", "the workbook is offered first")
        ws.click("export-save-data")
        workbook = ws.saved[-1]
        book = openpyxl.load_workbook(workbook)
        sheet = book["Data"]
        column = [cell.value for cell in sheet[1]].index("study_hours") + 1
        rows = [r for r in range(2, sheet.max_row + 1)
                if f"{sheet.cell(r, column).value:.1f}" == self.value("hours.max")]
        self.assertEqual(len(rows), 1, "the text speaks of one row")
        sheet.delete_rows(rows[0])
        changed = workbook.with_name("without_one_row.xlsx")
        book.save(changed)
        ws.run(ws.app.load_path(str(changed), remember=False))
        session = ws.app.session
        self.assertEqual(str(len(session.df)), self.value("without.n"))
        self.assertEqual({session.variables[name].confirmed for name in ("study_hours", "faculty")},
                         {"scale", "nominal"}, "the levels come with the file")
        ws.app.navigate("analyze")
        ws.click("goal-compare")
        ws.check("role-outcome-study_hours")
        ws.choose("role-group", "faculty")
        for box in ws.find_all("design-confirm-"):
            ws.check(box.data)
        entry = self.run_quietly(ws, "guided-run")
        self.assertPrinted(entry, f"= {self.value('without.f')}")
        ws.segment("result-view", "result-view-tables")
        entry = self.run_quietly(ws, "result-posthoc")
        differ = {row[0] for row in entry.run.tables[0].rows if row[-1] == "Yes"}
        self.assertEqual(len(differ), 2, entry.run.tables[0].rows)
        self.assertTrue(all("Engineering" in pair for pair in differ), differ)

    def test_tutorial_4(self):
        ws = self.workspace()
        self.score_scales(ws)
        self.catalog(ws, "batch_correlation")
        ws.choose("form-x", "stress")
        for name in ("sleep_hours", "study_hours", "engagement", "exam_2"):
            ws.check(f"form-ys-{name}")
        ws.choose("form-option-method", "pearson")
        self.assertEqual(ws.find("form-option-adjust").value, "holm", "left as it is")
        ws.check("form-confirm-pearson")
        entry = self.run_quietly(ws, "form-run")
        table = entry.run.tables[0]
        rows = {row[1]: dict(zip(table.columns, row)) for row in table.rows}
        for name, key, holm in (("sleep_hours", "corr_sleep", "sleep"),
                                ("study_hours", "corr_hours", "hours"),
                                ("engagement", "corr_eng", "eng"), ("exam_2", "corr_exam", "exam")):
            row = rows[name]
            self.assertEqual(row["r"].replace("-", "−"), self.value(f"{key}.r"))
            self.assertEqual(row["p (unadjusted)"], self.value(f"{key}.p").removeprefix("= "))
            self.assertEqual(row["p (Holm)"], self.value(f"holm.{holm}").removeprefix("= "))
        ws.app.navigate("analyze")
        ws.segment("analyze-mode", "guided")
        ws.click("goal-predict")
        ws.choose("role-outcome", "exam_2")
        for name in ("study_hours", "sleep_hours", "stress"):
            ws.check(f"role-predictors-{name}")
        for box in ws.find_all("design-confirm-"):
            ws.check(box.data)
        entry = self.run_quietly(ws, "guided-run")
        # Three decimals on screen, two in the text, as the tutorial says.
        report = self.report(entry)
        self.assertEqual(rh.format_value(float(re.search(r"R² = (0\.\d{3}),", report)[1]), "r2"),
                         self.value("reg.r2"))
        for name, key in (("study_hours", "hours"), ("stress", "stress")):
            line = next(x for x in report.splitlines() if x.startswith(f"{name} | "))
            cells = line.split(" | ")
            self.assertEqual(rh.format_value(float(cells[1].replace("−", "-")), "f2"),
                             self.value(f"reg.{key}_b"))
            self.assertEqual(cells[4], f"p {self.value(f'reg.{key}_p')}")

    def test_tutorial_5(self):
        from docx import Document

        ws = self.workspace()
        ws.type("project-new-title", "Handbook study")
        ws.click("project-create")
        self.open_study(ws)
        ws.app.navigate("project")
        ws.type("plan-q0-text", "Do students of the online format reach lower marks?")
        ws.segment("plan-q0-type", "compare")
        self.assertEqual(self.label(ws, "plan-q0-add-hypothesis"),
                         t("en", "next.add_hypothesis_button", q=1))
        ws.click("plan-q0-add-hypothesis")
        ws.type("plan-h0-text", "Online students have a lower mean mark.")
        self.assertEqual((ws.find("plan-h0-priority").value, ws.find("plan-h0-alpha").value),
                         ("primary", "0.05"))
        ws.click("plan-save")
        create = next(c for c in ws.controls() if isinstance(c, ft.Button)
                      and c.content == t("en", "next.create_analysis_button", h=1))
        ws.click(create.data)
        self.assertEqual(ws.app.route, "analyze")
        ws.check("role-outcome-exam_2")
        ws.choose("role-group", "course_format")
        ws.check("design-confirm-independent")
        ws.check("design-confirm-assumptions")
        self.run_quietly(ws, "guided-run")
        ws.segment("result-view", "result-view-checks")
        for box in ws.find_all("review-"):
            ws.check(box.data)
        ws.type("result-notes", "A fictional interpretation in two sentences.")
        ws.click("result-add-report")
        ws.app.navigate("reports")
        ws.click("reports-export-docx")
        text = "\n".join(p.text for p in Document(str(ws.saved[-1])).paragraphs)
        self.assertIn("H1 was planned before the results.", text)
        self.assertIn("A fictional interpretation in two sentences.", text)
        self.assertIn(f"t({self.value('welch.df')}) = {self.value('welch.t')}", text)


if __name__ == "__main__":
    unittest.main()
