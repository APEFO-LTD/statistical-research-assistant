"""The figure of the research planner (docs D55B): power by the number of
people, for the assumed effect and for two smaller ones.

One question, three sizes of the same effect: one colour, from dark to light,
with a line pattern and a name at the end of each line, so that nothing is told
by colour alone. The goal is a dashed line; the plan is the marked point.
"""

from __future__ import annotations

from io import BytesIO

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from figure_numbers import alone, savefig  # noqa: E402
from number_style import NumberStyle, usual  # noqa: E402
import planning_text as pt  # noqa: E402
import sample_planning as sp  # noqa: E402

LINES = (("#12376B", "-", 2.4), ("#2F6DB5", (0, (6, 2)), 2.0), ("#6E9BCB", (0, (2, 1.6)), 2.0))
GREYS = ("#111111", "#4D4D4D", "#7F7F7F")
INK, QUIET = "#222222", "#555555"


@alone
def power_chart(planning: sp.Planning, language: str = "en", numbers: NumberStyle | None = None,
                *, grey: bool = False) -> bytes | None:
    """The figure as PNG, or None for an answer without a power."""
    lines = sp.curves(planning)
    if not lines:
        return None
    a, write = planning.assumptions, numbers or NumberStyle(usual(language))
    total = lambda n: sum(sp._sizes(a, n))  # noqa: E731
    fig, ax = plt.subplots(figsize=(8.0, 4.3), layout="constrained")
    try:
        looks = [(tone, *look[1:]) for tone, look in zip(GREYS, LINES)] if grey else LINES
        for (effect, points), (color, dash, width) in zip(lines, looks):
            x, y = [total(n) for n, _ in points], [100 * p for _, p in points]
            ax.plot(x, y, color=color, linestyle=dash, linewidth=width, solid_capstyle="round")
            ax.annotate(write(pt.short_effect(a, effect)), (x[-1], y[-1]), xytext=(6, 0),
                        textcoords="offset points", va="center", fontsize=9, color=INK)
        ax.axhline(100 * a.power, color=QUIET, linewidth=1, linestyle="--")
        ax.annotate(f"{pt.say(language, 'planner.chart.goal')}: {pt.plain(100 * a.power)}%",
                    (0.01, 100 * a.power), xycoords=("axes fraction", "data"), xytext=(0, 4),
                    textcoords="offset points", fontsize=9, color=QUIET)
        ax.plot([planning.total], [100 * planning.power], marker="o", markersize=9, color=looks[0][0],
                markeredgecolor="white", markeredgewidth=1.5, zorder=5)
        ax.annotate(f"{pt.say(language, 'planner.chart.here')}: {planning.total}",
                    (planning.total, 100 * planning.power), xytext=(8, -17),
                    textcoords="offset points", fontsize=9, color=INK, zorder=6,
                    bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 1.2})
        ax.set_ylim(0, 103)
        ax.set_xlim(left=0)
        ax.set_xlabel(pt.say(language, "planner.chart.x"))
        ax.set_ylabel(pt.say(language, "planner.chart.y"))
        ax.grid(color="#E6E6E6", linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        buffer = BytesIO()
        savefig(fig, buffer, format="png", dpi=130, metadata={"Software": None})
        return buffer.getvalue()
    finally:
        plt.close(fig)


def described(planning: sp.Planning, language: str = "en", numbers: NumberStyle | None = None) -> str:
    """The figure in words, for a reader who does not see it."""
    write = numbers or NumberStyle(usual(language))
    return write(pt.say(language, "planner.chart.alt", count=3,
                        effect=pt.effect_text(language, planning.assumptions, planning.effect),
                        total=planning.total, power=pt.percent(planning.power)))
