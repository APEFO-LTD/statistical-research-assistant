"""The care of the answers (docs D56C, C2 to C5): the last step on the page of
a published questionnaire. How long the answers are kept, taking one back,
the end of a study, small groups, in which form the questions were shown, and
what was done.

Before anything is deleted, a dialog says what goes, what stays and what the
program cannot reach. The answers themselves are never shown here: who types
in a code does not need to know what that person said.
"""

from __future__ import annotations

import asyncio
from collections import Counter

import flet as ft

import survey_forms
import workspace_components as wc
import workspace_tokens as tk

EXPORTS = ("responses", "xlsx", "csv", "sav", "results", "bundle")
HISTORY = 12                    # so many of the last things done are shown at first


class CareStep:
    """``view``: the page of the version (``workspace_collection``)."""

    def __init__(self, view):
        self.view = view
        self.reset()

    def reset(self) -> None:
        self.opened: set[str] = set()
        self.groups: list[str] = []              # the questions of the small groups
        self.least = 0                           # 0: the usual size
        self.busy = False
        self.all_history = False

    @property
    def app(self):
        return self.view.app

    @property
    def _roots(self):
        return self.app.survey_root, self.app.project_root

    # ------------------------------------------------------------------- the step
    def build(self, survey, number: int, count: int) -> ft.Control:
        import survey_collection as sc
        import survey_history as history
        import survey_keeping as sk
        import survey_withdrawal as sw

        ui, root = self.app.ui, self.app.survey_root
        ended = next((day for one in sc.of_survey(root, survey.survey_id) if (day := one.state.get("ended_on"))), "")
        done = history.listed(root, survey.survey_id)
        if not count and not sw.gone(root, survey.survey_id):
            return wc.step_card(ui, number, ui.t("qcare.title"), self._history(done) if done else [], state="locked", summary=ui.t("qcare.locked"), data="qcare-step")
        content: list[ft.Control] = []
        if self.busy:
            content.append(wc.notice(ui, ui.t("qcare.busy"), "info", data="qcare-busy"))
        if ended and not count:
            content.append(wc.notice(ui, ui.t("qcare.ended", day=ended), "neutral", data="qcare-ended"))
        if count:
            now = sk.keeping(root, survey.survey_id)
            content += self._time(survey, now)
            content.append(ft.Row([
                wc.button(ui, ui.t("qcare.back"), lambda e: self.ask_code(survey), icon=ft.Icons.PERSON_REMOVE_OUTLINED, disabled=self.busy, data="qcare-back"),
                *([wc.button(ui, ui.t("qcare.longer"), lambda e: self.ask_longer(survey), kind="quiet", icon=ft.Icons.EDIT_CALENDAR_OUTLINED, data="qcare-longer")]
                  if now.told and now.state == "running" else []),
                *([wc.button(ui, ui.t("qcare.end"), wc.handler(self.ask_end, survey), kind="quiet", icon=ft.Icons.DELETE_SWEEP_OUTLINED, disabled=self.busy, data="qcare-end")]
                  if now.state not in ("soon", "over") else [])], wrap=True, spacing=tk.SPACE_2))
        content += [*self.view._told("care"), *(self._forms(survey, count) if count else []), *(self._small(survey) if count > 1 else []), *self._history(done)]
        return wc.step_card(ui, number, ui.t("qcare.title"), content, data="qcare-step")

    def _time(self, survey, now) -> list[ft.Control]:
        ui, shown = self.app.ui, []
        words = ui.t(f"qcare.time.{now.state}", day=now.until, days=max(0, now.days))
        if now.longer:
            words += "\n" + ui.t("qcare.time.longer", told=now.told, on=now.longer["on"], reason=now.longer["reason"])
        if now.state in ("soon", "over"):
            shown.append(wc.notice(ui, words, "warning" if now.state == "soon" else "danger", title=ui.t("qcare.time"), actions=[
                wc.button(ui, ui.t("qcare.end"), wc.handler(self.ask_end, survey), icon=ft.Icons.DELETE_SWEEP_OUTLINED, disabled=self.busy, data="qcare-end"),
                wc.button(ui, ui.t("qcare.longer"), lambda e: self.ask_longer(survey), kind="quiet", icon=ft.Icons.EDIT_CALENDAR_OUTLINED, data="qcare-longer")],
                data="qcare-time"))
        else:
            shown.append(wc.text(ui, words, tk.TYPE_BODY, data="qcare-time"))
        if now.undated and now.until:
            shown.append(wc.caption(ui, ui.t("qcare.time.undated", count=now.undated), data="qcare-undated"))
        return shown

    # -------------------------------------------------------------- in which form
    def _forms(self, survey, count: int) -> list[ft.Control]:
        """How many answers came in which form, when there is something to say."""
        import survey_collection as sc

        ui, root = self.app.ui, self.app.survey_root
        came = sc.origins(root, survey.survey_id)
        if not came:
            return []
        kept = {one.fingerprint: one for one in survey_forms.kept(root, survey.survey_id, "form")}
        named = Counter(origin.get("form", "") for origin in came.values())
        lines = [ui.t("qcare.forms.form", number=one.number, way=self._ways(one.content["presentation"]), theme=one.content["theme"]["name"], count=named[name])
                 for name, one in kept.items() if named[name]]
        for key, amount in (("before", named[""]), ("unknown", sum(named[name] for name in named if name and name not in kept)), ("here", count - len(came))):
            if amount:
                lines.append(ui.t(f"qcare.forms.{key}", count=amount))
        shown: list[ft.Control] = [wc.text(ui, f"{ui.t('qcare.forms')}: {'; '.join(lines)}", tk.TYPE_BODY, data="qcare-forms")]
        if len(lines) > 1:
            shown.append(wc.caption(ui, ui.t("qcare.forms.several"), data="qcare-forms-several"))
        return shown

    def _ways(self, presentation: dict) -> str:
        ways = dict.fromkeys([presentation["way"], *presentation["sections"].values()])
        return ", ".join(self.app.ui.t(f"qlook.way.{way}") for way in ways)

    # ----------------------------------------------------------------- small groups
    def _small(self, survey) -> list[ft.Control]:
        import survey_least as least
        from survey_storage import responses_dataframe

        ui = self.app.ui
        questions = [q for q in survey.questions if q["kind"] in least.BACKGROUND and not q.get("scale")]
        if not questions:
            return []
        chips = ft.Row([self._question_chip(q) for q in questions], wrap=True, spacing=tk.SPACE_2, run_spacing=tk.SPACE_2, data="qcare-small-questions")
        size = wc.text_field(ui, ui.t("qcare.small.least"), str(self.least or least.FEWEST), width=160, data="qcare-small-least", on_change=self._typed_least)
        size.input_filter = ft.NumbersOnlyInputFilter()
        content: list[ft.Control] = [wc.text(ui, ui.t("qcare.small.body"), tk.TYPE_BODY), chips, size]
        chosen = [q["key"] for q in questions if q["key"] in self.groups]
        if chosen and "qcare-small" in self.opened:
            fewest = self.least or least.FEWEST
            found = least.small_groups(responses_dataframe(self.app.survey_root, survey.survey_id).to_dict("records"), chosen, fewest)
            if found.people:
                names = {q["key"]: q["prompt"] for q in questions}
                lines = [ui.t("qcare.small.found", people=found.people, of=found.of, least=fewest, alone=found.alone),
                         *(ui.t("qcare.small.without", question=_short(names[name]), people=people) for name, people in found.without)]
                content.append(wc.notice(ui, "\n".join(lines), "warning", data="qcare-small-found"))
            else:
                content.append(wc.notice(ui, ui.t("qcare.small.none", least=fewest), "success", data="qcare-small-found"))
            content.append(wc.caption(ui, ui.t("qcare.small.note", least=fewest)))
        return [wc.expansion(ui, wc.text(ui, ui.t("qcare.small"), tk.TYPE_BODY), [ft.Container(ft.Column(content, spacing=tk.SPACE_3), padding=tk.SPACE_4)],
                             key="qcare-small", opened=self.opened, data="qcare-small")]

    def _question_chip(self, question: dict) -> ft.Control:
        ui, on = self.app.ui, question["key"] in self.groups

        def turn(e=None):
            self.groups = [name for name in self.groups if name != question["key"]] if on else [*self.groups, question["key"]]
            self.opened.add("qcare-small")
            self.app.render()

        return wc.chip(ui, _short(question["prompt"]), "info" if on else "neutral", icon=ft.Icons.CHECK_BOX if on else ft.Icons.CHECK_BOX_OUTLINE_BLANK, on_click=turn, data=f"qcare-small-{question['key']}")

    def _typed_least(self, e) -> None:
        text = (e.control.value or "").strip()
        size = int(text) if text.isdigit() else 0
        if 2 <= size <= 99 and size != self.least:
            self.least = size
            self.app.render()

    # ----------------------------------------------------------------- what was done
    def _history(self, done) -> list[ft.Control]:
        ui = self.app.ui
        if not done:
            return []
        lines = [f"{one.day} — {self._told(one)}" for one in reversed(done)]
        shown = lines if self.all_history else lines[:HISTORY]
        content: list[ft.Control] = [wc.text(ui, "\n".join(shown), tk.TYPE_BODY, selectable=True, data="qcare-history-lines"), wc.caption(ui, ui.t("qcare.history.note"))]
        if len(lines) > len(shown):
            content.insert(1, ft.Row([wc.button(ui, ui.t("qcol.import.all"), self._show_history, kind="quiet", data="qcare-history-all")]))
        return [wc.expansion(ui, wc.text(ui, ui.t("qcare.history"), tk.TYPE_BODY), [ft.Container(ft.Column(content, spacing=tk.SPACE_2), padding=tk.SPACE_4)],
                             key="qcare-history", opened=self.opened, data="qcare-history")]

    def _show_history(self, e=None) -> None:
        self.all_history = True
        self.app.render()

    def _told(self, entry) -> str:
        t, detail = self.app.ui.t, entry.detail
        if entry.kind == "page" and detail.get("form"):
            return t("qcare.history.page.form", form=detail["form"], information=detail.get("information") or "—")
        if entry.kind == "imported":
            return t("qcare.history.imported", received=detail.get("received", 0), taken=detail.get("taken", 0), known=detail.get("known", 0) + detail.get("twice", 0),
                     refused=sum((detail.get("refused") or {}).values()))
        if entry.kind == "exported":
            return t("qcare.history.exported", what=self._what(detail), rows=detail.get("rows", 0)) if detail.get("rows") else self._what(detail)
        values = {name: detail.get(name, "—") for name in ("number", "results", "until", "reason", "responses", "rows")}
        return t(f"qcare.history.{entry.kind}", **values)

    def _what(self, detail: dict) -> str:
        what = detail.get("what", "")
        return self.app.ui.t(f"qcare.what.{what}") if what in EXPORTS else str(what)

    # ------------------------------------------------------------------ keep longer
    def ask_longer(self, survey) -> None:
        import survey_keeping as sk

        app, ui, root, typed = self.app, self.app.ui, self.app.survey_root, {"until": "", "reason": ""}
        now, left = sk.keeping(root, survey.survey_id), wc.caption(self.app.ui, "", color=self.app.ui.p.danger, data="qcare-longer-problem")

        def save(e=None):
            if why := sk.problem(root, survey.survey_id, typed["until"].strip(), typed["reason"]):
                wc.set_text(left, ui.t(f"qcare.longer.problem.{why}"))
                app.page.update()
                return
            sk.keep_longer(root, survey.survey_id, typed["until"].strip(), typed["reason"])
            app.page.pop_dialog()
            self.view._say("care", "qcare.longer.done", "success", day=typed["until"].strip())

        def field(name, **more):
            return wc.text_field(ui, ui.t(f"qcare.longer.{name}"), "", width=440, on_change=lambda e: typed.update({name: e.control.value or ""}), data=f"qcare-longer-{name}", **more)

        app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, ui.t("qcare.longer.title"), tk.TYPE_TITLE_S), scrollable=True,
            content=ft.Container(ft.Column([wc.text(ui, ui.t("qcare.longer.body", told=now.told), tk.TYPE_BODY), field("until", hint="2030-12-31"), field("reason", multiline=True), left],
                                           spacing=tk.SPACE_3, tight=True), width=500),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(), kind="quiet", data="qcare-longer-cancel"),
                     wc.button(ui, ui.t("qcare.longer.save"), save, kind="primary", data="qcare-longer-save")]))

    # --------------------------------------------------------- taking a response back
    def ask_code(self, survey) -> None:
        """The code that a participant sent; what it would do comes next."""
        import survey_withdrawal as sw

        app, ui, typed = self.app, self.app.ui, {"code": ""}
        left = wc.caption(ui, ui.t("qcare.back.hint"), data="qcare-code-problem")

        async def look(e=None):
            try:
                found = await asyncio.to_thread(sw.find, *self._roots, survey, typed["code"])
            except sw.WithdrawalError as error:
                wc.set_text(left, ui.t(f"qcare.error.{error.reason}", **error.values))
                left.color = ui.p.danger
                app.page.update()
                return
            app.page.pop_dialog()
            self.show_found(found)

        field = wc.text_field(ui, ui.t("qcare.back.code"), "", multiline=True, width=480, on_change=lambda e: typed.update(code=e.control.value or ""), data="qcare-code")
        field.autofocus = True
        app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, ui.t("qcare.back.title"), tk.TYPE_TITLE_S), scrollable=True,
            content=ft.Container(ft.Column([wc.text(ui, ui.t("qcare.back.body"), tk.TYPE_BODY), field, left], spacing=tk.SPACE_3, tight=True), width=520),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(), kind="quiet", data="qcare-code-cancel"),
                     wc.button(ui, ui.t("qcare.back.look"), look, kind="primary", icon=ft.Icons.SEARCH, data="qcare-code-look")]))

    def show_found(self, found) -> None:
        """What goes, what stays, and what the program cannot reach."""
        app, ui, one = self.app, self.app.ui, found.kind == "withdrawn"
        said: list[ft.Control] = []
        if one:
            said.append(wc.text(ui, ui.t("qcare.back.found", number=found.numbers[0], day=found.day) + ". " + ui.t(f"qcare.back.found.{found.came}"), tk.TYPE_BODY,
                                weight=ft.FontWeight.W_600, data="qcare-found"))
            from datetime import date

            if found.until == "":
                said.append(wc.notice(ui, ui.t("qcare.back.until.never"), "warning", data="qcare-until"))
            elif found.until and found.until < date.today().isoformat():
                said.append(wc.notice(ui, ui.t("qcare.back.until.past", day=found.until), "warning", data="qcare-until"))
        goes, stays, yours = self.effects(found)
        for title, lines, name in (("qcare.goes", goes, "goes"), ("qcare.stays", stays, "stays"), ("qcare.yours", yours, "yours")):
            said += [wc.section_label(ui, ui.t(title)), wc.text(ui, "\n".join(f"• {line}" for line in lines), tk.TYPE_BODY, selectable=True, data=f"qcare-{name}")]

        async def do(e=None):
            app.page.pop_dialog()
            await self.withdraw(found)

        button = wc.button(ui, ui.t("qcare.back.do" if one else "qcare.end.do"), do, kind="primary", icon=ft.Icons.DELETE_OUTLINE, disabled=not one, data="qcare-do")
        if not one:
            def agreed(e):
                button.disabled = not bool(e.control.value if e.data is None else e.data)
                app.page.update()

            said.append(wc.check_line(ui, ui.t("qcare.end.yes"), False, agreed, data="qcare-end-yes"))
        app.page.show_dialog(ft.AlertDialog(
            modal=True, title=wc.heading(ui, ui.t("qcare.back.title" if one else "qcare.end.title"), tk.TYPE_TITLE_S), scrollable=True,
            content=ft.Container(ft.Column(said, spacing=tk.SPACE_2, tight=True), width=640),
            actions=[wc.button(ui, ui.t("common.cancel"), lambda e: app.page.pop_dialog(), kind="quiet", autofocus=True, data="qcare-cancel"), button]))

    def effects(self, found) -> tuple[list[str], list[str], list[str]]:
        t, one = self.app.ui.t, found.kind == "withdrawn"
        places = [*((place, "tables") for place in found.projects), *((place, "bin") for place in found.bin)]
        goes = [t("qcare.goes.response") if one else t("qcare.goes.responses", count=len(found.numbers))]
        goes += [t(f"qcare.goes.{key}", title=place.title, tables=", ".join(self._table(name, count) for name, count in place.datasets.items())) for place, key in places if place.datasets]
        results, quoting = [r for place, _ in places for r in place.results], [title for place, _ in places for _, title in place.quoting]
        if results:
            goes.append(t("qcare.goes.pictures"))
        if quoting:
            goes.append(t("qcare.goes.quoting" if one else "qcare.goes.quoting.all", titles=", ".join(self._title(title) for title in dict.fromkeys(quoting))))
        if not one:
            goes.append(t("qcare.goes.key"))
        stays = [t("qcare.stays.results", count=len(results)), t("qcare.stays.values")] if results else []
        groups = list(dict.fromkeys(name for place, _ in places for name in place.groups))
        if groups and one:
            stays.append(t("qcare.stays.groups", names=", ".join(groups)))
        stays += [t("qcare.stays.mark"), t("qcare.stays.questions")]
        yours = [t("qcare.yours.file" if one else "qcare.yours.files")] if found.came != "here" else []
        for entry in found.exported:
            rows = entry.detail.get("rows")
            yours.append(t("qcare.yours.exported", what=self._what(entry.detail), day=entry.day, rows=rows) if rows else t("qcare.yours.written", what=self._what(entry.detail), day=entry.day))
        if one and any(entry.detail.get("rows") for entry in found.exported):
            yours.append(t("qcare.yours.number", number=found.numbers[0]))
        for place, _ in places:
            yours += [t("qcare.yours.report", day=day, title=place.title) for day in place.reports if day >= found.since]
            yours += [t("qcare.yours.backup", name=name, day=day) for day, name in place.packages if day >= found.since]
            yours += [t("qcare.yours.linked", name=name, title=place.title) for name in place.linked]
            yours += [t("qcare.yours.unsure", name=name, title=place.title) for name in place.unsure]
        if notes := sum(place.notes for place, _ in places):
            yours.append(t("qcare.yours.notes", count=notes))
        if not one and found.copies:
            yours.append(t("qcare.yours.keys", days=", ".join(dict.fromkeys(found.copies))))
        return goes, stays, [*yours, t("qcare.yours.copies")]

    def _table(self, name: str, count: int) -> str:
        t = self.app.ui.t
        return t("qcare.goes.table.versions", name=name, count=count) if count > 1 else t("qcare.goes.table", name=name)

    def _title(self, title: str) -> str:
        return self.app.ui.t("qcare.goes.table", name=title)

    async def ask_end(self, survey) -> None:
        import survey_withdrawal as sw

        self.show_found(await asyncio.to_thread(sw.everything, *self._roots, survey))

    # -------------------------------------------------------------------- doing it
    async def withdraw(self, found) -> None:
        """One step. The open project is put down for it and taken up again."""
        import survey_collection as sc
        import survey_withdrawal as sw

        app, one = self.app, found.kind == "withdrawn"
        self.busy = True
        self.view.said.pop("care", None)
        app.render()

        def work():
            done = sw.withdraw(*self._roots, found)
            if not one and not done.left:
                sw.end(self.app.survey_root, found.survey)
            return done

        try:
            with app.projects.put_down():
                done = await asyncio.to_thread(work)
        except sw.WithdrawalError as error:
            self.busy = False
            self.view._say("care", f"qcare.error.{error.reason}", **error.values)
            return
        except sc.CollectionError as error:
            self.busy = False
            self.view._say("care", f"qcare.error.{error.reason}")
            return
        except Exception as error:                      # what was begun goes on at the next start
            self.busy = False
            self.view._say("care", "qcare.waits", names="—", error=error)
            return
        self.busy = False
        if not one:
            self.view.opened_keys.clear()
        if not app.projects.active:
            app.session.rows_gone(found.survey, found.numbers, found.kind)
        app.hub._reset_pages()
        if done.left:
            self.view._say("care", "qcare.waits", "warning", names=", ".join(dict.fromkeys(name for name, _ in done.left)), error=done.left[0][1])
        elif one:
            self.view._say("care", "qcare.back.done", "success", number=found.numbers[0], rows=done.rows, results=done.results)
        else:
            self.view._say("care", "qcare.end.done", "success", responses=done.responses, rows=done.rows, results=done.results)
        if app.projects.active:
            await app.hub.verify()


def _short(text: str, most: int = 60) -> str:
    return text if len(text) <= most else f"{text[:most - 1].rstrip()}…"


__all__ = ["CareStep"]
