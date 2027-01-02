"""D38: figures in black and white.

* Every figure of the program can be drawn without colour, and nothing in it
  moves. In colour it stays the picture it always was.
* Series that a legend tells apart by colour alone get a look of their own, in
  the plot and in the legend.
* The setting reaches every file, and a figure that cannot be drawn again
  loses its colours as a picture.

Synthetic data only.
"""

from __future__ import annotations

from io import BytesIO
import os
from pathlib import Path
import sys
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
os.environ.setdefault("MPLBACKEND", "Agg")

from docx import Document  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from figure_grey import DASHES, HATCHES, black_and_white, grey_png, tell_apart  # noqa: E402
import test_report_layout as layout_tests  # noqa: E402
from test_result_screen import jobs  # noqa: E402
from workspace_text import t  # noqa: E402

# Where a legend tells groups or levels apart by their colour.
BY_COLOUR = ("logistic", "ancova", "moderation", "conditional_process")


def opened(png: bytes) -> Image.Image:
    return Image.open(BytesIO(png))


def coloured(png: bytes) -> bool:
    pixels = np.asarray(opened(png).convert("RGB")).astype(int)
    return bool((np.ptp(pixels, axis=2) > 0).any())


def pictures(document) -> list[bytes]:
    return [part.blob for part in document.part.package.iter_parts()
            if part.partname.startswith("/word/media/")]


class FigureTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_every_figure_of_the_program(self):
        for key, _, options, run in jobs():
            if run.draw is None:
                continue
            with self.subTest(method=key, options=options):
                with black_and_white():
                    png = run.draw()
                self.assertFalse(coloured(png))
                self.assertTrue(coloured(run.png))
                self.assertEqual(opened(png).size, opened(run.png).size)
                if key not in BY_COLOUR:      # the same picture, only without its colours
                    self.assertEqual(png, grey_png(run.png))
                else:
                    self.assertNotEqual(png, grey_png(run.png))
                    self.assertEqual(run.draw(), run.png, "in colour it is what it was")

    def test_bars_of_two_groups(self):
        figure, axes = plt.subplots()
        rng = np.random.default_rng(1)
        axes.hist([rng.normal(size=40), rng.normal(size=40)], bins=5, label=["a", "b"])
        legend = axes.legend()
        before = [bar.get_height() for bars in axes.containers for bar in bars]
        tell_apart(figure)
        looks = [{(bar.get_facecolor(), bar.get_hatch()) for bar in bars}
                 for bars in axes.containers]
        self.assertEqual([len(look) for look in looks], [1, 1])
        self.assertEqual([look.pop() for look in looks],
                         [(h.get_facecolor(), h.get_hatch()) for h in legend.legend_handles])
        self.assertEqual([h.get_hatch() for h in legend.legend_handles], [None, HATCHES[1]])
        self.assertEqual([bar.get_height() for bars in axes.containers for bar in bars], before)

    def test_lines_of_three_levels(self):
        figure, axes = plt.subplots()
        lines = [axes.plot([0, 1], [0, n], label=str(n))[0] for n in range(1, 4)]
        other, = axes.plot([0, 1], [2, 2], color="black", linestyle="--")       # not in the legend
        legend = axes.legend()
        tell_apart(figure)
        self.assertEqual([line.get_linestyle() for line in lines], list(DASHES[:3]))
        self.assertEqual([(line.get_color(), line.get_linestyle()) for line in lines],
                         [(h.get_color(), h.get_linestyle()) for h in legend.legend_handles])
        self.assertEqual([list(line.get_ydata()) for line in lines], [[0, 1], [0, 2], [0, 3]])
        self.assertEqual((other.get_color(), other.get_linestyle()), ("black", "--"))

    def test_groups_of_points_with_a_line_each(self):
        """In colour the line of a group had the colour of its points."""
        figure, axes = plt.subplots()
        for n in range(3):
            points = axes.scatter([0, 1], [n, n + 1], alpha=.4, label=f"group {n}")
            axes.plot([0, 1], [n, n + 1], color=points.get_facecolors()[0])
        axes.legend(fontsize=8)
        tell_apart(figure)
        shapes = {len(points.get_paths()[0].vertices) for points in axes.collections}
        self.assertEqual(len(shapes), 3, "circles, triangles and squares")
        legend = axes.get_legend()
        self.assertEqual([text.get_text() for text in legend.get_texts()],
                         ["group 0", "group 1", "group 2"])
        shown = {line.get_linestyle() for line in legend.findobj(Line2D)}
        self.assertEqual(shown, {line.get_linestyle() for line in axes.lines})
        self.assertEqual(len(shown), 3, "the legend shows whose line is whose")

    def test_what_differs_already_keeps_its_look(self):
        figure, axes = plt.subplots()
        first, = axes.plot([0, 1], [0, 1], "o-", label="observed")
        second, = axes.plot([0, 1], [1, 0], "s--", label="simulated")
        axes.legend()
        before = [(line.get_color(), line.get_marker(), line.get_linestyle())
                  for line in (first, second)]
        tell_apart(figure)
        self.assertEqual([(line.get_color(), line.get_marker(), line.get_linestyle())
                          for line in (first, second)], before)

    def test_a_picture_with_transparency_becomes_white(self):
        target = BytesIO()
        Image.new("RGBA", (4, 4), (255, 0, 0, 0)).save(target, "PNG")
        self.assertEqual(opened(grey_png(target.getvalue())).getextrema(), (255, 255))


class FileTests(unittest.TestCase):
    """Every file with a figure, from the page where the choice is made."""

    workspace = layout_tests.PageTests.workspace

    def test_the_setting_reaches_every_file(self):
        ws = self.workspace()
        for choice, colour in (("grey", False), ("colour", True)):
            with self.subTest(figures=choice):
                ws.choose("reports-figures", choice)
                self.assertEqual(ws.app.session.report.grey, not colour)
                ws.click("reports-export-docx")
                ws.click("export-save-reports")
                report, bundle = ws.saved[-2:]
                with zipfile.ZipFile(bundle) as packed:
                    name = next(n for n in packed.namelist() if n.endswith(".docx"))
                    inner = Document(BytesIO(packed.read(name)))
                ws.app.navigate("results")
                note = t("lv", "prov.export_grey")
                self.assertEqual(note in ws.find("result-export-settings").value, not colour)
                ws.click("export-docx")
                one = Document(str(ws.saved[-1]))
                ws.click("export-png")
                for png in (*pictures(Document(str(report))), *pictures(inner), *pictures(one),
                            Path(ws.saved[-1]).read_bytes()):
                    self.assertEqual(coloured(png), colour)
                self.assertTrue(coloured(ws.app.session.results[-1].run.png), "the saved figure")
                ws.app.navigate("reports")

    def test_a_figure_that_cannot_be_drawn_again_loses_its_colours(self):
        ws = self.workspace(language="en")
        ws.choose("reports-figures", "grey")
        with mock.patch.object(ws.app.projects, "drawable",
                               new=mock.AsyncMock(return_value=False)):
            ws.click("reports-export-docx")
        document = Document(str(ws.saved[-1]))
        self.assertFalse(any(map(coloured, pictures(document))))
        self.assertFalse(any("Decimals in this figure" in p.text for p in document.paragraphs),
                         "its words are the report's")

    def test_a_chart_from_chart_studio_in_the_report(self):
        """It has a palette made for print; the researcher's view keeps its own."""
        ws = self.workspace()
        entry = next(e for e in ws.app.session.results if e.method == "groups")
        ws.app.session.selected_result = entry.id
        state = ws.app.pages["charts"].state(entry)
        state.report = state.active
        view = state.views[0]
        self.assertNotEqual(view.palette, "grayscale")
        ws.app.navigate("reports")
        for choice, colour in (("grey", False), ("colour", True)):
            ws.choose("reports-figures", choice)
            ws.click("reports-export-docx")
            (png,) = pictures(Document(str(ws.saved[-1])))
            self.assertEqual(coloured(png), colour, choice)
        self.assertEqual(state.views[0], view)


if __name__ == "__main__":
    unittest.main()
