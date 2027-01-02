"""The command palette (SAI Phase 4, D17): ``Ctrl+K`` on every page.

One field and a list of what can be reached from the keyboard: the pages
(with their own shortcuts), the views of the Data page, the project's
results by title, the presentation level (Guided, Standard, Expert), the
theme and the interface language. Typing narrows the list (every word must
appear) and adds the Research Handbook's articles, found by title and
keyword (D29); the arrow keys move the highlight, Enter opens it and Esc
closes the palette.

A command only opens or shows something. None of them runs an analysis,
gives a confirmation, changes data, deletes, exports or sends anything, so
the palette never shortens a step that the science needs; those stay on
their pages, with their checks.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import flet as ft

import user_settings as us
import workspace_components as wc
import workspace_tokens as tk


@dataclass(frozen=True)
class Command:
    id: str                    # data of its row: palette-item-{id}
    label: str
    group: str                 # Page, View, Result, Setting
    hint: str                  # its own shortcut, if it has one
    run: Callable[[], object]  # may return an awaitable
    words: str = ""            # also found by these (a Handbook article's keywords)


def words(text: str) -> list[str]:
    return [w for w in (text or "").casefold().split() if w]


def matches(command: Command, query: str) -> bool:
    """Every word of the query appears in the label, the group or the
    command's own words."""
    haystack = f"{command.label} {command.group} {command.words}".casefold()
    return all(word in haystack for word in words(query))


class CommandPalette:
    MAX_RESULTS = 20         # results of the project offered by title, newest first
    MAX_ARTICLES = 8         # Handbook articles offered for what is typed

    def __init__(self, app):
        self.app = app
        self.dialog: ft.AlertDialog | None = None
        self.query = ""
        self.index = 0
        self.field: ft.TextField | None = None
        self.rows: ft.Column | None = None
        self.empty: ft.Text | None = None

    # ------------------------------------------------------------ commands
    def commands(self) -> list[Command]:
        app = self.app
        ui = app.ui
        page, view, result, setting = (ui.t("palette.group.page"), ui.t("palette.group.view"),
                                       ui.t("palette.group.result"),
                                       ui.t("palette.group.setting"))
        from workspace_shell import AREAS, PRESENTATION_KEYS

        found: list[Command] = []
        keys = {area: f"Ctrl+{number}" for number, area in enumerate(AREAS, start=1)}
        routes = list(AREAS)
        if app.projects.active:
            routes.insert(1, "project")
            keys["project"] = "Ctrl+7"
        keys["help"] = "F1"
        for route in routes + ["settings", "help", "review"]:
            found.append(Command(f"page-{route}", ui.t(f"nav.{route}"), page, keys.get(route, ""),
                                 lambda r=route: app.navigate(r)))
        if app.session.has_data:
            data = app.pages["data"]
            for name, label in data.VIEWS.items():
                found.append(Command(
                    f"data-{name}", ui.t("palette.data_view", view=ui.t(label)), view, "",
                    lambda n=name: self._data_view(n)))
        for entry in list(reversed(app.session.results))[:self.MAX_RESULTS]:
            # By its name on every page; its English one finds it too.
            title = app.session.result_title(entry)
            found.append(Command(f"result-{entry.id}", f"{entry.id}. {title}", result, "",
                                 lambda i=entry.id: self._result(i), words=entry.title))
        for level, shortcut in zip(us.PRESENTATIONS, PRESENTATION_KEYS):
            found.append(Command(
                f"presentation-{level}",
                ui.t("presentation.name", level=ui.t(f"presentation.{level}")), setting,
                shortcut, lambda v=level: app.set_presentation(v)))
        found.append(Command(
            "theme", ui.t("context.theme_dark") if app.session.theme == "light"
            else ui.t("context.theme_light"), setting, "Ctrl+Shift+L", app.toggle_theme))
        for code in us.LANGUAGES:
            found.append(Command(f"language-{code}",
                                 ui.t("palette.language", name=us.LANGUAGE_NAMES[code]), setting,
                                 "", lambda c=code: app.set_language(c)))
        found.append(Command("open-data", ui.t("data.open"), page, "Ctrl+O",
                             app.open_data_dialog))
        found.append(Command("page-handbook", ui.t("nav.handbook"), page, "",
                             lambda: app.pages["handbook"].read()))
        found.append(Command("page-requirements", ui.t("req.page.title"), page, "",
                             lambda: app.navigate("requirements")))
        found.append(Command("page-planner", ui.t("planner.title"), page, "",
                             lambda: app.navigate("planner")))
        return found

    def articles(self) -> list[Command]:
        """The Handbook's articles, only once something is typed: they come
        after the commands and never crowd the list the palette opens with."""
        if not words(self.query):
            return []
        handbook = self.app.pages["handbook"]
        book = handbook.book()
        group = self.app.ui.t("palette.group.handbook")
        found = (Command(f"handbook-{article_id}", book.article(article_id).title, group, "",
                         lambda a=article_id: handbook.read(a),
                         " ".join(book.article(article_id).keywords))
                 for article_id in book.order())
        return [c for c in found if matches(c, self.query)][:self.MAX_ARTICLES]

    def shown(self) -> list[Command]:
        return [c for c in self.commands() if matches(c, self.query)] + self.articles()

    def _data_view(self, name: str) -> None:
        self.app.pages["data"].view = name
        self.app.navigate("data")

    def _result(self, entry_id: int) -> None:
        self.app.session.selected_result = entry_id
        self.app.navigate("results")

    # -------------------------------------------------------------- dialog
    @property
    def is_open(self) -> bool:
        return self.dialog is not None

    def open(self) -> None:
        if self.is_open:
            return
        app, ui = self.app, self.app.ui
        self.query, self.index = "", 0
        self.field = wc.text_field(ui, ui.t("palette.field"), on_change=self._typed,
                                   data="palette-field")
        self.field.autofocus = True
        self.field.on_submit = self._submit
        self.field.prefix_icon = ft.Icons.SEARCH
        self.rows = ft.Column(spacing=2, scroll=ft.ScrollMode.AUTO, height=360,
                              data="palette-items")
        self.empty = wc.caption(ui, "", data="palette-empty")
        self._fill()
        content = ft.Container(ft.Column([
            self.field, wc.caption(ui, ui.t("palette.keys"), color=ui.p.text_secondary),
            self.rows, self.empty], spacing=tk.SPACE_2, tight=True),
            width=min(640, max(320, app.content_width - 64)))
        self.dialog = ft.AlertDialog(
            title=wc.heading(ui, ui.t("palette.title"), tk.TYPE_TITLE_S),
            content=content, on_dismiss=self._dismissed, data="palette")
        app.page.show_dialog(self.dialog)

    def close(self) -> None:
        if self.dialog is None:
            return
        self.dialog = None
        self.app.page.pop_dialog()

    def _dismissed(self, e=None) -> None:
        self.dialog = None        # closed by the window (Esc or a click beside it)

    def _fill(self) -> None:
        ui = self.app.ui
        shown = self.shown()
        self.index = min(self.index, max(0, len(shown) - 1))
        rows = []
        for position, command in enumerate(shown):
            selected = position == self.index
            label = wc.text(ui, command.label, tk.TYPE_BODY,
                            weight=ft.FontWeight.W_600 if selected else None)
            label.expand = True
            rows.append(ft.Container(
                content=ft.Row([
                    label,
                    wc.caption(ui, " · ".join(p for p in (command.group, command.hint) if p),
                               color=ui.p.text_secondary)],
                    spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                bgcolor=ui.p.accent_subtle if selected else None,
                border=ft.Border.all(1, ui.p.accent if selected else ui.p.surface),
                border_radius=ui.radius("control"), ink=True,
                padding=ft.Padding.symmetric(horizontal=tk.SPACE_3, vertical=tk.SPACE_2),
                on_click=wc.handler(self._run, command), data=f"palette-item-{command.id}"))
        self.rows.controls = rows
        wc.set_text(self.empty, "" if shown else ui.t("palette.none", query=self.query))
        self.empty.visible = not shown

    def _refresh(self) -> None:
        self._fill()
        try:
            self.app.page.update()
        except Exception:
            pass

    def _typed(self, e) -> None:
        self.query = e.control.value or ""
        self.index = 0
        self._refresh()

    async def _submit(self, e=None) -> None:
        shown = self.shown()
        if shown:
            await self._run(shown[self.index])

    async def _run(self, command: Command) -> None:
        self.close()
        outcome = command.run()
        if hasattr(outcome, "__await__"):
            await outcome

    def shortcut(self, e: ft.KeyboardEvent, key: str) -> bool:
        """The palette's keys while it is open (True: handled here, so no
        page shortcut acts behind it)."""
        if not self.is_open:
            return False
        if key in ("ARROW DOWN", "ARROW UP"):
            count = len(self.shown())
            if count:
                self.index = (self.index + (1 if key == "ARROW DOWN" else -1)) % count
                self._refresh()
        elif key == "ESCAPE":
            self.close()
        return True
