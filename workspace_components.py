"""Reusable Stage 33 components built only from design tokens.

Rules every component follows (docs/UX_STAGE33_SPEC.md §7):

* colours come from the resolved :class:`workspace_tokens.Palette`;
* text sizes come from the type scale at the researcher's text size
  (``Ui.size``, Stage 37) and are never below 12 px;
* spacing and control heights come from the active density's tokens;
* icon-only buttons always carry a tooltip (screen-reader label);
* status is never shown by colour alone — tone chips have an icon and text;
* headings are sentence case, never all caps.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
import contextlib
import inspect
import math
from types import SimpleNamespace
from typing import Callable, Iterable

import flet as ft

import workspace_tokens as tk
from workspace_text import t as translate


@dataclass
class Ui:
    """Rendering context: palette, language, corner style and (Stage 37,
    issue #68) the researcher's text size (1.0 = 100 %) and typeface."""

    palette: tk.Palette
    language: str = "en"
    corners: str = "windows"
    text_scale: float = 1.0
    typeface: str = tk.DEFAULT_TYPEFACE
    redraw: Callable[[], None] | None = None     # draws the page again (see given())

    def t(self, key: str, **values) -> str:
        return translate(self.language, key, **values)

    def size(self, px: float) -> float:
        """A design text size at the researcher's text size."""
        return tk.scaled(px, self.text_scale)

    @property
    def p(self) -> tk.Palette:
        return self.palette

    def radius(self, kind: str = "card") -> int:
        base = {"control": tk.RADIUS_CONTROL, "card": tk.RADIUS_CARD,
                "dialog": tk.RADIUS_DIALOG}[kind]
        return base + (2 if self.corners == "macos" else 0)


TONES = {
    "neutral": ("surface_alt", "text_secondary", ft.Icons.INFO_OUTLINE),
    "info": ("accent_subtle", "on_accent_subtle", ft.Icons.INFO_OUTLINE),
    "success": ("success_subtle", "success", ft.Icons.CHECK_CIRCLE_OUTLINE),
    "warning": ("warning_subtle", "warning", ft.Icons.WARNING_AMBER_ROUNDED),
    "danger": ("danger_subtle", "danger", ft.Icons.ERROR_OUTLINE),
}


def text(ui: Ui, value: str, kind=tk.TYPE_BODY, *, color: str | None = None,
         selectable: bool = False, max_lines: int | None = None,
         weight=None, italic: bool = False, data=None, align=None,
         width: int | None = None) -> ft.Text:
    size, height, default_weight = kind
    return ft.Text(
        value, size=ui.size(size), weight=weight or default_weight,
        color=color or ui.p.text, selectable=selectable, max_lines=max_lines,
        overflow=ft.TextOverflow.ELLIPSIS if max_lines else None,
        style=ft.TextStyle(height=height / size, italic=italic),
        data=data, text_align=align, width=width,
        # Flutter leaves selectable text out of the accessibility tree: screen
        # readers (and UI Automation) only get it through an explicit label.
        semantics_label=(value or None) if selectable else None,
    )


def set_text(control: ft.Text, value: str) -> None:
    """Change a text in place; a selectable text keeps its accessible name."""
    control.value = value
    if control.selectable:
        control.semantics_label = value or None


def handler(fn: Callable, *args) -> Callable:
    """An event handler that calls ``fn(*args)``.

    Flet 1.x awaits a handler only when the handler itself is a coroutine
    function: a ``lambda`` around a coroutine function returns a coroutine that
    Flet drops, and the button silently does nothing."""
    if inspect.iscoroutinefunction(fn):
        async def run(e=None):
            await fn(*args)
    else:
        def run(e=None):
            fn(*args)
    return run


class _Left:
    """A field as the researcher left it: its value is the one given."""

    def __init__(self, control, value):
        self._control, self.value = control, value

    def __getattr__(self, name):
        return getattr(self._control, name)


def given(ui: Ui, handle: Callable | None) -> Callable | None:
    """``handle``, the handler of a tick or a choice, with what was given.

    The window shows a tick at once and sends it. A program that is busy
    with the one before first draws the page as it knew it then: that puts
    the field back, on the screen too, and a handler that reads
    ``e.control.value`` finds the old value. The third of three
    confirmations was lost that way (CI run 51383745323). The event still
    carries what was given: the handler reads that, and the page is drawn
    once more, so that the screen says the same.

    Not for typed text: its field can be ahead of the event, with the next
    letters in it already."""
    if handle is None:
        return None

    def as_left(e):
        value, control = getattr(e, "data", None), getattr(e, "control", None)
        if value is None or control is None or control.value == value:
            return None
        event = copy.copy(e)
        event.control = _Left(control, value)
        return event

    if inspect.iscoroutinefunction(handle):
        async def run(e):
            event = as_left(e)
            await handle(event or e)
            if event is not None and ui.redraw is not None:
                ui.redraw()
    else:
        def run(e):
            event = as_left(e)
            handle(event or e)
            if event is not None and ui.redraw is not None:
                ui.redraw()
    return run


def heading(ui: Ui, value: str, kind=tk.TYPE_TITLE_S, **kwargs) -> ft.Text:
    return text(ui, value, kind, **kwargs)


def caption(ui: Ui, value: str, **kwargs) -> ft.Text:
    return text(ui, value, tk.TYPE_CAPTION, color=kwargs.pop("color", ui.p.text_muted), **kwargs)


def _states(default: str, hovered: str, disabled: str) -> dict:
    """A per-state colour map that always has the same keys.

    Re-rendering reconciles a button instead of replacing it, so a primary
    button that becomes secondary (or back) is *patched*. Flet 1.x breaks
    the control (Flutter shows a grey error box) when a patch adds a key to
    such a map, so every kind uses all three keys (Stage 34.5)."""
    return {ft.ControlState.DEFAULT: default, ft.ControlState.HOVERED: hovered,
            ft.ControlState.DISABLED: disabled}


def _button_style(ui: Ui, *, kind: str, dense: bool = False) -> ft.ButtonStyle:
    shape = ft.RoundedRectangleBorder(radius=ui.radius("control"))
    padding = ft.Padding.symmetric(horizontal=tk.SPACE_3 - 2 if dense else tk.SPACE_4,
                                   vertical=tk.SPACE_1 if dense else tk.SPACE_2)
    text_style = ft.TextStyle(size=ui.size(13 if dense else 14), weight=ft.FontWeight.W_500)
    if kind == "primary":
        return ft.ButtonStyle(
            bgcolor=_states(ui.p.accent, ui.p.accent_hover, ui.p.surface_hover),
            color=_states(ui.p.on_accent, ui.p.on_accent, ui.p.text_muted),
            side=ft.BorderSide(1, ui.p.accent),
            shape=shape, padding=padding, elevation=0, text_style=text_style,
        )
    if kind == "secondary":
        return ft.ButtonStyle(
            bgcolor=_states(ui.p.surface, ui.p.surface_hover, ui.p.surface),
            color=_states(ui.p.text, ui.p.text, ui.p.text_muted),
            side=ft.BorderSide(1, ui.p.border_strong),
            shape=shape, padding=padding, elevation=0, text_style=text_style,
        )
    return ft.ButtonStyle(  # quiet
        color=_states(ui.p.accent, ui.p.accent, ui.p.text_muted),
        overlay_color=ft.Colors.with_opacity(0.08, ui.p.accent),
        shape=shape, padding=padding, text_style=text_style,
    )


def button(ui: Ui, label: str, on_click=None, *, kind: str = "secondary",
           icon=None, tooltip: str | None = None, disabled: bool = False,
           action=None, data=None, key=None, autofocus: bool = False,
           dense: bool = False) -> ft.Control:
    """``dense``: a lower button for a row that stays above the work (steps).
    ``autofocus``: the button has the keyboard focus when it first appears
    (the safe or main answer of a dialog, Stage 37 U11). ``action`` is a
    Flet client action (open a link, copy text, pick files) that runs inside
    the click; an ``on_click`` given with it still runs afterwards (before
    SAI Phase 2 it was dropped, so "Report copied" never showed)."""
    kwargs = dict(content=label, icon=icon, style=_button_style(ui, kind=kind, dense=dense),
                  tooltip=tooltip, disabled=disabled,
                  height=tk.DENSE_HEIGHT if dense else tk.CONTROL_HEIGHT, data=data)
    if autofocus:
        kwargs["autofocus"] = True
    if key is not None:
        kwargs["key"] = key
    if action is not None:
        kwargs["action"] = action
    if on_click is not None or action is None:
        kwargs["on_click"] = on_click
    if kind == "quiet":
        return ft.TextButton(**kwargs)
    return ft.Button(**kwargs)


def locked_step(ui: Ui, label: str, *, data=None, dense: bool = False) -> ft.Container:
    """A step that cannot be opened yet: text with a lock, not a button.

    Stage 36.8 (issue #62): Flutter's Windows accessibility bridge reports
    every button as enabled to UI Automation. Not one of ~4,800 elements in
    the UI Automation trees of the Stage 36 Windows runs was reported as
    disabled, so Narrator would announce a disabled step button as
    available. Plain text is announced as what it is, takes no keyboard
    focus and has nothing to invoke; the caller shows the reason as text.
    """
    return ft.Container(
        content=ft.Row(
            [ft.Icon(ft.Icons.LOCK_OUTLINE, size=16, color=ui.p.text_muted),
             text(ui, label, tk.TYPE_LABEL, color=ui.p.text_muted)],
            spacing=tk.SPACE_1, tight=True,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        height=tk.DENSE_HEIGHT if dense else tk.CONTROL_HEIGHT,
        border_radius=ui.radius("control"), border=ft.Border.all(1, ui.p.border),
        padding=ft.Padding.symmetric(horizontal=tk.SPACE_3 - 2 if dense else tk.SPACE_4,
                                     vertical=tk.SPACE_1 if dense else tk.SPACE_2),
        data=data,
    )


def icon_button(ui: Ui, icon, tooltip: str, on_click=None, *, selected: bool = False,
                data=None, disabled: bool = False) -> ft.IconButton:
    if not tooltip:
        raise ValueError("Icon-only buttons need a tooltip (accessible name).")
    return ft.IconButton(
        icon=icon, tooltip=tooltip, on_click=on_click, data=data, disabled=disabled,
        icon_color=ui.p.accent if selected else ui.p.text_secondary,
        icon_size=20, width=tk.CONTROL_HEIGHT, height=tk.CONTROL_HEIGHT,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=ui.radius("control"))),
    )


def chip(ui: Ui, label: str, tone: str = "neutral", *, icon=None,
         tooltip: str | None = None, on_click=None, data=None) -> ft.Container:
    bg, fg, default_icon = TONES[tone]
    return ft.Container(
        content=ft.Row(
            [ft.Icon(icon or default_icon, size=16, color=getattr(ui.p, fg)),
             text(ui, label, tk.TYPE_LABEL, color=getattr(ui.p, fg) if tone != "neutral"
                  else ui.p.text_secondary)],
            spacing=tk.SPACE_1, tight=True,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=getattr(ui.p, bg), border_radius=ui.radius("control"),
        padding=ft.Padding.symmetric(horizontal=tk.SPACE_2 + 2, vertical=tk.SPACE_1 + 2),
        tooltip=tooltip, on_click=on_click, data=data,
        ink=on_click is not None,
    )


def notice(ui: Ui, message: str, tone: str = "info", *, title: str | None = None,
           actions: Iterable[ft.Control] = (), data=None) -> ft.Container:
    bg, fg, icon = TONES[tone]
    body: list[ft.Control] = []
    if title:
        body.append(text(ui, title, tk.TYPE_LABEL, weight=ft.FontWeight.W_600))
    body.append(text(ui, message, tk.TYPE_BODY, selectable=True))
    actions = list(actions)
    if actions:
        body.append(ft.Row(actions, wrap=True, spacing=tk.SPACE_2))
    return ft.Container(
        content=ft.Row(
            [ft.Icon(icon, color=getattr(ui.p, fg), size=20),
             ft.Column(body, spacing=tk.SPACE_1, expand=True)],
            vertical_alignment=ft.CrossAxisAlignment.START, spacing=tk.SPACE_3,
        ),
        bgcolor=getattr(ui.p, bg), border_radius=ui.radius("card"),
        padding=tk.SPACE_4, data=data,
    )


def card(ui: Ui, content: list[ft.Control], *, title: str | None = None,
         description: str | None = None, actions: Iterable[ft.Control] = (),
         padding: int | None = None, expand=None, col=None, data=None,
         bgcolor: str | None = None, border: str | None = None) -> ft.Container:
    body: list[ft.Control] = []
    if title:
        body.append(heading(ui, title, tk.TYPE_TITLE_S))
    if description:
        body.append(text(ui, description, tk.TYPE_BODY, color=ui.p.text_secondary))
    body.extend(content)
    actions = list(actions)
    if actions:
        body.append(ft.Row(actions, wrap=True, spacing=tk.SPACE_2))
    return ft.Container(
        content=ft.Column(body, spacing=tk.SPACE_3, tight=True),
        bgcolor=bgcolor or ui.p.surface, border=ft.Border.all(1, border or ui.p.border),
        border_radius=ui.radius("card"), padding=tk.SPACE_5 if padding is None else padding,
        expand=expand, col=col, data=data,
    )


def page_header(ui: Ui, title: str, subtitle: str | None = None, *,
                actions: Iterable[ft.Control] = (), badge: ft.Control | None = None,
                stacked: bool = False) -> ft.Control:
    """``badge`` stands beside the title (the page's Handbook link). With
    ``stacked`` the actions go below the title instead of beside it: for a
    page with many of them in a narrow window, where they would squeeze the
    title into a column one word wide."""
    left = [ft.Row([heading(ui, title, tk.TYPE_TITLE_L)] + ([badge] if badge else []),
                   spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                   wrap=True)]
    if subtitle:
        left.append(text(ui, subtitle, tk.TYPE_BODY_L, color=ui.p.text_secondary))
    if stacked:
        return ft.Column([*left, ft.Row(list(actions), spacing=tk.SPACE_2, wrap=True)],
                         spacing=tk.SPACE_1)
    return ft.Row(
        [ft.Column(left, spacing=tk.SPACE_1, expand=True),
         ft.Row(list(actions), spacing=tk.SPACE_2)],
        vertical_alignment=ft.CrossAxisAlignment.START,
    )


def empty_state(ui: Ui, icon, title: str, body: str,
                actions: Iterable[ft.Control] = (), data=None) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            [ft.Icon(icon, size=40, color=ui.p.text_muted),
             heading(ui, title, tk.TYPE_TITLE_S, align=ft.TextAlign.CENTER),
             text(ui, body, tk.TYPE_BODY, color=ui.p.text_secondary, align=ft.TextAlign.CENTER),
             ft.Row(list(actions), alignment=ft.MainAxisAlignment.CENTER, wrap=True,
                    spacing=tk.SPACE_2)],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=tk.SPACE_3,
            tight=True,
        ),
        padding=tk.SPACE_7, alignment=ft.Alignment.CENTER, data=data,
        border=ft.Border.all(1, ui.p.border), border_radius=ui.radius("card"),
        bgcolor=ui.p.surface,
    )


TILE_ICON = 32


def action_tile(ui: Ui, icon, title: str, body: str, button_label: str, *,
                on_click=None, action=None, primary: bool = False, data=None,
                col=None) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            [ft.Row([ft.Container(ft.Icon(icon, size=20, color=ui.p.accent),
                                  bgcolor=ui.p.accent_subtle, border_radius=ui.radius("control"),
                                  width=TILE_ICON, height=TILE_ICON,
                                  alignment=ft.Alignment.CENTER),
                     ft.Container(heading(ui, title, tk.TYPE_TITLE_S), expand=True)],
                    spacing=tk.SPACE_2, vertical_alignment=ft.CrossAxisAlignment.CENTER),
             text(ui, body, tk.TYPE_BODY, color=ui.p.text_secondary),
             button(ui, button_label, on_click, action=action,
                    kind="primary" if primary else "secondary", data=data)],
            spacing=tk.SPACE_2, tight=True,
        ),
        bgcolor=ui.p.surface, border=ft.Border.all(1, ui.p.border),
        border_radius=ui.radius("card"), padding=tk.SPACE_4, col=col,
        data=f"{data}-tile" if data else None,
    )


def stat(ui: Ui, label: str, value: str, detail: str = "", *, col=None,
         max_lines: int | None = None, data=None) -> ft.Container:
    """A summary tile. ``max_lines`` keeps a long value (a file name) to its
    lines with an ellipsis; the whole value is the tooltip (SAI Phase 1, N6)."""
    controls = [caption(ui, label), text(ui, value, tk.TYPE_TITLE_M, selectable=True,
                                         max_lines=max_lines, data=data)]
    if detail:
        controls.append(caption(ui, detail, selectable=True))
    return ft.Container(
        content=ft.Column(controls, spacing=2, tight=True),
        bgcolor=ui.p.surface_alt, border_radius=ui.radius("card"),
        padding=ft.Padding.symmetric(horizontal=tk.SPACE_4, vertical=tk.SPACE_3),
        col=col, tooltip=value if max_lines else None,
    )


def facts(ui: Ui, pairs: Iterable[tuple[str, str, str | None]], *, data=None) -> ft.Container:
    """What a page is about, on one line: (label, value, data of the value).
    Of a long value the beginning and the end are shown; the tooltip has it
    whole. (Flutter cuts selectable text without an ellipsis.)"""
    def short(value: str) -> str:
        return value if len(value) <= 44 else f"{value[:28]}…{value[-15:]}"

    return ft.Container(
        ft.Row([ft.Row([caption(ui, label),
                        ft.Container(text(ui, short(value), tk.TYPE_BODY, selectable=True,
                                          weight=ft.FontWeight.W_600, data=name),
                                     tooltip=value if short(value) != value else None)],
                       spacing=tk.SPACE_2, tight=True) for label, value, name in pairs],
               wrap=True, spacing=tk.SPACE_5, run_spacing=tk.SPACE_1),
        bgcolor=ui.p.surface_alt, border_radius=ui.radius("card"), data=data,
        padding=ft.Padding.symmetric(horizontal=tk.SPACE_4, vertical=tk.SPACE_2))


def labeled(ui: Ui, label: str, value: str) -> ft.Row:
    return ft.Row(
        [ft.Container(caption(ui, label), width=150),
         ft.Container(text(ui, value, tk.TYPE_BODY, selectable=True), expand=True)],
        vertical_alignment=ft.CrossAxisAlignment.START, spacing=tk.SPACE_3,
    )


def _letters(text: str) -> float:
    """About how wide a text of 12 px is: 7.3 px for a Cyrillic letter, 7.1 for
    another one, 4.2 for a thin one (Segoe UI and Roboto, with a margin)."""
    return sum(7.3 if "\u0400" <= c <= "\u04ff" else 4.2 if c in _THIN else 7.1 for c in text)


def _on_two_lines(text: str) -> float:
    """The narrowest place in which a text of 12 px has two lines."""
    words = text.split(" ")
    return min((max(_letters(" ".join(words[:at])), _letters(" ".join(words[at:])))
                for at in range(1, len(words))), default=_letters(text))


def column_widths(ui: Ui, heads, rows, room: int) -> tuple[list[int | None], bool]:
    """The columns of a table that has ``room`` pixels: their widths (None
    where nothing has to give way), and whether it is wider all the same.

    A wide table can be scrolled, but nothing said that there was more of it:
    the *p* of a model with long names stood outside the page (docs D55). So
    the heads and then the names in the first column take two lines. Numbers
    never break."""
    body, head = ui.text_scale * 14 / 12, ui.text_scale * 13.6 / 12
    cells = [max((_letters(row[at]) for row in rows), default=0) * body for at in range(len(heads))]
    whole = [max(cell, _letters(name) * head) for cell, name in zip(cells, heads)]
    gaps = tk.SPACE_5 * (len(heads) - 1) + 2 * tk.SPACE_2
    if sum(whole) + gaps <= room:
        return [None] * len(heads), False
    given = [max(cell, _on_two_lines(name) * head) for cell, name in zip(cells, heads)]
    names = max((_on_two_lines(row[0]) for row in rows), default=0) * body
    given[0] = min(given[0], max(room - gaps - sum(given[1:]), names, _on_two_lines(heads[0]) * head))
    return ([None if width >= most else math.ceil(width) for width, most in zip(given, whole)],
            sum(given) + gaps > room)


def apa_table(ui: Ui, columns: tuple[str, ...], rows: tuple[tuple[str, ...], ...], *,
              title: str = "", number: int | None = None, note: str = "",
              hide: tuple[str, ...] = ("Sig.",), room: int | None = None) -> ft.Control:
    """APA 7 style: number, italic title, horizontal rules only. ``room``: the
    pixels that the page has for it (:func:`column_widths`)."""
    keep = [i for i, name in enumerate(columns) if name not in hide]
    heads, cells = [columns[i] for i in keep], [[row[i] for i in keep] for row in rows]
    widths, wider = column_widths(ui, heads, cells, room) if room and keep else ([None] * len(keep), False)

    table = ft.DataTable(
        columns=[ft.DataColumn(text(ui, name, tk.TYPE_LABEL, weight=ft.FontWeight.W_600, width=width))
                 for name, width in zip(heads, widths)],
        rows=[ft.DataRow(cells=[ft.DataCell(text(ui, cell, tk.TYPE_BODY, selectable=True,
                                                 width=None if at else widths[0]))
                                for at, cell in enumerate(row)]) for row in cells],
        heading_row_height=40 if widths == [None] * len(keep) else math.ceil(36 * ui.text_scale) + 10,
        data_row_min_height=36, data_row_max_height=56,
        column_spacing=tk.SPACE_5, horizontal_margin=tk.SPACE_2,
        border=ft.Border(top=ft.BorderSide(1.5, ui.p.text), bottom=ft.BorderSide(1.5, ui.p.text)),
        horizontal_lines=ft.BorderSide(0.5, ui.p.border),
        heading_row_color=ui.p.surface,
    )
    controls: list[ft.Control] = []
    if number is not None:
        controls.append(text(ui, ui.t("results.table_number", number=number), tk.TYPE_LABEL,
                             weight=ft.FontWeight.W_700))
    if title:
        controls.append(text(ui, title, tk.TYPE_BODY, italic=True))
    # What is still wider shows its scroll bar all the time, below the last row.
    controls.append(ft.Row([ft.Container(table, padding=ft.Padding.only(bottom=tk.SPACE_4))],
                           scroll=ft.ScrollMode.ALWAYS) if wider else
                    ft.Row([table], scroll=ft.ScrollMode.AUTO))
    if note:
        controls.append(caption(ui, note))
    return ft.Column(controls, spacing=tk.SPACE_2)


def figure(ui: Ui, png: bytes, *, caption_text: str = "", on_enlarge=None,
           max_height: int = 460, enlarge_label: str = "",
           semantics: str | None = None) -> ft.Control:
    """Figure that scales to its container instead of a fixed pixel size.
    ``semantics`` is what a screen reader says for the image (its text
    alternative); by default the caption."""
    image = ft.Image(src=png, fit=ft.BoxFit.CONTAIN, height=max_height,
                     semantics_label=semantics or caption_text or ui.t("results.figure"),
                     gapless_playback=True)
    controls: list[ft.Control] = [
        ft.Container(image, bgcolor="#FFFFFF", border_radius=ui.radius("card"),
                     padding=tk.SPACE_2, border=ft.Border.all(1, ui.p.border),
                     alignment=ft.Alignment.CENTER),
    ]
    row = []
    if caption_text:
        row.append(ft.Container(caption(ui, caption_text), expand=True))
    if on_enlarge is not None:
        row.append(button(ui, enlarge_label or ui.t("results.enlarge"), on_enlarge, kind="quiet",
                          icon=ft.Icons.OPEN_IN_FULL))
    if row:
        controls.append(ft.Row(row, vertical_alignment=ft.CrossAxisAlignment.CENTER))
    return ft.Column(controls, spacing=tk.SPACE_2)


def step_card(ui: Ui, number: int, title: str, content: list[ft.Control], *,
              state: str = "active", summary: str = "", data=None,
              scroll_key: str | None = None) -> ft.Container:
    """Guided step: 'done' shows a summary, 'locked' explains what is missing."""
    marker_bg = {"done": ui.p.success_subtle, "active": ui.p.accent,
                 "locked": ui.p.surface_alt}[state]
    marker_fg = {"done": ui.p.success, "active": ui.p.on_accent,
                 "locked": ui.p.text_muted}[state]
    marker = ft.Container(
        content=(ft.Icon(ft.Icons.CHECK, size=16, color=marker_fg) if state == "done"
                 else text(ui, str(number), tk.TYPE_LABEL, color=marker_fg,
                           weight=ft.FontWeight.W_700)),
        width=28, height=28, border_radius=14, bgcolor=marker_bg,
        alignment=ft.Alignment.CENTER,
    )
    header = ft.Row([marker, heading(ui, title, tk.TYPE_TITLE_S,
                                     color=ui.p.text if state != "locked" else ui.p.text_muted)],
                    spacing=tk.SPACE_3, vertical_alignment=ft.CrossAxisAlignment.CENTER)
    body: list[ft.Control] = [header]
    if summary:
        body.append(ft.Container(text(ui, summary, tk.TYPE_BODY, color=ui.p.text_secondary),
                                 padding=ft.Padding.only(left=40)))
    if content:
        body.append(ft.Container(ft.Column(content, spacing=tk.SPACE_3),
                                 padding=ft.Padding.only(left=40)))
    return ft.Container(
        content=ft.Column(body, spacing=tk.SPACE_3),
        key=ft.ScrollKey(scroll_key) if scroll_key else None,
        bgcolor=ui.p.surface,
        border=ft.Border.all(1.5 if state == "active" else 1,
                             ui.p.accent if state == "active" else ui.p.border),
        border_radius=ui.radius("card"), padding=tk.SPACE_5, data=data,
    )


def segmented(ui: Ui, options: list[tuple[str, str]], value: str,
              on_change: Callable[[str], None], *, data=None,
              tooltips: dict[str, str] | None = None, compact: bool = False,
              wrap: bool = False) -> ft.Control:
    """Accessible two-to-four way switch built from buttons (keyboard focusable).
    ``wrap``: long options continue on a second line in a narrow window."""
    controls = []
    for key, label in options:
        selected = key == value
        controls.append(ft.Button(
            content=label, data=key, height=32 if compact else 36,
            on_click=lambda e, k=key: on_change(k),
            style=ft.ButtonStyle(
                bgcolor=ui.p.surface if selected else ui.p.surface_alt,
                color=ui.p.text if selected else ui.p.text_secondary,
                side=ft.BorderSide(1, ui.p.border_strong if selected else ui.p.surface_alt),
                shape=ft.RoundedRectangleBorder(radius=ui.radius("control")),
                elevation=0, text_style=ft.TextStyle(
                    size=ui.size(14),
                    weight=ft.FontWeight.W_600 if selected else ft.FontWeight.W_500),
            ),
            tooltip=(tooltips or {}).get(key),
        ))
    return ft.Container(
        content=ft.Row(controls, spacing=tk.SPACE_1, tight=True, wrap=wrap),
        bgcolor=ui.p.surface_alt, border_radius=ui.radius("control") + 2,
        padding=3, data=data,
    )


def choice_chips(ui: Ui, label: str, options: list[tuple[str, str]], value: str | None,
                 on_change: Callable[[str], None], *, data=None, shown: bool = True) -> ft.Control:
    """One choice among a handful of options, all shown at once as buttons
    that wrap: one click picks one (a dropdown takes two: open, pick). The
    chosen one is marked by a check and a border, not by colour alone. Built
    from buttons like :func:`segmented` (each keyboard focusable, named by its
    text for screen readers); ``label`` names the group above it. When the
    heading right above says the same (``shown`` is False), only a screen
    reader is told the name of the group."""
    buttons = []
    for key, text_value in options:
        selected = key == value
        buttons.append(ft.Button(
            content=text_value, data=key, height=34,
            icon=ft.Icons.CHECK if selected else None,
            on_click=lambda e, k=key: on_change(k),
            style=ft.ButtonStyle(
                bgcolor=ui.p.accent_subtle if selected else ui.p.surface,
                color=ui.p.on_accent_subtle if selected else ui.p.text,
                icon_color=ui.p.on_accent_subtle,
                side=ft.BorderSide(1.5 if selected else 1,
                                   ui.p.accent if selected else ui.p.border_strong),
                shape=ft.RoundedRectangleBorder(radius=ui.radius("control")),
                elevation=0, padding=ft.Padding.symmetric(horizontal=tk.SPACE_3),
                text_style=ft.TextStyle(
                    size=ui.size(14),
                    weight=ft.FontWeight.W_600 if selected else ft.FontWeight.W_500),
            ),
        ))
    row = ft.Row(buttons, wrap=True, spacing=tk.SPACE_2, run_spacing=tk.SPACE_2, data=data)
    return ft.Column([caption(ui, label), row] if shown else [ft.Semantics(label=label, container=True, content=row)],
                     spacing=tk.SPACE_1, tight=True)


def chosen(group: ft.Control) -> str | None:
    """The key of the option :func:`choice_chips` shows as chosen, or None."""
    for control in getattr(group, "controls", ()):
        if isinstance(control, ft.Button) and control.icon == ft.Icons.CHECK:
            return control.data
    return None


_THIN = frozenset(" .,:;()[]|'’iīljtfrIĪ")
WIDEST = 560                        # a field with the name of a long question stays on the page


def fitting(ui: Ui, label: str, width: int | None, choices: Iterable[str] = ()) -> int | None:
    """``width``, or as much more as the label needs to stay on one line, and
    the longest of the ``choices`` to be read whole.

    A label that is longer than its field breaks in two, and both lines lie
    over what stands above the field (seen in the forms of the models, docs
    D55). A label has letters of 12 px at 100 %, a chosen value of 14 px, with
    the arrow behind it. No field grows beyond ``WIDEST``: a label can be a
    question of the researcher's."""
    if width is None:
        return None
    needed = [_letters(label) + 44 / ui.text_scale,
              *(_letters(choice) * 14 / 12 + 76 / ui.text_scale for choice in choices)]
    return max(width, min(WIDEST, math.ceil(max(needed) * ui.text_scale)))


def dropdown(ui: Ui, label: str, options: list[tuple[str, str]], value: str | None,
             on_select=None, *, width: int | None = 280, data=None,
             disabled: bool = False, tooltip: str | None = None) -> ft.Dropdown:
    return ft.Dropdown(
        label=label, value=value, width=fitting(ui, label, width), data=data, disabled=disabled,
        options=[ft.DropdownOption(key=k, text=v) for k, v in options],
        on_select=given(ui, on_select), border_radius=ui.radius("control"),
        border_color=ui.p.border_strong, focused_border_color=ui.p.focus,
        text_size=ui.size(14), tooltip=tooltip, dense=False,
    )


def text_field(ui: Ui, label: str, value: str = "", *, width: int | None = None,
               multiline: bool = False, on_change=None, data=None, hint: str | None = None,
               expand=None) -> ft.TextField:
    return ft.TextField(
        label=label, value=value, width=fitting(ui, label, width), multiline=multiline,
        min_lines=3 if multiline else None, max_lines=8 if multiline else 1,
        on_change=on_change, data=data, hint_text=hint, expand=expand,
        border_radius=ui.radius("control"), border_color=ui.p.border_strong,
        focused_border_color=ui.p.focus, text_size=ui.size(14),
    )


def wide(field: ft.Control) -> ft.Row:
    """A field that takes the width of its card (SAI Phase 1, audit N7): in
    a card's column a text field without a width keeps a narrow default
    width; in a row it can expand."""
    field.expand = True
    return ft.Row([field], data=f"{getattr(field, 'data', None) or 'field'}-row")


def checkbox(ui: Ui, label: str, value: bool = False, on_change=None, *,
             data=None, disabled: bool = False) -> ft.Checkbox:
    return ft.Checkbox(
        label=label, value=value, on_change=given(ui, on_change), data=data, disabled=disabled,
        label_style=ft.TextStyle(size=ui.size(14), color=ui.p.text),
        active_color=ui.p.accent, check_color=ui.p.on_accent,
    )


def check_line(ui: Ui, label: str, value: bool = False, on_change=None, *,
               data=None, disabled: bool = False) -> ft.MergeSemantics:
    """A box to tick whose text takes as many lines as it needs (docs D53).

    Flet puts the label of a check box on one line and cuts it at the edge:
    what the researcher confirms could not be read to its end. Here the text
    stands beside the box and breaks. For the keyboard and for a screen reader
    it is one control with the whole text as its name, and a click on the text
    ticks the box as well. It takes the width of its place: a line of a column
    or a card, not a place in a row that wraps."""
    box = checkbox(ui, "", value, on_change, data=data, disabled=disabled)
    box.label = None
    box._said = label                   # for tests and tools (label_of); not sent to the window

    def ticked(e) -> SimpleNamespace:
        """The event of the box itself, with the other value (see given())."""
        return SimpleNamespace(control=box, data=not box.value, name="change",
                               page=getattr(e, "page", None))

    def shown(value: bool) -> None:
        if not hasattr(box, "_frozen"):         # in a dialog, that no page draws again
            box.value = value
            with contextlib.suppress(RuntimeError):     # drawn again: another box shows it
                box.update()

    if inspect.iscoroutinefunction(box.on_change):
        async def tap(e) -> None:
            event = ticked(e)
            await box.on_change(event)
            shown(event.data)
    else:
        def tap(e) -> None:
            event = ticked(e)
            if box.on_change is not None:
                box.on_change(event)
            shown(event.data)

    words = ft.Container(
        ft.Text(label, size=ui.size(14), color=ui.p.text_muted if disabled else ui.p.text),
        padding=ft.Padding.only(top=tk.SPACE_2 + 2, bottom=tk.SPACE_1))
    beside = ft.Container(words, expand=True) if disabled else ft.GestureDetector(
        words, on_tap=tap, exclude_from_semantics=True, expand=True,
        mouse_cursor=ft.MouseCursor.CLICK)
    return ft.MergeSemantics(ft.Row([box, beside], spacing=0,
                                    vertical_alignment=ft.CrossAxisAlignment.START))


def label_of(control) -> str:
    """The text of a check box, wherever it stands."""
    if said := getattr(control, "_said", None):
        return said
    label = getattr(control, "label", None)
    return label if isinstance(label, str) else getattr(control, "semantics_label", None) or ""


def readable(control: ft.Control) -> ft.Row:
    """A long text among wide content: its lines stay short enough to read
    (docs D45)."""
    return ft.Row([ft.Container(control, expand=True, expand_loose=True,
                                max_width=tk.LINE_MAX_WIDTH)])


def section_label(ui: Ui, value: str) -> ft.Text:
    return text(ui, value, tk.TYPE_LABEL, color=ui.p.text_secondary,
                weight=ft.FontWeight.W_600)


def divider(ui: Ui) -> ft.Divider:
    return ft.Divider(height=1, thickness=1, color=ui.p.border)


def expansion_handler(opened: set, key: str, on_open: Callable[[], None] | None = None):
    """``on_change`` for an ExpansionTile that records its state in ``opened``.
    ``on_open`` is called when the section opens (SAI Phase 6, D26: the page
    renders the children it builds only while the section is open)."""

    def remember(e):
        value = None
        if isinstance(getattr(e, "data", None), str) and e.data in ("true", "false"):
            value = e.data == "true"
        elif isinstance(getattr(e, "data", None), bool):
            value = e.data
        if value is None:
            value = bool(getattr(e.control, "expanded", key not in opened))
        (opened.add if value else opened.discard)(key)
        if value and on_open is not None:
            on_open()

    return remember


def first_of(ui: Ui, everything: list, most: int, *, key: str, opened: set,
             render: Callable[[], None]) -> tuple[list, list[ft.Control]]:
    """The first ``most`` of a list, and the button to the rest with its number:
    nothing that is kept on this computer is out of reach without a word.
    Whether the whole list is shown lives in ``opened``, as for a section."""
    if len(everything) <= most:
        return everything, []
    whole = key in opened

    def change(e=None):
        opened.symmetric_difference_update({key})
        render()

    said = ui.t("common.less") if whole else f"{ui.t('common.more')} ({len(everything) - most})"
    return (everything if whole else everything[:most]), [
        ft.Row([button(ui, said, change, kind="quiet", data=key)])]


def expansion(ui: Ui, title: ft.Control, controls: list[ft.Control] | None = None, *,
              key: str, opened: set, subtitle: ft.Control | None = None, data=None,
              build: Callable[[], list[ft.Control]] | None = None,
              on_open: Callable[[], None] | None = None) -> ft.Container:
    """A collapsible section whose open/closed state lives in ``opened`` (a set
    the page keeps), so a re-render never closes what the researcher opened.

    SAI Phase 6 (D26): with ``build`` the children are built only while the
    section is open, and ``on_open`` renders the page again when it opens. A
    page sent to the client is frozen (Issue #80), so the children cannot be
    added to the shown section in place."""
    is_open = key in opened
    if build is not None:
        controls = build() if is_open else []
    tile = ft.ExpansionTile(
        title=title, subtitle=subtitle, controls=list(controls or []), expanded=is_open,
        on_change=expansion_handler(opened, key, on_open if build is not None and not is_open
                                    else None),
        bgcolor=ui.p.surface,
        collapsed_bgcolor=ui.p.surface, key=key, data=data,
    )
    return ft.Container(tile, border=ft.Border.all(1, ui.p.border),
                        border_radius=ui.radius("card"))
