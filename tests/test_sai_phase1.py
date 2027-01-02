"""SAI Phase 1: regression tests for the Stage 37 defects found in the
independent product audit (docs/product/sai/independent_product_ux_audit.md
§1.4, N1–N11); each N-test failed on the baseline fb00e61 before its fix.
The remaining classes check the other Phase 1 items: AC-10 (question kinds
in one click), the dark theme's field text, the eleven-scale workflow and
SQLite migration integrity."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class N1RoleNamesTests(unittest.TestCase):
    """N1: "already vars.role.mediators" — every role a method can hold has
    its "already …" name in EN, LV and RU, so no raw key reaches the screen."""

    def test_every_method_role_has_its_already_name(self):
        import workspace_methods as wm
        import workspace_text as wt
        from workspace_variables import role_name

        roles = set()
        for spec in wm.METHODS.values():
            for role in spec.roles:
                roles.add(role_name(role))
                if role.key == "outcome":
                    roles.add("outcomes")
        for goal_roles in wm.GOAL_ROLES.values():
            for role in goal_roles:
                roles.add(role_name(role))
        missing = []
        for name in sorted(roles):
            key = f"vars.role.{name}"
            for language in ("en", "lv", "ru"):
                text = wt.t(language, key)
                if text == key or not text.strip():
                    missing.append(f"{key} [{language}]")
        self.assertEqual(missing, [])

    def test_the_mediation_form_names_the_mediator_role_in_words(self):
        import workspace_text as wt
        for language in ("en", "lv", "ru"):
            line = wt.t(language, "vars.why.role", names="SYN_SUP_MEAN",
                        role=wt.t(language, "vars.role.mediators"))
            self.assertNotIn("vars.role", line)



# ------------------------------------------------------------------ N2–N3
import sys as _sys
import tempfile as _tempfile
import warnings as _warnings

_sys.path.insert(0, str(ROOT / "tests"))


class _Opened:
    """The master fixture opened in the workspace harness (as the scales
    register tests open it)."""

    def opened(self):
        _warnings.simplefilter("ignore")
        from test_stage36_ux_baseline import CountingWorkspace
        import windows_gui_e2e as e2e

        folder = _tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        csv = e2e.master_fixture(Path(folder.name))
        ws = CountingWorkspace(root=Path(folder.name) / "root")
        self.addCleanup(ws.close)
        ws.app.projects.create("Fictional SAI study")
        self.assertTrue(ws.run(ws.app.load_path(str(csv))))
        ws.check("data-accept-confirm")
        ws.click("data-accept")
        ws.click("nav-data")
        return ws


class N2ConfirmationTests(_Opened, unittest.TestCase):
    """N2: the one-construct confirmation is kept while the scale's
    specification is the same, and a genuine change says why it no longer
    holds (it is never silently cleared)."""

    def test_the_same_specification_keeps_the_confirmation(self):
        import scale_register as sr
        d = sr.ScaleDefinition("S", ("a", "b", "c"), method="mean", min_answered=3)
        d = d.with_reverse("b", True).with_range(1, 4).confirm("one_construct", True)
        self.assertTrue(d.holds("one_construct"))
        # Typing the range again (each keystroke) ends with the same range: held.
        again = d.with_range(1, None).with_range(1, 4)
        self.assertTrue(again.holds("one_construct"))
        # Unmarking and marking the same item back: the same specification.
        self.assertTrue(d.with_reverse("b", False).with_reverse("b", True).holds("one_construct"))
        # A genuine change: not held, and the reason is named.
        changed = d.with_range(0, 4)
        self.assertFalse(changed.holds("one_construct"))
        self.assertEqual(changed.stale_reasons("one_construct"), ["range"])
        self.assertEqual(d.with_items(("a", "b")).stale_reasons("one_construct"), ["items"])

    def test_score_all_keeps_the_confirmation_and_the_row_says_what_waits(self):
        ws = self.opened()
        ws.click("scales-add")
        ws.type("scales-name", "LON_SUM")
        ws.click("scales-items:group:SYN_LON_")
        ws.check("scales-confirm-one_construct")          # ticked first …
        ws.check("scales-reverse-SYN_LON_03")             # … then the specification changes
        ws.type("scales-low", "1")
        ws.type("scales-high", "4")
        ws.segment("scales-method", "sum")
        ws.type("scales-min", "20")
        ws.app.render()
        import workspace_text as wt
        card = ws.app.pages["data"].scales
        self.assertFalse(card.definitions[0].holds("one_construct"))
        # The editor says why the tick went away, instead of clearing it silently.
        self.assertEqual(card.definitions[0].stale_reasons("one_construct"),
                         ["reverse", "range"])
        self.assertTrue(ws.has_text(wt.t("en", "scales.stale", what=", ".join(
            wt.t("en", f"scales.stale.{part}") for part in ("reverse", "range")))))
        ws.check("scales-confirm-one_construct")
        ws.click("scales-score-all")
        self.assertTrue(card.definitions[0].holds("one_construct"), "Score all cleared nothing")
        ws.click("scales-levels")
        self.assertFalse(ws.find("scales-check-all").disabled)



class N3TypingTests(_Opened, unittest.TestCase):
    """N3: typing a scale's name, minimum or range does not rebuild the page
    on every keystroke and keeps what is typed (spaces included) until the
    field is left."""

    def test_typing_does_not_render_and_the_name_is_trimmed_when_left(self):
        from unittest import mock

        ws = self.opened()
        ws.click("scales-add")
        with mock.patch.object(ws.app, "render", wraps=ws.app.render) as render:
            ws.type("scales-name", "L")              # the name problem is solved: shown once
            first = render.call_count
            for text in ("LO", "LON", "LON_", "LON_S", "LON_SU"):
                ws.type("scales-name", text)         # nothing else changes: no rebuild
            self.assertEqual(render.call_count, first)
            self.assertLessEqual(first, 1)
            for text in ("LON SUM", "LON SUM "):
                ws.type("scales-name", text)
        self.assertEqual(ws.find("scales-name").value, "LON SUM ")
        card = ws.app.pages["data"].scales
        self.assertEqual(card.definitions[0].name, "LON SUM ")       # as typed, space kept
        field = ws.find("scales-name")
        ws.dispatch(field.on_blur, None)
        self.assertEqual(card.definitions[0].name, "LON SUM")        # trimmed when left


class N4ThemeTests(_Opened, unittest.TestCase):
    """N4: the status bar follows the theme (it stayed white in dark mode)."""

    def test_the_status_bar_takes_the_theme_of_the_page(self):
        ws = self.opened()
        for choice in ("dark", "light", "dark"):
            ws.app.set_theme(choice)
            bar = ws.find("workspace-status-bar")
            self.assertEqual(bar.bgcolor, ws.app.ui.p.surface, choice)
            self.assertEqual(bar.border.top.color, ws.app.ui.p.border, choice)
            self.assertEqual(ws.find("workspace-status").color, ws.app.ui.p.text, choice)


class N7PlanWidthTests(_Opened, unittest.TestCase):
    """N7: the plan's text fields take the card's width (they stayed in a
    ~260 px column and clipped the drafted H0)."""

    def test_every_plan_text_field_expands_in_a_row(self):
        import flet as ft

        ws = self.opened()
        plan = ws.app.pages["project"].plan
        project = ws.app.projects.project
        plan._sync(project)
        plan.draft["hypotheses"].append({"id": "h1", "text": "H1 text", "null": "H0 text"})
        ws.app.navigate("project")
        fields = [c for c in ws.find_all("plan-") if isinstance(c, ft.TextField)]
        self.assertTrue(fields)
        narrow = [c.data for c in fields if c.width is None and not c.expand]
        self.assertEqual(narrow, [])


class N8NavigationTests(_Opened, unittest.TestCase):
    """N8: Russian navigation is not cut, "(prepared)" is translated and the
    context bar keeps a long dataset name short."""

    def test_sidebar_labels_take_two_lines_and_keep_their_full_name(self):
        import flet as ft

        ws = self.opened()
        ws.app.set_language("ru")
        ws.app.render()
        for button in ws.find_all("nav-"):
            if not isinstance(button, ft.TextButton):
                continue
            labels = [c for c in ws.controls(button) if isinstance(c, ft.Text) and c.value]
            if labels:
                self.assertGreaterEqual(labels[0].max_lines, 2, button.data)

    def test_prepared_is_translated_and_the_dataset_chip_is_short(self):
        import workspace_text as wt

        ws = self.opened()
        s = ws.app.session
        s.source_name = "synthetic_master_research_n180.csv (prepared)"
        for language in ("lv", "ru"):
            ws.app.set_language(language)
            chip = ws.find("context-dataset")
            texts = [c.value for c in ws.controls(chip) if getattr(c, "value", None)]
            label = " ".join(t for t in texts if isinstance(t, str))
            self.assertNotIn("(prepared)", label)
            self.assertIn(wt.t(language, "data.prepared_suffix"), chip.tooltip)
            self.assertLessEqual(len(label.split(" · ")[0]), 28)


# ------------------------------------------------------------------------ N9
def _master_frame():
    import json
    import pandas as pd

    _sys.path.insert(0, str(ROOT / "tests" / "fixtures" / "stage37"))
    import generate_master_fixture as fixture

    with _tempfile.TemporaryDirectory() as folder:
        csv, _spec = fixture.generate(Path(folder))
        return pd.read_csv(csv)


class N9FigureNumberTests(_Opened, unittest.TestCase):
    """N9: the figure number on screen, in the field and in the PNG and Word
    exports is one number: the chart's own fixed "Figure N" header is not
    shown, the field is localised and an invalid number is never exported."""

    def test_the_header_band_ends_at_the_first_blank_row(self):
        from PIL import Image
        from apa_figures import embedded_header_rows

        image = Image.new("RGB", (100, 200), "white")
        for y in list(range(4, 21)) + list(range(26, 200)):     # header to row 20, plot from 26
            for x in range(100):
                image.putpixel((x, y), (0, 0, 0) if y < 21 else (20, 80, 180))
        self.assertEqual(embedded_header_rows(image), 21)        # not 20: no sliver of the title
        full = Image.new("RGB", (100, 200), (20, 80, 180))       # no blank row: the fixed 10 %
        self.assertEqual(embedded_header_rows(full), 20)

    def test_only_charts_with_a_fixed_header_are_cropped_for_the_screen(self):
        from io import BytesIO
        from PIL import Image
        import analysis_runs as ar
        from apa_figures import screen_figure_png

        df = _master_frame()
        run = ar.run_correlation(df, "SYN_LON_TOTAL", "SYN_WELL_0_100", "pearson", "scale",
                                 "scale", True)
        shown = screen_figure_png(run.png, run.section)
        with Image.open(BytesIO(run.png)) as whole, Image.open(BytesIO(shown)) as cropped:
            self.assertEqual(cropped.width, whole.width)
            cut = whole.height - cropped.height
            self.assertTrue(0.085 * whole.height <= cut <= 0.14 * whole.height, cut)
            # The top row of what is shown is blank: no part of "Figure 2" or its title.
            self.assertGreaterEqual(cropped.convert("L").crop(
                (0, 0, cropped.width, 1)).getextrema()[0], 245)
        self.assertIs(screen_figure_png(b"not a png", "correlation"), b"not a png")
        self.assertIs(screen_figure_png(run.png, "process"), run.png)

    def _result(self):
        import analysis_runs as ar

        ws = self.opened()
        run = ar.run_correlation(ws.app.session.df, "SYN_LON_TOTAL", "SYN_WELL_0_100",
                                 "pearson", "scale", "scale", True)
        entry = ws.app.session.add_result(run, method="correlation")
        ws.app.navigate("results")
        return ws, entry

    def test_the_caption_follows_the_field_and_the_exports_print_the_same_number(self):
        import zipfile
        from io import BytesIO
        import flet as ft
        from PIL import Image
        from apa_figures import screen_figure_png

        ws, entry = self._result()
        title = entry.run.title
        self.assertTrue(ws.has_text(f"Figure 1. {title}"))
        image = next(c for c in ws.controls(ws.find("result-figure")) if isinstance(c, ft.Image))
        self.assertEqual(image.src, screen_figure_png(entry.run.png, entry.run.section))
        ws.type("export-figure-number", "3")
        self.assertTrue(ws.has_text(f"Figure 1. {title}"))       # typing does not rebuild
        ws.dispatch(ws.find("export-figure-number").on_blur, None)
        self.assertTrue(ws.has_text(f"Figure 3. {title}"))
        self.assertFalse(ws.has_text(f"Figure 1. {title}"))
        ws.click("export-png")
        with Image.open(BytesIO(ws.saved[-1].read_bytes())) as exported:
            self.assertEqual(exported.info["Title"], f"Figure 3: {title}")
        page = ws.app.pages["results"]
        name, writer = page.export_payload(entry, "docx")
        folder = _tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        written = writer(Path(folder.name) / name)
        with zipfile.ZipFile(written) as archive:
            document = archive.read("word/document.xml").decode("utf-8")
        self.assertIn("Figure 3", document)
        self.assertNotIn("Figure 1<", document)

    def test_an_invalid_number_is_explained_and_never_exported(self):
        import workspace_text as wt

        ws, entry = self._result()
        saved = len(ws.saved)
        for typed in ("abc", "0", "1000", ""):
            ws.type("export-figure-number", typed)
            ws.dispatch(ws.find("export-figure-number").on_blur, None)
            # ``error`` is what Flet shows under a field (D37: the program set
            # ``error_text``, which this version does not know).
            self.assertEqual(ws.find("export-figure-number").error,
                             wt.t("en", "results.figure_number_invalid"), typed)
            ws.click("export-png")
            self.assertEqual(len(ws.saved), saved, typed)
            self.assertTrue(ws.has_text(wt.t("en", "results.figure_number_invalid")))

    def test_the_field_label_is_localised(self):
        import workspace_text as wt

        ws, _entry = self._result()
        for language in ("en", "lv", "ru"):
            ws.app.set_language(language)
            self.assertEqual(ws.find("export-figure-number").label,
                             wt.t(language, "chart.figure_number"))
        self.assertEqual(wt.t("lv", "chart.figure_number"), "Attēla numurs")

    def test_the_word_export_rejects_a_number_out_of_range(self):
        import analysis_runs as ar
        from interpretation_docx import build_apa_docx

        run = ar.run_correlation(_master_frame(), "SYN_LON_TOTAL", "SYN_WELL_0_100", "pearson",
                                 "scale", "scale", True)
        for number in (0, 1000, True, "2"):
            with self.subTest(number=number), self.assertRaises(ValueError):
                build_apa_docx(run.evidence(), figure_number=number)
        document = build_apa_docx(run.evidence(), figure_number=12)
        self.assertIn("Figure 12", [p.text for p in document.paragraphs])


class N9PathDiagramTests(unittest.TestCase):
    """N9: in the Model 4 path diagram no estimate touches another label or
    another path, with one to four parallel mediators; the values printed
    are the model's own estimates, unchanged."""

    @classmethod
    def setUpClass(cls):
        cls.df = _master_frame().dropna(
            subset=["SYN_LON_TOTAL", "SYN_COPE_DIM1_MEAN", "SYN_SUP_MEAN", "SYN_WELL_0_100"])

    def _diagram(self, mediators):
        import dataclasses
        import matplotlib.pyplot as plt
        import process_charts as pc
        from process_models import ProcessSpec, fit_process

        spec = dataclasses.replace(ProcessSpec("4", "SYN_LON_TOTAL", "SYN_WELL_0_100",
                                               tuple(mediators)), resamples=500)
        result = fit_process(self.df.dropna(subset=list(mediators)), spec)
        fig, axes = plt.subplots(2, 2, figsize=(12.5, 9.2))
        self.addCleanup(plt.close, fig)
        ax = axes[0][0]
        pc._path_diagram(ax, result)
        fig.tight_layout()
        fig.canvas.draw()
        return result, ax, fig.canvas.get_renderer()

    def test_labels_on_one_or_two_paths_touch_no_other_path_or_label(self):
        import numpy as np
        from matplotlib.text import Annotation

        for mediators in (["SYN_COPE_DIM1_MEAN"], ["SYN_COPE_DIM1_MEAN", "SYN_SUP_MEAN"]):
            with self.subTest(k=len(mediators)):
                result, ax, renderer = self._diagram(mediators)
                arrows = [(np.array(a.xyann, float), np.array(a.xy, float)) for a in ax.texts
                          if isinstance(a, Annotation) and a.arrow_patch is not None]
                labels = [t for t in ax.texts
                          if " = " in t.get_text() and not isinstance(t, Annotation)]
                boxes = [(t.get_bbox_patch() or t).get_window_extent(renderer) for t in labels]
                for i in range(len(boxes)):
                    for j in range(i + 1, len(boxes)):
                        self.assertFalse(boxes[i].overlaps(boxes[j]),
                                         (labels[i].get_text(), labels[j].get_text()))
                for label, box in zip(labels, boxes):
                    anchor = np.array(label.get_position(), float)
                    for a, b in arrows:
                        t = np.clip(np.dot(anchor - a, b - a) / np.dot(b - a, b - a), 0, 1)
                        if np.linalg.norm(anchor - (a + t * (b - a))) < 0.05:
                            continue                      # the label sits on its own path
                        for u in np.linspace(0.0, 1.0, 80):
                            x, y = ax.transData.transform(a + u * (b - a))
                            self.assertFalse(box.contains(x, y), label.get_text())
                shown = " ".join(t.get_text() for t in labels)
                for j in range(len(mediators)):
                    self.assertIn(f"{result.estimate(f'a:m{j}').value:.3f}", shown)
                    self.assertIn(f"{result.estimate(f'b:m{j}').value:.3f}", shown)
                self.assertIn(f"{result.estimate('direct').value:.3f}", shown)

    def test_with_three_or_four_mediators_no_arrow_crosses_another_box(self):
        import numpy as np

        names = ["SYN_COPE_DIM1_MEAN", "SYN_SUP_MEAN", "age_years", "SYN_WELL_RAW"]
        for k in (3, 4):
            with self.subTest(k=k):
                result, ax, renderer = self._diagram(names[:k])
                boxes = [t for t in ax.texts if t.get_text().startswith("M")]
                self.assertEqual(len(boxes), k)
                extents = [b.get_bbox_patch().get_window_extent(renderer) for b in boxes]
                start = ax.transData.transform((2.0, 2.9))
                end_y = ax.transData.transform((8.0, 2.9))
                for j, extent in enumerate(extents):
                    text = boxes[j].get_text()
                    self.assertIn(f"{result.estimate(f'a:m{j}').value:.3f}", text)
                    self.assertIn(f"{result.estimate(f'b:m{j}').value:.3f}", text)
                    left = np.array([extent.x0, (extent.y0 + extent.y1) / 2])
                    right = np.array([extent.x1, (extent.y0 + extent.y1) / 2])
                    for a, b in ((start, left), (right, end_y)):
                        for t in np.linspace(0.0, 0.97, 60):
                            x, y = a + t * (b - a)
                            for other, box in enumerate(extents):
                                if other != j:
                                    self.assertFalse(box.contains(x, y), (k, j, other))



# -------------------------------------------------------------------- N10–N11
class N10CopyTests(_Opened, unittest.TestCase):
    """N10: no stale method count, "1 version" (not "1 versions"), every
    navigation shortcut named in Help, and the template button says what it
    does."""

    def test_the_method_tip_names_no_count(self):
        import workspace_text as wt

        for language in ("en", "lv", "ru"):
            self.assertIsNone(re.search(r"\d", wt.t(language, "journey.method.tip")), language)

    def test_plan_history_counts_versions_in_each_language(self):
        import workspace_text as wt

        expected = {("en", 1): "1 version", ("en", 2): "2 versions",
                    ("lv", 1): "1 versija", ("lv", 2): "2 versijas",
                    ("ru", 1): "1 версия", ("ru", 3): "3 версии", ("ru", 5): "5 версий"}
        for (language, count), words in expected.items():
            line = wt.t(language, "plan.history",
                        versions=wt.count_text(language, count, "versions"))
            self.assertIn(words, line)
            self.assertNotIn("versions)", line if count == 1 else "")

    def test_help_names_every_area_shortcut_and_ctrl_7_opens_the_project(self):
        import workspace_shell as shell
        import workspace_text as wt

        ws = self.opened()
        ws.app.navigate("help")
        for number, area in enumerate(shell.AREAS, start=1):
            self.assertTrue(ws.has_text(f"{number} {wt.t('en', f'nav.{area}')}"), area)
        self.assertTrue(ws.has_text("Ctrl+7"))
        ws.key("7", ctrl=True)
        self.assertEqual(ws.app.route, "project")
        ws.key("2", ctrl=True)
        self.assertEqual(ws.app.route, "data")          # Ctrl+1 … Ctrl+6 unchanged

    def test_the_template_button_says_use_this_template(self):
        import workspace_text as wt

        ws = self.opened()
        ws.app.navigate("questionnaires")
        button = ws.find("q-template-load")
        label = " ".join(c.value for c in ws.controls(button) if isinstance(
            getattr(c, "value", None), str)) or str(getattr(button, "content", ""))
        self.assertIn(wt.t("en", "q.template.use"), label)
        self.assertNotIn(wt.t("en", "common.continue"), label)


class N11FormScrollTests(_Opened, unittest.TestCase):
    """N11: an analysis form opened from the catalog starts at its top, not
    at the scroll position of the catalog."""

    def test_opening_a_method_scrolls_the_page_to_its_top(self):
        ws = self.opened()
        ws.app.navigate("analyze")
        ws.segment("analyze-mode", "all")
        before = len(ws.page.tasks)
        ws.click("method-correlation")
        scrolls = [(h, kw) for h, _a, kw in ws.page.tasks[before:]
                   if getattr(h, "__name__", "") == "scroll_to"]
        self.assertTrue(scrolls, "no scroll requested")
        handler, kwargs = scrolls[-1]
        self.assertIs(getattr(handler, "__self__", None), ws.app.page_control)
        self.assertEqual(kwargs.get("offset"), 0)



# ------------------------------------------------------------- AC-10, theme
class AC10QuestionKindTests(_Opened, unittest.TestCase):
    """AC-10: the kind of a research question is one click (all kinds are
    shown as buttons), so the measured beginner flow meets ≤ 20."""

    def test_the_kinds_are_buttons_and_one_click_chooses_one(self):
        import flet as ft
        import research_workflow as rw
        import workspace_components as wc

        ws = self.opened()
        ws.app.navigate("project")
        group = ws.find("plan-q0-type")
        keys = [b.data for b in ws.controls(group) if isinstance(b, ft.Button)]
        self.assertEqual(keys, list(rw.QUESTION_TYPES))
        self.assertIsNone(wc.chosen(group))
        ws.segment("plan-q0-type", "relate")
        self.assertEqual(wc.chosen(ws.find("plan-q0-type")), "relate")
        self.assertEqual(ws.app.pages["project"].plan.draft["questions"][0]["type"], "relate")


class DarkThemeTextTests(unittest.TestCase):
    """Found while checking AC-10 in the dark theme: the text typed in a field
    and its hint were drawn black on the dark surface, because the theme's
    text styles had no colour and Flet uses them in place of Flutter's."""

    def test_every_text_style_and_the_hint_take_the_palettes_colours(self):
        import workspace_tokens as tk

        for mode in ("light", "dark"):
            p = tk.palette(mode)
            theme = tk.build_theme(mode)
            for role in tk.MATERIAL_SIZES:
                self.assertEqual(getattr(theme.text_theme, role).color, p.text, (mode, role))
            self.assertEqual(theme.hint_color, p.text_muted, mode)



# --------------------------------------------------------------- 11 scales
# The eleven scales of a full study on the master fixture: loneliness,
# support and wellbeing by their name groups, and eight coping dimensions by
# item ranges. The fixture defines only dimension 1 (items 1–7); the other
# seven are a synthetic split of items 8–52, for measuring the workload only.
_COPE = ((1, 7), (8, 13), (14, 19), (20, 26), (27, 32), (33, 39), (40, 45), (46, 52))
ELEVEN_SCALES = (
    ("LON_SUM", [f"SYN_LON_{n:02d}" for n in range(1, 21)], "sum", 20, None),
    ("SUP_AVG", [f"SYN_SUP_{n:02d}" for n in range(1, 13)], "mean", 10, None),
    ("WELL_SUM", [f"SYN_WELL_{n:02d}" for n in range(1, 6)], "sum", 5, None),
    *((f"COPE{d}_AVG", [f"SYN_COPE_{n:02d}" for n in range(a, b + 1)], "mean", b - a,
       f"SYN_COPE_{a:02d}..SYN_COPE_{b:02d}") for d, (a, b) in enumerate(_COPE, start=1)),
)


class ElevenScalesTests(_Opened, unittest.TestCase):
    """The Stage 37 target for a whole study's scales: eleven scales defined,
    scored, their scores' level confirmed and their reliability checked in
    ≤ 50 interactions (the counting rule of docs/stage37/measure_baseline.py:
    a click, a tick or a segment 1, a dropdown 2; typed fields apart). Every
    scale's own one-construct confirmation is given; scores and α equal an
    oracle."""

    def test_eleven_scales_in_at_most_fifty_interactions(self):
        import numpy as np

        ws = self.opened()
        segments = []
        original = ws.segment

        def counted_segment(data, key):
            segments.append(data)
            return original(data, key)

        ws.segment = counted_segment
        typed = []
        original_type = ws.type

        def counted_type(data, value):
            typed.append(data)
            return original_type(data, value)

        ws.type = counted_type
        ws.counts.clear()
        ws.strict_views = True                    # only what is on screen (SAI Phase 3, D14)
        ws.segment("data-view", "data-view-scales")       # the Scales view: one click
        for name, items, method, minimum, by_range in ELEVEN_SCALES:
            ws.click("scales-add")
            ws.type("scales-name", name)
            if by_range is None:
                ws.click(f"scales-items:group:{items[0][:-2]}")
            else:
                ws.type("scales-items:search", by_range)
                ws.click("scales-items:select-shown")
            ws.segment("scales-method", method)
            ws.type("scales-min", str(minimum))
            ws.check("scales-confirm-one_construct")
        card = ws.app.pages["data"].scales
        self.assertEqual([list(d.items) for d in card.definitions],
                         [s[1] for s in ELEVEN_SCALES])
        ws.click("scales-score-all")
        ws.click("scales-levels")
        session = ws.app.session
        before = len(session.results)
        with _warnings.catch_warnings():
            _warnings.simplefilter("ignore")
            ws.click("scales-check-all")
        interactions = ws.total + len(segments)
        self.assertLessEqual(interactions, 50, "11 scales: interactions")
        self.assertEqual(interactions, 1 + 11 * 4 + 3)   # the view, 4 per scale, 3 for all
        self.assertEqual(len(typed), 11 * 2 + 8, "typed fields (names, minimums, 8 ranges)")
        frame = session.df
        for name, items, method, minimum, _ in ELEVEN_SCALES:
            values = frame[items].to_numpy(dtype=float)
            answered = (~np.isnan(values)).sum(axis=1)
            if method == "sum":
                expected = np.where(answered == len(items), np.nansum(values, axis=1), np.nan)
            else:
                with np.errstate(invalid="ignore", divide="ignore"):
                    expected = np.nansum(values, axis=1) / answered
            expected = np.where(answered >= minimum, expected, np.nan)
            self.assertTrue(np.allclose(frame[name].to_numpy(dtype=float), expected,
                                        equal_nan=True, rtol=0, atol=1e-12), name)
            self.assertEqual(session.level(name), "scale", name)
        results = [e for e in session.results[before:] if e.method == "item_diagnostics"]
        self.assertEqual([list(e.roles["items"]) for e in results], [s[1] for s in ELEVEN_SCALES])
        for entry, (_name, items, *_rest) in zip(results, ELEVEN_SCALES):
            complete = frame[items].dropna().to_numpy(dtype=float)
            k = complete.shape[1]
            alpha = k / (k - 1) * (1 - complete.var(axis=0, ddof=1).sum()
                                   / complete.sum(axis=1).var(ddof=1))
            self.assertAlmostEqual(entry.run.result.alpha.value, alpha, delta=1e-9)
            self.assertEqual(entry.confirms, {"one_construct": True})


class MigrationIntegrityTests(unittest.TestCase):
    """Phase 1, SQLite migration integrity: a format-5 project (what a 36.8
    build left) opened by this build keeps every row of every table it had,
    passes SQLite's own integrity and foreign-key checks, and its backup is
    the untouched format-5 database. Content equality, not byte identity:
    the migration adds a table, so the file itself changes."""

    # Opening a project records when it was opened (project_store: UPDATE
    # project SET last_opened_at); that one value is meant to change.
    OPENED = {("project", "last_opened_at")}

    @staticmethod
    def _rows(path, *, without=()):
        import sqlite3
        from contextlib import closing

        with closing(sqlite3.connect(path)) as db:
            tables = [r[0] for r in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name")]
            found = {}
            for table in tables:
                columns = ", ".join(f'"{r[1]}"' for r in db.execute(f'PRAGMA table_info("{table}")')
                                    if (table, r[1]) not in without)
                found[table] = sorted(map(repr, db.execute(f'SELECT {columns} FROM "{table}"')))
            return found

    @staticmethod
    def _opened_at(path) -> str:
        import sqlite3
        from contextlib import closing

        with closing(sqlite3.connect(path)) as db:
            return db.execute("SELECT last_opened_at FROM project").fetchone()[0]

    @staticmethod
    def _checks(path):
        import sqlite3
        from contextlib import closing

        with closing(sqlite3.connect(path)) as db:
            return (db.execute("PRAGMA integrity_check").fetchall(),
                    db.execute("PRAGMA foreign_key_check").fetchall(),
                    db.execute("PRAGMA user_version").fetchone()[0])

    def test_a_format_5_project_keeps_every_row_and_passes_sqlite_checks(self):
        import sqlite3
        from contextlib import closing

        _sys.path.insert(0, str(ROOT / "tests"))
        import project_store as ps
        import test_stage37_store as store_tests

        with _tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            store = ps.ProjectStore(base / "projects")
            info = store.create("Format five, every row")
            with store.open(info.id) as project:
                project.add_question("Does sleep relate to stress?")
                dataset = project.import_dataset(ROOT / "examples" / "sample_scale.csv",
                                                 mode="copy")
                store_tests.Case.groups_run(self, project, dataset)
                project.save_plan({"objectives": "Kept", "hypotheses": [
                    {"text": "Group B reports more stress", "priority": "primary"}]})
            database = info.path / ps.DB_NAME
            with closing(sqlite3.connect(database)) as db, db:    # what a 36.8 build left
                db.execute("DROP TABLE protocol_records")
                db.execute("PRAGMA user_version = 5")
            before = self._rows(database)
            kept_before = self._rows(database, without=self.OPENED)
            opened_before = self._opened_at(database)
            self.assertEqual(self._checks(database), ([("ok",)], [], 5))
            self.assertTrue(any(before.values()), "the fixture holds rows")

            with ps.ProjectStore(base / "projects").open(info.id):
                pass                                            # opening migrates

            after = self._rows(database, without=self.OPENED)
            self.assertEqual(self._checks(database), ([("ok",)], [], 6))
            self.assertEqual(set(after) - set(before), {"protocol_records"},
                             "the migration only adds")
            self.assertEqual({table: after[table] for table in before}, kept_before,
                             "every row of every table it had is kept")
            self.assertGreaterEqual(self._opened_at(database), opened_before,
                                    "only the time of opening moves, forward")
            self.assertEqual(after["protocol_records"], [])
            backups = list((base / "projects" / ps.BACKUPS).glob(f"{info.id}-v5-*.sqlite3"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(self._checks(backups[0]), ([("ok",)], [], 5))
            self.assertEqual(self._rows(backups[0]), before, "the backup is the format-5 data")


if __name__ == "__main__":
    unittest.main()
