"""APA 7-style export wrapper for locally generated statistical figures.

The original plot pixels remain unchanged and are not re-analysed. APA 7
requires figure number, italic title, legible axes and figure notes; users
must still check journal-specific image resolution, captions and ordering.
"""

from functools import lru_cache
from io import BytesIO
import textwrap
from typing import TYPE_CHECKING

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from PIL.PngImagePlugin import PngInfo

import app_identity
from figure_numbers import alone
from figure_page import size_of
from output_workspace import PNG_SIGNATURE

if TYPE_CHECKING:
    from result_language import Wording


DEFAULT_NOTE = (
    "Note. Generated from the current analysis. Interpret plotted estimates "
    "with their numerical report, sample size and assumptions. "
    "Renumber the figure to match its order in the manuscript."
)


# Current plotting functions usually include fixed legacy figure numbers (1–14).
# Descriptive graphs are the only exception; they have no embedded Figure header.
EMBEDDED_CAPTION_SECTIONS = frozenset({
    "reliability", "omega", "factor", "correlation", "matrix",
    "groups", "paired", "chi", "omnibus", "regression", "logistic",
    "ancova", "repeated",
    # The research report asks by the key of the method: the same charts.
    "alpha", "posthoc", "explore",
})
# Charts with a title but no number of their own above the plot, and where to
# look for its end (fractions of the height). Their note at the bottom stays.
TITLE_BANDS = {"batch_correlation": (0.08, 0.17), "batch_groups": (0.06, 0.14),
               # Its title begins at 2 % of any height, and the legend after a wide gap.
               "item_diagnostics": (0.022, 0.2)}

SECTION_NOTES = {
    "descriptive": "Note. Frequencies and distributions are descriptive; "
                   "confirm the measurement scale and treatment of missing values.",
    "multiple_response": "Note. Bars are percentages of the respondents in the base; lines are "
                         "individual 95% intervals (Wilson). One person can select several "
                         "answers, so the bars can add up to more than 100%.",
    "one_sample": "Note. Bars show how many people have each value. The dashed line is the "
                  "reference value; the point is the estimate with its 95% interval.",
    "one_proportion": "Note. Bars are percentages; lines are individual 95% intervals (Wilson).",
    "two_proportions": "Note. Bars are percentages; lines are individual 95% intervals (Wilson).",
    "mcnemar": "Note. Bars are percentages; lines are individual 95% intervals (Wilson).",
    "goodness_of_fit": "Note. Bars are observed percentages with individual 95% intervals (Wilson); "
                       "diamonds are the expected percentages.",
    "partial_correlation": "Note. Correlations with control variables held constant. A partial "
                           "correlation does not show a cause.",
    "logistic_model": "Note. Points are odds ratios with 95% intervals (Wald) on a logarithmic axis. "
                      "The dashed line at 1 marks no association.",
    "factorial": "Note. Points are the means of the combinations with individual 95% intervals, from "
                 "the spread within all combinations together.",
    "reliability": "Note. Error bars apply only to the full-scale Cronbach alpha. "
                   "Item-deletion estimates have no displayed confidence intervals. "
                   "Reliability does not establish construct validity.",
    "omega": "Note. One-factor omega uses a Pearson-based factor model; "
             "loadings and correlations depend on assumptions and complete cases.",
    "factor": "Note. EFA estimates common-factor structure, while PCA reduces "
              "total variance. Retention and rotation decisions remain exploratory.",
    "correlation": "Note. The plotted relationship is not evidence of causality. "
                   "Tied Spearman scores may be jittered for display only; "
                   "estimates use the original observations.",
    "matrix": "Note. Correlations are exploratory associations, not causation. "
              "Different pairs may have different effective sample sizes.",
    "groups": "Note. Compare distributions and assumptions before interpreting "
              "between-group differences as effects.",
    "paired": "Note. Connected observations belong to the same participants. "
              "Within-person changes alone do not establish causation.",
    "chi": "Note. Sparse expected counts can invalidate asymptotic chi-square "
           "approximations; check the numerical report.",
    "omnibus": "Note. Group comparisons depend on design, distributional "
               "assumptions and multiple-test correction; no causation implied.",
    "regression": "Note. Fitted associations and residual diagnostics are "
                  "in-sample; they do not establish causality or external accuracy.",
    "logistic": "Note. ROC and calibration are in-sample diagnostics, not "
                "external validation or a causal claim.",
    "ancova": "Note. Adjusted means depend on covariate reference values "
              "and the common-slope or interaction model.",
    "repeated": "Note. Trajectories describe repeated measurements within "
                "participants; check sphericity, missingness and design.",
}


# The key of a method whose chart is another section's (docs D36).
_NOTE_OF = {"alpha": "reliability", "posthoc": "omnibus", "explore": "descriptive"}


def default_section_figure_note(section: str) -> str:
    return SECTION_NOTES.get(_NOTE_OF.get(section, section), DEFAULT_NOTE)


def section_embeds_figure_header(section: str) -> bool:
    return section in EMBEDDED_CAPTION_SECTIONS


# The band at the top of an embedded-caption chart that holds its fixed
# "Figure N" and italic title: about the top 10 % of the image.
HEADER_FRACTION = 0.10


def embedded_header_rows(image: Image.Image) -> int:
    """How many rows at the top hold the chart's own "Figure N" header.

    The fixed 10 % band can end on the title's last line (its underscores
    and descenders), so the cut moves down to the first blank row between
    8.5 % and 14 % of the height; a chart with no blank row there (its plot
    reaches into the band) is cut at the fixed 10 %. Plot pixels below the
    header are never removed (SAI Phase 1, audit N9)."""
    return _blank_row(image, 0.085, 0.14) or int(image.height * HEADER_FRACTION)


def _blank_row(image: Image.Image, start: float, stop: float) -> int:
    """The first row without ink between two fractions of the height, or 0:
    where a wide gap begins, because the underscore of a name such as
    ``exam_2`` stands a few rows below its letters (docs D36), else any."""
    blank, wide = _blank(image), _wide(image)
    rows = [row for row in range(int(image.height * start), int(image.height * stop))
            if blank[row]]
    return max(next((row for row in rows if all(blank[row:row + wide])),
                    next(iter(rows), 0)), 1 if rows else 0)


def _blank(image: Image.Image) -> list[bool]:
    """Which rows hold no ink."""
    return (np.asarray(image.convert("L")).min(axis=1) >= 245).tolist()


def _wide(image: Image.Image) -> int:
    """More rows than stand between the lines of a caption: a gap around it."""
    return max(9, round(image.height * .012))


# The bottom band of an embedded-caption chart, when its note is not found.
NOTE_FRACTION = 0.89


def embedded_note_row(image: Image.Image) -> int:
    """The row above the chart's own "Note.", where a caption is cut off.

    The lines of the note stand 2 to 6 rows apart, and the labels of the plot
    at least 13 rows above it: the cut is in the middle of the first wide gap
    above the last line. A note has more lines in another language or for a
    longer name, and a cut at a fixed height went through one of them (docs
    D36)."""
    blank, height = _blank(image), image.height
    wide, row, note = _wide(image), height - 1, False
    while row > height * .7:
        start = row
        while row >= 0 and blank[row] == blank[start]:
            row -= 1
        if not blank[start]:
            note = True
        elif note and start - row >= wide:
            return (start + row) // 2 + 1
    return int(height * NOTE_FRACTION)


def without_caption(image: Image.Image, section: str) -> Image.Image:
    """The plot without the number, title and note the chart prints itself, for
    a document or a file that gives it its own. ``section`` is the method's
    key (a section says too little: an item analysis is "reliability" too)."""
    if section_embeds_figure_header(section):
        top, bottom = embedded_header_rows(image), embedded_note_row(image)
        if bottom - top < 50:
            raise ValueError("Chart is too short to remove embedded captions.")
        return image.crop((0, top, image.width, bottom))
    top = title_rows(image, section)
    return image.crop((0, top, image.width, image.height)) if top else image


def plot_only(png: bytes, section: str) -> bytes:
    """:func:`without_caption` for the bytes of a chart. One that was drawn
    for a page has no caption of its own."""
    if size_of(png):
        return png
    with Image.open(BytesIO(png)) as opened:
        image = opened.convert("RGB")
    plot = without_caption(image, section)
    if plot is image:
        return png
    output = BytesIO()
    plot.save(output, format="PNG")
    return output.getvalue()


def title_rows(image: Image.Image, section: str) -> int:
    """How many rows at the top hold the chart's own title without a number
    (``TITLE_BANDS``); 0 when there is none, or no clean place to cut."""
    band = TITLE_BANDS.get(section)
    return _blank_row(image, *band) if band else 0


@lru_cache(maxsize=8)
def screen_figure_png(png: bytes, section: str) -> bytes:
    """The figure as the Results page shows it (SAI Phase 1, audit N9).

    A chart that prints a fixed legacy "Figure N" header (see
    ``EMBEDDED_CAPTION_SECTIONS``) is shown without that header, the band the
    PNG export removes too, so that the only figure number on screen is the
    one the researcher sets and exports. Its note band stays. Every other
    chart is returned unchanged, as is anything that is not a readable PNG.
    """
    if not section_embeds_figure_header(section) or not png.startswith(PNG_SIGNATURE):
        return png
    try:
        with Image.open(BytesIO(png)) as opened:
            image = opened.convert("RGB")
        top = embedded_header_rows(image)
        output = BytesIO()
        image.crop((0, top, image.width, image.height)).save(output, format="PNG")
        return output.getvalue()
    except Exception:  # noqa: BLE001 - a figure that cannot be cropped is shown whole
        return png


PAGE_WIDTH = 8.5                       # inches
_LINE_ROOM = PAGE_WIDTH * .88 * 72     # points from the left margin (7 %) to 5 % of the right edge


def _lines(text: str, longest: int, size: float, room: float = _LINE_ROOM, **font) -> list[str]:
    """``text`` in lines of at most ``longest`` letters that fit the page.
    Russian letters are wider than Latin ones: a note of 105 letters in a
    line ran out of the saved figure (docs D36)."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath

    letters = FontProperties(family="DejaVu Sans", **font)
    while True:
        lines = textwrap.wrap(text, width=longest)
        width = max(TextPath((0, 0), line, size=size, prop=letters).get_extents().x1
                    for line in lines)
        if width <= room or longest <= 30:
            return lines
        longest = min(longest - 1, int(longest * room / width))


MARGIN = 0.1                           # inches around a figure that was drawn for a page


def _captioned(png: bytes, size: tuple[float, float], label: str, title: str, note: str,
               dpi: int) -> bytes:
    """A figure drawn for a page with its number, title and note, in its own
    size: put into a document as it is, it has the letters it was drawn with
    (docs D39). The caption is 12 points high and the note 10."""
    width, tall = size
    titles = _lines(title, 90, 12, width * 72, style="italic")
    notes = _lines(note, 110, 10, width * 72)
    top = MARGIN + .24 + .22 * len(titles) + .1
    bottom = .12 + .17 * len(notes) + MARGIN
    height = top + tall + bottom
    fig = plt.figure(figsize=(width + 2 * MARGIN, height), facecolor="white")
    try:
        left = MARGIN / (width + 2 * MARGIN)
        common = {"ha": "left", "va": "top", "fontfamily": "DejaVu Sans", "color": "black",
                  "linespacing": 1.15}
        fig.text(left, 1 - MARGIN / height, label, fontsize=12, weight="bold", **common)
        fig.text(left, 1 - (MARGIN + .24) / height, "\n".join(titles), fontsize=12,
                 style="italic", **common)
        fig.text(left, (bottom - .12) / height, "\n".join(notes), fontsize=10, **common)
        words, output, about = BytesIO(), BytesIO(), PngInfo()
        fig.savefig(words, format="png", dpi=dpi, facecolor="white", metadata={
            "Title": f"{label}: {title}", "Description": note,
            "Software": f"{app_identity.DISPLAY_NAME} (APA 7-style export)"})
    finally:
        plt.close(fig)
    with Image.open(words) as sheet, Image.open(BytesIO(png)) as photo:
        for key, text in sheet.text.items():
            about.add_text(key, text)
        sheet, plot = sheet.convert("RGB"), photo.convert("RGB")
        across = (round(width * dpi), round(tall * dpi))
        sheet.paste(plot if plot.size == across else plot.resize(across, Image.LANCZOS),
                    (round(MARGIN * dpi), round(top * dpi)))
        sheet.save(output, format="PNG", dpi=(dpi, dpi), pnginfo=about)
    return output.getvalue()


@alone
def make_apa7_export_png(
    original_png: bytes, title: str, *,
    figure_number: int = 1, note: str = DEFAULT_NOTE,
    dpi: int = 300, strip_embedded_caption: bool = False, words: "Wording | None" = None,
) -> bytes:
    """Add manuscript-style number, italic title and explanatory note.

    ``title`` and ``note`` come in the language they are printed in; ``words``
    gives the number the same one ("1. attēls", docs D36).

    This is an export layout, not a guarantee that the source chart's pixel
    density or every research-specific caption meets a publisher requirement.
    """
    if not isinstance(original_png, bytes) or not original_png.startswith(PNG_SIGNATURE):
        raise ValueError("A valid PNG chart is required.")
    if len(original_png) > 25_000_000:
        raise ValueError("PNG chart is too large for safe figure export.")
    if isinstance(figure_number, bool) or not isinstance(figure_number, int):
        raise ValueError("Figure number must be a positive whole number.")
    if not 1 <= figure_number <= 999:
        raise ValueError("Figure number must be between 1 and 999.")
    if dpi < 150 or dpi > 600:
        raise ValueError("Figure resolution must be between 150 and 600 dpi.")
    if not isinstance(title, str) or not title.strip() or len(title) > 220:
        raise ValueError("Figure title must be 1–220 characters.")
    size = size_of(original_png)            # of a figure that was drawn for a page
    if not isinstance(note, str) or len(note) > (1500 if size else 500):
        raise ValueError("Figure note must be no more than 500 characters.")
    with Image.open(BytesIO(original_png)) as photo:
        if photo.width * photo.height > 24_000_000:
            raise ValueError("PNG chart has too many pixels.")
        source_image = photo.convert("RGBA").copy()
    if strip_embedded_caption:
        # Older plots in this project embed hard-coded Figure numbers in the
        # top margin and their Note in the bottom margin. Their matplotlib
        # layouts reserve roughly 10–15% top and 8–12% bottom for captions.
        # Crop *only* those reserved margins; the axes retain the whole
        # statistical image. User-specified title/note replace them below.
        top = embedded_header_rows(source_image)
        bottom = embedded_note_row(source_image)
        if bottom - top < 50:
            raise ValueError("Original PNG too short to replace its caption.")
        source_image = source_image.crop(
            (0, top, source_image.width, bottom)
        )
    say = words or str
    effective_note = note.strip() or say(DEFAULT_NOTE)
    label = say(f"Figure {figure_number}")
    if size:
        return _captioned(original_png, size, label, " ".join(title.split()), effective_note, dpi)
    note_lines = _lines(effective_note, 105, 9)
    note_margin = max(0.85, 0.20 + 0.16 * len(note_lines))
    plot_height = min(
        8.5, max(3.0, source_image.height / source_image.width * 7.25)
    )
    height = plot_height + 1.30 + note_margin
    fig = plt.figure(figsize=(PAGE_WIDTH, height), facecolor="white")
    try:
        y_top = 1.0 - 1.16 / height
        y_bottom = note_margin / height
        ax = fig.add_axes([0.07, y_bottom, 0.86, y_top - y_bottom])
        ax.imshow(source_image)
        ax.set_axis_off()
        fig.text(
            0.07, 1.0 - 0.25 / height, label,
            ha="left", va="top", fontsize=12, weight="bold",
            fontfamily="DejaVu Sans", color="black",
        )
        short_title = "\n".join(_lines(" ".join(title.split()), 78, 11, style="italic"))
        fig.text(
            0.07, 1.0 - 0.62 / height, short_title,
            ha="left", va="top", fontsize=11, style="italic",
            fontfamily="DejaVu Sans", color="black",
        )
        fig.text(
            0.07, (note_margin - 0.18) / height,
            "\n".join(note_lines),
            ha="left", va="top", fontsize=9, fontfamily="DejaVu Sans",
            color="black",
        )
        output = BytesIO()
        fig.savefig(
            output, format="png", dpi=dpi, facecolor="white",
            metadata={
                "Title": f"{label}: {' '.join(title.split())}",
                "Description": effective_note,
                "Software": f"{app_identity.DISPLAY_NAME} (APA 7-style export)",
            },
        )
        return output.getvalue()
    finally:
        plt.close(fig)
