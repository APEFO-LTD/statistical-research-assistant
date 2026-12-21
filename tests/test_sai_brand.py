"""SAI Phase 2: the mark, the visible names and Help → About SAI.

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

PALETTE = {"navy": (0x16, 0x3A, 0x5F), "teal": (0x1D, 0x6F, 0x5C), "light": (0xF6, 0xF7, 0xF9)}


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

    def test_the_mark_is_in_the_sai_palette(self):
        from PIL import Image

        image = Image.open(ROOT / "brand" / "sai-mark-256.png").convert("RGBA")
        self.assertTrue(_near(image.getpixel((40, 40)), PALETTE["navy"]), "the tile")
        self.assertTrue(_near(image.getpixel((128, 170)), PALETTE["teal"]), "the middle band")
        self.assertTrue(_near(image.getpixel((128, 69)), PALETTE["light"]), "the curve's peak")
        self.assertTrue(_near(image.getpixel((128, 186)), PALETTE["light"]), "the baseline")
        self.assertEqual(image.getpixel((1, 1))[3], 0, "transparent outside the tile")

    def test_the_svg_is_the_source_the_generator_writes(self):
        import make_brand_assets as mark

        text = (ROOT / "brand" / "sai-mark.svg").read_text(encoding="utf-8")
        self.assertEqual(text, mark.svg(), "brand/sai-mark.svg is written by the generator")
        root = ET.fromstring(text)
        self.assertEqual(root.get("viewBox"), "0 0 256 256")
        self.assertEqual(root.get("role"), "img")
        title = root.find("{http://www.w3.org/2000/svg}title")
        self.assertEqual(title.text, app_identity.DISPLAY_NAME)
        for colour in (mark.NAVY, mark.TEAL, mark.LIGHT):
            self.assertIn(colour, text)
        self.assertEqual((mark.NAVY, mark.TEAL, mark.LIGHT), ("#163A5F", "#1D6F5C", "#F6F7F9"))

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


class FrozenIdentifierTests(unittest.TestCase):
    """What an installed program, an update or a project depends on."""

    def test_the_identifiers_keep_their_values(self):
        self.assertEqual(app_identity.NAME, "Statistical Research Assistant")
        self.assertEqual(app_identity.APP_ID, "StatisticalResearchAssistant")
        self.assertEqual(app_identity.INSTALLER_APP_ID, "{8467540D-B8DC-4046-A878-0EE29F330E63}")
        self.assertEqual(app_identity.MUTEX, "StatisticalResearchAssistant.Running")
        self.assertEqual(app_identity.REPOSITORY, "adriano18/statistical-research-assistant")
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
        self.assertEqual(app_identity.DISPLAY_NAME, "SAI — Scientific Analysis Interface")
        self.assertEqual(app_identity.TAGLINE, "Research with clarity.")
        self.assertEqual(app_identity.WEBSITE, "https://apefo.ltd")
        self.assertEqual(app_identity.COPYRIGHT, "© 2026 APEFO LTD")
        self.assertEqual(app_identity.describe()["product"], app_identity.DISPLAY_NAME)
        self.assertEqual(app_identity.describe()["name"], app_identity.NAME)

    def test_every_window_title_is_the_sai_name(self):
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
        self.assertEqual(boot["startup_message"], "Starting SAI…")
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
        self.assertEqual(images[0].semantics_label, app_identity.DISPLAY_NAME)
        texts = [c for c in found if isinstance(c, ft.Text)]
        self.assertEqual(texts[0].value, "SAI")
        self.assertIn("Scientific Analysis Interface", [t.value for t in texts])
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
        self.assertEqual(ws.find("brand-name").value, "SAI")
        self.assertEqual(ws.find("brand-long-name").value, "Scientific Analysis Interface")
        ws.app.toggle_sidebar()
        mark = ws.find("brand-mark", ft.Image)
        self.assertEqual(mark.tooltip, app_identity.DISPLAY_NAME, "named when collapsed")
        self.assertFalse(ws.find_all("brand-name"))


class AboutTests(_Workspace, unittest.TestCase):
    def about_texts(self, ws) -> list[str]:
        ws.click("nav-help")
        about = ws.find("help-about")
        return [c.value for c in ws.controls(about) if hasattr(c, "value")
                and isinstance(c.value, str)]

    def test_about_shows_this_source_checkout_as_it_is(self):
        ws = self.workspace()
        shown = self.about_texts(ws)
        for expected in ("About SAI", "SAI — Scientific Analysis Interface",
                         "Research with clarity.", f"Version {app_identity.VERSION}",
                         "Channel: source checkout", "Project format: 6",
                         "Developed by APEFO LTD", "© 2026 APEFO LTD · MIT License"):
            self.assertIn(expected, shown)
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
        self.assertIn("О программе SAI", shown)
        self.assertTrue(any("1.1.0-preview.3" in t for t in shown), shown)
        self.assertTrue(any("512" in t and "0123456789ab" in t for t in shown), shown)
        import update_ui

        self.assertIn(update_ui.t("ru", "unsigned"), shown)
        self.assertNotIn(update_ui.t("ru", "signed"), shown)
        self.assertIn("Формат проекта: 6", shown)

    def test_the_website_opens_in_the_click_and_the_mark_has_a_name(self):
        import flet as ft

        ws = self.workspace(language="lv")
        ws.click("nav-help")
        site = ws.find("help-about-website")
        self.assertIsInstance(site.action, ft.OpenUrl)
        self.assertEqual(site.action.url, "https://apefo.ltd")
        self.assertEqual(site.tooltip, "Atver https://apefo.ltd pārlūkprogrammā")
        mark = ws.find("help-about-mark", ft.Image)
        self.assertEqual(mark.semantics_label, app_identity.DISPLAY_NAME)
        self.assertEqual(mark.src, app_identity.mark_png(256))
        ws.page.update()                      # the card is sent as Flet sends it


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
                english, latvian, russian = T[key]
                self.assertIn(f"| `{key}` | {english} | {latvian} | {russian} |", doc)
        for key in ("app.name", "app.long_name"):
            self.assertEqual(len(set(T[key])), 1, f"{key}: a product name, the same everywhere")


class OpenUrlTests(_Workspace, unittest.TestCase):
    """Flet 1.1 has no Page.launch_url: these buttons raised and opened
    nothing (found while building About SAI)."""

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
