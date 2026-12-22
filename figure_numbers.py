"""The notation of the numbers inside a figure.

Every figure of the program is saved through :func:`savefig`. That is
matplotlib's own ``savefig``, and the picture is the one it always was,
unless the figure is drawn inside :func:`written`: then its texts and tick
labels are first put into the notation of the report (``number_style``).
Points, lines, axes and limits are never touched, so the figure shows the
same thing with ``0,5`` where it had ``0.5``.
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar

from number_style import PROGRAM, NumberStyle

_STYLE: ContextVar[NumberStyle] = ContextVar("figure_numbers", default=PROGRAM)


@contextmanager
def written(style: NumberStyle):
    """Figures saved in this block have their numbers in ``style``."""
    token = _STYLE.set(style)
    try:
        yield
    finally:
        _STYLE.reset(token)


def savefig(figure, target, **options) -> None:
    style = _STYLE.get()
    if style.changes:
        rewrite(figure, style)
    figure.savefig(target, **options)


def rewrite(figure, style: NumberStyle) -> None:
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
        text.set_text(style(text.get_text()))


def _formatter(inner, style: NumberStyle):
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
            return style(inner(x, pos))

        def format_ticks(self, values):
            return [style(label) for label in inner.format_ticks(values)]

        def get_offset(self):
            return style(inner.get_offset())

    return Written()
