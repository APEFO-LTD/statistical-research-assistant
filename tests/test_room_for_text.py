"""Room for the texts of a page (docs D55): a label stands on one line of its
field, a chosen answer can be read whole, and no column of a result's table
is hidden without a sign. Widths are estimated, because a page cannot measure
text; the numbers here were measured in the browser. Synthetic data only."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import flet as ft  # noqa: E402

import workspace_components as wc  # noqa: E402
import workspace_tokens as tk  # noqa: E402


class LabelTests(unittest.TestCase):
    """docs D55: a label longer than its field broke in two and lay over the text above it."""

    # Pixels of the label in the browser (Roboto, 100 %); Segoe UI is a few per cent wider.
    MEASURED = {
        "Reizinājuma loceklis (pēc izvēles): pirmais prediktors": 301,
        "Centrēt reizinājuma locekļa kvantitatīvos prediktorus ap vidējo": 353,
        "course_format: atsauces kategorija": 201,
        "Член-произведение (необязательно): первый предиктор": 339,
        "Событие: категория, которая объясняется": 252,
        "Mean-centre the quantitative predictors of the product term": 337}

    def test_a_field_is_as_wide_as_its_label_needs(self):
        ui = wc.Ui(tk.palette("light"))
        for label, pixels in self.MEASURED.items():
            with self.subTest(label):
                room = wc.dropdown(ui, label, [], None, width=100).width - 32
                self.assertGreaterEqual(room, pixels * 1.02)
                self.assertLess(room, pixels * 1.12 + 20)
        self.assertEqual(wc.dropdown(ui, "Alternative", [], None, width=320).width, 320)
        self.assertEqual(wc.dropdown(ui, "How often did you " * 9, [], None, width=320).width, wc.WIDEST)
        self.assertIsNone(wc.text_field(ui, "A title as long as the card", width=None).width)

    def test_a_chosen_answer_can_be_read_whole(self):
        ui = wc.Ui(tk.palette("light"))
        # 14 px letters, measured; the frame and the arrow take 68 px.
        for choice, pixels in {"Попарно: все, у кого есть обе переменные": 298,
                               "Pairwise: everyone who has both variables": 283,
                               "course_format · Nominālais (kategorijas)": 274}.items():
            with self.subTest(choice):
                room = wc.fitting(ui, "Missing values", 320, ["Short", choice]) - 68
                self.assertGreaterEqual(room, pixels * 1.02)
        self.assertEqual(wc.fitting(ui, "Missing values", 320, ["Short"]), 320)

    def test_larger_letters_need_more_room(self):
        label = next(iter(self.MEASURED))
        usual, large = (wc.text_field(wc.Ui(tk.palette("light"), text_scale=scale), label, width=100).width
                        for scale in (1.0, 1.25))
        self.assertGreater(large - 44, 1.24 * (usual - 44))


class TableTests(unittest.TestCase):
    """The p of a model with long names stood outside the page, and nothing said so."""

    HEADS = ("Оценка", "Значение", "Индивидуальный 95% ДИ", "p (без поправки)", "p (поправка Холма)")
    ROWS = (("Отношение шансов: faculty = Social sciences (относительно Business)", "1,16", "[0,51; 2,64]",
             "0,719", "—"), ("N", "160", "—", "—", "—"))

    def setUp(self):
        self.ui = wc.Ui(tk.palette("light"))

    def drawn(self, room, heads=HEADS, rows=ROWS):
        """(the table, the row that holds it) as the page has them."""
        row = next(c for c in wc.apa_table(self.ui, heads, rows, room=room).controls if isinstance(c, ft.Row))
        held = row.controls[0]
        return (held.content if isinstance(held, ft.Container) else held), row

    def test_a_table_with_enough_room_is_left_alone(self):
        table, row = self.drawn(1200)
        self.assertTrue(all(isinstance(column.label, ft.Text) for column in table.columns))
        self.assertEqual((table.heading_row_height, row.scroll), (40, ft.ScrollMode.AUTO))
        self.assertEqual(wc.column_widths(self.ui, self.HEADS, self.ROWS, 1200), ([None] * 5, False))

    def test_long_names_and_heads_take_two_lines_and_every_column_is_seen(self):
        widths, wider = wc.column_widths(self.ui, self.HEADS, self.ROWS, 770)      # a window of 1440 px
        self.assertFalse(wider)
        self.assertIsNone(widths[1], "one word")
        self.assertGreaterEqual(widths[0], 310 * 1.02, "Отношение шансов: faculty = Social sciences")
        self.assertGreaterEqual(widths[2], 105 * 1.02, "Индивидуальный")
        table, row = self.drawn(770)
        self.assertEqual(row.scroll, ft.ScrollMode.AUTO)
        self.assertEqual([getattr(c.label, "width", None) if isinstance(c.label, ft.Container) else None
                          for c in table.columns], widths)
        self.assertEqual(table.rows[0].cells[0].content.width, widths[0])
        self.assertIsInstance(table.rows[0].cells[3].content, ft.Text, "a number has no width to break in")

    def test_a_table_that_is_still_wider_shows_its_scroll_bar(self):
        widths, wider = wc.column_widths(self.ui, self.HEADS, self.ROWS, 500)
        self.assertTrue(wider)
        self.assertGreaterEqual(widths[0], 246 * 1.02, "two lines, never three: … = Social | sciences …")
        self.assertEqual(self.drawn(500)[1].scroll, ft.ScrollMode.ALWAYS)

    def test_the_tables_of_a_result_in_a_usual_window(self):
        from test_number_style import calculate, prepare
        from workspace_harness import Workspace

        warnings.simplefilter("ignore")
        ws = Workspace(width=1440, language="ru")
        self.addCleanup(ws.close)
        prepare(ws.app.session)
        roles = {"outcome": "passed_first_try", "predictors": ["study_hours"],
                 "factors": ["faculty", "course_format"]}
        run, options, confirms = calculate(ws.app.session, "logistic_model", roles, {
            "event": "1", "references": '{"faculty": "Business", "course_format": "on site"}',
            "compare": "faculty", "weights": "equal"})
        ws.app.session.add_result(run, method="logistic_model", roles=roles, options=options,
                                  confirms=confirms)
        ws.app.navigate("results")
        ws.app.pages["results"]._set_view("result-view-tables")
        tables = [c for c in ws.controls() if isinstance(c, ft.DataTable)]
        self.assertGreaterEqual(len(tables), 5)
        self.assertGreater(tables[0].heading_row_height, 40, "its heads have two lines")


if __name__ == "__main__":
    unittest.main()
