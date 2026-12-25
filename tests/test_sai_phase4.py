"""SAI Phase 4 (D17): Guided, Standard and Expert are three presentations
of one state, and the command palette (Ctrl+K) reaches pages, views,
results and settings from the keyboard.

The level is the researcher's own setting (settings.json), never written
into a project. Switching it changes only what a page shows at once: the
project, its data, the analysis being set up, the confirmations given and
every result stay as they are, nothing is computed again, and every
mandatory confirmation, check and caution is shown in every level. No
estimator is ever switched because an assumption test crossed a threshold;
the level does not choose or change an option. Fictional data only; drives
the real controls through the test harness."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import flet as ft  # noqa: E402

from test_sai_phase3 import run_groups, run_item_diagnostics  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_text import T  # noqa: E402
import user_settings as us  # noqa: E402

LEVELS = ("guided", "standard", "expert")


def workspace(test: unittest.TestCase, **kwargs) -> Workspace:
    ws = Workspace(**kwargs)
    test.addCleanup(ws.close)
    return ws


def settings_file(ws: Workspace) -> dict:
    return json.loads((ws.root / us.FILE_NAME).read_text(encoding="utf-8"))


def analysis_state(page) -> dict:
    """Everything the Analyze page holds of the analysis being set up."""
    return {name: repr(getattr(page, name)) for name in (
        "mode", "goal", "selection", "confirms", "confirm_scopes", "override", "method",
        "form_roles", "form_options", "form_confirms", "form_scopes", "task_id")}


def results_state(session) -> list:
    return [(e.id, e.title, e.method, repr(e.options), repr(e.confirms), e.run.summary,
             repr([(r.parameter, r.estimate, r.ci, r.p) for r in e.run.evidence().rows]))
            for e in session.results]


def level_menu(ws: Workspace) -> ft.PopupMenuButton:
    return ws.find("context-presentation", ft.PopupMenuButton)


def item_texts(ws: Workspace, item: ft.PopupMenuItem) -> list[str]:
    return [c.value for c in ws.controls(item.content) if isinstance(c, ft.Text)]


def choose_level(ws: Workspace, level: str) -> None:
    item = next(i for i in level_menu(ws).items if i.data == f"context-presentation-{level}")
    ws.dispatch(item.on_click, None)


class PresentationSettingTests(unittest.TestCase):
    def test_standard_by_default_switched_from_the_top_bar_and_kept_for_the_user(self):
        ws = workspace(self)
        self.assertEqual(ws.app.presentation, "standard")
        menu = level_menu(ws)
        shown = [c.value for c in ws.controls(menu.content) if isinstance(c, ft.Text)]
        self.assertEqual(shown, ["Standard"], "the button names the level")
        self.assertEqual(menu.tooltip, "Presentation: Standard (Alt+1 / Alt+2 / Alt+3)")
        self.assertEqual([item_texts(ws, i)[:2] for i in menu.items],
                         [["Guided", "Alt+1"], ["Standard", "Alt+2"], ["Expert", "Alt+3"]])
        self.assertEqual([item_texts(ws, i)[2] for i in menu.items],
                         [T[f"presentation.{level}.body"][0] for level in LEVELS],
                         "each level says what it shows first")
        self.assertEqual([i.checked for i in menu.items], [False, True, False])
        choose_level(ws, "expert")
        self.assertEqual(ws.app.presentation, "expert")
        self.assertEqual([c.value for c in ws.controls(level_menu(ws).content)
                          if isinstance(c, ft.Text)], ["Expert"])
        self.assertEqual(settings_file(ws)["presentation"], "expert")
        self.assertTrue(ws.has_text(T["presentation.changed"][0].format(level="Expert")))
        restarted = workspace(self, root=ws.root)
        self.assertEqual(restarted.app.presentation, "expert", "kept for the next start")

    def test_the_switch_is_on_every_page_and_in_a_narrow_window(self):
        ws = workspace(self)
        for route in ("home", "data", "analyze", "results", "reports", "settings", "help"):
            ws.app.navigate(route)
            self.assertTrue(level_menu(ws), route)
        narrow = workspace(self, width=900)
        choose_level(narrow, "guided")
        self.assertEqual(narrow.app.presentation, "guided")

    def test_alt_1_2_3_switch_the_level_and_altgr_is_left_to_the_keyboard(self):
        ws = workspace(self)
        for key, level in zip("132", ("guided", "expert", "standard")):
            ws.key(key, alt=True)
            self.assertEqual(ws.app.presentation, level)
        ws.key("3", alt=True, ctrl=True)        # AltGr on a Latvian keyboard
        self.assertEqual(ws.app.presentation, "standard")

    def test_the_level_is_never_written_into_a_project(self):
        ws = workspace(self)
        ws.app.projects.create("Fictional presentation study")
        ws.run(ws.app.load_sample("sample_scale.csv"))
        run_groups(ws)
        folder = ws.app.projects.project.path
        before = {p: p.read_bytes() for p in Path(folder).rglob("*") if p.is_file()}
        for level in ("expert", "guided", "standard", "expert"):
            ws.app.set_presentation(level)
        after = {p: p.read_bytes() for p in Path(folder).rglob("*") if p.is_file()}
        self.assertEqual(after, before, "switching writes nothing into the project")

    def test_an_unknown_level_shows_standard_and_stays_in_the_file(self):
        ws = workspace(self)
        root = ws.root
        data = settings_file(ws) if (root / us.FILE_NAME).exists() else {}
        data.update({"format": us.FORMAT, "presentation": "studio"})
        (root / us.FILE_NAME).write_text(json.dumps(data), encoding="utf-8")
        restarted = workspace(self, root=root)
        self.assertEqual(restarted.app.presentation, "standard")
        restarted.app.toggle_theme()                   # another setting is saved
        self.assertEqual(settings_file(restarted)["presentation"], "studio")

    def test_reset_settings_returns_to_standard(self):
        ws = workspace(self)
        ws.app.set_presentation("guided")
        ws.app.reset_settings()
        self.assertEqual(ws.app.presentation, "standard")


class LosslessSwitchTests(unittest.TestCase):
    """Specification §1.2: zero state loss, non-destructive downshifting and
    zero forced re-execution."""

    def test_every_level_shows_the_same_state_and_computes_nothing(self):
        ws = workspace(self)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        run_groups(ws)
        analyze = ws.app.pages["analyze"]
        ws.app.navigate("analyze")
        ws.segment("analyze-mode", "all")
        ws.click("method-mediation")
        analyze.form_options.update({"resamples": "10000", "hc3": "yes"})
        analyze.form_roles.update({"x": "stress_q1"})
        ws.app.render()
        results, state = results_state(ws.app.session), analysis_state(analyze)
        import workspace_analyze
        import workspace_methods

        with mock.patch.object(workspace_methods, "run_method",
                               side_effect=AssertionError("recomputed")), \
                mock.patch.object(workspace_analyze, "run_method",
                                  side_effect=AssertionError("recomputed"), create=True):
            for level in ("guided", "standard", "expert", "guided"):
                ws.app.set_presentation(level)
                for route in ("analyze", "results", "data", "analyze"):
                    ws.app.navigate(route)
                    self.assertEqual(results_state(ws.app.session), results, (level, route))
                    self.assertEqual(analysis_state(analyze), state, (level, route))
        ws.app.navigate("analyze")
        self.assertEqual(ws.app.presentation, "guided")
        self.assertEqual(ws.find("form-options-values").value,
                         "Bootstrap resamples (percentile interval): 10000 · Use HC3 "
                         "heteroskedasticity-robust coefficient standard errors: Yes · Monte "
                         "Carlo sensitivity simulation at this N: Off",
                         "the changed options are named on the Guided fold")

    def test_mandatory_confirmations_and_run_rules_are_the_same_in_every_level(self):
        ws = workspace(self)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        ws.app.navigate("analyze")
        ws.segment("analyze-mode", "all")
        ws.click("method-groups")
        seen = {}
        for level in LEVELS:
            ws.app.set_presentation(level)
            boxes = sorted(c.data for c in ws.find_all("form-confirm-"))
            seen[level] = (boxes, ws.find("form-run").disabled)
        self.assertEqual(seen["guided"], seen["standard"])
        self.assertEqual(seen["expert"], seen["standard"])
        self.assertTrue(seen["standard"][0], "the method asks for confirmations")


class ProjectionTests(unittest.TestCase):
    def shown_view(self, ws: Workspace) -> list[str]:
        return [name for name in ("summary", "tables", "checks", "report", "provenance")
                if ws.find(f"result-view-{name}-panel", ft.Column).visible]

    def test_a_new_result_opens_at_its_summary_or_in_expert_at_its_tables(self):
        for level, view in (("guided", "summary"), ("standard", "summary"),
                            ("expert", "tables")):
            ws = workspace(self)
            ws.app.set_presentation(level, announce=False)
            ws.run(ws.app.load_sample("sample_scale.csv"))
            entry = run_groups(ws)
            self.assertEqual(self.shown_view(ws), [view], level)
            # Unconfirmed checks are named next to the views in every level.
            self.assertTrue(ws.find("result-view-unreviewed"), level)
            interpretation = ws.find("result-interpretation-section", ft.ExpansionTile)
            self.assertEqual(interpretation.expanded, level == "guided", level)
            depth = ws.app.pages["results"]._default_depth()
            self.assertEqual(depth, "professor" if level == "expert" else "student", level)
            ws.app.set_presentation("standard")
            self.assertEqual(self.shown_view(ws), [view], "switching keeps the view")
            self.assertTrue(entry in ws.app.session.results)

    def test_a_chosen_depth_is_kept_in_every_level(self):
        ws = workspace(self)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        run_groups(ws)
        ws.app.pages["results"]._set_depth("student")
        ws.app.set_presentation("expert")
        group = ws.find("result-depth")
        selected = [c.data for c in ws.controls(group)
                    if isinstance(c, ft.Button) and c.style.color == ws.app.ui.p.text]
        self.assertEqual(selected, ["student"])

    def test_expert_shows_a_long_list_of_verified_estimates_as_an_open_table(self):
        ws = workspace(self)
        ws.app.set_presentation("expert", announce=False)
        entry = run_item_diagnostics(ws)
        rows = entry.run.evidence().rows
        with self.assertRaises(AssertionError):
            ws.find("result-estimates-folded")
        card = ws.find("result-table")
        tables = [c for c in ws.controls(card) if isinstance(c, ft.DataTable)]
        self.assertEqual([len(t.rows) for t in tables],
                         [len(rows), len(entry.run.tables[0].rows)])
        ws.app.set_presentation("standard")
        self.assertFalse(ws.find("result-estimates-folded", ft.ExpansionTile).expanded)

    def test_guided_folds_a_methods_options_under_the_values_in_use(self):
        ws = workspace(self)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        ws.app.navigate("analyze")
        ws.segment("analyze-mode", "all")
        ws.click("method-mediation")
        ws.app.set_presentation("guided")
        fold = ws.find("form-options-fold", ft.ExpansionTile)
        self.assertFalse(fold.expanded)
        self.assertEqual(ws.find("form-options-values").value,
                         "Bootstrap resamples (percentile interval): 5000 (default) · Use HC3 "
                         "heteroskedasticity-robust coefficient standard errors: No · Monte "
                         "Carlo sensitivity simulation at this N: Off")
        inside = {c.data for c in ws.controls(fold)}
        self.assertTrue({"form-option-resamples", "form-option-hc3"} <= inside)
        self.assertFalse(any(str(d).startswith("form-confirm-") for d in inside),
                         "confirmations stay outside the fold")
        for level in ("standard", "expert"):
            ws.app.set_presentation(level)
            with self.assertRaises(AssertionError):
                ws.find("form-options-fold")
            self.assertTrue(ws.find("form-option-resamples"), level)

    def test_an_option_still_to_be_chosen_opens_the_guided_fold(self):
        ws = workspace(self)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        ws.app.set_presentation("guided")
        ws.app.navigate("analyze")
        ws.segment("analyze-mode", "all")
        ws.click("method-conditional_process")
        self.assertTrue(ws.find("form-options-fold", ft.ExpansionTile).expanded)
        self.assertTrue(ws.find("form-choose-option"), "and its notice says what to choose")


class PaletteTests(unittest.TestCase):
    def items(self, ws: Workspace) -> list[str]:
        return [c.data.removeprefix("palette-item-") for c in ws.find_all("palette-item-")]

    def open(self, ws: Workspace) -> None:
        ws.key("K", ctrl=True)
        self.assertIsNotNone(ws.page.dialog)

    def test_ctrl_k_lists_pages_first_with_their_shortcuts(self):
        ws = workspace(self)
        self.open(ws)
        items = self.items(ws)
        self.assertEqual(items[:6], ["page-home", "page-data", "page-questionnaires",
                                     "page-analyze", "page-results", "page-reports"])
        self.assertIn("presentation-expert", items)
        self.assertTrue(ws.has_text("Page · Ctrl+1"))
        self.assertTrue(ws.has_text("Setting · Alt+3"))

    def test_typing_narrows_the_list_and_enter_opens_the_first(self):
        ws = workspace(self)
        self.open(ws)
        ws.type("palette-field", "resul")
        self.assertEqual(self.items(ws)[0], "page-results")
        ws.dispatch(ws.find("palette-field", ft.TextField).on_submit, None)
        self.assertIsNone(ws.page.dialog)
        self.assertEqual(ws.app.route, "results")

    def test_arrows_move_the_highlight_and_escape_closes(self):
        ws = workspace(self)
        self.open(ws)
        ws.type("palette-field", "expert")
        self.assertEqual(self.items(ws), ["presentation-expert"])
        ws.type("palette-field", "presentation")
        ws.key("ARROW DOWN")
        ws.key("ARROW DOWN")
        ws.dispatch(ws.find("palette-field", ft.TextField).on_submit, None)
        self.assertEqual(ws.app.presentation, "expert")
        self.open(ws)
        ws.key("ESCAPE")
        self.assertIsNone(ws.page.dialog)
        self.assertFalse(ws.app.palette.is_open)

    def test_nothing_found_is_said(self):
        ws = workspace(self)
        self.open(ws)
        ws.type("palette-field", "zzzz")
        self.assertEqual(self.items(ws), [])
        self.assertTrue(ws.has_text(T["palette.none"][0].format(query="zzzz")))

    def test_results_and_data_views_are_offered_and_open(self):
        ws = workspace(self)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        entry = run_groups(ws)
        ws.app.navigate("home")
        self.open(ws)
        items = self.items(ws)
        self.assertIn(f"result-{entry.id}", items)
        self.assertIn("data-export", items)
        ws.click(f"palette-item-data-export")
        self.assertEqual((ws.app.route, ws.app.pages["data"].view), ("data", "export"))
        self.open(ws)
        ws.click(f"palette-item-result-{entry.id}")
        self.assertEqual((ws.app.route, ws.app.session.selected_result), ("results", entry.id))

    def test_no_command_runs_confirms_changes_or_sends_anything(self):
        ws = workspace(self)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        run_groups(ws)
        ws.app.projects.create("Fictional palette study")
        self.open(ws)
        prefixes = ("page-", "data-", "result-", "presentation-", "theme", "language-",
                    "open-data")
        self.assertTrue(all(item.startswith(prefixes) for item in self.items(ws)),
                        self.items(ws))

    def test_page_shortcuts_wait_while_the_palette_is_open(self):
        ws = workspace(self)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        ws.app.navigate("analyze")
        self.open(ws)
        with mock.patch.object(ws.app.pages["analyze"], "run_current",
                               side_effect=AssertionError("ran behind the palette")):
            ws.key("ENTER", ctrl=True)
        ws.key("2", ctrl=True)
        self.assertEqual(ws.app.route, "analyze", "Ctrl+2 waits until the palette is closed")

    def test_the_shortcuts_are_listed_in_help_and_translated(self):
        ws = workspace(self)
        ws.app.navigate("help")
        self.assertTrue(ws.has_text("Ctrl+K"))
        self.assertTrue(ws.has_text("Alt+1 / Alt+2 / Alt+3"))
        for language in ("lv", "ru"):
            other = workspace(self, language=language)
            index = {"lv": 1, "ru": 2}[language]
            labels = [item_texts(other, i)[0] for i in level_menu(other).items]
            self.assertEqual(labels, [T[f"presentation.{lvl}"][index] for lvl in LEVELS])

    def test_the_analyze_page_choice_is_not_also_named_guided(self):
        ws = workspace(self)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        ws.app.navigate("analyze")
        names = [c.content for c in ws.controls() if isinstance(c, ft.Button)
                 and isinstance(c.content, str)]
        self.assertNotIn("Guided", names, "Guided names the level only")
        self.assertIn("By question", names)


if __name__ == "__main__":
    unittest.main()
