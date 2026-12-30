"""The figure of a question with several answers (docs D42): a bar for each
answer, as long as its percentage of respondents, with its interval; for
groups a point for each group beside the others, with a mark of its own.

Drawn from the finished result only. It has no title of its own: the page and
the report write it. Its note says what the bars and the lines are.
"""

from __future__ import annotations

from io import BytesIO
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from figure_numbers import alone, savefig  # noqa: E402

ACCENT = "#1F5FAD"
NOTHING = "#8C96A3"
NOTE = ("Note. Bars are percentages of the respondents in the base; lines are individual 95% "
        "intervals (Wilson). One person can select several answers, so the bars can add up to "
        "more than 100%.")
GROUPS_NOTE = ("Note. Points are percentages of the respondents of each group; lines are "
               "individual 95% intervals (Wilson). The groups are described side by side; "
               "differences between them were not tested.")
# When the groups were compared (docs D55).
TESTED_NOTE = ("Note. Points are percentages of the respondents of each group; lines are individual "
               "95% intervals (Wilson). The tests of the differences are in the tables.")
# Told apart by their marks too, not by colour alone.
GROUPS = (("#1F5FAD", "o"), ("#B45309", "s"), ("#2F7D4F", "^"), ("#7A3E9D", "D"),
          ("#A11B3A", "v"), ("#4B5563", "P"))


@alone
def make_response_chart(result) -> bytes:
    """``result``: the structured result of ``response_sets.analyze``."""
    groups = result.inputs.get("groups") or []
    if 0 < len(groups) <= len(GROUPS):
        return _groups_chart(result, groups)
    table = result.tables[0]
    shares = {q.label.removesuffix(", % of respondents"): q
              for q in (*result.quantities, *result.diagnostics)
              if q.key.startswith("respondents:") or q.key == "nothing"}
    bars = [(row[0], shares[row[0]]) for row in table.rows if row[0] in shares]
    people = result.quantity("respondents").value
    names = [textwrap.fill(name, 34) for name, _ in bars]
    lines = sum(name.count("\n") for name in names)
    below = 0.62                                # inches for the note, three lines of it
    height = max(2.8, 0.46 * len(bars) + 0.16 * lines + 1.3) + below
    fig, ax = plt.subplots(figsize=(8.5, height))
    # Laid out when it is drawn, so that the words of another language have room.
    fig.set_layout_engine("tight", rect=(0, below / height, 1, 1))
    try:
        y = np.arange(len(bars))[::-1]
        values = [q.value for _, q in bars]
        ax.barh(y, values, height=0.58,
                color=[NOTHING if q.key == "nothing" else ACCENT for _, q in bars])
        for place, (_, q) in zip(y, bars):
            ax.plot([q.ci_low, q.ci_high], [place, place], color="#222222", linewidth=1.4)
            ax.text(q.ci_high + 1.2, place, f"{q.value:.1f}%", va="center", fontsize=9)
        ax.set_yticks(y)
        ax.set_yticklabels(names)
        ax.set_xlim(0, max(100.0, max(q.ci_high for _, q in bars) + 11))
        ax.set_xticks(range(0, 101, 20))
        ax.set_xlabel(f"% of respondents (N = {people})")
        ax.set_ylabel("Answer")
        ax.grid(axis="x", color="#DDDDDD", linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        fig.text(0.02, 0.08 / height, textwrap.fill(NOTE, width=112), fontsize=8.5, va="bottom",
                 color="#333333")
        buffer = BytesIO()
        savefig(fig, buffer, format="png", dpi=115, metadata={"Software": None})
        return buffer.getvalue()
    finally:
        plt.close(fig)


def _groups_chart(result, groups: list[str]) -> bytes:
    """An answer on each line and the groups on it one below the other."""
    found = {q.key: q for q in result.diagnostics if q.key.startswith("by:")}
    codes = [key.split(":", 2)[2] for key in found
             if key.startswith("by:0:") and not key.endswith(":n")]
    own = {q.key.split(":", 1)[1]: q.label.removesuffix(", % of respondents")
           for q in result.quantities if q.key.startswith("respondents:")}
    names = [textwrap.fill(own.get(code, "Nothing selected"), 34) for code in codes]
    lines = sum(name.count("\n") for name in names)
    below = 0.62                                # inches for the note
    legend = 0.27 * -(-len(groups) // 3)        # and for the legend above the axes
    step = 0.17 * len(groups) + 0.2
    height = max(2.8, step * len(codes) + 0.08 * lines + 0.9) + below + legend
    fig, ax = plt.subplots(figsize=(8.5, height))
    fig.set_layout_engine("tight", rect=(0, below / height, 1, 1))
    try:
        y = np.arange(len(codes))[::-1].astype(float)
        apart = 0.17 / step
        highest = 0.0
        for number, name in enumerate(groups):
            colour, mark = GROUPS[number]
            shares = [found[f"by:{number}:{code}"] for code in codes]
            place = y + apart * ((len(groups) - 1) / 2 - number)
            for at, q in zip(place, shares):
                ax.plot([q.ci_low, q.ci_high], [at, at], color=colour, linewidth=1.3)
            ax.plot([q.value for q in shares], place, linestyle="none", marker=mark,
                    markersize=5.5, color=colour,
                    label=f"{name} (n = {found[f'by:{number}'].value})")
            highest = max(highest, *(q.ci_high for q in shares))
        ax.set_yticks(y)
        ax.set_yticklabels(names)
        ax.set_ylim(-0.6, len(codes) - 0.4)
        ax.marks_on_a_line = len(groups)            # room for them on a page (figure_page)
        ax.set_xlim(0, max(100.0, highest + 2))
        ax.set_xticks(range(0, 101, 20))
        ax.set_xlabel("% of respondents in the group")
        ax.set_ylabel("Answer")
        ax.grid(axis="x", color="#DDDDDD", linewidth=0.6)
        for line in y[:-1]:
            ax.axhline(line - 0.5, color="#EEEEEE", linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.legend(loc="lower left", ncols=min(3, len(groups)), frameon=False, fontsize=9,
                  bbox_to_anchor=(0, 1), borderaxespad=0.2)
        note = GROUPS_NOTE if result.inputs.get("compare", "none") == "none" else TESTED_NOTE
        fig.text(0.02, 0.08 / height, textwrap.fill(note, width=112), fontsize=8.5,
                 va="bottom", color="#333333")
        buffer = BytesIO()
        savefig(fig, buffer, format="png", dpi=115, metadata={"Software": None})
        return buffer.getvalue()
    finally:
        plt.close(fig)
