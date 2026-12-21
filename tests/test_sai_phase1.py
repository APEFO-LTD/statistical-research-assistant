"""SAI Phase 1: regression tests for the Stage 37 defects found in the
independent product audit (docs/product/sai/independent_product_ux_audit.md
§1.4, N1–N11). Each test failed on the baseline fb00e61 before its fix."""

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


if __name__ == "__main__":
    unittest.main()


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
