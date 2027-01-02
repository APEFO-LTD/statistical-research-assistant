"""SAI Phase 6 (D20): the research workspace starts without the classic
interface (``workspace_boot``), which is imported and built the first time
it is opened; the workspace imports the analysis and chart modules when they
are first used (``lazy_module``). The numbers are not touched: the same
functions run. D21: the Data page builds only the view shown of its two
growing views, and shows a long dictionary and a wide preview in pages.
D24: a result's Tables view is built only while it is shown. D26: the
long list of verified estimates folded in it is built when the fold opens.
D28: an import compiles its number formats once and parses each distinct
text of a column once; what is read as a number, and how, is unchanged."""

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
import workspace_components as wc  # noqa: E402
from workspace_components import label_of  # noqa: E402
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
                     "data-accept-all-pages", "data-dictionary-filter"):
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
        # D23: the bulk confirmation is in the bar below the page while a
        # level is left; above the rows, the line that says where it is.
        order = [c.data for c in ws.controls(ws.find("data-view-variables-panel"))
                 if c.data in ("data-accept-pinned", "data-dictionary-search", "data-dictionary",
                               "data-dictionary-next")]
        self.assertEqual(order, ["data-accept-pinned", "data-dictionary-search",
                                 "data-dictionary", "data-dictionary-next"])
        self.assertIn(ws.find("data-accept-confirm"), ws.controls(ws.find("data-accept-bar")))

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

    def test_the_review_step_lists_the_levels_still_to_confirm(self):
        # D21 showed the page of the first level to confirm; D22 shows the
        # "To confirm" filter instead, so the levels to confirm are together.
        ws = self.workspace(120)
        session = ws.app.session
        for name in list(session.variables)[:60]:
            session.confirm_level(name, "scale", "data")
        ws.app.render()
        # On page 1 every level is confirmed: the next step lists the others.
        ws.click("data-next-levels")
        self.assertEqual(self.rows(ws), [f"var_{i:03d}" for i in range(60, 110)])
        self.assertEqual(wc.chosen(ws.find("data-dictionary-filter")), "pending")
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Found 60 of 120; showing 1–50")
        self.assertEqual(ws.find_all("data-next-levels"), [], "the first one is shown")
        # From another view, too, and with a search that hides it.
        ws.type("data-dictionary-search", "var_00*")
        self.assertTrue(ws.find_all("data-next-levels"))
        ws.segment("data-view", "data-view-export")
        ws.click("data-next-levels")
        self.assertEqual((ws.app.pages["data"].view, self.rows(ws)[0]), ("variables", "var_060"))
        self.assertEqual(ws.find("data-dictionary-search").value, "")
        # The journey strip's and the context bar's way in (open_section).
        ws.segment("data-dictionary-filter", "all")
        ws.app.navigate("analyze")
        ws.app.navigate("data", section="variables")
        self.assertEqual(self.rows(ws)[0], "var_060")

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


def mixed(columns: int = 120, rows: int = 40, seed: int = 1):
    """Synthetic data with the facts the dictionary's filters list: columns
    3, 13, … are stored as text; 0, 7, 14, … miss 5 of 40 values (12.5%);
    11 and 22 miss 2 of 40 (5%, not over 5%)."""
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(seed)
    frame = {}
    for i in range(columns):
        values = np.round(rng.normal(0, 1, size=rows), 3).astype(object)
        if i % 10 == 3:
            values = np.array([f"t{int(v * 10)}" for v in rng.normal(0, 1, size=rows)],
                              dtype=object)
        if i % 7 == 0:
            values[:5] = None
        elif i in (11, 22):
            values[:2] = None
        frame[f"var_{i:03d}"] = values
    return pd.DataFrame(frame)


class DictionaryFilterTests(unittest.TestCase):
    """SAI Phase 6 (D22): a dictionary in pages has filters above its rows,
    each with how many variables it lists: All, To confirm, Numbers, Text
    and Missing over 5%. They are facts of the file and what is still to
    confirm, never a measurement level; no filter sets a level, and the bulk
    confirmation still covers every variable."""

    TEXT = [f"var_{i:03d}" for i in range(120) if i % 10 == 3]
    MISSING = [f"var_{i:03d}" for i in range(120) if i % 7 == 0]

    def workspace(self, language: str = "en", data=None):
        from workspace_harness import Workspace

        ws = Workspace(language=language)
        self.addCleanup(ws.close)
        ws.app.session.set_dataset(mixed() if data is None else data, "mixed_120.csv")
        ws.app.navigate("data")
        return ws

    rows = staticmethod(DataPageInPagesTests.rows)
    text = staticmethod(DataPageInPagesTests.text)

    @staticmethod
    def labels(ws) -> list[str]:
        return [button.content for button in ws.find("data-dictionary-filter").controls]

    def test_the_filters_list_facts_of_the_file_with_their_counts(self):
        ws = self.workspace()
        self.assertEqual(self.labels(ws), ["All (120)", "To confirm (120)", "Numbers (108)",
                                           "Text (12)", "Missing over 5% (18)"])
        self.assertEqual(wc.chosen(ws.find("data-dictionary-filter")), "all")
        ws.segment("data-dictionary-filter", "text")
        self.assertEqual(self.rows(ws), self.TEXT)
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Found 12 of 120; showing 1–12")
        ws.segment("data-dictionary-filter", "missing")
        self.assertEqual(self.rows(ws), self.MISSING)
        self.assertNotIn("var_011", self.rows(ws), "5% is not over 5%")
        ws.segment("data-dictionary-filter", "number")
        numbers = [name for name in ws.app.session.variables if name not in self.TEXT]
        self.assertEqual(self.rows(ws), numbers[:50])
        ws.click("data-dictionary-next")
        self.assertEqual(self.rows(ws), numbers[50:100])
        self.assertEqual(self.text(ws, "data-dictionary-range"),
                         "Found 108 of 120; showing 51–100")
        ws.segment("data-dictionary-filter", "all")
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Variables 1–50 of 120")

    def test_to_confirm_keeps_the_rows_it_listed_while_they_are_confirmed(self):
        ws = self.workspace()
        ws.segment("data-dictionary-filter", "pending")
        self.assertEqual(self.text(ws, "data-dictionary-filter-note"),
                         T["data.dict.filter.pending_note"][0])
        first = self.rows(ws)
        for name in first[:3]:
            ws.choose(f"level-{name}", "scale")
        ws.app.render()
        # The rows stay where they were; the count says what is left.
        self.assertEqual(self.rows(ws), first)
        self.assertEqual(self.labels(ws)[1], "To confirm (117)")
        # The next page starts where the first ended: no row is skipped.
        ws.click("data-dictionary-next")
        self.assertEqual(self.rows(ws)[0], "var_050")
        # Chosen again, the filter lists what is still to confirm.
        ws.segment("data-dictionary-filter", "pending")
        self.assertEqual(self.rows(ws)[:2], ["var_003", "var_004"])
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Found 117 of 120; showing 1–50")

    def test_to_confirm_lists_a_variable_added_while_it_is_chosen(self):
        # A new version of the same data (a score, prepared columns) keeps
        # the view and the filter; the new variable waits for its level and
        # is in the list without choosing the filter again.
        ws = self.workspace()
        session = ws.app.session
        ws.segment("data-dictionary-filter", "pending")
        for name in list(session.variables):
            session.confirm_level(name, "scale", "data")
        frame = session.df.copy()
        frame["score_new"] = 1.0
        session.add_prepared_columns(frame, [{"kind": "test", "params": {},
                                              "output_columns": ["score_new"]}])
        ws.app.render()
        self.assertEqual(wc.chosen(ws.find("data-dictionary-filter")), "pending")
        self.assertEqual(self.labels(ws)[1], "To confirm (1)")
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Found 121 of 121; showing 1–50")
        ws.click("data-dictionary-next")
        ws.click("data-dictionary-next")
        self.assertEqual(self.rows(ws)[-1], "score_new")
        self.assertEqual(ws.find_all("data-next-levels"), [], "it is shown")
        # From page 1, the next step's way to it lists it alone.
        ws.click("data-dictionary-previous")
        ws.click("data-dictionary-previous")
        ws.click("data-next-levels")
        self.assertEqual(self.rows(ws), ["score_new"])

    def test_the_search_looks_within_the_filter(self):
        ws = self.workspace()
        ws.segment("data-dictionary-filter", "text")
        ws.type("data-dictionary-search", "var_0*")
        self.assertEqual(self.rows(ws), self.TEXT[:10])
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Found 10 of 120; showing 1–10")
        # A range keeps the data's order.
        ws.type("data-dictionary-search", "var_000..var_050")
        self.assertEqual(self.rows(ws), ["var_003", "var_013", "var_023", "var_033", "var_043"])
        ws.type("data-dictionary-search", "")
        ws.segment("data-dictionary-filter", "missing")
        ws.type("data-dictionary-search", "var_003")
        self.assertEqual(self.rows(ws), [])
        self.assertEqual(self.text(ws, "data-dictionary-range"), "No variable matches “var_003”.")

    def test_a_filter_that_lists_nothing_says_so(self):
        ws = self.workspace(data=wide(120))          # numbers only
        self.assertEqual(self.labels(ws)[3], "Text (0)")
        ws.segment("data-dictionary-filter", "text")
        self.assertEqual(self.rows(ws), [])
        self.assertEqual(self.text(ws, "data-dictionary-range"), "No variable is in this list.")

    def test_no_filter_sets_a_level_and_the_bulk_confirmation_covers_all(self):
        ws = self.workspace()
        session = ws.app.session
        for key in ws.app.pages["data"].FILTERS:
            ws.segment("data-dictionary-filter", key)
        self.assertEqual(session.pending_levels(), 120)
        ws.segment("data-dictionary-filter", "text")
        self.assertTrue(ws.find("data-accept").disabled, "not before the tick")
        ws.check("data-accept-confirm", True)
        ws.click("data-accept")
        # Every suggestion is confirmed, on every page and whatever the
        # filter; a variable without a suggestion is left to the researcher.
        self.assertEqual({n: v.confirmed for n, v in session.variables.items()},
                         {n: v.suggested for n, v in session.variables.items()})
        self.assertNotEqual(session.level("var_000"), "unknown")
        self.assertEqual(session.pending_levels(), sum(
            1 for v in session.variables.values() if v.suggested == "unknown"))

    def test_another_dataset_opens_with_every_variable(self):
        ws = self.workspace()
        ws.segment("data-dictionary-filter", "pending")
        ws.app.session.set_dataset(mixed(130, seed=2), "mixed_130.csv")
        ws.app.render()
        page = ws.app.pages["data"]
        self.assertEqual((page.dictionary_filter, page.dictionary_pending), ("all", []))
        self.assertEqual(self.text(ws, "data-dictionary-range"), "Variables 1–50 of 130")

    def test_the_filters_speak_latvian_and_russian(self):
        for language, expected in (
                ("lv", ["Visi (120)", "Jāapstiprina (120)", "Skaitļi (108)", "Teksts (12)",
                        "Trūkst vairāk nekā 5 % (18)"]),
                ("ru", ["Все (120)", "Ждут подтверждения (120)", "Числа (108)", "Текст (12)",
                        "Пропусков больше 5 % (18)"])):
            with self.subTest(language=language):
                self.assertEqual(self.labels(self.workspace(language)), expected)


class BulkConfirmationInViewTests(unittest.TestCase):
    """SAI Phase 6 (D23): in a dictionary in pages, while a level is still
    to confirm, the bulk confirmation is in a bar below the page, which
    stays in view while the rows are read. The same tick, button and texts:
    the button still needs the tick and still covers every variable. Up to
    50 variables it stays above the rows."""

    BLOCK = ("data-accept-confirm", "data-accept", "data-accept-reason")

    def workspace(self, columns: int = 120, language: str = "en"):
        from workspace_harness import Workspace

        ws = Workspace(language=language)
        self.addCleanup(ws.close)
        ws.app.session.set_dataset(wide(columns), f"wide_{columns}.csv")
        ws.app.navigate("data")
        return ws

    @staticmethod
    def bar(ws):
        found = ws.find_all("data-accept-bar")
        return found[0] if found else None

    def in_bar(self, ws) -> list:
        return [c.data for c in ws.controls(self.bar(ws)) if c.data in self.BLOCK]

    def test_up_to_fifty_variables_it_stays_above_the_rows(self):
        ws = self.workspace(50)
        self.assertIsNone(self.bar(ws))
        self.assertEqual(ws.find_all("data-accept-pinned"), [])
        panel = ws.controls(ws.find("data-view-variables-panel"))
        self.assertIn(ws.find("data-accept-confirm"), panel)

    def test_in_pages_it_is_in_the_bar_below_the_page_on_every_page(self):
        ws = self.workspace(120)
        self.assertEqual(self.in_bar(ws), list(self.BLOCK))
        self.assertIn(self.bar(ws), ws.controls(ws.find("workspace-footer")))
        # Above the rows: the explanation, and where the tick and button are.
        self.assertEqual(self.text(ws, "data-accept-pinned"), T["data.accept_pinned"][0])
        self.assertEqual(self.text(ws, "data-accept-all-pages"), T["data.dict.accept_all_pages"][0])
        panel = ws.find("data-view-variables-panel")
        self.assertFalse([c for c in ws.controls(panel) if c.data in self.BLOCK])
        # A page, a filter and a search keep it; another view has none.
        ws.click("data-dictionary-next")
        ws.segment("data-dictionary-filter", "pending")
        ws.type("data-dictionary-search", "var_1*")
        self.assertEqual(self.in_bar(ws), list(self.BLOCK))
        ws.segment("data-view", "data-view-scales")
        self.assertIsNone(self.bar(ws))
        ws.segment("data-view", "data-view-variables")
        self.assertIsNotNone(self.bar(ws))

    def test_the_bar_needs_its_tick_and_covers_every_page(self):
        ws = self.workspace(120)
        session = ws.app.session
        ws.click("data-dictionary-next")
        self.assertTrue(ws.find("data-accept").disabled, "not before the tick")
        self.assertEqual(self.text(ws, "data-accept-reason"), T["data.accept_tick_first"][0])
        ws.check("data-accept-confirm", True)
        self.assertFalse(ws.find("data-accept").disabled)
        ws.click("data-accept")
        self.assertEqual(session.pending_levels(), 0)
        self.assertEqual({n: v.confirmed for n, v in session.variables.items()},
                         {n: v.suggested for n, v in session.variables.items()})
        # The page goes back to its top, where the next step is, and the
        # keyboard focus to its button: the one it was on is gone.
        handler, args, _ = ws.page.tasks[-1]
        self.assertEqual((handler.__name__, args), ("_scroll_to_key", ("data-top",)))
        self.assertEqual(ws.page.focus_requests()[-1].data, "data-next-analyze")
        # Nothing is left to confirm: no bar, and the card says so.
        self.assertIsNone(self.bar(ws))
        self.assertEqual(self.text(ws, "data-accept-reason"), T["data.accept_none_left"][0])
        self.assertIn(ws.find("data-accept-confirm"),
                      ws.controls(ws.find("data-view-variables-panel")))

    def test_the_last_level_confirmed_by_hand_takes_the_bar_away(self):
        ws = self.workspace(120)
        session = ws.app.session
        for name in list(session.variables)[1:]:
            session.confirm_level(name, "scale", "data")
        ws.app.render()
        self.assertIsNotNone(self.bar(ws), "one level is left")
        ws.choose("level-var_000", "scale")
        self.assertIsNone(self.bar(ws))
        self.assertEqual(self.text(ws, "data-accept-reason"), T["data.accept_none_left"][0])
        # Set back to "Not confirmed", a level brings the bar back.
        ws.choose("level-var_001", "unknown")
        self.assertEqual(self.in_bar(ws), list(self.BLOCK))

    def test_the_bar_is_above_the_project_s_next_step(self):
        ws = self.workspace(120)
        ws.app.projects.create("Fictional bulk confirmation")
        ws.app.navigate("data")
        footer = ws.find("workspace-footer")
        order = [c.data for c in ws.controls(footer)
                 if c.data in ("data-accept-bar", "footer-next-action")]
        self.assertEqual(order, ["data-accept-bar", "footer-next-action"])

    def test_the_bar_speaks_latvian_and_russian(self):
        for language, index in (("lv", 1), ("ru", 2)):
            with self.subTest(language=language):
                ws = self.workspace(120, language)
                self.assertEqual(self.text(ws, "data-accept-pinned"),
                                 T["data.accept_pinned"][index])
                self.assertEqual(label_of(ws.find("data-accept-confirm")),
                                 T["data.accept_confirm"][index])

    text = staticmethod(DataPageInPagesTests.text)



class ResultTablesWhileShownTests(unittest.TestCase):
    """SAI Phase 6 (D24): a result's Tables view grows with the result (an
    item analysis of 20 items: 3,258 of the page's 3,651 controls) and is
    built only while it is shown. The other views, and the interpretation,
    the AI panel and the exports below them, are built in every view."""

    def workspace(self, presentation: str = "standard"):
        from workspace_harness import Workspace

        ws = Workspace()
        self.addCleanup(ws.close)
        ws.app.set_presentation(presentation, announce=False)
        ws.run(ws.app.load_sample("sample_scale.csv"))
        ws.app.session.confirm_level("stress_q1", "ordinal")
        ws.app.session.confirm_level("group", "nominal")
        ws.run(ws.app.pages["analyze"]._execute(
            "groups", {"outcome": "stress_q1", "group": "group"}, {}, {"independent": True}))
        self.assertEqual(ws.app.route, "results")
        return ws

    @staticmethod
    def tables(ws) -> list:
        import flet as ft

        return [c for c in ws.controls() if isinstance(c, ft.DataTable)]

    @staticmethod
    def cards(ws) -> list:
        return [c for c in ws.controls() if getattr(c, "data", None) == "result-table"]

    def test_the_tables_are_built_while_their_view_is_shown(self):
        ws = self.workspace()
        entry = ws.app.session.results[-1]
        report = entry.run.report
        self.assertEqual(ws.app.pages["results"].view, "summary")
        self.assertEqual((self.cards(ws), self.tables(ws)), ([], []))
        self.assertTrue(ws.find("result-view-tables"), "the view is still offered")
        ws.segment("result-view", "result-view-tables")
        self.assertEqual(len(self.cards(ws)), 1)
        self.assertTrue(ws.has_text(f"{entry.run.title}: verified estimates"))
        [table] = self.tables(ws)            # every verified estimate, one row each
        self.assertEqual([row.cells[0].content.value for row in table.rows],
                         [row.parameter for row in entry.run.evidence().rows])
        for name in ("summary", "checks", "report", "provenance"):
            ws.segment("result-view", f"result-view-{name}")
            self.assertEqual((self.cards(ws), self.tables(ws)), ([], []), name)
        # A view shows what was computed; nothing is computed again.
        self.assertEqual(len(ws.app.session.results), 1)
        self.assertIs(ws.app.session.results[-1].run, entry.run)
        self.assertEqual(entry.run.report, report)

    def test_the_expert_presentation_opens_a_new_result_at_its_tables(self):
        ws = self.workspace("expert")
        self.assertEqual(ws.app.pages["results"].view, "tables")
        self.assertEqual(len(self.cards(ws)), 1)
        self.assertTrue(self.tables(ws))

    def test_the_tables_view_names_the_checks_not_confirmed(self):
        ws = self.workspace()
        ws.segment("result-view", "result-view-tables")
        self.assertTrue(ws.find("result-view-unreviewed"))
        ws.click("result-view-unreviewed")       # a click shows them
        self.assertEqual(ws.app.pages["results"].view, "checks")
        self.assertEqual((self.cards(ws), self.tables(ws)), ([], []))
        self.assertTrue(ws.find("result-checks"))



class FoldedEstimatesWhenOpenTests(unittest.TestCase):
    """SAI Phase 6 (D26): the long list of verified estimates, folded above
    the method's own tables (D16), is built when its fold opens: 2,555 of the
    Tables view's 3,258 controls for a 20-item scale. While it is closed, its
    number, title and row count are shown."""

    def workspace(self):
        from test_sai_phase3 import run_item_diagnostics
        from workspace_harness import Workspace

        ws = Workspace()
        self.addCleanup(ws.close)
        entry = run_item_diagnostics(ws)          # opens the Tables view
        return ws, entry

    @staticmethod
    def fold(ws):
        import flet as ft

        return ws.find("result-estimates-folded", ft.ExpansionTile)

    def rows_in_fold(self, ws) -> list[list[str]]:
        import flet as ft

        return [[row.cells[0].content.value for row in table.rows]
                for table in ws.controls(self.fold(ws)) if isinstance(table, ft.DataTable)]

    def test_the_rows_are_built_when_the_fold_opens(self):
        ws, entry = self.workspace()
        run = entry.run
        rows = run.evidence().rows
        self.assertGreater(len(rows), 30)
        self.assertFalse(self.fold(ws).expanded)
        self.assertEqual(self.rows_in_fold(ws), [], "not built while folded")
        self.assertEqual(ws.find("result-estimates-count").value, f"{len(rows)} rows")
        self.assertTrue(ws.has_text("Table 1"))
        self.assertTrue(ws.has_text(f"{run.title}: verified estimates"))
        ws.expand("result-estimates-folded")      # the page renders as it opens
        self.assertTrue(self.fold(ws).expanded)
        self.assertEqual(self.rows_in_fold(ws), [[row.parameter for row in rows]],
                         "every verified estimate, one row each, in order")
        ws.expand("result-estimates-folded", False)
        ws.app.render()
        self.assertFalse(self.fold(ws).expanded)
        self.assertEqual(self.rows_in_fold(ws), [])
        # Opening a fold computes nothing again.
        self.assertEqual(len(ws.app.session.results), 1)
        self.assertIs(ws.app.session.results[-1].run, run)

    def test_an_open_fold_stays_open_across_renders_and_views(self):
        ws, entry = self.workspace()
        count = len(entry.run.evidence().rows)
        ws.expand("result-estimates-folded")
        ws.app.render()
        ws.segment("result-view", "result-view-summary")
        ws.segment("result-view", "result-view-tables")
        self.assertTrue(self.fold(ws).expanded)
        self.assertEqual([len(rows) for rows in self.rows_in_fold(ws)], [count])

    def test_a_section_with_its_children_given_is_unchanged(self):
        import flet as ft
        from workspace_harness import Workspace

        ws = Workspace()
        self.addCleanup(ws.close)
        ui = ws.app.ui
        opened: set = set()
        built: list = []
        renders: list = []

        def build():
            built.append(1)
            return [ft.Text("row")]

        def section(**kwargs):
            return wc.expansion(ui, ft.Text("Section"), key="lazy", opened=opened,
                                on_open=lambda: renders.append("lazy"), **kwargs).content

        tile = section(build=build)
        self.assertEqual((tile.controls, built, tile.expanded), ([], [], False))
        tile.on_change(SimpleNamespace(control=tile, data=True))
        self.assertEqual((opened, renders), ({"lazy"}, ["lazy"]), "opening renders the page")
        tile = section(build=build)
        self.assertEqual(([c.value for c in tile.controls], tile.expanded), (["row"], True))
        tile.on_change(SimpleNamespace(control=tile, data=False))
        self.assertEqual((opened, renders), (set(), ["lazy"]), "closing renders nothing")
        # Without build: the children are built while closed and opening
        # renders nothing, as before D26.
        given = wc.expansion(ui, ft.Text("Section"), [ft.Text("child")], key="given",
                             opened=opened, on_open=lambda: renders.append("given")).content
        self.assertEqual([c.value for c in given.controls], ["child"])
        given.on_change(SimpleNamespace(control=given, data=True))
        self.assertEqual((opened, renders), ({"given"}, ["lazy"]))


class NumberConversionOnceTests(unittest.TestCase):
    """D28: a 20,000-row questionnaire took 4.8 s to read, 0.95 s now. The
    formats below are what the reader accepted before the change."""

    # The text, then the number read with the decimal style auto, dot, comma
    # (None: not read as a number).
    FORMATS = (
        ("3", 3.0, 3.0, 3.0),
        (" -12 ", -12.0, -12.0, -12.0),
        ("+0.5", 0.5, 0.5, None),
        ("1,5", 1.5, None, 1.5),
        ("1,234", None, 1234.0, 1.234),          # ambiguous unless a style is chosen
        ("1.234", 1.234, 1.234, 1234.0),
        ("1,234.5", 1234.5, 1234.5, None),
        ("1.234,5", 1234.5, None, 1234.5),
        ("12,000", None, 12000.0, 12.0),
        ("1\u00a0234,5", 1234.5, None, 1234.5),
        ("1\u202f234.5", 1234.5, 1234.5, None),
        ("1 234", 1234.0, 1234.0, 1234.0),
        ("-3,5e2", None, None, -350.0),
        ("2.5E-2", 0.025, 0.025, None),
        ("1e3", 1000.0, 1000.0, 1000.0),
        ("5%", None, None, None),                # percentages are never divided
        ("\u0663", 3.0, 3.0, 3.0),                # Arabic-Indic three
        ("1..2", None, None, None),
        ("x", None, None, None),
        ("", None, None, None),
    )

    def test_each_format_is_read_as_before(self):
        import data_loader

        for text, *expected in self.FORMATS:
            for style, number in zip(("auto", "dot", "comma"), expected):
                with self.subTest(text=text, style=style):
                    self.assertEqual(data_loader._numeric_value(text, style), number)

    def test_a_column_is_parsed_once_per_distinct_text(self):
        import pandas as pd
        import data_loader

        answers = ["1", "2", "3", "4", "5", "", None] * 300     # 2,100 cells, five texts
        frame = pd.DataFrame({"q1": pd.Series(answers, dtype=object)})
        with mock.patch.object(data_loader, "_numeric_value",
                               side_effect=data_loader._numeric_value) as parse:
            converted = data_loader._convert_numeric(frame, "auto", [])
        self.assertEqual(converted, ["q1"])
        self.assertEqual(parse.call_count, 5)       # it was 3,000: every answer, twice
        self.assertEqual(frame["q1"].isna().tolist(), [a in ("", None) for a in answers])
        self.assertEqual(frame["q1"].dropna().tolist(),
                         [float(a) for a in answers if a not in ("", None)])

    def test_blanks_codes_and_ambiguous_text_keep_their_places_and_warnings(self):
        import pandas as pd
        import data_loader

        frame = pd.DataFrame({
            "score": pd.Series(["", "1,5", None, "2,25", " "], dtype=object),
            "code": pd.Series(["001", "002", "", "003", "004"], dtype=object),
            "amount": pd.Series(["1,234", "2,345", "", "3,456", "1"], dtype=object),
            "grouped": pd.Series(["1,234", "2,345", "", "3,456", None], dtype=object),
        })
        warnings: list[str] = []
        converted = data_loader._convert_numeric(frame, "auto", warnings)
        self.assertEqual(converted, ["score"])
        self.assertEqual(frame["score"].isna().tolist(), [True, False, True, False, True])
        self.assertEqual(frame["score"].dropna().tolist(), [1.5, 2.25])
        self.assertEqual(frame["code"].tolist(), ["001", "002", "", "003", "004"])
        self.assertEqual(frame["amount"].tolist(), ["1,234", "2,345", "", "3,456", "1"])
        self.assertEqual(len(warnings), 3)
        self.assertIn("'code' has leading-zero codes", warnings[0])
        self.assertIn("'amount' has mixed or ambiguous numeric text", warnings[1])
        self.assertIn("'grouped' has ambiguous locale-formatted numbers", warnings[2])


if __name__ == "__main__":
    unittest.main()
