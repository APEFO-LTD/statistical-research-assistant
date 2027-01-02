"""The Windows driver on the workspace harness: a journey's own code runs in a
test, instead of a copy of its steps.

:class:`HarnessGui` is the driver's window class (``windows_gui_e2e.Gui``)
with everything Windows gives it replaced: the list of controls, the mouse,
the keyboard, the file dialogs, screenshots. The search by name and kind, the
waits and the checks are the driver's own.

The window has a height, as on Windows: a control must be on screen to be
clicked, the wheel scrolls the page, or the part of a page under the pointer
that scrolls by itself (D45), and each look takes time, so a journey that
looks in the wrong direction or place runs out of its timeout here too. The
places are rough (a line for each control, or for what a row holds), and the
program has always answered before the driver looks again. :class:`LateGui` is
the opposite, a busy computer whose program answers seconds later. Over an open
dialog nothing else is listed.
A journey that uses the keyboard focus or opens a folded section does not run
here. Of the keys, those of :data:`KEYS` reach the program; it is followed when
it scrolls to a control (``scroll_to_key``, ``reveal``).
"""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from workspace_harness import Workspace          # puts tools/ on the path

import flet as ft

from ux_inventory import _children
from workspace_components import label_of
import windows_gui_e2e as e2e

# The numbers are those of the Windows runner (evidence of the CI runs 51411793588
# and 51595448410).
WIDTH, HEIGHT = 1920, 1032      # the screen above the taskbar
WINDOW = (-8, -8, 1928, 1040)   # the maximized window: its edges are outside the screen
TOP, BOTTOM = 99, 987           # the page: between the context bar and the status line
LINE = 30                       # a control of the page, with the space below it
LONG = 130                      # a text of more characters takes another line
NEAR = 250                      # how far from the visible part controls are listed
NOTCH = 100                     # what one notch of the wheel scrolls
LOOK = 0.5                      # seconds for one look at the controls
KEYS = {"%{DOWN}": ("Arrow Down", True), "%{UP}": ("Arrow Up", True)}   # (key, with Alt)


class Clock:
    """The driver's time, without waiting for it."""

    def __init__(self):
        self.now = 0.0

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


class Rect(SimpleNamespace):
    def width(self):
        return self.right - self.left

    def height(self):
        return self.bottom - self.top


class Shown:
    """One control as UI Automation lists it (its ``element_info`` too)."""

    automation_id = ""

    def __init__(self, gui, control, kind: str, name: str, box: tuple, part=None):
        self.gui, self.control, self.box, self.part = gui, control, box, part
        self.control_type, self.name = kind, name
        self.element_info = self

    @property
    def rectangle(self) -> Rect:
        left, top, right, bottom = self.box
        up = self.part.offset if self.part is not None else 0
        return Rect(left=left, top=top - up, right=right, bottom=bottom - up)

    @property
    def parent(self):
        """The part of the page it stands in: a group without a name, as in
        the trees of run 52424769322."""
        part = self.part
        return None if part is None else Shown(
            self.gui, part.control, "Group", "", (part.left, part.top, part.right, self.gui.bottom))

    def click_input(self, coords=None):
        assert self.gui.on_screen(self), f"a click on {self.name!r}, which is not on screen"
        assert self.part is None or self.rectangle.top >= self.part.top, \
            f"a click on {self.name!r}, which is hidden by what stands above its part of the page"
        self.gui.pressed = self

    def get_toggle_state(self):
        self.gui.settle()
        return self.gui.ws.find(self.control.data, ft.Checkbox).value

    def get_value(self):
        return self.control.value


def inside(control) -> list:
    """What a control holds on screen: not the rows of a closed section."""
    closed = {id(c) for c in control.controls} \
        if isinstance(control, ft.ExpansionTile) and not control.expanded else set()
    return [c for c in _children(control) if id(c) not in closed]


def _merged(control) -> list:
    return [c for child in _children(control) for c in (child, *_merged(child))]


def holds(control, one) -> bool:
    return any(child is one or holds(child, one) for child in _children(control))


def words(control) -> list[str]:
    own = [control.value] if isinstance(control, ft.Text) and control.value else []
    return own + [word for child in inside(control) for word in words(child)]


KINDS = {ft.Text: ("Text", "value"), ft.Checkbox: ("CheckBox", "label"),
         ft.Radio: ("RadioButton", "label"),
         ft.Dropdown: ("ComboBox", "label"), ft.TextField: ("Edit", "label")}


class Part(SimpleNamespace):
    """What scrolls by itself: the page, or a list or an editor in a page that
    fills the window. ``offset``: how far it is scrolled."""


def width_of(control) -> float | None:
    """A fixed width: the control's own, or that of what the edge between two
    panels holds."""
    if isinstance(control, ft.GestureDetector):
        control = control.content
    width = getattr(control, "width", None)
    return width if isinstance(width, (int, float)) else None


def scrolling(control, left: float, right: float) -> list[Part]:
    """The parts of ``control`` that scroll by themselves, with their edges."""
    if getattr(control, "visible", True) is False:
        return []
    if isinstance(control, (ft.ListView, ft.ReorderableListView)) or \
            isinstance(control, ft.Column) and control.scroll is not None:
        return [Part(control=control, key=control.key, left=left, right=right, offset=0, top=0,
                     length=0)]
    if not isinstance(control, ft.Row) or control.wrap:
        return [part for child in inside(control) for part in scrolling(child, left, right)]
    widths = [width_of(child) for child in control.controls]
    free = (right - left - sum(w or 0 for w in widths)) / max(1, widths.count(None))
    found = []
    for child, width in zip(control.controls, widths):
        found += scrolling(child, left, left + (free if width is None else width))
        left += free if width is None else width
    return found


def listed(control, line: int = 0, parts: dict | None = None) -> tuple[list[tuple], int]:
    """([(line, control, kind, name)] of what a screen reader finds in
    ``control``, the next free line). What a row holds shares its line. For
    one of ``parts`` its place alone is listed."""
    if getattr(control, "visible", True) is False:
        return [], line
    if parts and id(control) in parts:
        return [(line, control, "part", "")], line + 1
    if isinstance(control, (ft.Button, ft.TextButton)) or getattr(control, "on_click", None):
        tooltip = control.tooltip if isinstance(control.tooltip, str) else ""
        content = getattr(control, "content", None)              # an icon has none
        name = content if isinstance(content, str) else "\n".join(words(control))
        # Windows lists a tooltip as an element over the button. An icon has no
        # other name: its button is listed without one.
        over = [(line, control, "Group", tooltip)] if tooltip else []
        return [*over, (line, control, "Button", name)] if not name else \
            [(line, control, "Button", name), *over], line + 1
    if isinstance(control, ft.MergeSemantics):      # a box and its text: one check box (D53)
        box = next(c for c in _merged(control) if isinstance(c, ft.Checkbox))
        said = label_of(box)
        return [(line, box, "CheckBox", said)], line + 1 + len(said) // LONG
    found, end = [], line
    for of, (kind, name) in KINDS.items():
        if isinstance(control, of) and (said := getattr(control, name)):
            if not isinstance(said, str):        # a long label is a text of its own
                said = "\n".join(words(said))
            found.append((line, control, kind, said))
            end = line + 1 + len(said) // LONG
    beside = isinstance(control, (ft.Row, ft.ResponsiveRow))
    for child in inside(control):
        more, after = listed(child, line if beside else end, parts)
        found, end = found + more, max(end, after)
    return found, end


def line_of(control, key: str) -> int | None:
    """The line on which the part of ``control`` with the scroll key begins."""
    def keyed(one):
        if getattr(getattr(one, "key", None), "value", None) == key:
            return one
        return next((found for child in inside(one) if (found := keyed(child))), None)

    target = keyed(control)
    return None if target is None else next(
        (line for line, shown, *_ in listed(control)[0]
         if shown is target or holds(target, shown)), None)


class HarnessGui(e2e.Gui):
    """``near``: Windows lists the whole of some pages (6,869 px down on the
    import review) and of others only what is near the visible part, so a
    journey has to work either way."""

    def __init__(self, root: Path, *, near: int = NEAR):
        super().__init__(Path("harness"), root, root / "evidence")
        self.near, self.clock = near, Clock()
        self.start()

    # ------------------------------------------------------- the program
    def start(self, *args, **kwargs):
        self.ws = Workspace(root=self.data_dir)
        self.pressed, self.parts, self.requests = None, [], 0
        self.bottom = BOTTOM

    def stop(self, **kwargs):
        self.settle()
        self.ws.close()

    def settle(self, path: Path | None = None, *, save: bool = False) -> None:
        """Carry out the last click. It is kept until the driver's next step,
        because a click that asks for a file ends with the file's name."""
        pressed, self.pressed = self.pressed, None
        asked = []

        async def save_dialog(title, file_name, extension):
            asked.append("save")
            return str(path) if path is not None else None

        self.ws.app.save_dialog = save_dialog
        control = pressed.control if pressed is not None else None
        if isinstance(control, ft.Checkbox):
            self._set(control, not control.value, control.on_change)
        elif isinstance(control, ft.Radio):
            group = next(c for c in self.ws.controls()
                         if isinstance(c, ft.RadioGroup) and holds(c, control))
            self._set(group, control.value, group.on_change)
        elif isinstance(getattr(control, "action", None), ft.PickFiles):
            asked.append("open")
            if path is not None:
                file = SimpleNamespace(name=path.name, path=str(path), bytes=None)
                self.ws.run(control.action.file_picker.on_result(SimpleNamespace(files=[file])))
        elif pressed is not None:
            assert control is not None, "the window's own Close button was pressed"
            handler = getattr(control, "on_click", None)
            assert handler and not control.disabled, f"{pressed.name!r} cannot be pressed"
            self.ws.dispatch(handler, SimpleNamespace(control=control, data=None))
        expected = [] if path is None else ["save" if save else "open"]
        assert asked == expected, f"file dialogs opened: {asked}, the journey fills in {expected}"

    def _set(self, control, value, handler) -> None:
        self.ws.client_sets(control, value=value)
        self.ws.dispatch(handler, SimpleNamespace(control=control, data=value))

    # -------------------------------------------------------- the window
    def window_box(self):
        return WINDOW

    def elements(self) -> list[Shown]:
        self.settle()
        self.clock.sleep(LOOK)
        app = self.ws.app
        # The title bar has a button named "Close" too.
        found = [Shown(self, None, "Button", "Close", (WIDTH - 50, 0, WIDTH, 22))]
        if self.ws.page.dialog is not None:        # what is behind it is not listed
            return found + self.in_dialog(self.ws.page.dialog)
        for line, *item in listed(app.sidebar_host)[0]:
            found.append(Shown(self, *item, (10, 80 + 42 * line, 221, 120 + 42 * line)))
        for bar, top in ((app.context_host, 40), (app.status_bar, HEIGHT - 35)):
            for at, (_, *item) in enumerate(listed(bar)[0]):
                found.append(Shown(self, *item, (300 + 90 * at, top, 380 + 90 * at, top + 30)))
        self.bottom = BOTTOM                       # the page ends above its sticky footer
        for footer in reversed(app._page_stack.controls[1:]):
            items, lines = listed(footer)
            self.bottom -= LINE * lines
            for at, (line, *item) in enumerate(items):
                top, left = self.bottom + LINE * line, 300 + 90 * at
                found.append(Shown(self, *item, (left, top, left + 80, top + LINE - 6)))
        # What enters the page starts at its top, and so does a part that the
        # program scrolls there; the others keep their place (by their keys).
        requests, self.requests = self.ws.page.tasks[self.requests:], len(self.ws.page.tasks)
        # A part stays the same one, so that what was listed before moves with
        # it when the wheel turns after another look.
        former = {part.key: part for part in self.parts if part.key is not None}
        self.parts = scrolling(app.page_control, 300, WIDTH - 10)
        for at, part in enumerate(self.parts):
            if part.key in former:
                same = former[part.key]
                same.control, same.left, same.right = part.control, part.left, part.right
                self.parts[at] = same
        fixed, _ = listed(app.page_control, parts={id(p.control): p for p in self.parts})
        controls: list = []

        def place(items, top, part=None):
            for line, control, kind, name in items:
                if not controls or controls[-1] is not control:  # a tooltip: over its button
                    controls.append(control)
                left = (part.left if part else 300) + 10 * (len(controls) % 20)
                box = (left, top + LINE * line, left + 90, top + LINE * line + LINE - 6)
                found.append(Shown(self, control, kind, name, box, part))

        # As on Windows: what stands above and beside the parts comes first, so
        # a journey that looks for "1. " finds the first step before item 1
        # (run 51683067054).
        place([item for item in fixed if item[2] != "part"], TOP)
        for part in self.parts:
            line = next(line for line, control, *_ in fixed if control is part.control)
            items, lines = listed(part.control)
            part.top, part.length = TOP + LINE * line, LINE * lines
            for task, asked, how in requests:
                if task.__name__ == "scroll_to" and "offset" in how and \
                        getattr(getattr(task, "__self__", None), "key", None) == part.key:
                    part.offset = how["offset"]
                elif task.__name__ == "_scroll_to_key" and part.control is app.scroll_control \
                        and (row := line_of(part.control, *asked)) is not None:
                    part.offset = LINE * row
            place(items, part.top, part)
        self.wheel(0)
        return [e for e in found if e.part is None
                or e.part.top - self.near < e.rectangle.top < BOTTOM + self.near]

    def in_dialog(self, dialog) -> list[Shown]:
        """A dialog: its title, its content, which scrolls, and its buttons in
        a row below that."""
        title, lines = listed(dialog.title) if dialog.title is not None else ([], 0)
        top, self.bottom = TOP + LINE * lines, BOTTOM - 2 * LINE
        items, length = listed(dialog.content) if dialog.content is not None else ([], 0)
        same = [p for p in self.parts if p.key == "dialog"]
        part = same[0] if same else Part(key="dialog", left=600, right=1300, offset=0)
        part.top, part.length, self.parts = top, LINE * length, [part]
        found = [Shown(self, None, "Group", "Alert", (600, TOP, 1300, BOTTOM))]
        for shown, at, of in ((title, TOP, None), (items, top, part)):
            found += [Shown(self, *item, (620, at + LINE * line, 1280, at + LINE * line + LINE - 6),
                            of) for line, *item in shown]
        self.wheel(0)
        for at, action in enumerate(dialog.actions):
            found += [Shown(self, *item, (620 + 160 * at, BOTTOM - 40, 770 + 160 * at, BOTTOM - 10))
                      for _, *item in listed(action)[0]]
        return found

    def wheel(self, clicks: int, at=None) -> None:
        """Scrolls the part of the page under the pointer: in the middle, as
        the driver's own wheel, if ``at`` does not say where."""
        left, _, right, _ = self.content_box()
        x = at[0] if at else (left + right) // 2
        for part in self.parts:
            turned = clicks if part.left <= x <= part.right else 0
            part.offset = min(max(0, part.offset - turned * NOTCH),
                              max(0, part.length - (self.bottom - part.top - LINE)))
        self.clock.sleep(0.35 if clicks else 0)

    def keep_in_front(self, point=None, *, why: str) -> None:
        pass

    def grey(self, element) -> bool:
        """What a person sees on the window, and the driver in its picture."""
        return bool(getattr(element.control, "disabled", False))

    def shot(self, name: str):
        self.settle()

    dump = log_screen = shot

    # ----------------------------------------- the keyboard and the dialogs
    def keys(self, keys):
        self.settle()
        key, alt = KEYS[keys]
        self.ws.dispatch(self.ws.page.on_keyboard_event, SimpleNamespace(
            key=key, alt=alt, ctrl=False, shift=False, meta=False))
        self.clock.sleep(LOOK)

    def type_into(self, label, text, *, clear=True, index=0, regex=None):
        field = self.find(None if regex else label, regex=regex, control_type="Edit",
                          index=index).control
        self._set(field, text if clear else (field.value or "") + text, field.on_change)

    def choose(self, label, option, *, index=0, options=None, current=None):
        """Also what the driver knows about the list, because on Windows it
        may have to count the entries from the current one."""
        control = self.find(label, control_type="ComboBox", index=index).control
        entries = {entry.text: entry.key for entry in control.options}
        e2e.expect(options is None or list(entries) == list(options),
                   f"{label!r} lists {list(entries)}, not {options}")
        e2e.expect(current is None or entries[current] == control.value,
                   f"{label!r} shows {control.value!r}, not {current!r}")
        self._set(control, entries[option], control.on_select)

    def browser_window(self, title, *, timeout=60):
        """There is no browser here: the page that it would be sent to."""
        self.settle()
        preview = self.ws.app.page_preview
        e2e.expect(preview is not None and bool(preview.address) and title in preview.window(), f"no preview shows {title!r}")
        return {"title": title}

    def close_browser(self, window):
        pass

    def file_dialog(self, path, *, save, timeout=30):
        self.settle(Path(path), save=save)


class LateGui(HarnessGui):
    """A busy computer. What the window does by itself is seen at once: a tick,
    a word that is typed, an entry that is chosen. The program hears of it, and
    of every click, ``late`` seconds later, in their order, and until then the
    page is the former one. A click on a grey button is lost on Windows; here
    it fails. Three journeys had stopped on Windows for one second of this kind
    (2026-12-31), each once in many rounds."""

    late = 3.0
    at_once = False
    _pressed = None

    def __init__(self, root: Path, **more):
        self.queue: list = []            # (when, what is done then, the control that shows it already, its value)
        super().__init__(root, **more)
        sleep = self.clock.sleep

        def slept(seconds: float) -> None:
            sleep(seconds)
            if seconds:                  # not in the middle of a look
                self.hear()

        self.clock.sleep = slept

    @property
    def pressed(self):
        return self._pressed

    def there(self, control):
        """The control that stands on the page now for ``control``, which may
        have been found before the page was drawn again."""
        same = (c for c in self.ws.controls() if type(c) is type(control) and c.data == control.data)
        return control if control is None or control.data is None else next(same, control)

    @pressed.setter
    def pressed(self, one):
        if one is not None:
            one.control = self.there(one.control)
        assert one is None or not self.grey(one), f"a click on {one.name!r}, which is still grey"
        self._pressed = one
        if one is not None and isinstance(one.control, (ft.Checkbox, ft.Radio)):
            self.settle()

    def start(self, *args, **kwargs):
        super().start(*args, **kwargs)
        self.answer = self.ws.dispatch
        self.ws.dispatch = self.later

    def later(self, handler, event):
        if self.at_once:
            return self.answer(handler, event)
        value = getattr(event, "data", None)
        self.queue.append((self.clock.now + self.late, lambda: self.answer(handler, event),
                           None if value is None else event.control, value))

    def hear(self, *, everything: bool = False) -> None:
        """What is due reaches the program, and the page is drawn again. What
        the window shows and the program has not heard of yet stays shown."""
        while self.queue and (everything or self.queue[0][0] <= self.clock.now):
            self.queue.pop(0)[1]()
            for _, _, control, value in self.queue:
                if control is not None:
                    self.ws.client_sets(self.there(control), value=value)

    def file_dialog(self, path, *, save, timeout=30):
        """It opens when the program has heard of the click. A file that is
        chosen is read later too."""
        pressed, self._pressed = self._pressed, None
        self.hear(everything=True)
        self._pressed, self.at_once, run = pressed, True, self.ws.run
        if not save:
            self.ws.run = lambda reading: self.queue.append((self.clock.now + self.late, lambda: run(reading), None, None))
        try:
            super().file_dialog(path, save=save, timeout=timeout)
        finally:
            self.at_once, self.ws.run = False, run

    def stop(self, **kwargs):
        self.settle()
        self.hear(everything=True)
        super().stop(**kwargs)


def run_journey(name: str, gui: HarnessGui, work: Path) -> e2e.Journey:
    """The journey ``name`` as the driver runs it; a step that fails raises."""
    journey = e2e.Journey(name, gui)
    with mock.patch.object(e2e, "time", gui.clock):
        e2e.JOURNEYS[name](gui, work, journey)
    return journey
