"""The figures of the essential methods (docs D55), drawn from finished results.

* shares: a bar for each share with its interval; the reference as a line;
* goodness of fit: the observed shares as bars, the expected ones as marks;
* one sample: the distribution, the reference value and the estimate with
  its interval, on one scale;
* partial correlation: with several variables every coefficient with its
  interval, beside the one without control variables; with one, what the
  control variables leave of the two variables, as points.

They have no title of their own: the page and the report write it. Each says
in its note what its marks are. Marks differ in shape too, not by colour alone.
"""

from __future__ import annotations

from io import BytesIO
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from figure_numbers import alone, savefig  # noqa: E402

ACCENT, OTHER, INK = "#1F5FAD", "#B45309", "#222222"
BELOW = 0.62                    # inches for the note, three lines of it
SHARES_NOTE = "Note. Bars are percentages; lines are individual 95% intervals (Wilson)."
REFERENCE_NOTE = "The dashed line is the reference percentage."
PAIRS_NOTE = ("The same people stand in both bars, so the intervals do not show whether the change is "
              "significant: the test does.")
FIT_NOTE = ("Note. Bars are observed percentages with individual 95% intervals (Wilson); diamonds are "
            "the expected percentages.")
SAMPLE_NOTE = ("Note. Bars show how many people have each value. The dashed line is the reference "
               "value; the point is the estimate with its 95% interval.")
FOREST_NOTE = ("Note. Points are partial correlations with individual 95% intervals; squares are the "
               "correlations of the same people without control variables. The dashed line marks no "
               "association. A partial correlation does not show a cause.")
SCATTER_NOTE = ("Note. Each point is a person. Both axes show what is left of a variable after a linear "
                "regression on the control variables; the dashed line is the linear trend.")
RANKS_NOTE = ("Note. Each point is a person. Both axes show what is left of the ranks of a variable "
              "after a linear regression on the ranks of the control variables; the dashed line is the "
              "linear trend.")
ESTIMATES = {"t": ("mean", "difference", "Mean"), "wilcoxon": ("pseudomedian", "", "Pseudomedian"),
             "sign": ("median", "", "Median")}


def _saved(fig, note: str, height: float) -> bytes:
    fig.text(0.02, 0.08 / height, textwrap.fill(note, width=112), fontsize=8.5, va="bottom",
             color="#333333")
    buffer = BytesIO()
    savefig(fig, buffer, format="png", dpi=115, metadata={"Software": None})
    return buffer.getvalue()


def _figure(height: float):
    fig, ax = plt.subplots(figsize=(8.5, height))
    # Laid out when it is drawn, so that the words of another language have room.
    fig.set_layout_engine("tight", rect=(0, BELOW / height, 1, 1))
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_axisbelow(True)
    return fig, ax


def _lines(names) -> int:
    return sum(name.count("\n") for name in names)


@alone
def make_shares_chart(result) -> bytes:
    """One share, two shares, or one share at two times."""
    i, q = result.inputs, result.quantity
    if result.method_id == "one_proportion":
        bars, note = [(i["category_name"], q("share"))], SHARES_NOTE
    elif result.method_id == "mcnemar":
        bars = [(i["before"], q("before")), (i["after"], q("after"))]
        note = f"{SHARES_NOTE} {PAIRS_NOTE}"
    else:
        bars, note = [(name, q(f"share:{k}")) for k, name in enumerate(i["groups"])], SHARES_NOTE
    names = [textwrap.fill(str(name), 34) for name, _ in bars]
    height = 0.7 * len(bars) + 0.16 * _lines(names) + 1.35 + BELOW
    fig, ax = _figure(height)
    try:
        y = np.arange(len(bars))[::-1]
        ax.barh(y, [share.value for _, share in bars], height=0.5, color=ACCENT)
        for place, (_, share) in zip(y, bars):
            ax.plot([share.ci_low, share.ci_high], [place, place], color=INK, linewidth=1.6)
            ax.text(share.ci_high + 1.2, place, f"{share.value:.1f}%", va="center", fontsize=9)
        reference = i.get("reference")
        if result.method_id == "one_proportion" and reference is not None:
            ax.axvline(reference, color=OTHER, linewidth=1.6, linestyle="--",
                       label=f"Reference: {reference:.10g}%")
            ax.legend(loc="lower left", frameon=False, fontsize=9, bbox_to_anchor=(0, 1),
                      borderaxespad=0.2)
            note = f"{SHARES_NOTE} {REFERENCE_NOTE}"
        ax.set_yticks(y)
        ax.set_yticklabels(names)
        ax.set_ylim(-0.6, len(bars) - 0.4)
        ax.set_xlim(0, max(100.0, max(share.ci_high for _, share in bars) + 11))
        ax.set_xticks(range(0, 101, 20))
        ax.set_xlabel("%" if result.method_id == "one_proportion" else f"“{i['category_name']}”, %")
        ax.grid(axis="x", color="#DDDDDD", linewidth=0.6)
        return _saved(fig, note, height)
    finally:
        plt.close(fig)


@alone
def make_fit_chart(result) -> bytes:
    """The observed distribution and the expected one."""
    shares = [x for x in result.quantities if x.key.startswith("share:")]
    n, expected = result.quantity("n").value, result.inputs["expected_counts"]
    names = [textwrap.fill(str(name), 34) for name in result.inputs["categories"]]
    height = max(2.6, 0.5 * len(shares) + 0.16 * _lines(names) + 1.5) + BELOW
    fig, ax = _figure(height)
    try:
        y = np.arange(len(shares))[::-1]
        ax.barh(y, [share.value for share in shares], height=0.56, color=ACCENT, label="Observed, %")
        for place, share in zip(y, shares):
            ax.plot([share.ci_low, share.ci_high], [place, place], color=INK, linewidth=1.4)
        wanted = [100 * count / n for count in expected]
        ax.plot(wanted, y, linestyle="none", marker="D", markersize=8, color=OTHER,
                markeredgecolor="white", markeredgewidth=1.2, label="Expected, %")
        ax.set_yticks(y)
        ax.set_yticklabels(names)
        ax.set_ylim(-0.6, len(shares) - 0.4)
        ax.set_xlim(0, min(100.0, 1.08 * max(*wanted, *(share.ci_high for share in shares))))
        ax.set_xlabel("% of the values")
        ax.set_ylabel("Category")
        ax.grid(axis="x", color="#DDDDDD", linewidth=0.6)
        marks, words = ax.get_legend_handles_labels()
        ax.legend(marks[::-1], words[::-1], loc="lower left", ncols=2, frameon=False, fontsize=9,
                  bbox_to_anchor=(0, 1), borderaxespad=0.2)
        return _saved(fig, FIT_NOTE, height)
    finally:
        plt.close(fig)


@alone
def make_one_sample_chart(result, values) -> bytes:
    """The values, the reference value and the estimate of the chosen test."""
    i, q = result.inputs, result.quantity
    values = np.asarray(values, dtype=float)
    key, _, name = ESTIMATES[i["method"]]
    estimate, reference = q(key), i["reference"]
    limits = (estimate.ci_low, estimate.ci_high)
    if i["method"] == "t":                          # the interval of the mean itself
        limits = tuple(reference + x for x in (q("difference").ci_low, q("difference").ci_high))
    height = 3.9 + BELOW
    fig, ax = _figure(height)
    try:
        distinct = np.unique(values)
        if len(distinct) <= 12:
            counts = [int((values == value).sum()) for value in distinct]
            step = float(np.diff(distinct).min()) if len(distinct) > 1 else 1.0
            ax.bar(distinct, counts, width=0.8 * step, color="#A9C4E4")
        else:
            bins = min(30, max(6, len(np.histogram_bin_edges(values, "auto")) - 1))
            counts, *_ = ax.hist(values, bins=bins, color="#A9C4E4", edgecolor="white", linewidth=1.2)
        top = float(max(counts))
        ax.axvline(reference, color=OTHER, linewidth=1.8, linestyle="--",
                   label=f"Reference value: {reference:.10g}")
        if estimate.ok:
            if limits[0] is not None:
                ax.plot(limits, [1.1 * top] * 2, color=ACCENT, linewidth=2)
            ax.plot(estimate.value, 1.1 * top, "o", color=ACCENT, markersize=8,
                    markeredgecolor="white", markeredgewidth=1.2,
                    label=f"{name}: {estimate.value:.2f}")
        ax.set_ylim(0, 1.2 * top)
        ax.set_xlabel(i["variable"])
        ax.set_ylabel("Number of people")
        ax.grid(axis="y", color="#DDDDDD", linewidth=0.6)
        ax.legend(loc="lower left", ncols=2, frameon=False, fontsize=9, bbox_to_anchor=(0, 1),
                  borderaxespad=0.2)
        return _saved(fig, SAMPLE_NOTE, height)
    finally:
        plt.close(fig)


@alone
def make_partial_forest(result) -> bytes:
    """Every partial correlation beside the one without control variables."""
    x, symbol = result.inputs["x"], "r" if result.inputs["method"] == "pearson" else "ρ"
    rows = [(y, q) for y in result.inputs["others"]
            if (q := result.quantity(f"{x}~{y}")) is not None and q.ok]
    names = [textwrap.fill(str(name), 34) for name, _ in rows]
    height = max(2.6, 0.55 * len(rows) + 0.16 * _lines(names) + 1.5) + BELOW
    fig, ax = _figure(height)
    try:
        y = np.arange(len(rows))[::-1]
        for place, (name, q) in zip(y, rows):
            if q.has_ci:
                ax.plot([q.ci_low, q.ci_high], [place, place], color=ACCENT, linewidth=2)
        # A little under its line: the two are often nearly the same.
        ax.plot([result.quantity(f"zero:{x}~{name}").value for name, _ in rows], y - 0.24,
                linestyle="none", marker="s", markersize=7, markerfacecolor="white",
                markeredgecolor=OTHER, markeredgewidth=1.6, label="Without control variables")
        ax.plot([q.value for _, q in rows], y, linestyle="none", marker="o", markersize=8,
                color=ACCENT, markeredgecolor="white", markeredgewidth=1.2,
                label="Holding the control variables constant")
        ax.axvline(0, color="#555555", linewidth=1, linestyle="--")
        ax.set_yticks(y)
        ax.set_yticklabels(names)
        ax.set_ylim(-0.7, len(rows) - 0.4)
        ax.set_xlim(-1, 1)
        ax.set_xlabel(f"{symbol} with {x}")
        ax.set_ylabel("Variable")
        ax.grid(axis="x", color="#DDDDDD", linewidth=0.6)
        marks, words = ax.get_legend_handles_labels()
        ax.legend(marks[::-1], words[::-1], loc="lower left", ncols=2, frameon=False, fontsize=9,
                  bbox_to_anchor=(0, 1), borderaxespad=0.2)
        return _saved(fig, FOREST_NOTE, height)
    finally:
        plt.close(fig)


@alone
def make_partial_scatter(result, left) -> bytes:
    """``left``: what the control variables leave of x and of the other
    variable, for each person (``partial_correlation.left_over``)."""
    a, b = left
    ranks = result.inputs["method"] == "spearman"
    height = 4.6 + BELOW
    fig, ax = _figure(height)
    try:
        ax.scatter(a, b, alpha=0.65, s=38, color=ACCENT, edgecolors="white", linewidths=0.6)
        slope = float(a @ b / (a @ a))
        ends = np.array([a.min(), a.max()])
        ax.plot(ends, slope * ends, color=OTHER, linewidth=1.6, linestyle="--")
        kind = "ranks, residuals" if ranks else "residuals"
        ax.set_xlabel(f"{result.inputs['x']}, {kind}")
        ax.set_ylabel(f"{result.inputs['others'][0]}, {kind}")
        ax.grid(color="#E6E6E6", linewidth=0.6)
        return _saved(fig, RANKS_NOTE if ranks else SCATTER_NOTE, height)
    finally:
        plt.close(fig)
