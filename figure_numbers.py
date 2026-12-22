"""The words and the numbers inside a figure, as a report writes them.

Every figure of the program is saved through :func:`savefig`. That is
matplotlib's own ``savefig``, and the picture is the one it always was,
unless the figure is drawn inside :func:`written`: then its texts and tick
labels are first put into the language and the notation of the report
(``result_language``, ``number_style``). Points, lines, axes and limits are
never touched, so the figure shows the same thing with ``0,5`` where it had
``0.5`` and *Biežums* where it had *Frequency*. A report in black and white
has its figures drawn inside ``figure_grey.black_and_white`` as well, and every
figure of a file inside ``figure_page.for_page``.
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps
from io import BytesIO
import re
import textwrap
import threading
from typing import TYPE_CHECKING

import figure_grey
import figure_page
from number_style import PROGRAM, NumberStyle

if TYPE_CHECKING:
    from result_language import Wording

_STYLE: ContextVar["NumberStyle | Wording"] = ContextVar("figure_numbers", default=PROGRAM)


_DRAWING = threading.RLock()


def alone(draw):
    """For a function that makes a figure: one at a time. The settings of
    matplotlib and its list of open figures belong to the whole program, so a
    figure drawn in one thread got the font or the canvas of another drawn at
    the same moment (docs D36)."""

    @wraps(draw)
    def wait_and_draw(*args, **options):
        with _DRAWING:
            return draw(*args, **options)

    return wait_and_draw


@contextmanager
def written(style: "NumberStyle | Wording"):
    """Figures saved in this block have their texts and numbers in ``style``."""
    token = _STYLE.set(style)
    try:
        yield
    finally:
        _STYLE.reset(token)


def savefig(figure, target, **options) -> None:
    style, picture = _STYLE.get(), options.get("format") == "png"
    page, grey = figure_page.wanted() if picture else None, picture and figure_grey.wanted()
    sheet = figure_page.Sheet(figure, page) if page is not None else None
    if style.changes:
        rewrite(figure, style)
    if grey:
        figure_grey.tell_apart(figure)
    if sheet is not None:
        drawn, about = sheet.finish(style), options.get("metadata") or {}
        options |= {**drawn, "metadata": {**about, **drawn["metadata"]}}
    if not grey:
        figure.savefig(target, **options)
        return
    drawn = BytesIO()
    figure.savefig(drawn, **options)
    target.write(figure_grey.grey_png(drawn.getvalue()))


def rewrite(figure, style: "NumberStyle | Wording") -> None:
    """Every text of ``figure`` in ``style``, the tick labels included."""
    from matplotlib.text import Text

    for axes in figure.axes:
        for axis in (axes.xaxis, axes.yaxis):
            for get, put in ((axis.get_major_formatter, axis.set_major_formatter),
                             (axis.get_minor_formatter, axis.set_minor_formatter)):
                formatter = get()
                # Axes that share a scale share its formatter: once is enough.
                if not getattr(formatter, "written_in", None):
                    put(_formatter(formatter, style))
    for text in figure.findobj(Text):
        text.set_text(_text(text.get_text(), style))
    for note in figure.texts:
        _keep_inside(figure, note)


def ink_on(colour) -> str:
    """Black or white, whichever is read on a cell of this colour."""
    red, green, blue = colour[:3]
    return "white" if 0.2126 * red + 0.7152 * green + 0.0722 * blue < 0.45 else "black"


def _text(text: str, style: "NumberStyle | Wording") -> str:
    """One text of a chart. Lines of their own (``on site`` over ``(n = 80)``)
    stay lines; what the chart has wrapped over several lines is put together
    again before it is translated."""
    if "\n" in text and getattr(style, "language", "en") != "en":
        lines = text.split("\n")
        if any(style.sentence(line) is None for line in lines):
            whole = style.sentence(re.sub(r"(?<!-)\n", " ", text).replace("\n", ""))
            if whole is not None:
                return textwrap.fill(whole, max(map(len, lines)))
    return style(text)


def _keep_inside(figure, note) -> None:
    """A line under the plot that has become longer than the picture is wide
    goes on a second line."""
    box, width = note.get_window_extent(), figure.bbox.width
    if box.x0 >= 0 and box.x1 > width:
        text = note.get_text().replace("\n", " ")
        longest = max(map(len, note.get_text().split("\n")))
        room = (width - 2 * box.x0) / box.width         # the same margin on both sides
        note.set_text(textwrap.fill(text, max(20, int(longest * room))))


def _formatter(inner, style: "NumberStyle | Wording"):
    """``inner`` with its labels in ``style``. Tick labels are made anew at
    each drawing, so they are rewritten where they are made."""
    from matplotlib.ticker import Formatter

    class Written(Formatter):
        written_in = style.key

        def set_axis(self, axis):
            super().set_axis(axis)
            inner.set_axis(axis)

        def set_locs(self, locs):
            inner.set_locs(locs)

        def __call__(self, x, pos=None):
            return _text(inner(x, pos), style)

        def format_ticks(self, values):
            return [_text(label, style) for label in inner.format_ticks(values)]

        def get_offset(self):
            return style(inner.get_offset())

    return Written()
