"""A figure drawn for the page it will stand on (docs D39).

The figures of the program are drawn for the screen, 7 to 16 inches wide. The
text of a page is 6 inches wide, so a report made their letters three to nine
points high. The guides for theses ask for one size of letters and numbers in
a figure, not less than 10 points, for the legend beside the plot or under it,
and for a note under the figure that explains it.

Every figure of the program is saved through ``figure_numbers.savefig``; one
drawn inside :func:`for_page` is laid out again before it is saved:

* it is as wide as the page has room for, and stands there in its own size;
* all its letters and numbers are 10 points high;
* its panels stand two in a row, or one under another where two have no room;
* a legend stands under its panel instead of over the data;
* names that would touch are set on several lines, or turned;
* its number, its title and its note are not in the picture. The document has
  them as text; the note goes along in the file (:func:`note_of`).

No point, line, bar or cell changes its value and no number is calculated: only
the places, the sizes and the line breaks are new. An axis that has the values
of its bars written beside them may become a little longer, to hold them.
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from io import BytesIO
import re

LETTERS = 10.0                  # points: every letter and number of a figure
DPI = 300
WIDTH = 6.0                     # inches; what a figure takes of a page that has more
GAP = 0.2                       # between two panels, and under a row of them
EDGE = 0.03                     # around the whole figure
MARK = 0.12                     # a mark among several on one line, with its interval
FEW = 12                        # points that stand for a group or an estimate each
NOTE, SMALLEST = "Note", "Smallest letters"          # what the file says of itself


@dataclass(frozen=True)
class Page:
    """The room for a figure, in inches, and the size of its letters.
    ``line`` is the height of a line of the note under it, which should stand
    on the same page if it can. ``keep``: the researcher has set the size of
    this figure, so it is measured and left as it is."""

    width: float = WIDTH
    height: float = 8.3
    line: float = 0.0
    letters: float = LETTERS
    keep: bool = False


_PAGE: ContextVar[Page | None] = ContextVar("figure_page", default=None)


@contextmanager
def for_page(page: Page | None):
    """Figures saved in this block are drawn for ``page`` (if there is one)."""
    token = _PAGE.set(page)
    try:
        yield
    finally:
        _PAGE.reset(token)


def wanted() -> Page | None:
    return _PAGE.get()


# ------------------------------------------------------ what a file tells of itself
def size_of(png: bytes) -> tuple[float, float] | None:
    """The width and the height in inches of a figure that was drawn for a
    page, or None for any other picture."""
    from PIL import Image

    with Image.open(BytesIO(png)) as image:
        if NOTE not in image.info:
            return None
        dots = image.info.get("dpi", (DPI, DPI))[0]
        return round(image.width / dots, 3), round(image.height / dots, 3)


def note_of(png: bytes) -> str:
    """The note of a figure that was drawn for a page."""
    from PIL import Image

    with Image.open(BytesIO(png)) as image:
        return str(image.info.get(NOTE, ""))


def smallest_letters(png: bytes) -> float | None:
    """The size in points of the smallest letters of such a figure."""
    from PIL import Image

    with Image.open(BytesIO(png)) as image:
        size = image.info.get(SMALLEST)
    return float(size) if size else None


def parts(png: bytes, height: float) -> list[bytes]:
    """A figure taller than ``height`` inches in pieces that are not, each cut
    off between two rows of panels. One that has no such place stays whole."""
    import numpy as np
    from PIL import Image

    with Image.open(BytesIO(png)) as opened:
        image = opened.copy()
    dots = image.info.get("dpi", (DPI, DPI))[0]
    blank = np.asarray(image.convert("L")).min(axis=1) >= 250
    pieces, top, most, least = [], 0, int(height * dots), int(0.7 * GAP * dots)
    while image.height - top > most:
        cut = next((row for row in range(top + most, top + most // 4, -1)
                    if blank[row - least:row].all()), None)
        if cut is None:
            return [png]
        pieces.append((top, cut))
        top = cut
    found = []
    for first, last in [*pieces, (top, image.height)]:
        piece = BytesIO()
        image.crop((0, first, image.width, last)).save(piece, format="PNG", dpi=(dots, dots))
        found.append(piece.getvalue())
    return found if pieces else [png]


# ------------------------------------------------------------------- the panels
class _Panel:
    """One plot of a figure and what belongs to it."""

    def __init__(self, axes, figure_width: float):
        self.axes = axes
        self.bar = next((bar for artist in (*axes.images, *axes.collections)
                         if (bar := getattr(artist, "colorbar", None)) is not None), None)
        self.was = axes.get_position().width * figure_width
        self.cells = _cells(axes)
        self.drawing = not axes.axison
        self.title = axes.get_title()
        self.x_label, self.y_label = axes.get_xlabel(), axes.get_ylabel()
        self.x_names = _names(axes.xaxis)       # "n = 52" has a line of its own there
        self.y_names = [(place, _one_line(name)) for place, name in _names(axes.yaxis)]
        self.joined = False         # it has the names of the panel before it
        self.apart = False          # it needs a row of its own for its names
        self.crowded = False        # its names were cut, or stand too close
        legend = axes.get_legend()
        self.legend = None if legend is None else (
            legend.made_of, [text.get_text() for text in legend.get_texts()],
            legend.get_title().get_text())
        self.left, self.right, self.top, self.bottom = 0.6, 0.1, 0.2, 0.5
        self.width = self.height = 2.0
        self.lines = 1              # of the longest name beside the plot
        self.scale = 1.0            # of the numbers in the cells, when they have no room

    @property
    def listed(self) -> bool:
        """Rows with a name each: bars or intervals, one under another."""
        return bool(self.y_names) and not self.cells and not self.drawing


def _cells(axes) -> tuple[int, int] | None:
    """The rows and columns of a map of cells."""
    from matplotlib.collections import QuadMesh

    for artist in (*axes.images, *(c for c in axes.collections if isinstance(c, QuadMesh))):
        rows, columns = artist.get_array().shape[:2]
        return rows, columns
    return None


def _names(axis) -> list[tuple[float, str]]:
    """The ticks that were set one by one, with what is written at them."""
    from matplotlib.category import StrCategoryLocator
    from matplotlib.ticker import FixedLocator

    if not isinstance(axis.get_major_locator(), (FixedLocator, StrCategoryLocator)):
        return []
    low, high = sorted(axis.get_view_interval())
    labels = [label.get_text() if label.get_visible() else ""
              for label in axis.get_majorticklabels()]
    names = [(float(place), label) for place, label in zip(axis.get_majorticklocs(), labels)
             if low <= place <= high]
    return names if any(label.strip() for _, label in names) else []


def _handles(axes, legend) -> list:
    """What the entries of a legend stand for."""
    handles, labels = axes.get_legend_handles_labels()
    return handles if labels == [text.get_text() for text in legend.get_texts()] \
        else list(legend.legend_handles)


# ------------------------------------------------------------------- line breaks
# Kept on one line: "(n = 52)", "95% CI", "p = .05", "± 1 SD".
_WHOLE = re.compile(r"\([^()\s]+(?: [^()\s]+){0,3}\)\S*|± ?\S+(?: SD)?|\d+% \w+"
                    r"|\S+ [=<>≤≥] ?[^\s;,]+[;,]?")


def _words(line: str) -> list[str]:
    """The parts of a line that stay whole, each with the space after it."""
    parts, end = [], 0
    for whole in _WHOLE.finditer(line):
        parts += re.findall(r"\S+\s*|\s+", line[end:whole.start()])
        after = whole.end() + len(re.match(r"\s*", line[whole.end():])[0])
        parts.append(line[whole.start():after])
        end = after
    return parts + re.findall(r"\S+\s*|\s+", line[end:])


def _filled(text: str, room: float, wide) -> tuple[list[str], bool]:
    """``text`` on lines of at most ``room``, and whether every word is whole."""
    lines, whole = [], True
    for given in text.split("\n"):
        line = ""
        waiting = _words(given)
        while waiting:
            word = waiting.pop(0)
            if wide((line + word).rstrip()) <= room:
                line += word
                continue
            if line:
                lines.append(line.rstrip())
                line = ""
                waiting.insert(0, word)
                continue
            smaller = re.findall(r"\S+\s*", word)
            if len(smaller) == 1:           # after an underscore or a hyphen, else anywhere
                smaller, whole = re.findall(r"[^_/-]*[_/-]+|[^_/-]+$", word.rstrip()), False
            if len(smaller) > 1:
                waiting[:0] = smaller
                continue
            word = word.rstrip()
            cut = next((n for n in range(len(word) - 1, 1, -1) if wide(word[:n]) <= room), 1)
            lines.append(word[:cut])
            if word[cut:]:
                waiting.insert(0, word[cut:])
        lines.append(line.rstrip())
    return lines, whole


def broken(text: str, room: float, wide) -> tuple[str, bool]:
    """``text`` on as few lines of at most ``room`` as it takes, of like
    length, and whether every word stayed whole. ``wide`` tells the width of
    a text."""
    lines, whole = _filled(text, room, wide)
    if len(lines) > text.count("\n") + 1 and whole:
        low, high = max(wide(line) for line in lines) / 2, room
        for _ in range(7):
            middle = (low + high) / 2
            found, still = _filled(text, middle, wide)
            if still and len(found) <= len(lines):
                high, lines = middle, found
            else:
                low = middle
    return "\n".join(lines), whole


# --------------------------------------------------------------------- the sheet
class Sheet:
    """A figure on its way to a page. Made before its words are translated,
    because its legends and its note are recognised by them; laid out after."""

    def __init__(self, figure, page: Page):
        self.figure, self.page = figure, page
        self.letters = self.smallest = page.letters
        self.line = page.letters * 1.2 / 72             # the height of a line of letters
        self.said: list[tuple[str, str]] = []           # a text of the note, and its end
        self._widths: dict[str, float] = {}
        if page.keep:
            return
        for text in list(figure.texts):
            # The number and the title stand above the plot, the note under it.
            if text.get_position()[1] < 0.5:
                self.said.append((_one_line(text.get_text()), ""))
            text.remove()
        for axes in figure.axes:
            for text in list(axes.texts):
                # A remark over the data ("Other covariates held at …") is for the note.
                if text.get_transform() == axes.transAxes and len(text.get_text()) > 30:
                    self.said.append((_one_line(text.get_text()), "."))
                    text.remove()
            legend = axes.get_legend()
            if legend is not None:
                legend.made_of = _handles(axes, legend)

    def note(self, words=str) -> str:
        """The note of the figure, in the language of ``words``."""
        return " ".join(words(text) + end for text, end in self.said)

    def finish(self, words=str) -> dict:
        """Lay the figure out. Returns how it is to be saved: its resolution
        and what the file says of itself, in the language of ``words``."""
        from matplotlib.text import Text

        if self.page.keep:
            self.figure.draw_without_rendering()        # the numbers at the axes are made then
            self.smallest = min((text.get_fontsize() for text in self.figure.findobj(Text)
                                 if text.get_visible() and text.get_text().strip()),
                                default=self.letters)
            return {"metadata": {NOTE: "", SMALLEST: f"{self.smallest:g}"}}
        self._lay()
        return {"dpi": DPI, "metadata": {NOTE: self.note(words), SMALLEST: f"{self.smallest:g}"}}

    def _lay(self) -> None:
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.font_manager import FontProperties
        from matplotlib.text import Text

        figure = self.figure
        figure.set_layout_engine("none")
        figure.set_dpi(DPI)
        if not hasattr(figure.canvas, "get_renderer"):
            FigureCanvasAgg(figure)
        self.renderer = figure.canvas.get_renderer()
        self.font = FontProperties(size=self.letters)
        width = figure.get_size_inches()[0]
        bars = {bar.ax for axes in figure.axes for artist in (*axes.images, *axes.collections)
                if (bar := getattr(artist, "colorbar", None)) is not None}
        self.panels = []
        for axes in list(figure.axes):
            if axes in bars:
                continue
            if not axes.axison and not axes.texts:
                axes.remove()                       # the empty place of a grid
                continue
            self.panels.append(_Panel(axes, width))
        for text in figure.findobj(Text):
            text.set_fontsize(self.letters)
        for panel in self.panels:
            panel.axes.tick_params(which="both", labelsize=self.letters)
            panel.axes.xaxis.labelpad = panel.axes.yaxis.labelpad = 3
            if panel.legend:
                panel.axes.get_legend().remove()
        for panel in self.panels:
            self._prepare(panel)
        for before, panel in zip(self.panels, self.panels[1:]):
            panel.joined = before.listed and panel.axes.get_shared_y_axes().joined(
                before.axes, panel.axes)
        self._arrange(self.page.width, self.page.height)
        for panel in self.panels:
            self._shrink(panel)

    def _prepare(self, panel: _Panel) -> None:
        from matplotlib.patheffects import withStroke

        axes = panel.axes
        if panel.cells:
            axes.set_aspect("auto")
        if panel.drawing:                   # no empty room above and below it
            places = [text.get_position()[1] for text in axes.texts if text.get_text()]
            axes.set_ylim(min(places) - 0.5, max(places) + 1.0)
            # The boxes at its sides leave their arrows free on a narrow page too.
            left, right = axes.get_xlim()
            for text in axes.texts:
                if abs(text.get_position()[0] - (left + right) / 2) > 0.3 * (right - left):
                    text.set_text(self._break(text.get_text(), 0.25 * self.page.width - 0.12))
        if not panel.listed:
            return
        # Half a row above the first and below the last one.
        places = sorted(place for place, _ in panel.y_names)
        half = min((b - a for a, b in zip(places, places[1:])), default=1.0) * 0.6
        ends, first, last = (places[0] - half, places[-1] + half), *axes.get_ylim()
        axes.set_ylim(ends if first < last else ends[::-1])
        for same in axes.get_shared_y_axes().get_siblings(axes):
            for text in same.texts:             # a number is read over a line behind it
                text.set_path_effects([withStroke(linewidth=2.5, foreground="white")])

    def _shrink(self, panel: _Panel) -> None:
        """Points and lines keep their proportion to the plot, which was drawn
        larger, but no point is smaller than one can see, and a few points,
        such as the means of groups, are larger than hundreds of them."""
        from matplotlib.collections import PathCollection

        by = min(1.0, panel.width / panel.was)
        for line in panel.axes.lines:
            line.set_linewidth(max(min(0.8, line.get_linewidth()),
                                   line.get_linewidth() * max(by, 0.7)))
            size, least = line.get_markersize(), 5.0 if len(line.get_xdata()) <= FEW else 3.4
            line.set_markersize(max(min(size, least), size * by))
            line.set_markeredgewidth(max(0.6, line.get_markeredgewidth() * by))
        for points in panel.axes.collections:
            if isinstance(points, PathCollection):
                sizes = points.get_sizes()      # one for all, or one for each
                least = 5.0 if len(sizes) > 1 else 25.0 if len(points.get_offsets()) <= FEW \
                    else 12.0
                points.set_sizes([max(min(size, least), size * by * by) for size in sizes])
        if panel.legend:
            self._under(panel)                  # it shows them as they are now

    # ---------------------------------------------------------------- measuring
    def wide(self, text: str) -> float:
        """The width in inches of the longest line of ``text``."""
        found = self._widths.get(text)
        if found is None:
            found = self._widths[text] = max(
                self.renderer.get_text_width_height_descent(line or " ", self.font, False)[0]
                for line in text.split("\n")) / DPI
        return found

    def _break(self, text: str, room: float) -> str:
        return broken(text, room, self.wide)[0] if text and self.wide(text) > room else text

    def _name(self, text: str, room: float) -> str:
        """The name of an axis or a plot, whose words are not cut anywhere: a
        long one may stand out a little."""
        words = re.findall(r"[^\s_/-]+[_/-]*", text)
        return self._break(text, max([room, *map(self.wide, words)]))

    # ----------------------------------------------------------- rows of panels
    def _rows(self, width: float, most: int) -> list[tuple[list[_Panel], int]]:
        """The panels in rows, each with the number of columns it is divided
        into. The last one of an odd number keeps the width of the others."""
        rows: list[tuple[list[_Panel], int]] = []
        waiting, grid = list(self.panels), False
        while waiting:
            row = [waiting.pop(0)]
            if waiting and waiting[0].joined:
                rows.append(([*row, waiting.pop(0)], 2))
                continue
            alone = self._alone(row[0], width)
            # A plot before two maps of cells leaves them a row together.
            maps = [bool(panel.cells) for panel in (*row, *waiting)] == [False, True, True]
            while not (alone or maps) and waiting and len(row) < most and \
                    not self._alone(waiting[0], width):
                row.append(waiting.pop(0))
            grid = grid or len(row) > 1
            rows.append((row, most if grid and not alone else 1))
        return rows

    def _alone(self, panel: _Panel, width: float) -> bool:
        """Whether a panel needs a row for itself."""
        if panel.cells:
            return panel.cells[1] * self._cell(panel)[0] + self._names_room(panel) + 0.15 \
                > (width - GAP) / 2 - EDGE
        return panel.listed or panel.drawing or panel.apart or len(self.panels) == 1

    def _cell(self, panel: _Panel) -> tuple[float, float]:
        """The least width and height of a cell for what is written in it."""
        texts = [text.get_text() for text in panel.axes.texts]
        lines = max((text.count("\n") + 1 for text in texts), default=1)
        return (max(map(self.wide, texts), default=0.2) * panel.scale + 0.09,
                lines * self.line * panel.scale + 0.05)

    def _names_room(self, panel: _Panel) -> float:
        """What the names beside a map of cells take of the width."""
        return max((self.wide(self._break(name, self._beside(panel)))
                    for _, name in panel.y_names), default=0.0)

    # -------------------------------------------------------------- the layout
    def _arrange(self, width: float, height: float) -> None:
        self._fit_cells(width)
        # The note under the figure has about 88 letters in a line of 6 inches,
        # and one in another language is longer.
        said = len(self.note())
        below = self.page.line * (1 + int(said * 1.15 / 88 * WIDTH / width)) if said else 0.0
        whole, height = height, height - below
        many = len(self.panels) > 4         # small plots of one kind, three in a row
        most = 3 if many else 2
        while True:
            rows = self._rows(width, most)
            self._settle(rows, width, height)
            together = [p for row, columns in rows if columns > 1 for p in row]
            narrow = any(p.width < (1.25 if many else 1.5) and not p.cells for p in together)
            crowded = [p for p in together if p.crowded and not p.apart and not p.cells]
            if most == 1 or not (narrow or crowded):
                break
            if narrow or many:
                most -= 1
            for panel in crowded:
                panel.apart = not many
        if self.tall > height + 0.01:
            height = whole
            self._settle(rows, width, height)
        for lines in (2, 1):            # that a name may have, when all are too tall
            if self.tall <= height + 0.01 or not any(p.listed for p in self.panels):
                break
            for panel in self.panels:
                self._shorten(panel, lines)
            self._settle(rows, width, height)

    def _settle(self, rows, width: float, height: float) -> None:
        self._share_labels(rows)
        for _ in range(6):
            before = [(p.left, p.right, p.top, p.bottom, p.width, p.height) for p in self.panels]
            self._place(rows, width, height)
            for panel in self.panels:
                self._tune(panel)
                self._measure(panel)
            after = [(p.left, p.right, p.top, p.bottom, p.width, p.height) for p in self.panels]
            if all(abs(a - b) < 0.012 for x, y in zip(before, after) for a, b in zip(x, y)):
                break
        self._place(rows, width, height)
        for panel in self.panels:
            self._under(panel)

    def _place(self, rows, width: float, height: float) -> None:
        """Give every panel its place, from the edges measured last."""
        most = max(columns for _, columns in rows)
        grid = [(row, columns) for row, columns in rows if columns > 1]
        lefts = [max((row[c].left for row, _ in grid if c < len(row)), default=0.0)
                 for c in range(most)]
        rights = [max((row[c].right for row, _ in grid if c < len(row)), default=0.0)
                  for c in range(most)]
        room = width - 2 * EDGE
        each = (room - sum(lefts) - sum(rights) - GAP * (most - 1)) / most
        wishes = []
        for row, columns in rows:
            for panel in row:
                panel.width = max(0.8, each if columns > 1 else room - panel.left - panel.right)
                if panel.cells:
                    least = self._cell(panel)[0]
                    panel.width = min(panel.width, panel.cells[1] * max(least, 1.1))
            wishes.append([self._heights(panel, columns, len(rows)) for panel in row])
            if row[-1].joined:                      # as high as the one before it
                wishes[-1][-1] = wishes[-1][-2]
        edges = sum(max(p.top for p in row) + GAP for row, _ in rows) - GAP + 2 * EDGE
        best = [max(ideal + p.bottom for (ideal, _), p in zip(wish, row))
                for wish, (row, _) in zip(wishes, rows)]
        least = [max(low + p.bottom for (_, low), p in zip(wish, row))
                 for wish, (row, _) in zip(wishes, rows)]
        spare = sum(best) - sum(least)
        share = 1.0 if edges + sum(best) <= height or spare <= 0 else \
            max(0.0, (height - edges - sum(least)) / spare)
        self.tall = edges + sum(low + share * (high - low) for low, high in zip(least, best))
        self.figure.set_size_inches(width, self.tall)
        y = self.tall - EDGE
        for (row, columns), wish, low, high in zip(rows, wishes, least, best):
            y -= max(panel.top for panel in row)
            deep = low + share * (high - low)
            for c, (panel, (ideal, small)) in enumerate(zip(row, wish)):
                if columns > 1:
                    x = EDGE + sum(lefts[:c + 1]) + sum(rights[:c]) + c * (each + GAP)
                    x += (each - panel.width) / 2
                else:
                    x = EDGE + panel.left + max(0.0, (
                        room - panel.left - panel.right - panel.width) / 2)
                # Cells and lists keep their height; a plot fills what the row has.
                panel.height = small + share * (ideal - small) \
                    if panel.cells or panel.listed or panel.joined \
                    else max(small, deep - max(p.bottom for p in row))
                panel.axes.set_position([x / width, (y - panel.height) / self.tall,
                                         panel.width / width, panel.height / self.tall])
            y -= deep + GAP

    def _heights(self, panel: _Panel, columns: int, rows: int) -> tuple[float, float]:
        """The height a plot should have, and the least it can do with."""
        if panel.cells:
            tall = panel.cells[0] * self._cell(panel)[1]
            return tall + panel.cells[0] * 0.08, tall
        if panel.listed:
            count = len(panel.y_names)
            roomy = 0.16 if count < 5 else 0.1
            # Several marks one below the other on a line (groups, D42) need
            # their room too.
            row = max(panel.lines * self.line, MARK * getattr(panel.axes, "marks_on_a_line", 1))
            return count * (row + roomy), count * (row + 0.005)
        if panel.drawing:
            tall = self._drawing_height(panel)
            return tall, tall
        if columns > 1:
            return 0.92 * panel.width, min(1.1, 0.8 * panel.width)
        tall = min((0.52 if rows == 1 else 0.43) * panel.width, 2.8)
        return tall, min(1.45, tall)

    def _drawing_height(self, panel: _Panel) -> float:
        """A drawing is as high as its boxes need to stand apart."""
        import numpy as np

        boxes = [text for text in panel.axes.texts if text.get_bbox_patch() is not None]
        across, high = np.ptp(panel.axes.get_xlim()), np.ptp(panel.axes.get_ylim())
        need = 0.55 * panel.width
        found = [(text.get_position(), *self._box(text)) for text in boxes]
        for number, ((x, y), wide, tall) in enumerate(found):
            for (u, v), other, height in found[number + 1:]:
                if abs(x - u) / across * panel.width < (wide + other) / 2 and y != v:
                    need = max(need, ((tall + height) / 2 + 0.05) * high / abs(y - v))
        return min(need, 1.1 * panel.width)

    def _box(self, text) -> tuple[float, float]:
        extent = text.get_window_extent(self.renderer)
        pad = 2 * 0.4 * self.letters / 72
        return extent.width / DPI + pad, extent.height / DPI + pad

    # ------------------------------------------------------- one panel in its place
    def _tune(self, panel: _Panel) -> None:
        """Break and turn the words of a panel for the width it has now."""
        axes = panel.axes
        axes.set_title(self._name(panel.title, panel.width + 0.25), fontsize=self.letters,
                       pad=8)                   # above the highest number of an axis
        if panel.drawing:
            return
        axes.set_xlabel(self._name(panel.x_label, panel.width + 0.15))
        axes.set_ylabel(self._name(panel.y_label, panel.height + 0.2))
        if panel.x_names:
            self._under_names(panel)
        else:
            self._thin(axes.xaxis, 0)
        if panel.y_names:
            self._beside_names(panel)
        else:
            self._thin(axes.yaxis, 1)
        if panel.listed or panel.joined:
            self._hold_values(panel)

    def _under_names(self, panel: _Panel) -> None:
        """Names under a plot: as they are, on several lines, or turned."""
        import numpy as np

        axis = panel.axes.xaxis
        places = [place for place, _ in panel.x_names]
        names = [name for _, name in panel.x_names]
        # As far apart as they are drawn: an axis of ratios is logarithmic (docs D55C).
        drawn = axis.get_transform().transform
        at, (low, high) = sorted(drawn(np.array(places, float))), sorted(drawn(np.array(panel.axes.get_xlim())))
        step = min((b - a for a, b in zip(at, at[1:])), default=high - low) / (high - low) * panel.width
        room, angle = step - 0.09, 0
        panel.crowded = len(names) > 1 and step < 0.25
        if max(map(self.wide, names)) > room:
            found = [broken(name, room, self.wide) for name in names]
            if all(re.fullmatch(r"[-−+]?[\d.,]+", name) for name in names if name):
                # Numbers are not turned: every second of them is enough.
                every = next(n for n in range(2, 99)
                             if max(map(self.wide, names)) <= n * step - 0.09)
                names = [name if n % every == 0 else "" for n, name in enumerate(names)]
                panel.crowded = False
            elif all(whole for _, whole in found) and max(
                    name.count("\n") for name, _ in found) < 4:
                names = [name for name, _ in found]
            else:
                angle = 45 if step * 0.7 >= self.line else 90
                lines = max(1, int(step * (0.7 if angle == 45 else 1) / self.line))
                turned = [self._turned(name, lines) for name in names]
                panel.crowded |= any(cut for _, cut in turned)
                names = [name for name, _ in turned]
        axis.set_ticks(places, labels=names)
        for label in axis.get_majorticklabels():
            label.set_rotation(angle)
            label.set_rotation_mode("anchor" if angle == 45 else "default")
            label.set_horizontalalignment("right" if angle == 45 else "center")
            label.set_verticalalignment("top")

    def _turned(self, name: str, lines: int) -> tuple[str, bool]:
        """A turned name on at most ``lines`` lines, and whether it was cut."""
        joined = re.sub(r"\n(?!\()(.+)$", r" (\1)", name).replace("\n", " ")
        for text, room in ((name, 1.6), (joined, 1.6), (joined, 2.2)):
            found, whole = broken(text, room, self.wide)
            if whole and found.count("\n") < lines:
                return found, False
        if lines > 1:
            found, _ = broken(joined, 2.2, self.wide)
            if found.count("\n") < lines:
                return found, False
        return self._cut(joined, 2.2), self.wide(joined) > 2.2

    def _beside_names(self, panel: _Panel) -> None:
        names = [self._break(name, self._beside(panel)) for _, name in panel.y_names]
        panel.lines = max(name.count("\n") + 1 for name in names)
        panel.axes.yaxis.set_ticks([place for place, _ in panel.y_names], labels=names)

    def _beside(self, panel: _Panel) -> float:
        """The most room that the names beside a plot may take."""
        return 1.6 if panel.cells or any(p.joined for p in self.panels) \
            else 0.58 * self.figure.get_size_inches()[0]

    def _shorten(self, panel: _Panel, lines: int) -> None:
        """Long names of many rows are cut, so that the figure keeps to its
        page. Their whole text is in the tables of the report."""
        if not panel.listed:
            return
        room, cut = self._beside(panel), []
        for place, name in panel.y_names:
            kept = self._break(name, room).split("\n")
            if len(kept) > lines:
                kept = kept[:lines - 1] + [self._cut(" ".join(kept[lines - 1:]), room)]
            cut.append((place, "\n".join(kept)))
        panel.y_names = cut

    def _cut(self, name: str, room: float) -> str:
        if self.wide(name) <= room:
            return name
        while len(name) > 1 and self.wide(name + "…") > room:
            name = name[:-1].rstrip()
        return name + "…"

    def _thin(self, axis, side: int) -> None:
        """Fewer ticks where their numbers would touch."""
        from matplotlib.ticker import MaxNLocator

        for _ in range(8):
            (low, high), labels = sorted(axis.get_view_interval()), axis.get_majorticklabels()
            boxes = sorted((box.x0, box.x1) if side == 0 else (box.y0, box.y1) for box in (
                label.get_window_extent(self.renderer)
                for place, label in zip(axis.get_majorticklocs(), labels)
                if low <= place <= high and label.get_visible() and label.get_text()))
            apart = (0.08 if side == 0 else 0.06) * DPI
            locator = axis.get_major_locator()
            if len(boxes) < 3 or not isinstance(locator, MaxNLocator) or all(
                    b[0] - a[1] >= apart for a, b in zip(boxes, boxes[1:])):
                return
            locator.set_params(nbins=max(2, len(boxes) - 2))

    def _hold_values(self, panel: _Panel) -> None:
        """A number beside the end of a bar stays inside the plot."""
        axes = panel.axes
        for _ in range(3):
            inside, (low, high) = axes.bbox, axes.get_xlim()
            boxes = [text.get_window_extent(self.renderer) for text in axes.texts
                     if text.get_transform() != axes.transAxes]
            if not boxes:
                return
            over = max(0.0, max(box.x1 for box in boxes) + 0.05 * DPI - inside.x1)
            under = max(0.0, inside.x0 + 0.05 * DPI - min(box.x0 for box in boxes))
            if over + under < 2:
                return
            scale = (high - low) / inside.width
            axes.set_xlim(low - under * scale * 1.1, high + over * scale * 1.1)

    def _measure(self, panel: _Panel) -> None:
        """How much room the words of a panel take on each of its sides."""
        axes = panel.axes
        inside = axes.bbox
        boxes = [text.get_window_extent(self.renderer) for text in axes.texts]
        if not panel.drawing:
            boxes += [box for axis in (axes.xaxis, axes.yaxis)
                      if (box := axis.get_tightbbox(self.renderer)) is not None]
        if axes.get_title():
            boxes.append(axes.title.get_window_extent(self.renderer))
        panel.left = max([0.0, *(inside.x0 - box.x0 for box in boxes)]) / DPI
        panel.right = max([0.0, *(box.x1 - inside.x1 for box in boxes)]) / DPI
        panel.top = max([0.0, *(box.y1 - inside.y1 for box in boxes)]) / DPI
        panel.words = panel.bottom = max([0.0, *(inside.y0 - box.y0 for box in boxes)]) / DPI
        self._under(panel)

    # ----------------------------------------------------- the legend and the scale
    def _under(self, panel: _Panel) -> None:
        """The legend of a panel, or the scale of its colours, under it."""
        place = panel.axes.get_position()
        width, tall = self.figure.get_size_inches()
        x, y = place.x0 * width, place.y0 * tall - panel.words
        panel.bottom = panel.words
        if panel.legend:
            y -= 0.08
            legend = self._legend(panel, (x + panel.width / 2) / width, y / tall)
            box = legend.get_window_extent(self.renderer)
            # Under the middle of the plot, but not over the edge of the figure.
            room = (EDGE * DPI, (width - EDGE) * DPI)
            moved = max(0.0, room[0] - box.x0) - max(0.0, box.x1 - room[1])
            if moved:
                legend.set_bbox_to_anchor(((x + panel.width / 2) / width + moved / DPI / width,
                                           y / tall), self.figure.transFigure)
            panel.bottom += 0.08 + box.height / DPI
        if panel.bar is not None:
            panel.bottom += self._scale(panel, x, y - 0.1, width, tall)

    def _legend(self, panel: _Panel, x: float, y: float):
        """In as many columns as there is room for."""
        handles, labels, title = panel.legend
        room = min(panel.left + panel.width + panel.right + 0.1,
                   self.figure.get_size_inches()[0] - 2 * EDGE)
        for columns in range(min(4, len(labels)), 0, -1):
            if len(labels) < 5 and len(labels) % columns:
                continue                        # not two entries over one
            words = labels if columns > 1 else [self._break(label, room - 0.55)
                                                for label in labels]
            legend = panel.axes.legend(
                handles, words, title=title or None, loc="upper center", bbox_to_anchor=(x, y),
                bbox_transform=self.figure.transFigure, frameon=False, ncols=columns,
                fontsize=self.letters, title_fontsize=self.letters, borderaxespad=0, borderpad=0,
                labelspacing=0.35, handletextpad=0.5, columnspacing=1.5,
                handlelength=3 if any(isinstance(h, tuple) for h in handles) else 1.8)
            if legend.get_window_extent(self.renderer).width / DPI <= room:
                break
        return legend

    def _scale(self, panel: _Panel, x: float, y: float, width: float, tall: float) -> float:
        """The colours of a map of cells and what they stand for."""
        from matplotlib.ticker import MaxNLocator

        old = panel.bar
        if old.orientation == "vertical":
            label, form = old.ax.get_ylabel(), old.ax.yaxis.get_major_formatter()
            mappable = old.mappable
            whole = mappable.get_array().dtype.kind in "iu"         # counts
            old.ax.remove()
            axes = self.figure.add_axes([0.1, 0.1, 0.1, 0.1], label=old.ax.get_label())
            panel.bar = self.figure.colorbar(mappable, cax=axes, orientation="horizontal",
                                             ticks=MaxNLocator(4, integer=whole))
            panel.bar.ax.xaxis.set_major_formatter(form)
            panel.bar.outline.set_linewidth(0.6)
            panel.bar.ax.set_xlabel(label, fontsize=self.letters, labelpad=2)
            panel.bar.ax.tick_params(labelsize=self.letters, length=2.5, pad=2)
        across = min(max(1.8, 0.6 * panel.width), panel.width + panel.left)
        left = min(max(EDGE, x + (panel.width - across) / 2), width - EDGE - across)
        for _ in range(2):
            panel.bar.ax.set_position([left / width, (y - 0.11) / tall, across / width,
                                       0.11 / tall])
            box = panel.bar.ax.get_tightbbox(self.renderer)
            left -= max(0.0, box.x1 / DPI - width + EDGE)
        return 0.1 + (y * DPI - box.y0) / DPI

    # --------------------------------------------------------------------- cells
    def _fit_cells(self, width: float) -> None:
        """What is written in the cells of a wide map has to be shorter."""
        for panel in self.panels:
            if not panel.cells:
                continue
            room = width - 2 * EDGE - 0.1 - self._names_room(panel) \
                - (self.line if panel.y_label else 0.0)
            if panel.cells[1] * self._cell(panel)[0] <= room:
                continue
            texts = panel.axes.texts
            pairs = [re.fullmatch(r"(.+)\nN = (\d+)", text.get_text()) for text in texts]
            counts = [re.fullmatch(r"\S+ = (.+)\n\S+ = (.+)", text.get_text()) for text in texts]
            if any(pairs):
                # Not those of the diagonal: a variable makes no pairs with itself.
                numbers = sorted(int(pair[2]) for text, pair in zip(texts, pairs)
                                 if pair and len(set(text.get_position())) == 2)
                for text, pair in zip(texts, pairs):
                    if pair:
                        text.set_text(pair[1])
                self._say("N is the number of complete paired observations in each cell.",
                          f"Each coefficient rests on {numbers[0]} complete pairs."
                          if numbers[0] == numbers[-1] else
                          f"Each coefficient rests on {numbers[0]} to {numbers[-1]} complete "
                          "pairs.")
            elif all(counts):
                for text, count in zip(texts, counts):
                    text.set_text(f"{count[1]}\n{count[2]}")
                self._say("O denotes observed counts; E denotes expected counts under "
                          "independence.",
                          "In each cell the observed count stands above the count expected "
                          "under independence.")
            needed = self._cell(panel)[0]
            scale = (room / panel.cells[1] - 0.04) / (needed - 0.09)
            if scale < 1:                           # a map of 12 variables or more
                size = int(2 * self.letters * max(0.5, scale)) / 2
                panel.scale = size / self.letters
                self.smallest = min(self.smallest, size)
                for text in texts:
                    text.set_fontsize(size)

    def _say(self, old: str, new: str) -> None:
        self.said = [(text.replace(old, new), end) for text, end in self.said]

    def _share_labels(self, rows) -> None:
        """In a grid of like panels only those at its edge name the scales:
        the edge is another one now."""
        if len(self.panels) < 3 or any(p.listed or p.cells or p.drawing for p in self.panels):
            return
        for name in ("x_label", "y_label"):
            given = [getattr(panel, name) for panel in self.panels]
            if len(set(filter(None, given))) != 1 or all(given):
                continue
            shared = next(filter(None, given))
            for number, (row, _) in enumerate(rows):
                below = len(rows[number + 1][0]) if number + 1 < len(rows) else 0
                for c, panel in enumerate(row):
                    at_edge = c >= below if name == "x_label" else c == 0
                    setattr(panel, name, shared if at_edge else "")


def _one_line(text: str) -> str:
    """A text that was broken over several lines, whole again."""
    return re.sub(r"(?<!-)\n", " ", text).replace("\n", "").strip()
