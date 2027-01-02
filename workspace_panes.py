"""The edge between two panels, which the researcher can move (docs D53).

A list of long questions needs more width than one of short ones, and a small
print more than a large one. The edge is dragged; a double click gives the
usual width back, and a button beside it does the same without a mouse. The
widths are kept in the settings, for the next start.

While the edge moves, the page is drawn again a few times a second, as after
any other change: the controls of a drawn page are frozen (Issue #80). The
place is counted from where the drag began, so an event that is left out
loses nothing.
"""

from __future__ import annotations

import time

import flet as ft

from user_settings import PANES as LIMITS
import workspace_tokens as tk

PAUSE = 0.05                # seconds between two pictures of a moving edge

class Panes:
    def __init__(self, app) -> None:
        self.app = app
        self._moving: dict[str, float] = {}         # while an edge is dragged
        self._from = (0.0, 0.0)
        self._drawn = 0.0

    def get(self, name: str, usual: float) -> float:
        """The width of a panel: as it was left, else the usual one."""
        if name in self._moving:
            return self._moving[name]
        return (self.app.settings.get("panes") or {}).get(name, usual)

    def is_set(self, name: str) -> bool:
        return name in (self.app.settings.get("panes") or {})

    def set(self, name: str, value: float | None) -> None:
        """Keep a width; None: the usual one again."""
        self._moving.pop(name, None)
        kept = dict(self.app.settings.get("panes") or {})
        kept.pop(name, None)
        if value is not None:
            least, most = LIMITS[name]
            kept[name] = round(min(most, max(least, value)), 3)
        self.app.settings.update(panes=kept)

    def edge(self, name: str, width: float, whole: float = 1.0) -> ft.Control:
        """The edge after a panel that is ``width`` pixels wide now. ``whole``:
        the pixels that a share of 1 has, for a panel that is kept as a share."""
        ui, (least, most) = self.app.ui, LIMITS[name]

        def place(e) -> float:
            return min(most, max(least, (self._from[1] + e.global_position.x - self._from[0]) / whole))

        def begin(e) -> None:
            self._from = (e.global_position.x, width)

        def move(e) -> None:
            self._moving[name] = place(e)
            if time.monotonic() - self._drawn >= PAUSE:
                self.app.render()
                self._drawn = time.monotonic()

        def end(e) -> None:
            if name in self._moving:
                self.set(name, self._moving[name])
                self.app.render()

        def again(e) -> None:
            self.set(name, None)
            self.app.render()

        return ft.GestureDetector(
            ft.Container(ft.Container(width=2, border_radius=1, bgcolor=ui.p.border),
                         width=tk.SPACE_3, alignment=ft.Alignment.CENTER,
                         padding=ft.Padding.symmetric(vertical=tk.SPACE_6),
                         tooltip=ui.t("pane.edge")),
            mouse_cursor=ft.MouseCursor.RESIZE_COLUMN, drag_interval=int(PAUSE * 1000),
            on_horizontal_drag_down=begin, on_horizontal_drag_update=move,
            on_horizontal_drag_end=end, on_double_tap=again,
            data=f"pane-edge-{name}", key=f"pane-edge-{name}")


__all__ = ["Panes"]
