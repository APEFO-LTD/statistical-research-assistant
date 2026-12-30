"""What participants are told, as the researcher writes it (docs D56C, C1): a
step on the page of a published questionnaire, before its file is made.

The program brings the heads and a hint for each; it brings no sentence. What
is written is kept at once and can be left half done. A file for participants
is made only when the needed fields are filled in; the empty ones of the others
are named, because the program cannot know whether answers can be traced to a
person.
"""

from __future__ import annotations

from datetime import date

import flet as ft

import survey_forms
import survey_information as si
import workspace_components as wc
import workspace_tokens as tk

NEEDED, MORE = ("responsible", "contact", "purpose", "asked", "kept", "withdraw"), si.ASKED_FOR
CHOICES = ("quote", "reuse", "own")
LONG = {"purpose", "asked", "kept", "withdraw", "rights", "recipients"}


class InformationStep:
    """``view``: the page of the version (``workspace_collection``)."""

    def __init__(self, view):
        self.view = view
        self.reset()

    def reset(self) -> None:
        self.text: dict | None = None            # what is written now
        self.days: dict[str, str] = {}           # a day that is no day yet
        self.editing = False
        self.opened: set[str] = set()

    @property
    def app(self):
        return self.view.app

    # ------------------------------------------------------------- what is written
    def now(self, survey) -> dict:
        """The text of this version: what was written last, else the one that
        was given out last, else that of the version before."""
        if self.text is None:
            root = self.app.survey_root
            self.text = survey_forms.settings(root, survey.survey_id).get("information") or self._before(root, survey) or si.empty()
        return self.text

    @staticmethod
    def _before(root, survey) -> dict | None:
        from survey_storage import list_surveys

        versions = sorted((one for one in list_surveys(root) if one.family == survey.family and one.version <= survey.version),
                          key=lambda one: one.version, reverse=True)
        for one in versions:
            if one.survey_id != survey.survey_id and (kept := survey_forms.settings(root, one.survey_id).get("information")):
                return kept
            if given := survey_forms.kept(root, one.survey_id, "information"):
                return si.checked(given[-1].content)
        return None

    def missing(self, survey) -> list[str]:
        return si.missing(self.now(survey))

    def _write(self, survey, *, render: bool = False, **parts) -> None:
        whole = si.missing(self.text)
        self.text = {**self.text, **parts}
        survey_forms.choose(self.app.survey_root, survey.survey_id, information=si.checked(self.text))
        self.view.look.push()
        # A field that was filled in or emptied changes what is said below.
        if render or si.missing(self.text) != whole:
            self.app.render()

    def _field(self, survey, name: str, text: str) -> None:
        self._write(survey, fields={**self.text["fields"], name: text[:si.MOST]})

    def _day(self, survey, name: str, text: str) -> None:
        from survey_collection import is_day

        text = text.strip()
        if text and not is_day(text):
            self.days[name] = text
            return
        self.days.pop(name, None)
        self._write(survey, render=True, **{name: text})

    # ------------------------------------------------------------------- the step
    def build(self, survey, number: int, ready: bool) -> ft.Control:
        ui = self.app.ui
        if not ready:
            return wc.step_card(ui, number, ui.t("qinfo.title"), [], state="locked", summary=ui.t("qinfo.locked"), data="qinfo-step")
        text = self.now(survey)
        missing = si.missing(text)
        given = survey_forms.kept(self.app.survey_root, survey.survey_id, "information")
        if not missing and not self.editing:
            same = next((one for one in given if one.fingerprint == survey_forms.fingerprint(text)), None)
            said = ui.t("qinfo.done", number=same.number) if same else ui.t("qinfo.changed", number=given[-1].number) if given else ui.t("qinfo.done_new")
            return wc.step_card(ui, number, ui.t("qinfo.title"), [
                *self._left_empty(text), ft.Row([wc.button(ui, ui.t("qinfo.edit"), self._edit, kind="quiet", icon=ft.Icons.EDIT_OUTLINED, data="qinfo-edit")])],
                state="done", summary=said, data="qinfo-step")
        self.editing = True                      # it does not close under the hands of who writes
        content = [wc.text(ui, ui.t("qinfo.body"), tk.TYPE_BODY), *(self._text_field(survey, name, needed=True) for name in NEEDED), self._days(survey),
                   self._choices(survey),
                   wc.expansion(ui, wc.text(ui, ui.t("qinfo.more"), tk.TYPE_BODY), [ft.Container(ft.Column([
                       wc.caption(ui, ui.t("qinfo.more.body")), *(self._text_field(survey, name) for name in MORE)], spacing=tk.SPACE_3,
                       horizontal_alignment=ft.CrossAxisAlignment.STRETCH), padding=tk.SPACE_4)], key="qinfo-more", opened=self.opened, data="qinfo-more"),
                   *self._left_empty(text)]
        if missing:
            content.append(wc.notice(ui, ui.t("qinfo.missing", what=", ".join(self._named(name) for name in missing)), "warning", data="qinfo-missing"))
        else:
            content.append(ft.Row([wc.button(ui, ui.t("qinfo.close"), self._close, kind="primary", icon=ft.Icons.CHECK, data="qinfo-close")]))
        return wc.step_card(ui, number, ui.t("qinfo.title"), content, data="qinfo-step")

    def _named(self, name: str) -> str:
        t, (before, after) = self.app.ui.t, ("«", "»") if self.app.ui.language == "ru" else ("“", "”")
        return f"{before}{t(f'qinfo.field.{name}')}{after}" if name in si.FIELDS else t(f"qinfo.need.{name}")

    def _left_empty(self, text: dict) -> list[ft.Control]:
        ui, empty = self.app.ui, si.left_empty(text)
        if not empty:
            return []
        return [wc.caption(ui, ui.t("qinfo.more.empty", what=", ".join(self._named(name) for name in empty)) + " " + ui.t("qinfo.more.body"), data="qinfo-empty")]

    def _edit(self, e=None) -> None:
        self.editing = True
        self.app.render()

    def _close(self, e=None) -> None:
        self.editing = False
        self.app.render()

    def _text_field(self, survey, name: str, needed: bool = False) -> ft.Control:
        ui = self.app.ui
        field = wc.text_field(ui, ui.t(f"qinfo.field.{name}") + (" *" if needed else ""), self.text["fields"].get(name, ""), multiline=True,
                              hint=ui.t(f"qinfo.hint.{name}"), data=f"qinfo-{name}", on_change=lambda e: self._field(survey, name, e.control.value or ""))
        field.min_lines, field.max_length = 2 if name in LONG else 1, si.MOST
        return wc.wide(field)

    def _days(self, survey) -> ft.Control:
        ui, today = self.app.ui, date.today()

        def day(name: str, example: date) -> ft.Control:
            field = wc.text_field(ui, ui.t(f"qinfo.{name}") + (" *" if name == "kept_until" else ""), self.days.get(name, self.text[name]), width=300,
                                  hint=example.isoformat(), data=f"qinfo-{name}", on_change=lambda e: self._day(survey, name, e.control.value or ""))
            field.helper = ui.t("qinfo.day", day=example.isoformat())
            return field

        def can(e) -> None:
            on = bool(e.control.value if e.data is None else e.data)
            self.days.pop("withdraw_until", None)
            self.opened.add("withdraw") if on else self.opened.discard("withdraw")
            self._write(survey, render=True, withdraw_until=(self.text["withdraw_until"] if on else ""))

        possible = bool(self.text["withdraw_until"]) or "withdraw" in self.opened
        return ft.Column([ft.Row([day("kept_until", date(today.year + 5, 12, 31)), *([day("withdraw_until", date(today.year + 1, today.month, 1))] if possible else [])],
                                 wrap=True, spacing=tk.SPACE_3, run_spacing=tk.SPACE_3),
                          wc.check_line(ui, ui.t("qinfo.withdraw.can"), possible, can, data="qinfo-withdraw-can")], spacing=tk.SPACE_2)

    # -------------------------------------------------------------- what can be refused
    def _choices(self, survey) -> ft.Control:
        ui, choices = self.app.ui, self.text["choices"]
        rows: list[ft.Control] = [wc.section_label(ui, ui.t("qinfo.choices")), wc.caption(ui, ui.t("qinfo.choices.body"))]
        for place, one in enumerate(choices):
            kind = one["id"] if one["id"] in CHOICES else "own"
            field = wc.text_field(ui, f"{ui.t(f'qinfo.choice.{kind}')}: {ui.t('qinfo.choice.words')}", one["content"], multiline=True, data=f"qinfo-choice-{one['id']}",
                                  on_change=lambda e, place=place: self._choice(survey, place, e.control.value or ""))
            field.min_lines, field.max_length, field.expand = 1, si.CHOICE_MOST, True
            rows.append(ft.Row([field, wc.icon_button(ui, ft.Icons.DELETE_OUTLINE, ui.t("qlook.picture.remove"), lambda e, place=place: self._write(
                survey, render=True, choices=[c for n, c in enumerate(choices) if n != place]), data=f"qinfo-choice-{one['id']}-remove")]))
        if len(choices) < si.CHOICES_MOST:
            there = {one["id"] for one in choices}
            rows.append(ft.Row([wc.caption(ui, ui.t("qinfo.choice.add")), *(wc.button(ui, ui.t(f"qinfo.choice.{kind}"), lambda e, kind=kind: self._add(survey, kind),
                                                                                     kind="quiet", icon=ft.Icons.ADD, data=f"qinfo-add-{kind}")
                                                                           for kind in CHOICES if kind == "own" or kind not in there)], wrap=True, spacing=tk.SPACE_2,
                               vertical_alignment=ft.CrossAxisAlignment.CENTER))
        return ft.Column(rows, spacing=tk.SPACE_2, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    def _choice(self, survey, place: int, text: str) -> None:
        self._write(survey, choices=[{**one, "content": text[:si.CHOICE_MOST]} if n == place else one for n, one in enumerate(self.text["choices"])])

    def _add(self, survey, kind: str) -> None:
        there = {one["id"] for one in self.text["choices"]}
        name = kind if kind != "own" else next(f"own_{n}" for n in range(1, 99) if f"own_{n}" not in there)
        self._write(survey, render=True, choices=[*self.text["choices"], {"id": name, "content": ""}])


__all__ = ["InformationStep"]
