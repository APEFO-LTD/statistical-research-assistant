"""The fields of what a method asks beside its variables (docs D55).

The registry (``workspace_methods.Option``) says what kind of answer an option
takes: one of its choices, a typed number, a category of the data, what is
expected of each category, a reference category for each variable, or one of
the variables. The guided steps and the form of a method show the same fields;
both keep the answers as texts, and what is wrong with an answer is said by
``workspace_methods.option_problems``, never decided here.

A typed answer is kept with every key. The page is drawn again only when what
is typed becomes usable or stops being so, and when the field is left.
"""

from __future__ import annotations

import json

import flet as ft

import workspace_components as wc
import workspace_tokens as tk
from workspace_methods import (
    METHODS, option_categories, option_problems, read_references, reference_categories, side_names,
)
from workspace_text import label as engine_label

WIDTH = 320


class OptionFields:
    """The fields for the method on screen. ``now()``: its key, its roles and
    its options as they are, or None; ``put(key, value)`` keeps an answer."""

    def __init__(self, app, prefix: str, now, put):
        self.app, self.prefix, self.now, self.put = app, prefix, now, put
        self._shown: list = []

    # --------------------------------------------------------- what is missing
    def problems(self) -> list[tuple[str, dict]]:
        found = self.now()
        if found is None or not self.app.session.has_data:
            return []
        key, roles, options = found
        return option_problems(METHODS[key], roles, options, self.app.session)

    def _keep(self, key: str, value: str) -> None:
        self.put(key, value or "")
        self.app.render()

    def _type(self, key: str, value: str) -> None:
        before = bool(self.problems())
        self.put(key, value or "")
        if bool(self.problems()) != before:
            self.app.render()

    def _left(self, e=None) -> None:
        if self.problems() != self._shown:
            self.app.render()

    # -------------------------------------------------------------- the fields
    def controls(self, options) -> list[ft.Control]:
        """A field for each of these options, with a line on what it means."""
        found = self.now()
        if found is None:
            return []
        self._shown = self.problems()
        return [self._field(option, *found) for option in options]

    def _field(self, option, key: str, roles: dict, options: dict) -> ft.Control:
        ui = self.app.ui
        name, data = engine_label(ui.language, option.label), f"{self.prefix}-option-{option.key}"
        value = options.get(option.key, option.default)
        if option.kind == "number":
            field = wc.text_field(ui, name, value, width=WIDTH, data=data,
                                  on_change=lambda e: self._type(option.key, e.control.value))
            field.on_blur = field.on_submit = self._left
            if value and any(params.get("option") == (option.prompt or option.label)
                             for _, params in self._shown):
                field.error = ui.t("options.not_usable")
        elif option.kind == "expected":
            return self._expected(option, name, data, value, roles)
        elif option.kind == "references":
            return self._references(option, name, data, value, roles)
        else:
            choices = [(k, engine_label(ui.language, v)) for k, v in option.choices] \
                if option.kind == "choice" else \
                list(option_categories(option, roles, self.app.session).items())
            if option.kind == "variable" and not option.required:
                choices.insert(0, ("", ui.t("role.none")))
            field = wc.dropdown(ui, name, choices, value if value in dict(choices) else None,
                                on_select=lambda e: self._keep(option.key, e.control.value),
                                width=wc.fitting(ui, name, WIDTH, [text for _, text in choices]
                                                 if option.kind == "choice" else ()), data=data)
        if not option.hint:
            return field
        words = side_names(METHODS[key], roles, self.app.session)
        return ft.Column([field, wc.caption(ui, ui.t(option.hint, **words), data=f"{data}-hint")],
                         spacing=tk.SPACE_1, tight=True, width=field.width)

    # ---------------------------------------------------- reference categories
    def _references(self, option, name: str, data: str, value, roles: dict) -> ft.Control:
        """One category of each variable, with how many people it has."""
        from response_sets import counted

        ui, session = self.app.ui, self.app.session
        chosen = read_references(value)

        def pick(variable: str, code: str) -> None:
            now = read_references(self.now()[2].get(option.key))
            self._keep(option.key, json.dumps({**now, variable: code or ""}, ensure_ascii=False))

        fields = []
        for place, (variable, known) in enumerate(reference_categories(option, roles, session).items()):
            people = counted(session.df[variable])
            fields.append(wc.dropdown(
                ui, ui.t("option.reference_of", name=variable),
                [(code, ui.t("expected.row", name=text, n=people.get(code, 0)))
                 for code, text in known.items()],
                chosen.get(variable) if chosen.get(variable) in known else None,
                on_select=lambda e, v=variable: pick(v, e.control.value), width=WIDTH,
                data=f"{data}-{place}"))
        return ft.Column([ft.Row(fields, wrap=True, spacing=tk.SPACE_4, run_spacing=tk.SPACE_3),
                          wc.caption(ui, ui.t(option.hint), data=f"{data}-hint")],
                         spacing=tk.SPACE_1, tight=True, data=f"{data}-block")

    # ----------------------------------------------- the expected distribution
    def _expected(self, option, name: str, data: str, value, roles: dict) -> ft.Control:
        """What the researcher expects of each category: the same share for
        those that are ticked, or a share or a count typed for each."""
        from categorical_tests import codes_of
        from scale_register import parse_number

        ui, session = self.app.ui, self.app.session
        known = option_categories(option, roles, session)
        try:
            state = json.loads(value) if value else {}
        except json.JSONDecodeError:
            state = {}
        kind = state.get("kind")
        column = next((roles[r] for r in option.of if roles.get(r)), None)
        counts = codes_of(session.df[column]).value_counts().to_dict() if known else {}

        def keep(new: dict, draw: bool = True) -> None:
            (self._keep if draw else self._type)(option.key, json.dumps(new, ensure_ascii=False))

        def choose(new: str) -> None:
            keep({"kind": new, "codes": list(known)} if new == "equal" else
                 {"kind": new, "values": dict(state.get("values") or {})})

        rows: list[ft.Control] = [wc.dropdown(
            ui, name, [(k, ui.t(f"expected.{k}")) for k in ("equal", "share", "count")], kind,
            on_select=lambda e: choose(e.control.value), width=WIDTH, data=data)]
        if kind == "equal":
            chosen = [code for code in state.get("codes") or () if code in known]
            for place, (code, text) in enumerate(known.items()):
                n = int(counts.get(code, 0))
                rows.append(wc.checkbox(
                    ui, ui.t("expected.row", name=text, n=n), code in chosen,
                    lambda e, c=code: keep({"kind": "equal", "codes": [
                        k for k in known if (k in chosen) != (k == c)]}),
                    disabled=bool(n) and code in chosen, data=f"{data}-{place}"))
            if any(not counts.get(code) for code in known):
                rows.append(wc.caption(ui, ui.t("expected.equal_hint"), data=f"{data}-hint"))
        elif kind:
            values = dict(state.get("values") or {})

            def typed(code: str, text: str) -> None:
                # Read again: more than one field can be typed in before the
                # page is drawn anew.
                now = json.loads(self.now()[2][option.key])
                now["values"] = {**(now.get("values") or {}), code: text or ""}
                keep(now, draw=False)

            fields = []
            for place, (code, text) in enumerate(known.items()):
                field = wc.text_field(
                    ui, ui.t("expected.row", name=text, n=int(counts.get(code, 0))),
                    str(values.get(code, "")), width=WIDTH, data=f"{data}-{place}",
                    on_change=lambda e, c=code: typed(c, e.control.value))
                field.on_blur = field.on_submit = self._left
                fields.append(field)
            rows.append(ft.Row(fields, wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3))
            numbers = [parse_number(values.get(code) or "0") for code in known]
            if all(number is not None for number in numbers):
                total = session.number(f"{sum(numbers):.10g}")
                rows.append(wc.caption(ui, ui.t("expected.sum", total=total), data=f"{data}-sum"))
        return ft.Column(rows, spacing=tk.SPACE_4 if kind != "equal" else tk.SPACE_2, tight=True,
                         data=f"{data}-block")
