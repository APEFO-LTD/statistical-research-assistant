"""Stage 37 (issue #68): the flows of the packaged-program journeys
`startup-workspace` and `settings-language`, through the harness.

`tools/windows_gui_e2e.py` drives the real Windows program by the texts UI
Automation exposes. These tests start the program the way the launcher does
(``research_app.main``: no ``SRA_UI``, a data folder of its own, the
preferences file of earlier versions patched into it) and walk the same
flows, checking at each point that every text, button name, dropdown entry
and settings-file value the journey waits for is there, with the journey's
own texts and helpers. UI Automation reports every button as enabled, so
nothing here relies on a disabled state. Synthetic data only.
"""

from __future__ import annotations

import asyncio
import contextlib
import io
import json
import os
import re
from pathlib import Path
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

import flet as ft  # noqa: E402

import app_identity  # noqa: E402
import app_preferences  # noqa: E402
from test_stage368_acceptance import T, folder_of  # noqa: E402
import windows_gui_e2e as e2e  # noqa: E402  (imports nothing Windows-only)
from workspace_harness import FakePage, Workspace  # noqa: E402


class Program(Workspace):
    """The program as the launcher starts it, on a fake page: the research
    workspace, with the classic interface built the first time it is opened
    (SAI Phase 6), or the classic interface when it is the start interface
    (the harness otherwise builds the workspace alone). ``restart()`` is a
    new start on the same data folder."""

    def __init__(self, root: Path):
        self.root = Path(root)
        self.temp = None
        self._closed = False
        self.saved = []
        self._patches = [
            mock.patch.dict(os.environ, {"SRA_DATA_DIR": str(self.root), "SRA_UI": "",
                                         "SRA_LOG_DIR": str(self.root / "logs")}),
            mock.patch.object(app_preferences, "preferences_path",
                              lambda: self.root / "home" / "preferences.json"),
        ]
        for patch in self._patches:
            patch.start()
        self._start()

    def _start(self):
        """The launcher's start module (SAI Phase 6: ``workspace_boot``, the
        workspace without the classic interface, unless the classic
        interface is the start interface) and its ``main``."""
        import importlib

        import app
        from flet.controls.context import _context_page

        self.page = FakePage(1440)
        self._token = _context_page.set(self.page)
        start = importlib.import_module(app.start_module(app._settings()))
        asyncio.run(start.main(self.page))
        self._token_page = self.page

    @property
    def app(self):
        from workspace_shell import active_app

        return active_app()

    @property
    def in_workspace(self) -> bool:
        return getattr(self.page.controls[0], "data", None) == "workspace-root"

    def restart(self):
        self.stop()
        self._start()

    def stop(self):
        from flet.controls.context import _context_page

        app = self.app
        if app is not None:
            app.projects.close(clear=False)
        _context_page.reset(self._token)

    def close(self):
        if self._closed:
            return
        self._closed = True
        self.stop()
        import workspace_tokens

        workspace_tokens.apply_density(workspace_tokens.DEFAULT_DENSITY)
        for patch in reversed(self._patches):
            patch.stop()

    def names(self) -> list[str]:
        """Texts, button names and checkbox labels (what UI Automation lists)."""
        found = list(self.texts())
        for control in self.controls():
            content = getattr(control, "content", None)
            if isinstance(control, (ft.Button, ft.TextButton)):
                if isinstance(content, str):
                    found.append(content)
                elif isinstance(content, ft.Text) and isinstance(content.value, str):
                    found.append(content.value)
        return found

    def button(self, name: str):
        """The button UI Automation names ``name`` (its label)."""
        for control in self.controls():
            if isinstance(control, (ft.Button, ft.TextButton)):
                content = control.content
                label = content if isinstance(content, str) else getattr(content, "value", None)
                if label == name:
                    return control
        raise AssertionError(f"no button named {name!r}")

    def press(self, name: str):
        control = self.button(name)
        return self.dispatch(control.on_click, SimpleNamespace(control=control, data=None))

    def dropdown(self, label: str) -> ft.Dropdown:
        found = [c for c in self.controls() if isinstance(c, ft.Dropdown) and c.label == label]
        assert len(found) == 1, (label, found)
        return found[0]

    def pick(self, label: str, entry: str, *, current: str | None = None):
        """``gui.choose(label, entry, options=..., current=...)``: the entry
        named ``entry``, reached with the driver's keys in a model of the
        open menu (:func:`flutter_menu`) from the entry the field shows; the
        journey's ``current`` must be that entry."""
        field = self.dropdown(label)
        options = [o.text for o in field.options]
        shown = next((o.text for o in field.options if o.key == field.value), "")
        if current is not None:
            assert current == shown, (current, shown)
        keys = e2e.keyboard_keys(options, entry, current or "")
        assert flutter_menu(options, shown, keys) == entry, (shown, keys, entry)
        key = next(o.key for o in field.options if o.text == entry)
        field.value = key
        return self.dispatch(field.on_select, SimpleNamespace(control=field, data=key))


def flutter_menu(options: list[str], shown: str, keys: str) -> str:
    """The entry Enter picks in Flutter's DropdownMenu (material_ui 1.6.0)
    after ``keys``: a freshly built dropdown opens with the entry its field
    shows highlighted (none when empty); Down from none is the first entry,
    Up from none the last; both wrap round."""
    highlight = options.index(shown) if shown in options else None
    for key in re.findall(r"\{(DOWN|UP)\}", keys):
        if key == "DOWN":
            highlight = (-1 if highlight is None else highlight) + 1
        else:
            highlight = (0 if highlight is None else highlight) - 1
        highlight %= len(options)
    return shown if highlight is None else options[highlight]


class DropdownKeyboardTests(unittest.TestCase):
    """PR #79, startup-workspace on Windows: the field showed "Research
    workspace", UI Automation read '' and the driver pressed Down twice: the
    menu, opened on "Research workspace", wrapped round to it again."""

    def test_the_keys_counted_from_an_empty_field_miss_the_classic_interface(self):
        keys = e2e.keyboard_keys(e2e.START_OPTIONS, "Classic interface")
        self.assertEqual(keys, "{DOWN}{DOWN}")
        self.assertEqual(flutter_menu(e2e.START_OPTIONS, "Research workspace", keys),
                         "Research workspace")

    def test_the_keys_from_the_shown_entry_reach_it(self):
        for shown, wanted in (("Research workspace", "Classic interface"),
                              ("Classic interface", "Research workspace")):
            keys = e2e.keyboard_keys(e2e.START_OPTIONS, wanted, shown)
            self.assertEqual(flutter_menu(e2e.START_OPTIONS, shown, keys), wanted)
        # An empty field: Down from nothing (the variable dropdowns of the journeys).
        options = e2e.stage36_options()
        keys = e2e.keyboard_keys(options, e2e.option_label("UCLA", "scale"))
        self.assertEqual(flutter_menu(options, "", keys), e2e.option_label("UCLA", "scale"))


class LostClickGui:
    """A stand-in for windows_gui_e2e.Gui: the first click on the card is
    lost and leaves the window's system menu open (run 43894133123)."""

    def __init__(self, lose: int):
        self.lose, self.clicks, self.menu, self.form = lose, 0, False, False
        self.closed = 0

    def click(self, name=None, *, regex=None, control_type=None):
        self.clicks += 1
        if self.menu:
            self.menu = False            # a click while a menu is open only closes it
        elif self.clicks <= self.lose:
            self.menu = True
        else:
            self.form = True

    def query(self, name):
        return ["Outcome"] if self.form else []

    def system_menu_open(self):
        return self.menu

    def close_menus(self):
        self.closed += 1
        self.menu = False

    def find(self, name, timeout=15):
        if not self.form:
            raise e2e.StepFailure(f"not found on screen: {name!r} (any)")


class MethodFormTests(unittest.TestCase):
    def test_a_lost_click_on_the_method_card_is_repeated(self):
        gui = LostClickGui(lose=1)
        e2e.open_method_form(gui, "ANCOVA / general linear model", "Outcome", wait=0.1)
        self.assertTrue(gui.form)
        self.assertEqual((gui.clicks, gui.closed), (2, 1))

    def test_the_step_fails_where_the_form_never_opens(self):
        gui = LostClickGui(lose=5)
        with self.assertRaises(e2e.StepFailure):
            e2e.open_method_form(gui, "ANCOVA / general linear model", "Outcome", wait=0.1)


class StartupWorkspaceJourneyTests(unittest.TestCase):
    """Journey `startup-workspace`."""

    def test_the_normal_start_the_classic_interface_and_the_start_choice(self):
        with tempfile.TemporaryDirectory() as folder:
            program = Program(Path(folder))
            self.addCleanup(program.close)
            disk = folder_of(Path(folder))

            # A normal start opens the research workspace (no SRA_UI).
            self.assertTrue(program.in_workspace)
            self.assertIn(T("project.create"), program.names(), "the journey's ready text")
            self.assertNotIn(e2e.CLASSIC_BANNER, program.names())
            self.assertIn(e2e.stored_settings(disk).get("start_interface"), (None, "workspace"))
            self.assertEqual(e2e.settings_file(disk), Path(folder) / "settings.json")
            classic_item = program.find("nav-classic")
            self.assertEqual(classic_item.content.controls[-1].value, T("nav.classic"))

            # The classic interface is one click away, and its Home leads back.
            program.click("nav-classic")
            self.assertFalse(program.in_workspace)
            self.assertIn(e2e.CLASSIC_BANNER, program.names())
            program.press(e2e.CLASSIC_OPEN_WORKSPACE)
            self.assertTrue(program.in_workspace)
            self.assertIn(T("project.create"), program.names())

            # Settings: the classic interface as the start interface (the index
            # chip "Start" leads to it).
            program.app.navigate("settings")
            self.assertIn(T("settings.section.start"), [
                c.content.controls[-1].value for c in program.find_all("settings-jump-")])
            field = program.dropdown(T("settings.start_interface"))
            self.assertEqual([o.text for o in field.options], e2e.START_OPTIONS)
            program.pick(T("settings.start_interface"), T("settings.start.classic"),
                         current=T("settings.start.workspace"))
            self.assertEqual(e2e.stored_settings(disk)["start_interface"], "classic")

            # The next start opens the classic interface.
            program.restart()
            self.assertFalse(program.in_workspace)
            self.assertIn(e2e.CLASSIC_OPEN_WORKSPACE, program.names(), "the journey's ready text")
            self.assertIn(e2e.CLASSIC_BANNER, program.names())

            # The research workspace as the start interface again.
            program.press(e2e.CLASSIC_OPEN_WORKSPACE)
            program.app.navigate("settings")
            program.pick(T("settings.start_interface"), T("settings.start.workspace"),
                         current=T("settings.start.classic"))
            self.assertEqual(e2e.stored_settings(disk)["start_interface"], "workspace")
            program.restart()
            self.assertTrue(program.in_workspace)
            self.assertNotIn(e2e.CLASSIC_BANNER, program.names())


class SettingsLanguageJourneyTests(unittest.TestCase):
    """Journey `settings-language`."""

    def test_an_earlier_russian_preference_lv_after_a_restart_and_text_size(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            disk = folder_of(root)
            legacy = root / "home" / "preferences.json"
            legacy.parent.mkdir(parents=True)
            legacy.write_text(json.dumps(e2e.UPGRADE_PREFERENCES), encoding="utf-8")
            before = legacy.read_bytes()
            self.assertFalse(e2e.settings_file(disk).exists(), "this version never ran")

            program = Program(root)
            self.addCleanup(program.close)
            with mock.patch.object(app_preferences, "preferences_path", lambda: legacy):
                self.assertEqual(e2e.legacy_preferences(), legacy)

            # The program starts in Russian; the old file is unchanged.
            self.assertTrue(program.in_workspace)
            names = program.names()
            self.assertIn(e2e.text_in("ru", "project.create"), names, "the journey's ready text")
            self.assertIn(e2e.text_in("ru", "nav.analyze"), names)
            self.assertEqual(e2e.stored_settings(disk)["language"], "ru")
            self.assertEqual(legacy.read_bytes(), before)

            # The top bar offers EN and LV only (buttons named by their code).
            quick = {code: code.upper() in names for code in ("en", "lv", "ru")}
            self.assertEqual(quick, {"en": True, "lv": True, "ru": False})

            # Settings show Russian.
            program.click("nav-settings")
            self.assertIn(e2e.text_in("ru", "settings.section.language"), [
                c.content.controls[-1].value for c in program.find_all("settings-jump-")])
            self.assertIn(e2e.text_in("ru", "settings.language_note"), program.names())
            field = program.dropdown(e2e.text_in("ru", "settings.language"))
            shown = next(o.text for o in field.options if o.key == field.value)
            self.assertEqual(shown, "Русский")
            self.assertEqual([o.text for o in field.options], e2e.LANGUAGE_OPTIONS)

            # LV in the top bar: still on Settings, now in Latvian, saved.
            program.press("LV")
            self.assertEqual(program.app.route, "settings")
            self.assertIn(e2e.text_in("lv", "settings.language_note"), program.names())
            self.assertEqual(e2e.stored_settings(disk)["language"], "lv")

            # After a restart: Latvian.
            program.restart()
            names = program.names()
            self.assertIn(e2e.text_in("lv", "project.create"), names)
            self.assertIn(e2e.text_in("lv", "nav.analyze"), names)

            # Text size 125 %: the label above the sizes is larger (the index
            # chip the journey clicks first leads to it).
            program.click("nav-settings")
            chip = program.find("settings-jump-typography")
            self.assertEqual(chip.content.controls[-1].value,
                             e2e.text_in("lv", "settings.section.typography"))
            program.click("settings-jump-typography")
            label = e2e.text_in("lv", "settings.text_size")

            def label_size():
                sizes = [c.size for c in program.controls()
                         if isinstance(c, ft.Text) and c.value == label and c.size]
                self.assertEqual(len(sizes), 1, "one text of that name")
                return sizes[0]

            normal = label_size()
            program.press("125 %")
            self.assertEqual(e2e.stored_settings(disk)["text_scale"], 125)
            self.assertGreaterEqual(label_size() / normal, 1.15)
            self.assertEqual(program.app.route, "settings", "the page stays open")

            # Back to 100 % and English (the journeys after this one start so).
            program.press("100 %")
            program.press("EN")
            self.assertIn(T("settings.language_note"), program.names())
            stored = e2e.stored_settings(disk)
            self.assertEqual((stored["language"], stored["text_scale"]), ("en", 100))
            self.assertEqual(legacy.read_bytes(), before, "never written")

    def test_restore_settings_repairs_a_half_finished_run(self):
        with tempfile.TemporaryDirectory() as folder:
            disk = folder_of(Path(folder))
            (Path(folder) / "settings.json").write_text(json.dumps(
                {"format": 1, "language": "lv", "text_scale": 125, "accent": "teal"}),
                encoding="utf-8")
            e2e.restore_settings(disk, language="en", text_scale=100)
            self.assertEqual(e2e.stored_settings(disk),
                             {"format": 1, "language": "en", "text_scale": 100, "accent": "teal"})


class JourneyListTests(unittest.TestCase):
    def test_the_stage37_journeys_follow_the_others(self):
        names = list(e2e.JOURNEYS)
        self.assertEqual(names[16:18], ["confirmations", "report-composition"])
        # Stage 37 (#68): UX 1/2's journeys, then UX 2/2's, in this order,
        # after the 18 and the other Stage 37 journeys (combined order:
        # test_stage368_review_journeys, docs/STAGE37_INTEGRATION.md).
        ours = ["startup-workspace", "settings-language", "variable-picker"]
        start = names.index(ours[0])
        self.assertGreaterEqual(start, 18)
        self.assertEqual(names[start:start + 3], ours)
        self.assertTrue(set(names).isdisjoint(e2e.STARTS_ITSELF))

    def test_a_segmented_button_is_found_with_or_without_its_tooltip(self):
        import re

        for name in ("LV", "LV. Latviešu", "LV\nLatviešu"):
            self.assertTrue(re.search(e2e.segment("LV"), name), name)
        for label, name in (("LV", "LVA"), ("LV", "ELV"), ("125 %", "125 %x")):
            self.assertFalse(re.search(e2e.segment(label), name), name)
        self.assertTrue(re.search(e2e.segment("125 %"), "125 %"))

    def test_the_program_starts_without_sra_ui_unless_a_journey_forces_one(self):
        with tempfile.TemporaryDirectory() as folder:
            gui = e2e.Gui(Path("program.exe"), Path(folder), Path(folder))
            self.assertNotIn("SRA_UI", gui.environment())
            gui.start_ui = "classic"
            self.assertEqual(gui.environment()["SRA_UI"], "classic")
            self.assertEqual(gui.environment()["SRA_DATA_DIR"], folder)


class _Rect:
    def __init__(self, left, top, right, bottom):
        self.left, self.top, self.right, self.bottom = left, top, right, bottom

    def width(self):
        return self.right - self.left

    def height(self):
        return self.bottom - self.top


class _Element:
    """An element as UI Automation lists it (name, type and rectangle)."""

    def __init__(self, kind, name, rect):
        self.element_info = SimpleNamespace(name=name, control_type=kind,
                                            rectangle=_Rect(*rect))
        self.clicks = 0

    def click_input(self, **_):
        self.clicks += 1


class _Window:
    def __init__(self, rect, elements):
        self._rect, self._elements = _Rect(*rect), elements

    def rectangle(self):
        return self._rect

    def descendants(self):
        return list(self._elements)


# The maximized window and elements of the Windows CI run (run 43497797412):
# UI Automation's own names and rectangles.
MAXIMIZED = (-8, -8, 1928, 1040)
RUSSIAN_SETTINGS = [
    _Element("Group", "Язык. English", (1708, 35, 1848, 74)),
    _Element("Button", "EN", (1711, 38, 1777, 71)),
    _Element("Button", "LV", (1781, 38, 1845, 71)),
    _Element("Group", "Язык: Русский. Все языки", (1856, 34, 1896, 75)),
    _Element("Button", "Настройки", (10, 896, 221, 936)),
    _Element("Text", "Внешний вид", (621, 256, 746, 286)),
    _Element("Text", "Язык", (913, 256, 985, 286)),          # the hub's index
    _Element("Text", "Язык", (621, 1300, 660, 1324)),        # the section, below
    _Element("Button", "Язык", (621, 1336, 881, 1389)),
    _Element("Button", "Классический интерфейс", (10, 980, 221, 1020)),
]


class DriverGeometryTests(unittest.TestCase):
    """The driver finds what a researcher sees on the Windows screen (the
    failures of the first Windows run of the Stage 37 journeys)."""

    def gui(self, window, elements):
        gui = e2e.Gui(Path("program.exe"), Path("."), Path("."))
        gui.win = _Window(window, elements)
        for name in ("dump", "shot", "log_screen", "wheel"):
            setattr(gui, name, lambda *a, **k: None)
        gui.footer_top = lambda: None
        return gui

    def test_the_last_sidebar_entry_is_on_screen_at_any_window_size(self):
        # Maximized: the classic interface ends 20 px above the window's
        # outer edge (12 px sidebar padding, 8 px overhang), fully visible.
        classic = _Element("Button", "Classic interface", (10, 980, 221, 1020))
        gui = self.gui(MAXIMIZED, [classic])
        self.assertIs(gui.find("Classic interface", control_type=("Button", "Text"),
                               scroll=False, timeout=0.3), classic)
        # 1200 x 720 at (100, 100): the same 20 px.
        classic = _Element("Button", "Classic interface", (108, 760, 319, 800))
        gui = self.gui((100, 100, 1300, 820), [classic])
        self.assertTrue(gui.on_screen(classic))
        # Below the window it is not on screen.
        hidden = _Element("Button", "Classic interface", (108, 800, 319, 840))
        self.assertFalse(gui.on_screen(hidden))
        # The page keeps its margin above the status line.
        content = _Element("Button", "Create project", (700, 1000, 900, 1020))
        self.assertFalse(self.gui(MAXIMIZED, [content]).on_screen(content))

    def test_a_settings_chip_is_not_the_top_bar_language_group(self):
        gui = self.gui(MAXIMIZED, RUSSIAN_SETTINGS)
        e2e.click_chip(gui, "Язык")
        self.assertEqual(RUSSIAN_SETTINGS[6].clicks, 1)
        self.assertEqual(RUSSIAN_SETTINGS[0].clicks, 0)

    def test_the_top_bar_language_buttons_are_clickable(self):
        gui = self.gui(MAXIMIZED, RUSSIAN_SETTINGS)
        gui.click(regex=e2e.segment("LV"), control_type="Button", settle=0)
        self.assertEqual(RUSSIAN_SETTINGS[2].clicks, 1)
        # Not anything else that scrolled under the context bar.
        under = _Element("Button", "Run", (700, 60, 800, 100))
        self.assertFalse(self.gui(MAXIMIZED, [under]).clickable(under))

    def test_the_first_row_of_a_page_that_fills_the_window_is_reachable(self):
        """CI run 51595448410 (3cdc6f1): the title of a questionnaire was
        listed at this place, in full view, and the driver took it for
        something under the context bar."""
        title = _Element("Edit", "Questionnaire title", (312, 99, 932, 144))
        gui = self.gui(MAXIMIZED, [title])
        self.assertIs(gui.find("Questionnaire title", control_type="Edit", timeout=0.3), title)

    def test_a_list_that_lost_its_place_is_looked_for_again_and_never_pressed(self):
        """The same run: a tooltip opened under the resting pointer, the list
        *Layout of the Word file* lost its place, and the click on it went to
        the corner of the screen. The window's system menu opened there, and
        the keys meant for the list restored the window from it."""
        class Gone(_Element):
            def click_input(self, **_):
                raise AssertionError("a click on something without a place")

        gone = Gone("Button", "Layout of the Word file", (0, 0, 0, 0))
        there = _Element("Button", "Layout of the Word file", (264, 423, 764, 476))
        entry = _Element("Button", "Thesis", (270, 520, 760, 560))
        entry.element_info.automation_id = ""
        gui = self.gui(MAXIMIZED, [gone])
        looks = []

        def query(name=None, **_):
            looks.append(name)
            if name == "Thesis":
                return [entry] if there.clicks else []
            return [gone] if looks.count(name) == 1 else [there]

        gui.query = query
        with mock.patch.dict(sys.modules, {"pywinauto": SimpleNamespace(keyboard=None)}), \
                mock.patch.object(e2e, "time", _Clock()):
            gui.choose("Layout of the Word file", "Thesis")
            self.assertEqual((there.clicks, entry.clicks), (1, 1))
            gui.query = lambda name=None, **_: [gone]
            with self.assertRaisesRegex(e2e.StepFailure, "no place on screen"):
                gui.choose("Layout of the Word file", "Thesis")

    def test_the_pointer_does_not_rest_on_the_page_after_the_wheel(self):
        """Over an icon its tooltip would open, and while it is open Windows
        lists nothing of the page."""
        done = []
        gui = e2e.Gui(Path("program.exe"), Path("."), Path("."))
        gui.win = _Window(MAXIMIZED, [])
        mouse = SimpleNamespace(scroll=lambda coords, wheel_dist: done.append((coords, wheel_dist)))
        with mock.patch.dict(sys.modules, {"pywinauto": SimpleNamespace(mouse=mouse)}), \
                mock.patch.object(e2e, "time", _Clock()), \
                mock.patch.object(gui, "rest_pointer", lambda: done.append("rests")):
            gui.wheel(-2)
        self.assertEqual(done, [((1080, 546), -2), "rests"])


PROGRAM = {"hwnd": 100, "pid": 7, "class": e2e.FLUTTER_WINDOW_CLASS,
           "title": app_identity.DISPLAY_NAME}
# CI run 50874100761: the runner's console window in front of the program
# after a restart (step 192's screenshot), from (55, 45) to (1085, 672).
CONSOLE = {"hwnd": 200, "pid": 9, "class": "CASCADIA_HOSTING_WINDOW_CLASS",
           "title": "C:\\ProgramData\\GitHub\\Host"}


class _Clock:
    """The driver's clock, without waiting: a pause only moves it on."""

    def __init__(self):
        self.now = 0.0

    def monotonic(self):
        self.now += 0.01            # looking takes a moment too
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class _HomeAfterRestart:
    """Home as UI Automation listed it in CI run 51370210888 (a4a8e2a),
    journey stage37-hypothesis: laid out for the window of 1200 x 720, then
    once more for the maximized one. What was listed before that is gone: it
    has an empty rectangle, UI Automation cannot press it, and a mouse click
    on it goes to the corner of the screen, where it opens the window's
    system menu."""

    TITLE = "Fictional Stage 37 hypothesis study"
    NARROW, WIDE = (672, 646, 764, 686), (1389, 520, 1482, 560)

    def __init__(self, laid_out_at, *, at_the_click=False, answers=True):
        self.clock, self.laid_out_at = _Clock(), laid_out_at
        self.at_the_click, self.answers = at_the_click, answers
        self.menu, self.opened, self.corner = False, False, 0
        self.narrow = self.home(self.NARROW)
        self.wide = self.home(self.WIDE)

    def home(self, place):
        name = e2e.T("project.open_named", title=self.TITLE)
        page = [_Element("Button", "Home", (10, 145, 221, 185)),
                _Element("Text", self.TITLE, (494, 521, 726, 541)),
                _Element("Group", name, place),
                _Element("Button", e2e.T("project.open"), place)]
        for element in page[2:]:
            element.click_input = lambda e=element, **_: self.click(e)
        page[3].invoke = lambda e=page[3]: self.press(e)
        return page

    def gone(self, element):
        return element in self.narrow and self.clock.now >= self.laid_out_at

    def click(self, element):
        if self.at_the_click:                  # the new layout comes with the click
            self.laid_out_at = min(self.laid_out_at, self.clock.now)
        if self.gone(element):
            self.corner += 1
            self.menu = not self.menu
        else:
            self.opened = self.answers

    def press(self, element):
        if self.gone(element):
            raise RuntimeError("the element is not available")
        self.opened = self.answers

    def descendants(self):
        listed = self.listed()
        self.clock.sleep(0.3)       # listing the window takes a moment as well
        if self.clock.now >= self.laid_out_at:
            for element in self.narrow:
                element.element_info.rectangle = _Rect(0, 0, 0, 0)
        return listed

    def listed(self):
        if self.opened:
            return [_Element("Text", self.TITLE, (456, 111, 900, 143)),
                    _Element("Text", e2e.T("project.dashboard_subtitle"), (456, 155, 1200, 179))]
        return list(self.narrow if self.clock.now < self.laid_out_at else self.wide)


class OpenProjectTests(unittest.TestCase):
    """The driver opens a project where its button is, not where it was."""

    def open(self, home):
        gui = DriverGeometryTests.gui(self, MAXIMIZED, [])
        gui.win.descendants = home.descendants
        gui.keep_in_front = lambda *a, **k: None
        gui.system_menu_open = lambda: home.menu

        def close_menus():
            home.menu = False

        gui.close_menus = close_menus
        with mock.patch.object(e2e, "time", home.clock), contextlib.redirect_stdout(io.StringIO()):
            e2e.open_project(gui, home.TITLE)

    def test_the_page_is_laid_out_again_at_any_moment(self):
        for tenths in range(81):
            with self.subTest(laid_out_at=tenths / 10):
                home = _HomeAfterRestart(tenths / 10)
                self.open(home)
                self.assertTrue(home.opened)

    def test_the_page_is_laid_out_again_with_the_click(self):
        home = _HomeAfterRestart(1e9, at_the_click=True)
        self.open(home)
        self.assertTrue(home.opened)
        self.assertEqual(home.corner, 1, "the lost click is not repeated in the corner")
        self.assertFalse(home.menu, "the system menu it opened is closed first")

    def test_the_step_fails_where_open_does_nothing(self):
        for moment in (0.0, 1.0, 1e9):
            with self.subTest(laid_out_at=moment), self.assertRaises(e2e.StepFailure) as failure:
                self.open(_HomeAfterRestart(moment, answers=False))
            self.assertIn(e2e.T("project.dashboard_subtitle"), str(failure.exception))


class _NewProject:
    """Home while a project is created: the first click may get no answer."""

    def __init__(self, *, lost=False, answers=True):
        self.lost, self.answers = lost, answers
        self.pressed, self.made = [], False

    def click(self, name=None, *, regex=None, control_type=None):
        if name == e2e.T("project.create"):
            self.pressed.append("click")
            self.made = self.answers and not self.lost

    def find(self, name, control_type=None, timeout=15):
        return self

    def query(self, name=None, *, regex=None, control_type=None):
        """The title of Home, at the top of its page."""
        return [SimpleNamespace(element_info=SimpleNamespace(rectangle=SimpleNamespace(top=157)))]

    def invoke(self):
        self.pressed.append("invoke")
        self.made = self.answers

    def has_text(self, fragment):
        return self.made

    def wait_text(self, fragment):
        if not self.made:
            raise e2e.StepFailure(f"text never appeared: {fragment!r}")

    def type_into(self, label, text):
        pass

    def close_menus(self):
        pass

    def system_menu_open(self):
        return False


class CreateProjectTests(unittest.TestCase):
    def create(self, home):
        facts = {}
        journey = SimpleNamespace(step=lambda name: contextlib.nullcontext(), facts=facts)
        said = io.StringIO()
        with mock.patch.object(e2e, "time", _Clock()), contextlib.redirect_stdout(said):
            e2e.create_project(home, journey, "Fictional study")
        return facts, said.getvalue()

    def test_a_click_that_is_answered_is_the_only_one(self):
        home = _NewProject()
        self.assertEqual(self.create(home), ({}, ""))
        self.assertEqual(home.pressed, ["click"])

    def test_a_lost_click_is_repeated_once_and_said(self):
        home = _NewProject(lost=True)
        facts, said = self.create(home)
        self.assertEqual(home.pressed, ["click", "invoke"])
        self.assertEqual(facts, {"create_project_pressed_again": "Fictional study"})
        self.assertIn("nothing followed", said)

    def test_the_step_fails_where_the_program_does_not_answer(self):
        home = _NewProject(answers=False)
        with self.assertRaises(e2e.StepFailure):
            self.create(home)
        self.assertEqual(home.pressed, ["click", "invoke"], "once, not again and again")


class DriverFrontTests(unittest.TestCase):
    """A click reaches the program, not a window of another program in
    front of it (CI run 50874100761: after a restart the runner's console
    window stayed in front, and three journeys clicked and typed into it)."""

    def gui(self, elements, *, console=True, focus=None, stays=False):
        gui = DriverGeometryTests.gui(self, MAXIMIZED, elements)
        gui.handle, gui.window_pid = PROGRAM["hwnd"], PROGRAM["pid"]
        self.order, self.covered = [], console

        def window_at(x, y):
            covered = self.covered and 55 <= x < 1085 and 45 <= y < 672
            return dict(CONSOLE if covered else PROGRAM)

        def bring_to_front():
            self.order.append("front")
            self.covered = self.covered and stays

        gui.window_at, gui.bring_to_front = window_at, bring_to_front
        gui.foreground = lambda: focus
        for element in elements:
            element.click_input = (lambda e: lambda **_: (self.order.append(e.element_info.name),
                                                          setattr(e, "clicks", e.clicks + 1)))(element)
        return gui

    def test_the_program_comes_to_the_front_before_a_covered_click(self):
        questionnaires = _Element("Button", "Questionnaires", (10, 271, 221, 311))
        gui = self.gui([questionnaires])
        e2e.nav(gui, "nav.questionnaires")
        self.assertEqual(self.order, ["front", "Questionnaires"])
        self.assertEqual(len(gui.front_events), 1)
        event = gui.front_events[0]
        self.assertEqual(event["at_point"]["title"], CONSOLE["title"])
        self.assertTrue(event["in_front_after"])
        self.assertEqual(event["point"], [115, 291], "the centre that click_input() clicks")

    def test_a_click_the_program_receives_is_left_alone(self):
        create = _Element("Button", "Create project", (1531, 449, 1678, 489))
        gui = self.gui([create])           # right of the console
        gui.click("Create project", control_type="Button", settle=0)
        # Nor does a dialog of the program itself (the Windows Open dialog)
        # count as another program.
        self.assertTrue(gui.own_window({"hwnd": 300, "pid": 7, "class": "#32770", "title": "Open"}))
        self.assertFalse(gui.own_window(CONSOLE))
        self.assertEqual((self.order, gui.front_events), (["Create project"], []))

    def test_typing_and_ticking_reach_the_program(self):
        title = _Element("Edit", "New project title", (489, 443, 1519, 494))
        box = _Element("CheckBox", "Age · Quantitative", (521, 621, 1671, 662))
        gui = self.gui([title, box])
        keyboard = SimpleNamespace(send_keys=lambda *a, **k: self.order.append("keys"))
        with mock.patch.dict(sys.modules, {"pywinauto": SimpleNamespace(keyboard=keyboard)}):
            gui.type_into("New project title", "Fictional negative paths")
        self.assertEqual(self.order, ["front", "New project title", "keys", "keys"])
        self.covered, self.order = True, []
        box.get_toggle_state = lambda: 1 if box.clicks else 0
        gui.check("Age · Quantitative")
        self.assertEqual(self.order[:2], ["front", "Age · Quantitative"])
        # The box itself, at the left end of its row, is the point checked.
        self.assertEqual(gui.front_events[-1]["point"], [541, 641])

    def test_after_the_start_the_program_also_gets_the_keyboard(self):
        gui = self.gui([], console=False, focus=dict(CONSOLE))
        self.assertTrue(gui.keep_in_front(why="after the start"), "the point alone")
        self.assertEqual(self.order, [])
        gui.foreground = lambda: dict(CONSOLE) if "front" not in self.order else dict(PROGRAM)
        self.assertTrue(gui.keep_in_front(why="after the start", keyboard=True))
        self.assertEqual(self.order, ["front"])
        self.assertEqual(gui.front_events[0]["keyboard"]["title"], CONSOLE["title"])

    def test_a_window_still_in_front_is_reported(self):
        questionnaires = _Element("Button", "Questionnaires", (10, 271, 221, 311))
        gui = self.gui([questionnaires], stays=True)
        self.assertFalse(gui.keep_in_front(gui.click_point(questionnaires), why="click"))
        self.assertFalse(gui.front_events[0]["in_front_after"])

    def test_before_the_program_s_window_is_known_nothing_is_compared(self):
        # The unit tests' stand-in windows have no handle. On a Windows
        # runner the point would otherwise be looked up on the real screen,
        # where the runner's console is (windows-research-journey, 93a6d3c).
        language = _Element("Button", "Язык", (10, 271, 221, 311))
        gui = self.gui([language])
        gui.handle = None
        gui.window_at = lambda x, y: self.fail("the screen was looked up")
        gui.click("Язык", control_type="Button", settle=0)
        self.assertEqual(self.order, ["Язык"])
        self.assertEqual(gui.front_events, [])

    def test_a_label_the_console_cannot_show_is_escaped_not_an_error(self):
        import io

        language = _Element("Button", "Язык", (10, 271, 221, 311))
        gui = self.gui([language])
        console = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
        with mock.patch("sys.stdout", console):
            self.assertTrue(gui.keep_in_front(gui.click_point(language), why="click 'Язык'"))
            console.flush()
            said = console.buffer.getvalue().decode("cp1252")
        self.assertIn("click '\\u042f\\u0437\\u044b\\u043a'", said)
        self.assertEqual(self.order, ["front"])

    def test_the_pointer_rests_off_the_program_before_it_starts(self):
        # CI run 50886145765 (installer job): the pointer stayed on LV across
        # a restart; the new window's "Latviešu" tooltip opened under it, and
        # while it was open UI Automation listed nothing but the title bar.
        calls = []
        user32 = SimpleNamespace(
            GetSystemMetrics=lambda index: {0: 1920, 1: 1080}[index],
            SetCursorPos=lambda x, y: calls.append(("pointer", x, y)))

        class Launched(Exception):
            pass

        def launch(*args, **kwargs):
            calls.append(("launch",))
            raise Launched

        gui = DriverGeometryTests.gui(self, MAXIMIZED, [])
        application = SimpleNamespace(Application=None)
        modules = {"pywinauto": SimpleNamespace(Desktop=None, application=application),
                   "pywinauto.application": application}
        with mock.patch.dict(sys.modules, modules), \
                mock.patch.object(e2e, "ctypes_user32", return_value=user32), \
                mock.patch.object(e2e.subprocess, "Popen", launch):
            with self.assertRaises(Launched):
                gui.start()
            self.assertEqual(calls, [("pointer", 960, 4), ("launch",)])
            # After an in-app update: before the new window is looked for.
            calls.clear()
            with mock.patch.object(e2e, "top_windows", side_effect=Launched):
                with self.assertRaises(Launched):
                    gui.attach()
            self.assertEqual(calls, [("pointer", 960, 4)])
        # On the maximized window's title bar (y 0 to 22 in that run), above
        # every control of the program.
        self.assertLess(gui.POINTER_REST_Y, 22)
        # Never an error where there is no Windows.
        with mock.patch.object(e2e, "ctypes_user32", side_effect=OSError("no user32")):
            gui.rest_pointer()

    def test_a_window_with_nothing_but_its_title_bar_is_said(self):
        import io

        title_bar = [_Element("MenuItem", "System", (0, 0, 22, 22)),
                     _Element("Button", "Close", (1872, 0, 1920, 22))]
        for elements, said in ((title_bar, True),
                               (title_bar + [_Element("Button", "Analīze", (10, 280, 221, 320))],
                                False)):
            gui = DriverGeometryTests.gui(self, MAXIMIZED, elements)
            gui.close_menus = lambda: None
            gui.win.window_text = lambda: app_identity.DISPLAY_NAME
            # No real window is maximized on a Windows runner.
            with mock.patch("ctypes.windll", create=True), \
                    mock.patch.object(e2e.time, "sleep"), \
                    mock.patch("sys.stdout", new_callable=io.StringIO) as out:
                gui.maximize()
            self.assertEqual("nothing in the window but its title bar" in out.getvalue(), said,
                             out.getvalue())

    def test_all_quantitative_waits_until_the_boxes_are_ticked(self):
        calls = []
        gui = SimpleNamespace(click=lambda *a, **k: calls.append(("click", a[0])),
                              wait_text=lambda text, **k: calls.append(("wait", text)))
        e2e.pick_all_quantitative(gui, 10)
        self.assertEqual(calls, [("click", "All quantitative (10)"), ("wait", "Selected: 10 of")])
        # The panel's own count line (workspace_variables) contains it.
        self.assertIn(calls[1][1], e2e.T("vars.count", selected=10, total=11))
        self.assertNotIn(calls[1][1], e2e.T("vars.count", selected=0, total=11))
        # Every press of the button in the journeys goes through it.
        source = (ROOT / "tools" / "windows_gui_e2e.py").read_text(encoding="utf-8")
        self.assertEqual(source.count('T("pick.all_scale"'), 1)


if __name__ == "__main__":
    unittest.main()
