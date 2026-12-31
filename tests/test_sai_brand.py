"""SAI Phase 2, D44: the mark, the visible names and Help → About SAYVIQ.

The program is renamed on screen only. Every identifier an installed
program, an update, a shortcut, a data folder or a project depends on keeps
its Statistical Research Assistant value; these tests pin both sides.
"""

from __future__ import annotations

import io
import re
import sys
import tomllib
import unittest
import warnings
from pathlib import Path
from unittest import mock
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools"))

import app_identity  # noqa: E402

PALETTE = {"navy": (0x16, 0x3A, 0x5F), "white": (0xFF, 0xFF, 0xFF)}


def _near(pixel, colour, tolerance=6):
    return all(abs(a - b) <= tolerance for a, b in zip(pixel[:3], colour))


class MarkAssetTests(unittest.TestCase):
    def test_every_size_is_drawn_and_the_icon_holds_all_six(self):
        from PIL import Image

        for size in app_identity.MARK_SIZES:
            with self.subTest(size=size):
                image = Image.open(ROOT / "brand" / f"sai-mark-{size}.png")
                self.assertEqual(image.size, (size, size))
                self.assertEqual(image.mode, "RGBA")
                self.assertEqual(app_identity.mark_png(size),
                                 (ROOT / "brand" / f"sai-mark-{size}.png").read_bytes())
        icon = Image.open(ROOT / "brand" / "sai.ico")
        self.assertEqual(icon.format, "ICO")
        self.assertEqual(sorted(icon.info["sizes"]), [(s, s) for s in app_identity.MARK_SIZES])
        windows = Image.open(ROOT / "assets" / "icon_windows.png")
        self.assertEqual(windows.size, (1024, 1024), "flet build's finished Windows icon")

    def test_the_mark_is_the_precision_instrument_in_navy_and_white(self):
        """Brand specification, Concept 1: a navy tile, a white axis cross and
        two confidence-interval bars in opposite quadrants."""
        from PIL import Image

        image = Image.open(ROOT / "brand" / "sai-mark-256.png").convert("RGBA")
        white = {"the axes' crossing": (130, 126), "the horizontal axis": (70, 126),
                 "the vertical axis": (130, 190), "the upper interval's stem": (174, 84),
                 "its top cap": (155, 65), "the lower interval's stem": (86, 168),
                 "its bottom cap": (105, 187)}
        for where, xy in white.items():
            self.assertTrue(_near(image.getpixel(xy), PALETTE["white"]), where)
        navy = {"the tile": (40, 40), "between the cross and the upper interval": (144, 84),
                "beside the upper stem": (160, 84), "the empty quadrant": (80, 80),
                "the other empty quadrant": (180, 170)}
        for where, xy in navy.items():
            self.assertTrue(_near(image.getpixel(xy), PALETTE["navy"]), where)
        self.assertEqual(image.getpixel((1, 1))[3], 0, "transparent outside the tile")

    def test_the_small_sizes_are_drawn_on_whole_pixels_and_balanced(self):
        """16–48 px are placed by hand: inside the tile every pixel is navy or
        white (no grey edges), the axes are two pixels wide and the two
        intervals mirror each other through the centre."""
        import numpy as np
        from PIL import Image

        import make_brand_assets as mark

        for size, (radius, _rects) in mark.HINTED.items():
            with self.subTest(size=size):
                pixels = np.asarray(Image.open(ROOT / "brand" / f"sai-mark-{size}.png")
                                    .convert("RGBA"))
                inner = pixels[radius:size - radius, radius:size - radius, :3].reshape(-1, 3)
                colours = {tuple(int(v) for v in c) for c in np.unique(inner, axis=0)}
                self.assertEqual(colours, {PALETTE["navy"], PALETTE["white"]})
                glyph = (pixels[..., :3] == 255).all(axis=-1)
                self.assertTrue((glyph == glyph[::-1, ::-1]).all(), "point-symmetric")
                middle = size // 2
                # Just beside the crossing, a row meets only the vertical axis
                # and a column only the horizontal one: both two pixels wide.
                self.assertEqual(np.flatnonzero(glyph[middle - 2, :]).tolist(),
                                 [middle - 1, middle], "the vertical axis")
                self.assertEqual(np.flatnonzero(glyph[:, middle - 2]).tolist(),
                                 [middle - 1, middle], "the horizontal axis")

    def test_the_svg_is_the_source_the_generator_writes(self):
        import make_brand_assets as mark

        text = (ROOT / "brand" / "sai-mark.svg").read_text(encoding="utf-8")
        self.assertEqual(text, mark.svg(), "brand/sai-mark.svg is written by the generator")
        root = ET.fromstring(text)
        self.assertEqual(root.get("viewBox"), "0 0 256 256")
        self.assertEqual(root.get("role"), "img")
        title = root.find("{http://www.w3.org/2000/svg}title")
        self.assertEqual(title.text, app_identity.DISPLAY_NAME)
        for colour in (mark.NAVY, mark.WHITE):
            self.assertIn(colour, text)
        self.assertEqual((mark.NAVY, mark.WHITE), ("#163A5F", "#FFFFFF"))
        # High-contrast variants (brand specification): white on black, black on white.
        for name, tile, glyph in (("dark", "#000000", "#FFFFFF"), ("light", "#FFFFFF", "#000000")):
            variant = (ROOT / "brand" / f"sai-mark-contrast-{name}.svg").read_text(encoding="utf-8")
            self.assertEqual(variant, mark.svg(tile, glyph), name)

    def test_the_committed_pngs_are_what_the_geometry_draws(self):
        import numpy as np
        from PIL import Image

        import make_brand_assets as mark

        for size in (16, 64):
            with self.subTest(size=size):
                drawn = np.asarray(mark.draw(size), dtype=float)
                kept = np.asarray(Image.open(ROOT / "brand" / f"sai-mark-{size}.png"), dtype=float)
                self.assertLess(np.abs(drawn - kept).mean(), 1.0)

    def test_a_missing_mark_leaves_the_program_without_one_not_broken(self):
        with self.assertRaises(ValueError):
            app_identity.mark_png(20)
        app_identity.mark_png.cache_clear()
        self.addCleanup(app_identity.mark_png.cache_clear)
        with mock.patch.object(app_identity, "BRAND_DIR", "no-such-folder"):
            self.assertEqual(app_identity.mark_png(64), b"")


class InstallerBrandTests(unittest.TestCase):
    """Setup.exe carries the SAI icon and the wizard the navy side panel
    (brand specification §3); the installer's name and id do not change."""

    def iss_files(self, directive: str) -> list[Path]:
        script = (ROOT / "packaging" / "windows" / "StatisticalResearchAssistant.iss")
        value = re.search(rf"^{directive}=(.+)$", script.read_text(encoding="utf-8"),
                          re.MULTILINE).group(1)
        folder = script.parent
        return [Path(str(folder) + "/" + part.replace("{#SourcePath}", "").replace("\\", "/"))
                .resolve() for part in value.split(",")]

    def test_the_installer_uses_the_brand_files(self):
        from PIL import Image

        icon, = self.iss_files("SetupIconFile")
        self.assertEqual(icon, (ROOT / "brand" / "sai.ico").resolve())
        sizes = {"WizardImageFile": [(164, 314), (246, 471), (328, 628)],
                 "WizardSmallImageFile": [(55, 58), (83, 87), (110, 116)]}
        for directive, expected in sizes.items():
            with self.subTest(directive=directive):
                files = self.iss_files(directive)
                self.assertTrue(all(f.is_file() for f in files), files)
                self.assertTrue(all("packaging/windows/brand" in f.as_posix() for f in files),
                                "installer art stays outside the app bundle")
                found = []
                for path in files:
                    image = Image.open(path)
                    self.assertEqual((image.format, image.mode), ("BMP", "RGB"), path.name)
                    found.append(image.size)
                self.assertEqual(found, expected)

    def test_the_side_panel_is_navy_and_what_the_generator_draws(self):
        import numpy as np
        from PIL import Image, features

        import make_brand_assets as mark

        panel = Image.open(ROOT / "packaging" / "windows" / "brand" / "wizard-100.bmp")
        self.assertTrue(_near(panel.getpixel((4, 4)), PALETTE["navy"]))
        self.assertTrue(_near(panel.getpixel((4, 310)), PALETTE["navy"]))
        white = (np.asarray(panel) == 255).all(axis=-1)
        self.assertGreater(white.sum(), 500, "the glyph and SAI in white")
        if features.check("raqm"):
            drawn = np.asarray(mark.wizard(164, 314), dtype=float)
            self.assertLess(np.abs(drawn - np.asarray(panel, dtype=float)).mean(), 1.0)
        else:                                   # a Mac: no other image without a word
            with self.assertRaisesRegex(RuntimeError, "raqm"):
                mark.wizard(164, 314)


class FrozenIdentifierTests(unittest.TestCase):
    """What an installed program, an update or a project depends on."""

    def test_the_identifiers_keep_their_values(self):
        self.assertEqual(app_identity.NAME, "Statistical Research Assistant")
        self.assertEqual(app_identity.APP_ID, "StatisticalResearchAssistant")
        self.assertEqual(app_identity.INSTALLER_APP_ID, "{8467540D-B8DC-4046-A878-0EE29F330E63}")
        self.assertEqual(app_identity.MUTEX, "StatisticalResearchAssistant.Running")
        self.assertEqual(app_identity.REPOSITORY, "APEFO-LTD/statistical-research-assistant")
        self.assertTrue(app_identity.UPDATE_ENDPOINTS["stable"].endswith(
            "/releases/latest/download/sra-update-stable.json"))
        self.assertTrue(app_identity.UPDATE_ENDPOINTS["preview"].endswith(
            "/releases/download/preview-channel/sra-update-preview.json"))
        self.assertEqual(app_identity.FORMER_NAME, app_identity.NAME)

    def test_the_installer_keeps_its_id_folder_shortcuts_and_data_folder(self):
        script = (ROOT / "packaging" / "windows" / "StatisticalResearchAssistant.iss").read_text(
            encoding="utf-8")
        self.assertIn("AppId={{8467540D-B8DC-4046-A878-0EE29F330E63}", script)
        self.assertIn('#define AppName "Statistical Research Assistant"', script)
        self.assertIn('#define AppExe "StatisticalResearchAssistant.exe"', script)
        self.assertIn('#define AppMutex "StatisticalResearchAssistant.Running"', script)
        self.assertIn('#define DataFolder "StatisticalResearchAssistant"', script)
        self.assertIn("DefaultDirName={autopf}\\{#AppName}", script)

    def test_projects_and_the_flutter_data_folder_are_unchanged(self):
        import project_store

        self.assertEqual(project_store.SCHEMA_VERSION, 6)
        config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(config["tool"]["flet"]["company"], "Statistical Research Assistant",
                         "Flutter's per-user folder is named after the company")
        self.assertEqual(config["tool"]["flet"]["copyright"],
                         "Copyright (c) 2026 APEFO LTD", "the notice of LICENSE")
        self.assertIn("Copyright (c) 2026 APEFO LTD",
                      (ROOT / "LICENSE").read_text(encoding="utf-8"))


class VisibleNameTests(unittest.TestCase):
    def test_the_display_names(self):
        self.assertEqual(app_identity.DISPLAY_NAME,
                         "SAYVIQ — Statistical analysis and research workspace")
        self.assertEqual(app_identity.TAGLINE, "Research with clarity.")
        self.assertEqual(app_identity.WEBSITE, "https://apefo.ltd")
        self.assertEqual(app_identity.COPYRIGHT, "© 2026 APEFO LTD")
        self.assertEqual(app_identity.describe()["product"], app_identity.DISPLAY_NAME)
        self.assertEqual(app_identity.describe()["name"], app_identity.NAME)

    def test_every_window_title_is_the_product_s_name(self):
        for name in ("app.py", "workspace_app.py", "research_app.py",
                     "tools/workspace_scenarios.py"):
            source = (ROOT / name).read_text(encoding="utf-8")
            titles = re.findall(r"page\.title = (.+)", source)
            self.assertEqual(titles, ["app_identity.DISPLAY_NAME"], name)

    def test_the_splash_and_the_boot_screen_use_the_palette(self):
        import flet as ft

        import app
        import workspace_tokens as tk

        config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        boot = config["tool"]["flet"]["boot_screen"]["flet"]
        self.assertEqual(boot["bgcolor_light"], app.BACKGROUND, "no colour jump at the hand-over")
        self.assertEqual(boot["startup_message"],
                         "Starting SAYVIQ — Statistical analysis and research workspace…")
        self.assertEqual(boot["spinner_color_light"], app.NAVY, "the navy spinner")
        self.assertEqual(app.BACKGROUND, "#F6F7F9")
        view, _status = app.build_splash("ru")
        found = []

        def walk(node):
            found.append(node)
            for child in getattr(node, "controls", None) or []:
                walk(child)
            if getattr(node, "content", None) is not None:
                walk(node.content)

        walk(view)
        images = [c for c in found if isinstance(c, ft.Image)]
        self.assertEqual(len(images), 1)
        self.assertEqual(images[0].src, app_identity.mark_png(64))
        self.assertEqual(images[0].semantics_label, app_identity.display_name("ru"))
        texts = [c for c in found if isinstance(c, ft.Text)]
        self.assertEqual(texts[0].value, "SAYVIQ")
        self.assertIn("Среда статистического анализа и исследований", [t.value for t in texts])
        for text in texts:
            self.assertGreaterEqual(tk.contrast_ratio(text.color, app.BACKGROUND), 4.5,
                                    text.value)

    def test_the_windows_journeys_find_old_and_new_windows(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            import windows_gui_e2e as e2e
        self.assertEqual(e2e.WINDOW_TITLES, (app_identity.DISPLAY_NAME, app_identity.NAME))


class _Workspace:
    def workspace(self, **kwargs):
        warnings.simplefilter("ignore")
        from workspace_harness import Workspace

        ws = Workspace(**kwargs)
        self.addCleanup(ws.close)
        return ws


class SidebarTests(_Workspace, unittest.TestCase):
    def test_the_sidebar_shows_the_mark_and_the_names(self):
        import flet as ft

        ws = self.workspace()
        mark = ws.find("brand-mark", ft.Image)
        self.assertEqual(mark.src, app_identity.mark_png(64))
        self.assertEqual(mark.semantics_label, app_identity.DISPLAY_NAME)
        self.assertEqual(ws.find("brand-name").value, "SAYVIQ")
        self.assertEqual(ws.find("brand-long-name").value,
                         "Statistical analysis and research workspace")
        ws.app.toggle_sidebar()
        mark = ws.find("brand-mark", ft.Image)
        self.assertEqual(mark.tooltip, app_identity.DISPLAY_NAME, "named when collapsed")
        self.assertFalse(ws.find_all("brand-name"))


class AboutTests(_Workspace, unittest.TestCase):
    """About is a dialog opened from the top of Help (brand specification §4)."""

    def open_about(self, ws, entry=("nav-help", "help-about")):
        for data in entry:
            ws.click(data)
        return ws.find("about-dialog")

    def about_texts(self, ws) -> list[str]:
        dialog = self.open_about(ws)
        return [c.value for c in ws.controls(dialog) if hasattr(c, "value")
                and isinstance(c.value, str)]

    def test_about_shows_this_source_checkout_as_it_is(self):
        ws = self.workspace()
        shown = self.about_texts(ws)
        for expected in ("About SAYVIQ", "SAYVIQ — Statistical analysis and research workspace",
                         "Research with clarity.", f"Version {app_identity.VERSION}",
                         "Channel: source checkout", "Project format: 6",
                         "Developed by APEFO LTD", "© 2026 APEFO LTD · MIT License"):
            self.assertIn(expected, shown)
        self.assertTrue(any(t.startswith("Integrated workspace for academic research")
                            for t in shown))
        self.assertTrue(any("researcher's responsibility" in t for t in shown))
        self.assertTrue(any("previously called Statistical Research Assistant" in t
                            for t in shown))
        self.assertFalse(any("signed" in t.lower() for t in shown),
                         "a source checkout claims no signature either way")

    def test_about_reads_a_distributed_build_and_never_calls_it_signed(self):
        build = app_identity.BuildInfo(version="1.1.0-preview.3", channel="preview",
                                       build="512", commit="0123456789abcdef", signed=False)
        with mock.patch.object(app_identity, "build_info", return_value=build):
            ws = self.workspace(language="ru")
            shown = self.about_texts(ws)
            copy = ws.find("about-copy")
        self.assertIn("О программе SAYVIQ", shown)
        self.assertIn("SAYVIQ — Среда статистического анализа и исследований", shown)
        self.assertIn("Исследования с ясностью.", shown)
        self.assertTrue(any("1.1.0-preview.3" in t for t in shown), shown)
        self.assertTrue(any("512" in t and "0123456789ab" in t for t in shown), shown)
        import update_ui

        self.assertIn(update_ui.t("ru", "unsigned"), shown)
        self.assertNotIn(update_ui.t("ru", "signed"), shown)
        self.assertIn("Формат проекта: 6", shown)
        copied = copy.action.data
        self.assertIn(update_ui.t("en", "unsigned"), copied, "diagnostics are in English")
        self.assertNotIn(update_ui.t("en", "signed") + "\n", copied + "\n")

    def test_the_dialog_starts_on_close_closes_on_escape_and_fits(self):
        import flet as ft

        ws = self.workspace()
        dialog = self.open_about(ws)
        self.assertIsInstance(dialog, ft.AlertDialog)
        self.assertFalse(dialog.modal, "not modal: Esc and a click outside close it")
        self.assertLessEqual(dialog.content.width, 560)
        self.assertTrue(dialog.scrollable, "scrolls inside a small window, actions stay")
        close = ws.find("about-close")
        self.assertTrue(close.autofocus, "the focus starts on Close")
        self.assertEqual([getattr(a, "data", None) for a in dialog.actions][-1], "about-close")
        ws.click("about-close")
        self.assertIsNone(ws.page.dialog)

    def test_every_link_opens_in_the_click_and_was_checked(self):
        import flet as ft

        ws = self.workspace(language="lv")
        dialog = self.open_about(ws)
        expected = {"about-link-website": "https://apefo.ltd",
                    "about-link-changelog":
                        "https://github.com/APEFO-LTD/statistical-research-assistant/releases",
                    "about-link-issue":
                        "https://github.com/APEFO-LTD/statistical-research-assistant/issues",
                    "about-link-license": "https://github.com/APEFO-LTD/"
                                          "statistical-research-assistant/blob/main/LICENSE"}
        for data, url in expected.items():
            with self.subTest(link=data):
                link = ws.find(data)
                self.assertIsInstance(link.action, ft.OpenUrl)
                self.assertEqual(link.action.url, url)
                self.assertEqual(link.tooltip, f"Atver {url} pārlūkprogrammā")
        self.assertEqual(ws.find("about-link-website").content, "apefo.ltd")
        self.assertEqual(ws.find("about-link-changelog").content, "Izmaiņu žurnāls")
        mark = ws.find("about-mark", ft.Image)
        self.assertEqual(mark.semantics_label, app_identity.display_name("lv"))
        self.assertEqual(mark.src, app_identity.mark_png(256))
        self.assertIsNotNone(dialog)
        ws.page.update()                      # the dialog is sent as Flet sends it

    def test_copy_diagnostics_copies_build_and_system_but_nothing_private(self):
        import flet as ft

        ws = self.workspace()
        self.open_about(ws)
        copy = ws.find("about-copy")
        self.assertIsInstance(copy.action, ft.CopyToClipboard)
        text = copy.action.data
        for expected in (app_identity.DISPLAY_NAME, f"Version {app_identity.VERSION}",
                         "Project format: 6", "Interface language: en", "Python ", "Flet "):
            self.assertIn(expected, text)
        for private in (str(Path.home()), str(ROOT), ws.app.project_root.as_posix()):
            self.assertNotIn(private, text)
        ws.click("about-copy")
        self.assertIn("no project data", ws.app.status_text.value)
        self.assertIsNotNone(ws.page.dialog, "copying leaves the dialog open")

    def test_settings_updates_opens_the_same_dialog(self):
        ws = self.workspace()
        dialog = self.open_about(ws, entry=("nav-settings", "settings-about"))
        self.assertEqual(dialog.data, "about-dialog")

    def test_help_has_no_about_card_left_at_the_bottom(self):
        ws = self.workspace()
        ws.click("nav-help")
        self.assertEqual(ws.find("help-about").content, "About SAYVIQ")
        self.assertIsNone(ws.page.dialog)
        self.assertFalse([c for c in ws.controls() if getattr(c, "data", None) == "about-name"])


class ExportProvenanceTests(unittest.TestCase):
    """Exported files name the program (brand specification §3); .sav files
    exported under its former names are still recognised on import (§5)."""

    def test_reports_syntax_tables_and_figures_name_the_program(self):
        import apa_figures
        import data_export
        import export_bundle
        import report_docx

        # D25: the templates write the name as {product}, which the program
        # fills in from app_identity (tests/test_product_identity.py); the
        # texts are checked as written.
        for language, labels in report_docx.LABELS.items():
            with self.subTest(language=language):
                note = labels["generated"].format(product=app_identity.PRODUCT,
                                                  version="1.0.0", date="2026-12-21",
                                                  project="Demo")
                self.assertIn("SAYVIQ 1.0.0 (apefo.ltd)", note)
                self.assertNotIn("Statistical Research Assistant", labels["generated"])
        header = export_bundle.R_HEADER.format(
            title="R1. Demo", version="1.0.0", number=1, script="syntax/R1_demo.R",
            csv='"data/demo.csv"', product=app_identity.PRODUCT,
            product_long=app_identity.PRODUCT_LONG)
        self.assertIn("# R syntax written by SAYVIQ 1.0.0 "
                      "(Statistical analysis and research workspace)", header)
        codebook = data_export.Codebook(dataset="demo.csv", rows=2, columns=1, sha256="",
                                        variables=[], app_version="1.0.0")
        rows = data_export.provenance_rows(codebook, {})
        program = [r for r in rows if r and r[0] == ("Program", "text")][0]
        self.assertIn("SAYVIQ 1.0.0 (Statistical analysis and research workspace)", str(program[1]))

        from PIL import Image

        chart = io.BytesIO()
        Image.new("RGB", (40, 30), "white").save(chart, format="PNG")
        figure = apa_figures.make_apa7_export_png(chart.getvalue(), "Demo", dpi=150)
        software = Image.open(io.BytesIO(figure)).text.get("Software", "")
        self.assertEqual(software, "SAYVIQ — Statistical analysis and research workspace "
                                   "(APA 7-style export)")

    def test_sav_notes_start_with_the_program_s_mark(self):
        import pandas as pd

        import data_export
        import data_loader

        frame = pd.DataFrame({"Wellbeing score (T1)": [1.0, 2.0]})
        codebook = data_export.build_codebook(frame, "demo.csv")
        plan = data_export.plan_sav(frame, codebook)
        notes = data_export.sav_notes(codebook, plan, "2026-12-21")
        self.assertEqual(notes[0], "SAYVIQ export, 2026-12-21")
        self.assertEqual(data_loader.sav_renames(notes),
                         {spss: original for original, spss in plan.renamed.items()})

    def test_the_marks_of_every_name_restore_variable_names(self):
        import data_loader

        tail = ["Dataset: demo.csv", "Renamed: Wellbeing_T1 = Wellbeing score (T1)"]
        for mark in ("SAYVIQ export", "SAI export", "Statistical Research Assistant export"):
            with self.subTest(mark=mark):
                notes = [f"{mark}, 2026-01-05", *tail]
                self.assertEqual(data_loader.sav_renames(notes),
                                 {"Wellbeing_T1": "Wellbeing score (T1)"})
        self.assertEqual(data_loader.sav_renames(["Some other program", *tail]), {},
                         "only this program's notes are trusted")


class ButtonActionTests(_Workspace, unittest.TestCase):
    def test_a_button_with_a_client_action_keeps_its_click_handler(self):
        """The action runs inside the click; on_click still reports it (the
        results page's "Report copied" was silently dropped before)."""
        import flet as ft

        import workspace_components as wc

        ui = self.workspace().app.ui          # a client action needs a page
        clicked = []
        button = wc.button(ui, "Copy", lambda e: clicked.append(e),
                           action=ft.CopyToClipboard("text"))
        self.assertIsInstance(button.action, ft.CopyToClipboard)
        self.assertIsNotNone(button.on_click)
        quiet = wc.button(ui, "Open", action=ft.OpenUrl("https://apefo.ltd"), kind="quiet")
        self.assertIsNone(quiet.on_click, "an action alone has no Python handler")


class DraftTextTests(unittest.TestCase):
    def test_every_sai_text_has_three_languages_and_is_listed_for_review(self):
        from workspace_text import DRAFT_KEYS, SAI_DRAFT_KEYS, T

        self.assertTrue(SAI_DRAFT_KEYS)
        self.assertFalse(SAI_DRAFT_KEYS & DRAFT_KEYS)
        doc = (ROOT / "docs" / "product" / "sai" / "DRAFT_TEXTS.md").read_text(encoding="utf-8")
        for key in sorted(SAI_DRAFT_KEYS):
            with self.subTest(key=key):
                self.assertEqual(len(T[key]), 3)
                self.assertTrue(all(value.strip() for value in T[key]))
                english, latvian, russian = (words.replace("\n", "<br>") for words in T[key])
                self.assertIn(f"| `{key}` | {english} | {latvian} | {russian} |", doc)
        from tools import draft_texts

        self.assertEqual(draft_texts.updated(doc, T, set(SAI_DRAFT_KEYS), "New texts"), doc, "written again it is the same: no row twice, none broken in two")
        self.assertEqual(len(set(T["app.name"])), 1, "a name, the same everywhere")
        self.assertEqual(len(set(T["app.long_name"])), 3, "what it is, in each language")


class OpenUrlTests(_Workspace, unittest.TestCase):
    """Flet 1.1 has no Page.launch_url: these buttons raised and opened
    nothing (found while building About)."""

    def test_flet_has_no_page_launch_url(self):
        import flet as ft

        self.assertFalse(hasattr(ft.Page, "launch_url"))

    def test_the_ai_privacy_page_opens_in_the_click(self):
        import flet as ft

        import ai_providers as ap

        ws = self.workspace()
        ws.click("nav-settings")
        button = ws.find("ai-privacy")
        self.assertIsInstance(button.action, ft.OpenUrl)
        self.assertIn(button.action.url, {p.privacy_url for p in ap.PROVIDERS.values()})

    def test_the_release_notes_open_through_the_url_launcher(self):
        import asyncio

        import update_ui

        dialog = update_ui.UpdateDialog.__new__(update_ui.UpdateDialog)
        dialog.offer = mock.Mock()
        dialog.offer.manifest.release_notes_url = "https://example.org/notes"
        launcher = mock.Mock()
        launcher.return_value.launch_url = mock.AsyncMock()
        with mock.patch.object(update_ui.ft, "UrlLauncher", launcher):
            asyncio.run(dialog.notes())
        launcher.return_value.launch_url.assert_awaited_once_with("https://example.org/notes")


if __name__ == "__main__":
    unittest.main()
