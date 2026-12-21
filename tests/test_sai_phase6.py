"""SAI Phase 6 (D20): the research workspace starts without the classic
interface (``workspace_boot``), which is imported and built the first time
it is opened; the workspace imports the analysis and chart modules when they
are first used (``lazy_module``). The numbers are not touched: the same
functions run. D21: the Data page builds only the view shown of its two
growing views, and shows a long dictionary and a wide preview in pages."""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tests", ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
os.environ.setdefault("MPLBACKEND", "Agg")

import app_preferences  # noqa: E402
from test_stage37_shell_journeys import Program  # noqa: E402
import windows_gui_e2e as e2e  # noqa: E402  (imports nothing Windows-only)
from workspace_harness import FakePage  # noqa: E402
from workspace_text import T  # noqa: E402

# What the start screen must not wait for (pandas is the dataset itself).
NOT_AT_START = ("research_app", "scipy", "statsmodels", "matplotlib", "pingouin",
                "interface_layout", "survey_ui", "preparation_ui")


# The page's look as the client draws it.
DRAWN = ("theme", "dark_theme", "theme_mode", "bgcolor", "padding")


def english(key: str) -> str:
    return T[key][0]


class StartModuleTests(unittest.TestCase):
    def test_the_start_module_follows_the_start_interface(self):
        import app

        cases = [("", None, "workspace_boot"),
                 ("", {"start_interface": "workspace"}, "workspace_boot"),
                 ("", {"start_interface": "classic"}, "research_app"),
                 ("classic", {"start_interface": "workspace"}, "research_app"),
                 ("workspace", {"start_interface": "classic"}, "workspace_boot")]
        for override, settings, expected in cases:
            with self.subTest(SRA_UI=override, settings=settings), \
                    mock.patch.dict(os.environ, {"SRA_UI": override}):
                self.assertEqual(app.start_module(settings), expected)

    def test_a_normal_start_imports_neither_the_classic_interface_nor_the_statistics(self):
        """One fresh process per start interface, through the launcher, as
        ``tools/startup_profile.py`` measures it."""
        with tempfile.TemporaryDirectory() as folder:
            found = {}
            for interface in ("workspace", "classic"):
                out = Path(folder) / f"{interface}.json"
                result = subprocess.run(
                    [sys.executable, str(ROOT / "tools" / "startup_profile.py"), "--runs", "1",
                     "--interface", interface, "--json", str(out)],
                    cwd=ROOT, capture_output=True, text=True, timeout=600,
                    env={**os.environ, "PYTHONUTF8": "1"})
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                found[interface] = json.loads(out.read_text(encoding="utf-8"))["summary"]
        workspace, classic = found["workspace"], found["classic"]
        self.assertEqual((workspace["interfaces"], workspace["outcomes"]), (["workspace"], ["ok"]))
        self.assertEqual(set(workspace["heavy"]) & set(NOT_AT_START), set())
        phases = list(workspace["phases"])
        for name in ("splash_shown", "workspace_imported", "interface_built",
                     "interface_shown", "workspace_shown", "interface_ready"):
            self.assertIn(name, phases)
        self.assertLess(phases.index("splash_shown"), phases.index("workspace_imported"))
        self.assertLess(phases.index("workspace_imported"), phases.index("interface_shown"))
        # The classic interface as the start interface: as before.
        self.assertEqual((classic["interfaces"], classic["outcomes"]), (["classic"], ["ok"]))
        self.assertIn("research_app", classic["heavy"])

    def test_the_analysis_and_chart_modules_are_imported_when_first_used(self):
        code = (
            "import sys, workspace_methods, workspace_charts, chart_views\n"
            f"before = [m for m in {NOT_AT_START!r} + ('analysis_runs', 'chart_studio') "
            "if m in sys.modules]\n"
            "workspace_methods.runs.run_alpha\n"
            "workspace_charts.cs.KINDS\n"
            "print(before, 'analysis_runs' in sys.modules, 'chart_studio' in sys.modules)\n"
        )
        result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True,
                                text=True, timeout=300,
                                env={**os.environ, "MPLBACKEND": "Agg", "SRA_OCR_SELFTEST": "",
                                     "SRA_ANALYSIS_SELFTEST": ""})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "[] True True")


class WindowsEvidenceTests(unittest.TestCase):
    """The Windows journeys report each start's phases and each first open of
    the classic interface from the program's startup log (D20)."""

    def test_the_startup_log_gives_the_windows_timings(self):
        lines = [
            {"time": "t1", "outcome": "ok", "phases": [
                {"phase": "splash_shown", "seconds": 0.3},
                {"phase": "workspace_imported", "seconds": 1.2},
                {"phase": "interface_ready", "seconds": 1.6}], "python": "3.12"},
            {"event": "window_guard", "outcome": "shown"},
            {"event": "classic_interface", "outcome": "ok", "seconds": 4.2},
            {"event": "classic_interface", "outcome": "failed", "error": "ImportError: x"},
        ]
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "startup.log"
            log.write_text("\n".join([json.dumps(line) for line in lines] + ["not json"]),
                           encoding="utf-8")
            timings = e2e.startup_timings(log)
            self.assertEqual(e2e.window_guard_events(log), [lines[1]])
            self.assertEqual(e2e.startup_timings(Path(folder) / "missing.log"),
                             {"starts": [], "classic_interface": []})
        self.assertEqual(timings["starts"], [{"outcome": "ok", "splash_shown": 0.3,
                                              "workspace_imported": 1.2,
                                              "interface_ready": 1.6}])
        self.assertEqual(timings["classic_interface"],
                         [{"outcome": "ok", "seconds": 4.2},
                          {"outcome": "failed", "error": "ImportError: x"}])


class OnFirstUseTests(unittest.TestCase):
    def test_a_name_is_the_module_s_own(self):
        import json as module

        from lazy_module import OnFirstUse

        proxy = OnFirstUse("json")
        self.assertIs(proxy.dumps, module.dumps)
        self.assertIn("json", repr(proxy))

    def test_a_patch_of_the_module_is_what_the_workspace_calls(self):
        import analysis_runs
        import workspace_methods

        sentinel = object()
        with mock.patch.object(analysis_runs, "run_alpha", sentinel):
            self.assertIs(workspace_methods.runs.run_alpha, sentinel)
        self.assertIs(workspace_methods.runs.run_alpha, analysis_runs.run_alpha)

    def test_introspection_does_not_import(self):
        from lazy_module import OnFirstUse

        proxy = OnFirstUse("sai_no_such_module")
        self.assertFalse(hasattr(proxy, "__wrapped__"))
        self.assertIn("sai_no_such_module", repr(proxy))
        with self.assertRaises(ModuleNotFoundError):
            proxy.anything


class ClassicOnFirstOpenTests(unittest.TestCase):
    """The program as the launcher starts it (``Program``): the workspace,
    and the classic interface built by the first click on *Classic
    interface*."""

    def program(self) -> Program:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        program = Program(Path(folder.name))
        self.addCleanup(program.close)
        return program

    def test_the_first_open_builds_the_classic_interface_beside_the_workspace(self):
        from workspace_shell import EXAMPLES

        program = self.program()
        app, page = program.app, program.page
        self.assertTrue(program.in_workspace)
        self.assertIsNotNone(app.bridge.load_classic)
        self.assertIsNone(app.bridge.current_dataset, "no classic interface yet")
        asyncio.run(app.load_path(str(EXAMPLES / "sample_paired.csv")))

        program.click("nav-classic")
        self.assertFalse(program.in_workspace)
        self.assertIn(e2e.CLASSIC_BANNER, program.names())
        self.assertIsNone(app.bridge.load_classic, "built once")
        self.assertEqual((page.padding, page.bgcolor), (14, "#F5F7FC"), "the classic look")
        self.assertEqual(page.on_resize.__name__, "resize_navigation")
        classic_root = page.controls[0]
        # The dataset opened in the workspace went to the classic interface.
        df, _ = app.bridge.current_dataset()
        self.assertTrue(df.equals(app.session.df))
        self.assertTrue(program.has_text("sample_paired.csv"))
        self.assertNotIn(english("classic.loading"), [app.status_text.value])

        # Its Home leads back to the same workspace; the next click shows
        # the same classic interface (nothing is built again).
        program.press(e2e.CLASSIC_OPEN_WORKSPACE)
        self.assertTrue(program.in_workspace)
        self.assertIs(program.app, app)
        self.assertIs(page.controls[0], app.root)
        self.assertEqual(page.padding, 0, "the workspace look")
        program.click("nav-classic")
        self.assertIs(page.controls[0], classic_root)

    def test_the_workspace_keeps_its_look_while_the_classic_interface_is_built(self):
        import research_app

        program = self.program()
        app, page = program.app, program.page
        before = research_app.page_look(page)
        keyboard = page.on_keyboard_event
        seen = []
        update = page.update

        def drawn():
            """What the client draws (a resize handler is only 'there')."""
            return {name: getattr(page, name, None) for name in DRAWN}

        drawn_before = drawn()

        def recording(*controls):
            seen.append((page.controls[0] is app.root, drawn()))
            update(*controls)

        page.update = recording
        self.assertTrue(asyncio.run(app.bridge.load_classic()))
        page.update = update
        self.assertTrue(seen, "the status line said so")
        # The build updates the page (the survey screens, the navigation):
        # each time with the workspace on screen in its own look.
        self.assertGreater(len(seen), 2)
        self.assertTrue(all(shown and look == drawn_before for shown, look in seen), seen)
        self.assertEqual(research_app.page_look(page), before)
        self.assertIs(page.on_keyboard_event, keyboard)
        self.assertIs(page.controls[0], app.root)
        self.assertEqual(app.status_text.value, "", "the loading text is not left behind")

    def test_the_classic_interface_built_later_follows_the_workspace_language(self):
        program = self.program()
        program.app.set_language("lv")
        program.click("nav-classic")
        self.assertFalse(program.in_workspace)
        self.assertIn("Atvērt pētījumu darba vidi", program.names())
        self.assertEqual(app_preferences.load_preferences().language, "lv")

    def test_the_import_page_s_classic_survey_import_builds_it_first(self):
        program = self.program()
        app, page = program.app, program.page
        app.bridge.open_classic("survey")
        handler, args, kwargs = page.tasks[-1]
        asyncio.run(handler(*args, **kwargs))
        self.assertFalse(program.in_workspace)
        self.assertIsNone(app.bridge.load_classic)


class ClassicBuildFailureTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for patch in (mock.patch.dict(os.environ, {"SRA_DATA_DIR": str(self.root), "SRA_UI": "",
                                                   "SRA_LOG_DIR": str(self.root / "logs")}),
                      mock.patch.object(app_preferences, "preferences_path",
                                        lambda: self.root / "home" / "preferences.json")):
            patch.start()
            self.addCleanup(patch.stop)

    def workspace(self, import_classic):
        import workspace_boot
        from flet.controls.context import _context_page

        page = FakePage(1440)
        token = _context_page.set(page)
        self.addCleanup(_context_page.reset, token)
        app = workspace_boot.build(page, import_classic=import_classic)
        app.mount()
        self.addCleanup(app.projects.close, clear=False)
        return app, page

    def test_a_failed_build_leaves_the_workspace_and_says_why_in_startup_log(self):
        calls = []

        def broken():
            calls.append(True)
            raise ImportError("synthetic missing DLL")

        app, page = self.workspace(broken)
        self.assertFalse(asyncio.run(app.bridge.load_classic()))
        self.assertIs(page.controls[0], app.root)
        self.assertEqual(app.status_text.value, english("classic.failed"))
        record = json.loads((self.root / "logs" / "startup.log")
                            .read_text(encoding="utf-8").splitlines()[-1])
        self.assertEqual((record["event"], record["outcome"]), ("classic_interface", "failed"))
        self.assertIn("synthetic missing DLL", record["error"])
        # The next click tries again, once; the workspace is still shown.
        asyncio.run(app.return_to_classic(SimpleNamespace()))
        self.assertEqual(len(calls), 2)
        self.assertIs(page.controls[0], app.root)
        self.assertIsNotNone(app.bridge.load_classic)

    def test_two_quick_clicks_build_one_classic_interface(self):
        import importlib

        calls = []

        def counting():
            calls.append(True)
            return importlib.import_module("research_app")

        app, page = self.workspace(counting)

        async def both():
            return await asyncio.gather(app.bridge.load_classic(), app.bridge.load_classic())

        self.assertEqual(asyncio.run(both()), [True, True])
        self.assertEqual(len(calls), 1)
        self.assertIs(page.controls[0], app.root)
        record = json.loads((self.root / "logs" / "startup.log")
                            .read_text(encoding="utf-8").splitlines()[-1])
        self.assertEqual((record["event"], record["outcome"]), ("classic_interface", "ok"))
        self.assertGreaterEqual(record["seconds"], 0)


def wide(columns: int, rows: int = 30, seed: int = 21):
    """A synthetic file of ``columns`` numeric variables var_000, var_001, …"""
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(seed)
    return pd.DataFrame({f"var_{i:03d}": np.round(rng.normal(0, 1, size=rows), 3)
                         for i in range(columns)})


class DataPageInPagesTests(unittest.TestCase):
    """SAI Phase 6 (D21): the two views of the Data page that grow with the
    data are built only while shown; a dataset with more than 50 variables
    shows its dictionary 50 rows at a time, with a search, and its preview
    50 columns at a time. No level is set by a page or a search: the bulk
    confirmation still needs its tick, and covers every variable."""

    def workspace(self, columns: int, language: str = "en"):
        from workspace_harness import Workspace

        ws = Workspace(language=language)
        self.addCleanup(ws.close)
        ws.app.session.set_dataset(wide(columns), f"wide_{columns}.csv")
        ws.app.navigate("data")
        return ws

    @staticmethod
    def rows(ws) -> list[str]:
        return [c.data.removeprefix("level-") for c in ws.find_all("level-")]

    @staticmethod
    def text(ws, data: str) -> str:
        return ws.find(data).value

    def test_up_to_fifty_variables_are_one_table_without_pages(self):
        ws = self.workspace(50)
        self.assertEqual(self.rows(ws), [f"var_{i:03d}" for i in range(50)])
        for data in ("data-dictionary-search", "data-dictionary-range", "data-dictionary-next",
                     "data-accept-all-pages"):
            self.assertEqual(ws.find_all(data), [], data)

    def test_more_than_fifty_variables_are_shown_fifty_at_a_time(self):
        ws = self.workspace(120)
        self.assertEqual(self.rows(ws), [f"var_{i:03d}" for i in range(50)])
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Variables 1–50 of 120")
        self.assertEqual(self.text(ws, "data-dictionary-page"), "Page 1 of 3")
        self.assertTrue(ws.find("data-dictionary-previous").disabled)
        ws.click("data-dictionary-next")
        self.assertEqual(self.rows(ws), [f"var_{i:03d}" for i in range(50, 100)])
        # The buttons are below the rows: the page goes back up to the
        # dictionary, to read the new page from its first row.
        handler, args, _ = ws.page.tasks[-1]
        self.assertEqual((handler.__name__, args), ("_scroll_to_key", ("data-variables",)))
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Variables 51–100 of 120")
        ws.click("data-dictionary-next")
        self.assertEqual(self.rows(ws), [f"var_{i:03d}" for i in range(100, 120)])
        self.assertEqual(self.text(ws, "data-dictionary-page"), "Page 3 of 3")
        self.assertTrue(ws.find("data-dictionary-next").disabled)
        ws.click("data-dictionary-previous")
        self.assertEqual(self.rows(ws)[0], "var_050")

    def test_the_pages_are_below_the_rows_and_the_search_above_them(self):
        ws = self.workspace(120)
        order = [c.data for c in ws.controls(ws.find("data-view-variables-panel"))
                 if c.data in ("data-accept-confirm", "data-dictionary-search", "data-dictionary",
                               "data-dictionary-next")]
        self.assertEqual(order, ["data-accept-confirm", "data-dictionary-search",
                                 "data-dictionary", "data-dictionary-next"])

    def test_the_search_finds_names_patterns_and_ranges(self):
        ws = self.workspace(120)
        ws.click("data-dictionary-next")
        ws.type("data-dictionary-search", "var_07*")
        self.assertEqual(self.rows(ws), [f"var_{i:03d}" for i in range(70, 80)])
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Found 10 of 120; showing 1–10")
        ws.type("data-dictionary-search", "var_010..var_060")
        self.assertEqual(self.rows(ws), [f"var_{i:03d}" for i in range(10, 60)])
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Found 51 of 120; showing 1–50")
        ws.type("data-dictionary-search", "nothing")
        self.assertEqual(self.rows(ws), [])
        self.assertEqual(self.text(ws, "data-dictionary-range"), "No variable matches “nothing”.")
        ws.type("data-dictionary-search", "")
        self.assertEqual(self.rows(ws)[:1], ["var_000"])
        # The field keeps its place (and the keyboard) across the re-renders.
        self.assertEqual(ws.find("data-dictionary-search").key, "data-dictionary-search")

    def test_a_level_chosen_on_another_page_is_that_variable_s(self):
        ws = self.workspace(120)
        ws.click("data-dictionary-next")
        ws.choose("level-var_075", "nominal")
        session = ws.app.session
        self.assertEqual(session.level("var_075"), "nominal")
        self.assertEqual([n for n, v in session.variables.items() if v.confirmed != "unknown"],
                         ["var_075"])

    def test_the_bulk_confirmation_needs_its_tick_and_covers_every_page(self):
        ws = self.workspace(120)
        session = ws.app.session
        self.assertTrue(ws.find("data-accept").disabled, "not before the tick")
        self.assertEqual(self.text(ws, "data-accept-all-pages"),
                         T["data.dict.accept_all_pages"][0])
        ws.check("data-accept-confirm", True)
        ws.click("data-accept")
        self.assertEqual(session.pending_levels(), 0)
        self.assertEqual({n: v.confirmed for n, v in session.variables.items()},
                         {n: v.suggested for n, v in session.variables.items()})

    def test_the_review_step_shows_the_page_of_the_first_level_to_confirm(self):
        ws = self.workspace(120)
        session = ws.app.session
        for name in list(session.variables)[:60]:
            session.confirm_level(name, "scale", "data")
        ws.app.render()
        # On page 1 every level is confirmed: the next step leads to page 2.
        ws.click("data-next-levels")
        self.assertEqual(self.rows(ws)[0], "var_050")
        self.assertEqual(ws.find_all("data-next-levels"), [], "the first one is shown")
        # From another view, too, and with a search that hides it.
        ws.type("data-dictionary-search", "var_00*")
        self.assertTrue(ws.find_all("data-next-levels"))
        ws.segment("data-view", "data-view-export")
        ws.click("data-next-levels")
        self.assertEqual((ws.app.pages["data"].view, self.rows(ws)[0]), ("variables", "var_050"))
        self.assertEqual(ws.find("data-dictionary-search").value, "")
        # The journey strip's and the context bar's way in (open_section).
        ws.click("data-dictionary-previous")
        ws.app.navigate("analyze")
        ws.app.navigate("data", section="variables")
        self.assertEqual(self.rows(ws)[0], "var_050")

    def test_the_two_growing_views_are_built_only_while_shown(self):
        counts = {}
        for columns in (120, 300):
            ws = self.workspace(columns)
            panel = ws.find("data-view-preview-panel")
            self.assertEqual(ws.controls(panel), [panel], "no preview while Variables is shown")
            counts[columns] = len(ws.controls())
            ws.segment("data-view", "data-view-preview")
            panel = ws.find("data-view-variables-panel")
            self.assertEqual(ws.controls(panel), [panel], "no dictionary while Preview is shown")
            self.assertEqual(ws.find_all("level-"), [])
        # The page no longer grows with the number of variables.
        self.assertEqual(counts[120], counts[300])
        self.assertLess(counts[300], 2_000)

    def test_the_preview_shows_fifty_columns_at_a_time(self):
        import flet as ft

        from workspace_shell import _cell

        ws = self.workspace(120)
        frame = ws.app.session.df
        ws.segment("data-view", "data-view-preview")

        def table():
            card = ws.find("data-preview")
            return next(c for c in ws.controls(card) if isinstance(c, ft.DataTable))

        self.assertEqual([c.label.value for c in table().columns],
                         [f"var_{i:03d}" for i in range(50)])
        self.assertEqual(self.text(ws, "data-preview-range"), "Columns 1–50 of 120")
        ws.click("data-preview-next")
        ws.click("data-preview-next")
        self.assertEqual(self.text(ws, "data-preview-range"), "Columns 101–120 of 120")
        self.assertTrue(ws.find("data-preview-next").disabled)
        shown = table()
        self.assertEqual(shown.columns[0].label.value, "var_100")
        self.assertEqual(len(shown.rows), min(12, len(frame)))
        self.assertEqual(shown.rows[0].cells[0].content.value, _cell(frame.iloc[0, 100]))

    def test_another_dataset_opens_at_the_first_page_without_a_search(self):
        ws = self.workspace(120)
        ws.click("data-dictionary-next")
        ws.type("data-dictionary-search", "var_1*")
        ws.app.session.set_dataset(wide(130, seed=22), "wide_130.csv")
        ws.app.render()
        page = ws.app.pages["data"]
        self.assertEqual((page.dictionary_page, page.dictionary_query, page.preview_page),
                         (0, "", 0))
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Variables 1–50 of 130")

    def test_the_pages_speak_latvian_and_russian(self):
        for language, expected in (("lv", "Mainīgie 1–50 no 120"),
                                   ("ru", "Переменные 1–50 из 120")):
            with self.subTest(language=language):
                ws = self.workspace(120, language)
                self.assertEqual(self.text(ws, "data-dictionary-range"), expected)


if __name__ == "__main__":
    unittest.main()
