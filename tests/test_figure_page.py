"""D39: a figure drawn for the page it will stand on.

* Its values are those of the figure on the screen: points, bars, lines,
  cells and scales.
* Every letter and number is 10 points high on the page, in three languages,
  in colour and in black and white; no text touches another or leaves the
  figure, also with long names and many of them.
* Its note is text under the figure, in the language of the file.
* In a document it stands in its own size; one with more panels than a page
  has room for goes on over the page.
* A chart the researcher has given a size keeps it, and the page says so when
  its letters are small. So it does with a figure that cannot be drawn again.

Synthetic data only.
"""

from __future__ import annotations

from dataclasses import replace
from functools import lru_cache
from io import BytesIO
import math
import os
from pathlib import Path
import re
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
os.environ.setdefault("MPLBACKEND", "Agg")

from docx import Document  # noqa: E402
from matplotlib.collections import PathCollection, QuadMesh  # noqa: E402
from matplotlib.text import Text  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from PIL import Image  # noqa: E402

import analysis_runs as ar  # noqa: E402
import apa_figures  # noqa: E402
import chart_studio as cs  # noqa: E402
import chart_views as cv  # noqa: E402
import figure_numbers  # noqa: E402
import figure_page as fp  # noqa: E402
from figure_grey import black_and_white  # noqa: E402
from interpretation_docx import CAPTION_ROOM, figure_room, letters_in, place_figure  # noqa: E402
from report_layout import APA7, BELOW, THESIS, ReportLayout  # noqa: E402
from test_result_language import COMMA, NAMES, english_in, wording  # noqa: E402
from test_result_screen import add, jobs  # noqa: E402
from test_number_style import prepare  # noqa: E402
from workspace_harness import Workspace  # noqa: E402
from workspace_text import t  # noqa: E402

PAGES = (APA7, THESIS, ReportLayout(50, 50, 20, 20, 1.5, BELOW))


@lru_cache(maxsize=1)
def every_job():
    return tuple(job for job in jobs() if job[3].draw is not None)


@lru_cache(maxsize=1)
def long_names() -> pd.DataFrame:
    """A survey with whole questions for names, and many groups."""
    rng = np.random.default_rng(39)
    factor = rng.normal(size=(240, 1))
    frame = pd.DataFrame(np.clip(np.round(3 + .8 * factor + rng.normal(size=(240, 40)) * .8), 1, 5),
                         columns=[f"item_{n:02d}" for n in range(1, 41)])
    asked = ("Es jūtu, ka spēju tikt galā ar ikdienas grūtībām",
             "Man ir viegli lūgt palīdzību citiem cilvēkiem",
             "Pēc darba dienas man pietiek spēka saviem vaļaspriekiem",
             "Mani satrauc domas par nākotni", "Es labi guļu lielāko daļu nakšu",
             "Es varu paļauties uz saviem draugiem")
    for n, question in enumerate(asked, 1):
        frame[question] = frame[f"item_{n:02d}"]
    work = ["Pilna laika darbs valsts iestādē", "Pilna laika darbs privātā uzņēmumā",
            "Nepilna laika darbs", "Studijas", "Bērna kopšanas atvaļinājums", "Pensija"]
    frame["darbs"] = rng.choice(work, 240)
    frame["dzimums"] = rng.choice(["sieviete", "vīrietis"], 240)
    frame["kurss"] = rng.choice([f"{n}. kurss" for n in range(1, 11)], 240)
    frame["grupa"] = rng.choice([f"G{n}" for n in range(1, 11)], 240)
    for n, name in enumerate(("emocionālais_izsīkums", "depersonalizācija", "darba_slodze",
                              "personīgie_sasniegumi", "miega_kvalitāte", "vecums_gados",
                              "darba_stāžs", "atbalsts")):
        frame[name] = np.round(30 + factor[:, 0] * (4 + n) + rng.normal(size=240) * 6, 1)
    return frame


SCALES = ("emocionālais_izsīkums", "depersonalizācija", "darba_slodze", "personīgie_sasniegumi",
          "miega_kvalitāte", "vecums_gados", "darba_stāžs", "atbalsts")
ITEMS = [f"item_{n:02d}" for n in range(1, 41)]
QUESTIONS = 6


@lru_cache(maxsize=1)
def hard_cases() -> dict:
    d = long_names()
    questions = [name for name in d.columns if " " in name]
    return {
        "15 categories": ar.run_descriptive(d.assign(vieta=[f"Pilsēta {n % 15}" for n in d.index]),
                                            "vieta", "nominal"),
        "a table of 10 by 10": ar.run_chi_square(d, "kurss", "grupa", True),
        "6 long groups": ar.run_omnibus(d, "darbs", "atbalsts", "kruskal", "scale", True, True),
        "6 long groups explored": ar.run_explore(d, "atbalsts", "darbs"),
        "40 items": ar.run_alpha(d, ITEMS, True),
        "whole questions": ar.run_alpha(d, questions, True),
        "whole questions in two plots": ar.run_omega(d, questions, True),
        "8 long variables": ar.run_matrix(d, list(SCALES), "pearson", True),
        "12 outcomes": ar.run_batch_groups(d, "dzimums", ITEMS[:12], scale="ordinal"),
        "4 mediators": ar.run_process(d, model="4", x="darba_slodze", y="emocionālais_izsīkums",
                                      mediators=SCALES[1:2] + SCALES[3:5] + SCALES[7:],
                                      resamples=1000),
        "covariates": ar.run_ancova(d, "emocionālais_izsīkums", "darbs", ["vecums_gados",
                                                                          "atbalsts"],
                                    "ancova", True),
    }


class Drawn:
    """What :meth:`Sheet.finish` was given and what it made of it."""

    def __init__(self, make, page=fp.Page(), words=None, grey=False):
        self.before = self.after = self.texts = None
        finish, sheet = fp.Sheet.finish, self

        def watched(made, *args):
            sheet.before = values(made.figure)
            found = finish(made, *args)
            sheet.sheet, sheet.figure, sheet.after = made, made.figure, values(made.figure)
            sheet.boxes = boxes(made.figure)
            return found

        style = words or figure_numbers.PROGRAM
        with mock.patch.object(fp.Sheet, "finish", watched), figure_numbers.written(style), \
                black_and_white(grey), fp.for_page(page):
            self.png = make()
        self.size = fp.size_of(self.png)


def values(figure) -> list:
    """The data of every plot: what is drawn at which value, and the scales."""
    found = []
    for axes in figure.axes:
        if axes.get_label() == "<colorbar>":
            continue
        found.append({
            "lines": [np.asarray(line.get_xydata(), float) for line in axes.lines],
            "points": [np.asarray(c.get_offsets(), float) for c in axes.collections
                       if isinstance(c, PathCollection)],
            "paths": [np.concatenate([p.vertices for p in c.get_paths()]) for c in axes.collections
                      if not isinstance(c, (PathCollection, QuadMesh)) and c.get_paths()],
            "bars": [np.asarray([p.get_x(), p.get_y(), p.get_width(), p.get_height()])
                     if hasattr(p, "get_width") else np.asarray(p.get_path().vertices)
                     for p in axes.patches],
            "cells": [np.asarray(c.get_array(), float) for c in (
                *axes.images, *(c for c in axes.collections if isinstance(c, QuadMesh)))],
            "scales": np.asarray([*axes.get_xlim(), *axes.get_ylim()]),
            "written": [text.get_text() for text in axes.texts],
        })
    return found


def boxes(figure) -> list[tuple[str, np.ndarray]]:
    """Every text that is drawn, with the corners of the box it fills."""
    figure.draw_without_rendering()             # a legend puts its texts in place then
    renderer, found = figure.canvas.get_renderer(), []
    outside = set()
    for axes in figure.axes:
        for axis in (axes.xaxis, axes.yaxis):
            drawn = set(map(id, axis._update_ticks())) if axes.axison else set()
            outside |= {id(text) for tick in (*axis.get_major_ticks(), *axis.get_minor_ticks())
                        if id(tick) not in drawn for text in (tick.label1, tick.label2)}
            if not axes.axison:
                outside |= {id(axis.label), id(axis.offsetText)}
    for text in figure.findobj(Text):
        if not text.get_text().strip() or not text.get_visible() or id(text) in outside:
            continue
        angle = text.get_rotation()
        if angle % 90 == 0:
            box = text.get_window_extent(renderer)
            found.append((text.get_text(), np.array([[box.x0, box.y0], [box.x1, box.y0],
                                                     [box.x1, box.y1], [box.x0, box.y1]])))
            continue
        # A turned text: the box it has before it is turned, turned with it.
        x, y = text.get_transform().transform(text.get_position())
        text.set_rotation(0)
        box = text.get_window_extent(renderer)
        x, y = text.get_transform().transform(text.get_position())
        text.set_rotation(angle)
        turn = math.radians(angle)
        corners = np.array([[box.x0, box.y0], [box.x1, box.y0], [box.x1, box.y1],
                            [box.x0, box.y1]]) - (x, y)
        found.append((text.get_text(), corners @ np.array(
            [[math.cos(turn), math.sin(turn)], [-math.sin(turn), math.cos(turn)]]) + (x, y)))
    return found


def overlap(one: np.ndarray, other: np.ndarray) -> float:
    """How deep two boxes, turned or not, go into each other (separating axes)."""
    deep = math.inf
    for corners in (one, other):
        for start, end in zip(corners, np.roll(corners, -1, axis=0)):
            side = end - start
            normal = np.array([-side[1], side[0]]) / (math.hypot(*side) or 1)
            a, b = one @ normal, other @ normal
            deep = min(deep, min(a.max(), b.max()) - max(a.min(), b.min()))
    return deep


@lru_cache(maxsize=None)
def drawn_in(language: str) -> tuple:
    """Every figure of the program for a page, drawn once in each language
    (the Latvian ones in black and white): (where, run, what was drawn)."""
    words = wording(language, NAMES, notation="point" if language == "en" else COMMA)
    return tuple(((key, options.get("method"), language), run,
                  Drawn(run.draw, words=words, grey=language == "lv"))
                 for key, _, options, run in every_job())


@lru_cache(maxsize=None)
def drawn_hard(page: fp.Page) -> tuple:
    return tuple((name, run, Drawn(run.draw, page)) for name, run in hard_cases().items())


class Case(unittest.TestCase):
    def check_layout(self, drawn, where, letters=10.0, small=False):
        """One size of letters, inside the figure, and none on another.
        ``small``: the numbers in the cells of a map may be smaller; the file
        says so then."""
        width, height = drawn.figure.get_size_inches() * fp.DPI
        sizes = {round(text.get_fontsize(), 3) for text in drawn.figure.findobj(Text)
                 if text.get_text().strip() and text.get_visible()}
        self.assertEqual(sizes, {letters, fp.smallest_letters(drawn.png)} if small else {letters},
                         where)
        for text, corners in drawn.boxes:
            self.assertGreaterEqual(corners.min(), -2, (where, text))
            self.assertLessEqual((corners - (width, height)).max(), 2, (where, text))
        slack = 0.012 * fp.DPI                  # less than a pixel on a screen
        for n, (text, corners) in enumerate(drawn.boxes):
            for other, others in drawn.boxes[n + 1:]:
                self.assertLess(overlap(corners, others), slack, (where, text, other))

    def check_values(self, drawn, where):
        self.assertEqual(len(drawn.before), len(drawn.after), where)
        for before, after in zip(drawn.before, drawn.after):
            for kind in ("lines", "points", "paths", "bars", "cells"):
                self.assertEqual(len(before[kind]), len(after[kind]), (where, kind))
                for a, b in zip(before[kind], after[kind]):
                    np.testing.assert_array_equal(a, b, f"{where} {kind}")


class RatioAxisTests(Case):
    def test_the_numbers_under_a_logarithmic_axis_stay(self):
        """They are as far apart as they are drawn, not as their values are."""
        chart = next(run for key, _, _, run in every_job() if key == "logistic_model")
        ratios = Drawn(chart.draw).figure.axes[0]
        self.assertEqual(ratios.get_xscale(), "log")
        named = [label.get_text() for label in ratios.get_xticklabels()]
        self.assertEqual(named, ["0.3", "0.5", "0.7", "1", "1.5", "2", "3"])


class DrawingTests(Case):
    def test_every_figure_has_the_same_values_and_letters_of_ten_points(self):
        count = 0
        for language in ("en", "lv", "ru"):
            for where, _, drawn in drawn_in(language):
                self.check_values(drawn, where)
                self.check_layout(drawn, where)
                self.assertEqual(drawn.size[0], 6.0, where)
                self.assertLessEqual(drawn.size[1], fp.Page().height, where)
                self.assertEqual(fp.smallest_letters(drawn.png), 10.0)
                note = fp.note_of(drawn.png)
                self.assertNotRegex(note, "\n")
                if language != "en":
                    self.assertIsNone(english_in(note), where)
                shown = " ".join(text for text, _ in drawn.boxes)
                self.assertNotRegex(shown, r"Figure \d|Note\.|\d+\. attēls|Рисунок \d", where)
                self.assertTrue(note or where[0] == "descriptive", where)
                count += 1
        self.assertGreater(count, 80)

    def test_no_word_is_cut_that_has_room(self):
        """The name of an axis is not divided inside a word, and a name beside a
        bar has one line where it fits."""
        for language in ("en", "ru"):
            for where, _, drawn in drawn_in(language):
                for panel in drawn.sheet.panels:
                    axes = panel.axes
                    for text, shown in ((panel.title, axes.get_title()),
                                        (panel.x_label, axes.get_xlabel()),
                                        (panel.y_label, axes.get_ylabel())):
                        words = [re.findall(r"[^\s_/-]+", part) for part in (shown, text)]
                        self.assertEqual(*words, where)
                    if where[0] == "conditional_process" and panel.listed:
                        self.assertEqual(panel.lines, 1)

    def test_the_scales_are_the_same_too(self):
        """But for lists of names, where numbers beside the bars need room."""
        for (key, *_), _, drawn in drawn_in("en"):
            for panel, before, after in zip(drawn.sheet.panels, drawn.before, drawn.after):
                if panel.drawing:
                    continue
                if not (panel.listed or panel.joined):
                    np.testing.assert_array_equal(before["scales"], after["scales"], key)
                    continue
                (low, high), (now, then) = before["scales"][:2], after["scales"][:2]
                self.assertLessEqual(now, low, key)
                self.assertGreaterEqual(then, high, key)
                self.assertLess(then - now, 1.6 * (high - low), key)

    def test_nothing_that_is_written_in_a_plot_is_lost(self):
        """A remark over the data goes to the note, and the pairs behind a
        coefficient too when a cell has no room for them."""
        for name, _, drawn in (*drawn_in("en"), *drawn_hard(fp.Page())):
            note = fp.note_of(drawn.png)
            for before, after in zip(drawn.before, drawn.after):
                for text in before["written"]:
                    if text in after["written"]:
                        continue
                    if "\nN = " in text or "\nE = " in text:
                        number = text.split("\n")[0].removeprefix("O = ")
                        self.assertTrue(any(found.split("\n")[0] == number
                                            for found in after["written"]), (name, text))
                        self.assertRegex(note, r"Each coefficient rests on|In each cell", name)
                    else:
                        self.assertIn(text + ".", note, name)

    def test_long_names_and_many_of_them(self):
        for page in (fp.Page(), figure_room(PAGES[-1])):            # 6 inches wide, and 4.3
            for name, _, drawn in drawn_hard(page):
                self.check_values(drawn, name)
                # A page of 110 mm has no room for ten columns of numbers.
                self.check_layout(drawn, (name, page.width), small=page.width < 5)
                self.assertAlmostEqual(drawn.size[0], page.width, 2)

    def test_on_the_screen_a_figure_is_what_it_was(self):
        for where, run, _ in drawn_in("en")[::4]:
            self.assertTrue(run.draw() == run.png, where)
            self.assertIsNone(fp.size_of(run.png))
            self.assertIsNone(fp.smallest_letters(run.png))


class StudioTests(Case):
    """Charts of Chart Studio, whose size and letters the researcher sets."""

    VIEWS = {
        "histogram": dict(kind="histogram", variables=SCALES[:1], density="normal"),
        "curves": dict(kind="histogram", variables=SCALES[:1], group="dzimums", density="kde"),
        "boxes": dict(kind="multi_boxplot", variables=SCALES),
        "boxes of groups": dict(kind="multi_boxplot", variables=SCALES[:4], group="dzimums",
                                multibox_layout="by_group"),
        "panels": dict(kind="multi_boxplot", variables=SCALES[:6], group="dzimums",
                       multibox_layout="panels"),
        "violins": dict(kind="violin", variables=SCALES[:1], group="darbs"),
        "points": dict(kind="scatter", variables=SCALES[:2], group="darbs", trend="ols"),
        "quantiles": dict(kind="qq", variables=SCALES[:5]),
        "lines": dict(kind="line", variables=("item_01", *SCALES[:3])),
        "map": dict(kind="heatmap", variables=SCALES),
        "facets": dict(kind="faceted", variables=SCALES[:1], group="darbs"),
    }

    def view(self, **settings):
        spec = cs.ChartSpec(**settings)
        names = [*spec.variables]
        source = cs.snapshot(long_names(), names, spec.group)
        return cv.ChartState(source=source, views=[spec], report=0)

    def drawn(self, state, page=fp.Page()):
        found = {}
        drawn = Drawn(lambda: found.setdefault("figure", state.report_figure(page=page))[0], None)
        return drawn, found["figure"]

    def test_every_kind_of_chart(self):
        for name, settings in self.VIEWS.items():
            state = self.view(**settings)
            drawn, (png, title, note) = self.drawn(state)
            self.check_values(drawn, name)
            self.check_layout(drawn, name)
            self.assertEqual(drawn.size[0], 6.0)
            self.assertEqual(state.report_letters(), 10.0)
            plain = state.report_figure()
            self.assertEqual((title, note), plain[1:], "its title and note are the same")
            self.assertIsNone(fp.size_of(plain[0]), "without a page it is what it was")

    def test_the_size_of_the_letters_is_the_researchers(self):
        state = self.view(**self.VIEWS["histogram"], font_size=12)
        drawn, _ = self.drawn(state)
        self.check_layout(drawn, "12 points", letters=12.0)
        self.assertEqual(fp.smallest_letters(drawn.png), 12.0)

    def test_a_size_the_researcher_has_set_is_kept(self):
        for size in (dict(width_in=9.0), dict(width_in=5.0, height_in=4.0), dict(height_in=5.0)):
            state = self.view(kind="scatter", variables=SCALES[:2], **size)
            png, _, _ = state.report_figure(page=fp.Page())
            plain, _, _ = state.report_figure()
            self.assertTrue((np.asarray(Image.open(BytesIO(png))) ==
                             np.asarray(Image.open(BytesIO(plain)))).all(), "not a pixel moves")
            width, height = fp.size_of(png)
            self.assertAlmostEqual(width, size.get("width_in", width), 2)
            self.assertAlmostEqual(height, size.get("height_in", height), 2)
            self.assertEqual(fp.smallest_letters(png), 9.0, "the numbers at the axes")
            on_page = 9 * min(1, (210 - 50.8) / 25.4 / width)
            self.assertAlmostEqual(letters_in(png, APA7), on_page, 1)

    def test_a_map_of_24_variables_says_that_its_numbers_are_small(self):
        state = self.view(kind="heatmap", variables=ITEMS[:24])
        drawn, _ = self.drawn(state)
        small = fp.smallest_letters(drawn.png)
        self.assertTrue(5 <= small < 10)
        self.assertEqual(letters_in(drawn.png), small)
        sizes = {text.get_fontsize() for text in drawn.figure.findobj(Text)
                 if text.get_text().strip() and text.get_visible()}
        self.assertEqual(sizes, {small, 10.0}, "the names have ten points")


class DocumentTests(Case):
    def placed(self, png, layout, note="A note.", **more):
        document = Document()
        section = document.sections[0]
        from docx.shared import Mm
        section.page_width, section.page_height = Mm(210), Mm(297)
        for side in ("left", "right", "top", "bottom"):
            setattr(section, f"{side}_margin", Mm(getattr(layout, side)))
        place_figure(document, BytesIO(png), layout, label="Figure 5", title="A title", note=note,
                     continued="Figure 5 (continued)", **more)
        return document

    def test_a_figure_stands_in_its_own_size(self):
        run = next(run for key, _, _, run in every_job() if key == "regression")
        for layout in PAGES:
            room = figure_room(layout)
            with fp.for_page(room):
                png = run.draw()
            document = self.placed(png, layout)
            picture = document.inline_shapes[0]
            width, height = fp.size_of(png)
            self.assertAlmostEqual(picture.width.inches, width, 2)
            self.assertAlmostEqual(picture.height.inches, height, 1)
            self.assertAlmostEqual(width, min(6.0, (210 - layout.left - layout.right) / 25.4), 2)
            self.assertEqual(letters_in(png, layout), 10.0)
            self.assertLessEqual(height, room.height)

    def test_a_note_has_room_on_the_page_of_its_figure(self):
        """A full page of plots leaves the lines of its note free."""
        run = next(run for key, _, _, run in every_job() if key == "conditional_process")
        room = figure_room(THESIS)
        with fp.for_page(room):
            png = run.draw()
        lines = len(fp.note_of(png)) / 88
        self.assertLessEqual(fp.size_of(png)[1] + lines * room.line, room.height)

    def test_forty_outcomes_go_on_over_the_page(self):
        run = ar.run_batch_groups(long_names(), "dzimums", ITEMS, scale="ordinal")
        room = figure_room(APA7)
        with fp.for_page(room):
            png = run.draw()
        self.assertGreater(fp.size_of(png)[1], 2 * room.height)
        pieces = fp.parts(png, room.height)
        whole = np.asarray(Image.open(BytesIO(png)).convert("L"))
        found = [np.asarray(Image.open(BytesIO(piece)).convert("L")) for piece in pieces]
        self.assertTrue((np.concatenate(found) == whole).all(), "nothing is lost between them")
        for piece, picture in zip(pieces, found):
            self.assertLessEqual(len(picture) / fp.DPI, room.height + 0.01)
            self.assertGreater(picture[-3:].min(), 250, "cut where nothing is drawn")
            self.assertAlmostEqual(Image.open(BytesIO(piece)).info["dpi"][0], fp.DPI, 0)
        for layout in (APA7, THESIS):
            document = self.placed(png, layout)
            texts = [p.text for p in document.paragraphs if p.text]
            self.assertEqual(len(document.inline_shapes), len(pieces) if layout is APA7
                             else len(fp.parts(png, figure_room(layout).height)))
            self.assertEqual({round(s.width.inches, 2) for s in document.inline_shapes}, {6.0})
            self.assertEqual(texts.count("Figure 5 (continued)"), len(document.inline_shapes) - 1)
            self.assertEqual(texts[-1], "Note. A note.", "once, under the last of them")
            self.assertEqual(sum("A title" in text for text in texts), 1)

    def test_a_picture_that_was_not_drawn_for_a_page(self):
        """As before: as wide as the page has room for, up to six inches."""
        for size, width in (((900, 500), 6.0), ((300, 1500), None)):
            target = BytesIO()
            Image.new("RGB", size, (90, 90, 90)).save(target, "PNG")
            picture = self.placed(target.getvalue(), APA7).inline_shapes[0]
            high = (297 - 50.8) / 25.4 - CAPTION_ROOM
            self.assertAlmostEqual(picture.width.inches, width or high * size[0] / size[1], 2)

    def test_the_png_file_has_the_size_of_the_figure_and_its_caption(self):
        run = next(run for key, _, _, run in every_job() if key == "ancova")
        with fp.for_page(fp.Page()):
            png = run.draw()
        note = fp.note_of(png)
        self.assertGreater(len(note), 250)
        file = apa_figures.make_apa7_export_png(png, "A title", figure_number=4, note=note)
        image = Image.open(BytesIO(file))
        self.assertAlmostEqual(image.info["dpi"][0], 300, 0)
        width, height = fp.size_of(png)
        self.assertAlmostEqual(image.width / 300, width + 2 * apa_figures.MARGIN, 2)
        self.assertEqual((image.info["Title"], image.info["Description"]),
                         ("Figure 4: A title", note))
        whole, plot = (np.asarray(Image.open(BytesIO(data)).convert("RGB")) for data in (file, png))
        left = round(apa_figures.MARGIN * 300)
        rows = [row for row in range(len(whole) - len(plot))
                if (whole[row:row + len(plot), left:left + plot.shape[1]] == plot).all()]
        self.assertEqual(len(rows), 1, "every pixel of it, once")
        with self.assertRaises(ValueError):
            apa_figures.make_apa7_export_png(png, "A title", note="x" * 1501)


class PageTests(Case):
    """From the pages of the program to its files."""

    def workspace(self, *methods, language="lv"):
        ws = Workspace(1440, language=language)
        self.addCleanup(ws.close)
        session = prepare(ws.app.session)
        for key, roles, options, run in every_job():
            if key in methods:
                session.toggle_report(add(session, key, roles, options, run).id)
        ws.app.navigate("reports")
        return ws

    def report(self, ws):
        ws.click("reports-export-docx")
        return Document(str(ws.saved[-1])), ws.app.pages["reports"].feedback

    def test_the_word_report(self):
        for language in ("en", "lv"):
            ws = self.workspace("groups", "regression", language=language)
            before = [entry.run.png for entry in ws.app.session.results]
            document, (message, tone) = self.report(ws)
            texts = [p.text for p in document.paragraphs]
            notes = [text for text in texts if "1.5 × IQR" in text or "1,5 × IQR" in text]
            boxes_drawn = [e for e in ws.app.session.results if e.method == "groups"]
            self.assertEqual(len(notes), len(boxes_drawn))
            self.assertTrue(notes[0].startswith({"en": "Note.", "lv": "Piezīme."}[language]))
            self.assertEqual({round(s.width.inches, 2) for s in document.inline_shapes}, {6.0})
            for part in document.part.package.iter_parts():
                if part.partname.startswith("/word/media/"):
                    self.assertEqual(letters_in(part.blob, APA7), 10.0)
            self.assertNotIn("10", message.replace(str(ws.saved[-1]), ""))
            self.assertTrue([entry.run.png for entry in ws.app.session.results] == before)

    def test_a_figure_that_cannot_be_drawn_again_is_named(self):
        ws = self.workspace("groups", "correlation")
        entry = ws.app.session.results[0]
        entry.run = replace(entry.run, draw=None)
        title = ws.app.session.result_title(entry)
        for programme, size in (("", "8"), ("du-psychology-2023", "10")):
            ws.choose("reports-programme", programme)
            with mock.patch.object(ws.app.projects, "recalculation", return_value=None):
                _, (message, _) = self.report(ws)
            self.assertIn(t("lv", "reports.small_letters", size=size, titles=title), message)

    def test_a_chart_with_small_letters_is_named(self):
        ws = self.workspace("correlation")
        entry = ws.app.session.results[0]
        state = ws.app.pages["charts"].state(entry)
        state.report = 0
        self.assertNotIn(entry.run.title, self.report(ws)[1][0])
        state.update(replace(state.view, width_in=12.0))
        self.assertIn(t("lv", "reports.small_letters", size="8", titles="").rstrip("."),
                      self.report(ws)[1][0])

    def test_the_files_of_one_result(self):
        for language in ("en", "ru"):
            ws = self.workspace("explore", language=language)
            entry = ws.app.session.results[0]
            page = ws.app.pages["results"]
            page._viewed.add(entry.id)
            ws.app.navigate("results")
            ws.click("export-docx")
            document = Document(str(ws.saved[-1]))
            picture = document.inline_shapes[0]
            self.assertAlmostEqual(picture.width.inches, 6.0, 2)
            blob, = (part.blob for part in document.part.package.iter_parts()
                     if part.partname.startswith("/word/media/"))
            self.assertEqual(letters_in(blob, APA7), 10.0)
            note = fp.note_of(blob)
            self.assertIn(note.split(". ", 1)[1], "\n".join(p.text for p in document.paragraphs))
            ws.click("export-png")
            self.assertAlmostEqual(Image.open(ws.saved[-1]).width / 300, 6.2, 1)


if __name__ == "__main__":
    unittest.main()
