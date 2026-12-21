"""SAI Phase 6 (D20): the research workspace starts without the classic
interface (``workspace_boot``), which is imported and built the first time
it is opened; the workspace imports the analysis and chart modules when they
are first used (``lazy_module``). The numbers are not touched: the same
functions run."""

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


if __name__ == "__main__":
    unittest.main()
