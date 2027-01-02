"""The pages of a Word report: margins, line spacing and the place of a
figure's title (docs D37), its type, alignment, first line and page number
(docs D54).

APA 7 is the default, as it always was: 25.4 mm on every side, double spacing,
a figure's number and title above it. The guides of Latvian universities ask
for other values, and not all for the same ones: of the documents read
(``docs/ACADEMIC_REQUIREMENTS.md``), six want a figure's title below it and one
above, and the left margin is 20, 30 or 31.8 mm. So the researcher chooses, and
nothing is guessed from a language or a country.

Only the look of the pages changes. No number, word, table or saved result
does, and the choice never reaches the analysis.
"""

from __future__ import annotations

from dataclasses import dataclass
import re

SIDES = ("left", "right", "top", "bottom")
SPACINGS = (1.0, 1.15, 1.5, 2.0)
ABOVE, BELOW = "above", "below"
PLACES = (ABOVE, BELOW)
MARGIN_MM = (10.0, 50.0)            # what a margin may be; 110 mm are left for the text
OWN = "own"
# Types that every Word has, and how much wider their letters are than those of
# Times New Roman, which ``table_layout`` measures (their metrics, rounded up).
FONTS = {"Times New Roman": 1.0, "Arial": 1.12, "Calibri": 1.03, "Cambria": 1.1}
SIZES = (10, 11, 12, 13, 14)
LEFT, JUSTIFY = "left", "justify"
ALIGNMENTS = (LEFT, JUSTIFY)
INDENT_MM = (0.0, 20.0)             # the first line of a paragraph
PAGE_NUMBERS = tuple(f"{edge}_{side}" for edge in ("bottom", "top")
                     for side in ("center", "right", "left"))


@dataclass(frozen=True)
class ReportLayout:
    """Margins in millimetres, the spacing of the text in lines, and where the
    title of a figure stands. A table has its title above it everywhere.
    ``align`` and ``indent`` are for running text: heads, captions, notes and
    tables have their own."""

    left: float = 25.4
    right: float = 25.4
    top: float = 25.4
    bottom: float = 25.4
    spacing: float = 2.0
    figure_title: str = ABOVE
    font: str = "Times New Roman"
    size: int = 12
    align: str = LEFT
    indent: float = 0.0
    page_number: str = "bottom_center"

    @property
    def wider(self) -> float:
        """How much wider its letters are than those of Times New Roman."""
        return FONTS[self.font]

    @property
    def text_width(self) -> float:
        """The width of the text on a page of A4, in inches."""
        return (210 - self.left - self.right) / 25.4

    @property
    def name(self) -> str:
        """The name of a ready layout, or "own"."""
        return next((name for name, layout in PRESETS.items() if layout == self), OWN)

    def to_dict(self) -> dict:
        more = {name: getattr(self, name) for name in MORE
                if getattr(self, name) != getattr(APA7, name)}
        return {**{side: getattr(self, side) for side in SIDES},
                "spacing": self.spacing, "figure_title": self.figure_title, **more}

    @classmethod
    def from_dict(cls, data) -> "ReportLayout":
        """What a project saved. A value this version does not know is APA's."""
        data = data if isinstance(data, dict) else {}
        kept = {side: float(data[side]) for side in SIDES if _is_margin(data.get(side))}
        if data.get("spacing") in SPACINGS:
            kept["spacing"] = float(data["spacing"])
        if data.get("figure_title") in PLACES:
            kept["figure_title"] = data["figure_title"]
        for name, known in (("font", FONTS), ("size", SIZES), ("align", ALIGNMENTS),
                            ("page_number", PAGE_NUMBERS)):
            if isinstance(data.get(name), (str, int)) and data[name] in known:
                kept[name] = data[name]
        if _between(data.get("indent"), INDENT_MM):
            kept["indent"] = float(data["indent"])
        return cls(**kept)


MORE = ("font", "size", "align", "indent", "page_number")       # new in D54
APA7 = ReportLayout()
# The values named most often in the guides read; none has them for everybody.
THESIS = ReportLayout(left=30.0, right=20.0, top=20.0, bottom=20.0, spacing=1.5,
                      figure_title=BELOW)
PRESETS = {"apa7": APA7, "thesis": THESIS}


def _between(value, ends: tuple[float, float]) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and \
        ends[0] <= value <= ends[1]


def _is_margin(value) -> bool:
    return _between(value, MARGIN_MM)


def margin(text: str) -> float | None:
    """A margin as typed, ``30``, ``25,4`` or ``25.4 mm``; None when it is not
    a number of millimetres a margin can have."""
    value = _millimetres(text)
    return value if _is_margin(value) else None


def indent(text: str) -> float | None:
    """The first line's indent as typed; None when it cannot be one."""
    value = _millimetres(text)
    return value if _between(value, INDENT_MM) else None


def _millimetres(text: str) -> float | None:
    typed = re.fullmatch(r"\s*(\d{1,3}(?:[.,]\d{1,2})?)\s*(?:mm|мм)?\s*", text or "")
    return float(typed[1].replace(",", ".")) if typed else None


def written(value: float, language: str) -> str:
    """25.4 as a person writes it: ``25,4`` in Latvian and Russian."""
    text = f"{value:g}"
    return text if language == "en" else text.replace(".", ",")
