"""D25, D44: the program shows SAYVIQ; "SAI" was a temporary codename (a
competing statistics program is named SAI Statistics). The name the
researcher sees is written in one place, ``app_identity`` (PRODUCT,
PRODUCT_LONG, PRODUCT_LONG_IN, DISPLAY_NAME), so that a rename changes those
lines, the two startup messages of ``pyproject.toml`` and the brand images
``tools/make_brand_assets.py`` draws.

What a rename must not change (identifiers, the installer's AppId and
folders, project formats, the update channels, the ``.sav`` export mark) is
pinned by ``tests/test_sai_brand.py``."""

from __future__ import annotations

import ast
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import app_identity  # noqa: E402

NAMES = re.compile(r"\bSAI\b|\bSAYVIQ\b|Scientific Analysis Interface"
                   r"|Statistical analysis and research workspace")
# File-format markers, not names on screen: how the first note of a .sav file
# this program exported begins. Files already written carry the old one, so
# it stays; a rename adds a new mark beside it (data_loader.SAV_EXPORT_MARKS).
FORMAT_MARKERS = {("data_loader.py", "SAYVIQ export"), ("data_loader.py", "SAI export")}


def docstrings(tree: ast.AST) -> set[int]:
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                    and isinstance(body[0].value.value, str)):
                found.add(id(body[0].value))
    return found


def written_names(path: Path) -> list[tuple[int, str]]:
    """The strings of a module (docstrings aside) that name the product."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    skip = docstrings(tree)
    return [(node.lineno, node.value) for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
            and id(node) not in skip and NAMES.search(node.value)]


# Run in a fresh interpreter: the names are set before anything reads them.
RENAMED = r'''
import json, re, sys
sys.path[:0] = [sys.argv[1], sys.argv[1] + "/tools"]
import app_identity as ai
ai.PRODUCT, ai.PRODUCT_LONG = "Zeta", "Zeta Research Workbench"
ai.PRODUCT_LONG_IN = {"en": ai.PRODUCT_LONG, "lv": "Zeta darbavieta", "ru": "Среда Zeta"}
ai.DISPLAY_NAME = f"{ai.PRODUCT} — {ai.PRODUCT_LONG}"
import workspace_text, export_bundle, report_docx, make_brand_assets
names = re.compile(r"\bSAI\b|\bSAYVIQ\b|Scientific Analysis Interface"
                   r"|Statistical analysis and research workspace")
print(json.dumps({
    "app": [workspace_text.T["app.name"], workspace_text.T["app.long_name"]],
    "about": workspace_text.T["help.about"],
    "former": workspace_text.T["help.about.former"][0],
    "texts_with_a_former_name": sorted(k for k, row in workspace_text.T.items()
                               if any(names.search(text) for text in row)),
    "r_header": export_bundle.R_HEADER.format(title="R1. t", version="1.0.0", number=1,
                                              script="syntax/R1_t.R", csv='"data/d.csv"',
                                              product=ai.PRODUCT, product_long=ai.PRODUCT_LONG
                                              ).splitlines()[1],
    "report": report_docx.LABELS["en"]["generated"].format(
        product=ai.PRODUCT, version="1.0.0", date="2026-12-21", project="P"),
    "svg_title": re.search(r"<title[^>]*>(.*?)</title>", make_brand_assets.svg()).group(1),
}, ensure_ascii=False))
'''


class OnePlaceForTheNameTests(unittest.TestCase):
    def test_the_application_writes_the_product_s_name_only_in_app_identity(self):
        found = []
        for path in sorted(ROOT.glob("*.py")):
            if path.name == "app_identity.py":
                continue
            found += [(path.name, line, value) for line, value in written_names(path)
                      if (path.name, value) not in FORMAT_MARKERS]
        self.assertEqual(found, [])

    def test_the_format_markers_are_the_only_exception_and_all_are_recognised(self):
        import data_loader

        self.assertEqual([value for _, value in written_names(ROOT / "data_loader.py")],
                         ["SAYVIQ export", "SAI export"])
        self.assertEqual(data_loader.SAV_EXPORT_MARKS,
                         (f"{app_identity.PRODUCT} export", "SAI export",
                          "Statistical Research Assistant export"))
        self.assertEqual(data_loader.SAV_EXPORT_MARK, data_loader.SAV_EXPORT_MARKS[0])

    def test_the_build_s_startup_messages_use_the_names(self):
        boot = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        boot = boot["tool"]["flet"]["boot_screen"]["flet"]
        self.assertEqual(boot["startup_message"], f"Starting {app_identity.DISPLAY_NAME}…")
        self.assertEqual(boot["prepare_message"], f"Preparing {app_identity.PRODUCT} for first use…")

    def test_the_display_name_is_built_from_the_two_names(self):
        self.assertEqual(app_identity.DISPLAY_NAME,
                         f"{app_identity.PRODUCT} — {app_identity.PRODUCT_LONG}")
        self.assertEqual(app_identity.display_name(), app_identity.DISPLAY_NAME)
        self.assertEqual(set(app_identity.PRODUCT_LONG_IN), {"en", "lv", "ru"})
        self.assertEqual(app_identity.PRODUCT_LONG_IN["en"], app_identity.PRODUCT_LONG)
        self.assertEqual(app_identity.display_name("lv"),
                         f"{app_identity.PRODUCT} — {app_identity.PRODUCT_LONG_IN['lv']}")

    def test_a_new_name_reaches_the_texts_exports_reports_and_brand_images(self):
        done = subprocess.run([sys.executable, "-c", RENAMED, str(ROOT)], capture_output=True,
                              text=True, encoding="utf-8", timeout=300)
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        shown = json.loads(done.stdout.strip().splitlines()[-1])
        self.assertEqual(shown["app"], [["Zeta"] * 3, ["Zeta Research Workbench",
                                                       "Zeta darbavieta", "Среда Zeta"]])
        self.assertEqual(shown["about"], ["About Zeta", "Par Zeta", "О программе Zeta"])
        self.assertTrue(shown["former"].startswith("Zeta was previously called {former}."))
        self.assertEqual(shown["texts_with_a_former_name"], [])
        self.assertEqual(shown["r_header"],
                         "# R syntax written by Zeta 1.0.0 (Zeta Research Workbench) for result R1.")
        self.assertTrue(shown["report"].startswith("Generated by Zeta 1.0.0 (apefo.ltd)"))
        self.assertEqual(shown["svg_title"], "Zeta — Zeta Research Workbench")


if __name__ == "__main__":
    unittest.main()
