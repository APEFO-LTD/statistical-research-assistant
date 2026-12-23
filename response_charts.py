"""The figure of a question with several answers (docs D42): a bar for each
answer, as long as its percentage of respondents, with its interval.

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


@alone
def make_response_chart(result) -> bytes:
    """``result``: the structured result of ``response_sets.analyze``."""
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
