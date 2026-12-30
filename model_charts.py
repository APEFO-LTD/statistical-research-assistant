"""The figures of the models with categories (docs D55C), drawn from finished
results.

* logistic regression: every odds ratio with its interval on a scale of ratios
  and, when they were asked for, the adjusted percentages below;
* two-way ANOVA: the mean of every combination with its interval, joined for
  each category of one variable, so that an interaction is seen as lines that
  are not parallel.

They have no title of their own: the page and the report write it. Categories
differ by their marks too, not by colour alone.
"""

from __future__ import annotations

import math
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter, NullFormatter  # noqa: E402

from essential_charts import ACCENT, BELOW, _figure, _lines, _saved  # noqa: E402
from figure_numbers import alone  # noqa: E402
from proportions import LEVEL  # noqa: E402
from response_charts import GROUPS  # noqa: E402

RATIOS_NOTE = ("Note. Points are odds ratios with 95% intervals (Wald) on a logarithmic axis. The dashed "
               "line at 1 marks no association.")
BEYOND_NOTE = "An arrowhead marks an odds ratio beyond the axis."
SHARES_NOTE = ("Below: adjusted percentages from the model with individual 95% intervals.")
MEANS_NOTE = ("Note. Points are the means of the combinations with individual 95% intervals, from the "
              "spread within all combinations together. Lines that are not parallel point to an "
              "interaction; its test is in the table.")


def _ticks(low: float, high: float) -> list[float]:
    """Round numbers on a scale of ratios between two limits, 1 among them."""
    for steps in ((1, 1.5, 2, 3, 5, 7), (1, 2, 5), (1, 3), (1,)):
        found = [m * 10.0 ** e for e in range(math.floor(math.log10(low)), math.ceil(math.log10(high)) + 1)
                 for m in steps if low <= m * 10.0 ** e <= high]
        if len(found) <= 8:
            break
    return sorted({*found, 1.0})


@alone
def make_logistic_model_chart(result) -> bytes:
    """Every odds ratio, and the adjusted percentages when there are any."""
    ratios = [q for q in result.quantities if q.key.startswith("or:")]
    names = [textwrap.fill(q.label.removeprefix("Odds ratio of "), 38) for q in ratios]
    places = sorted({int(q.key.split(":")[1]) for q in result.quantities if q.key.startswith("share:")})
    shown = places if len(places) <= len(GROUPS) else []         # more of them stand in the table only
    first = max(1.5, 0.42 * len(ratios) + 0.16 * _lines(names) + 0.75)
    shares = {place: [q for q in result.quantities if q.key.startswith(f"share:{place}:")]
              for place in shown}
    count = len(shares[shown[0]]) if shown else 0
    second = max(1.6, (0.3 + 0.17 * len(shown)) * count + 1.05) if shown else 0.0
    height = first + second + BELOW
    if shown:
        fig, (ax, lower) = plt.subplots(2, 1, figsize=(8.5, height), height_ratios=(first, second))
        fig.set_layout_engine("tight", rect=(0, BELOW / height, 1, 1), h_pad=1.6)
        for one in (ax, lower):
            one.set_axisbelow(True)
            for side in ("top", "right"):
                one.spines[side].set_visible(False)
    else:
        (fig, ax), lower = _figure(height), None
    try:
        y = np.arange(len(ratios))[::-1]
        # An odds ratio, or its upper limit, can be beyond every number: then it is None.
        drawn = [(place, q.value, q.ci_low, q.ci_high or math.inf) for place, q in zip(y, ratios) if q.ok]
        low = max(1e-4, min([1.0, *(one[2] for one in drawn)])) / 1.15
        high = min(1e4, max([1.0, *(one[3] for one in drawn)])) * 1.15
        for place, _, least, most in drawn:
            ax.plot([max(least, low), min(most, high)], [place, place], color=ACCENT, linewidth=2)
        beyond = False
        for place, value, *_ in drawn:
            mark = "<" if value < low else ">" if value > high else "o"
            beyond |= mark != "o"
            ax.plot([min(max(value, low), high)], [place], linestyle="none", marker=mark, markersize=8,
                    color=ACCENT, markeredgecolor="white", markeredgewidth=1.2, clip_on=mark == "o")
        ax.axvline(1, color="#555555", linewidth=1, linestyle="--")
        ax.set_xscale("log")
        ax.set_xlim(low, high)
        ax.set_xticks(_ticks(low, high))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.minorticks_off()
        ax.set_yticks(y)
        ax.set_yticklabels(names)
        ax.set_ylim(-0.6, len(ratios) - 0.4)
        ax.set_xlabel(f"Odds ratio of “{result.inputs['event_name']}”")
        ax.grid(axis="x", color="#DDDDDD", linewidth=0.6)
        note = RATIOS_NOTE + (f" {BEYOND_NOTE}" if beyond else "")
        if lower is not None:
            _percentages(lower, result, shares)
            note = f"{note} {SHARES_NOTE}"
        return _saved(fig, note, height)
    finally:
        plt.close(fig)


def _percentages(ax, result, shares: dict) -> None:
    """The adjusted percentages: one mark for each situation of a category."""
    wheres = list(dict.fromkeys(words for _, _, words in result.inputs["pairs"]))
    several = len(shares) > 1
    count = len(next(iter(shares.values())))
    names = [textwrap.fill(q.label.split("” in “", 1)[1].split("”, adjusted %")[0], 38)
             for q in next(iter(shares.values()))]
    y = np.arange(count)[::-1]
    for number, (words, found) in enumerate(zip(wheres, shares.values())):
        color, mark = GROUPS[number]
        shift = 0.17 * ((len(shares) - 1) / 2 - number) if several else 0
        for place, q in zip(y + shift, found):
            ax.plot([q.ci_low, q.ci_high], [place, place], color=color, linewidth=1.8)
        ax.plot([q.value for q in found], y + shift, linestyle="none", marker=mark, markersize=7.5,
                color=color, markeredgecolor="white", markeredgewidth=1.1, label=words or None)
    ax.set_yticks(y)
    ax.set_yticklabels(names)
    ax.set_ylim(-0.6, count - 0.4)
    ax.set_xlim(0, 100)
    ax.set_xlabel(f"“{result.inputs['event_name']}”, adjusted %")
    ax.set_ylabel(result.inputs["compare"])
    ax.grid(axis="x", color="#DDDDDD", linewidth=0.6)
    if several:
        ax.legend(loc="lower left", ncols=min(3, len(shares)), frameon=False, fontsize=9,
                  bbox_to_anchor=(0, 1), borderaxespad=0.2)


@alone
def make_factorial_chart(result) -> bytes:
    """The mean of every combination of the two variables."""
    from scipy import stats

    i = result.inputs
    x = i["focus"] or i["a"]
    other = i["b"] if x == i["a"] else i["a"]
    cells = {(row[0], row[1]) if x == i["a"] else (row[1], row[0]): row[2:4] for row in i["cells"]}
    across = list(dict.fromkeys(pair[0] for pair in cells))
    lines = list(dict.fromkeys(pair[1] for pair in cells))
    t = float(stats.t.ppf(0.5 + LEVEL / 2, i["df_error"]))
    names = [textwrap.fill(str(name), max(9, 66 // len(across))) for name in across]
    height = 4.4 + 0.16 * max(name.count("\n") for name in names) + BELOW
    fig, ax = _figure(height)
    try:
        at = np.arange(len(across), dtype=float)
        for number, line in enumerate(lines):
            color, mark = GROUPS[number]
            here = at + 0.09 * (number - (len(lines) - 1) / 2)
            means = np.array([cells[one, line][1] for one in across])
            half = np.array([t * math.sqrt(i["mean_square"] / cells[one, line][0]) for one in across])
            ax.plot(here, means, color=color, linewidth=1.4, alpha=0.55)
            ax.vlines(here, means - half, means + half, color=color, linewidth=2)
            ax.plot(here, means, linestyle="none", marker=mark, markersize=8, color=color,
                    markeredgecolor="white", markeredgewidth=1.2, label=str(line))
        ax.set_xticks(at)
        ax.set_xticklabels(names)
        ax.set_xlim(-0.5, len(across) - 0.5)
        ax.set_xlabel(x)
        ax.set_ylabel(f"Mean of {i['outcome']}")
        ax.grid(axis="y", color="#DDDDDD", linewidth=0.6)
        ax.legend(title=other, loc="lower left", ncols=min(3, len(lines)), frameon=False, fontsize=9,
                  title_fontsize=9, alignment="left", bbox_to_anchor=(0, 1), borderaxespad=0.2)
        return _saved(fig, MEANS_NOTE, height)
    finally:
        plt.close(fig)
