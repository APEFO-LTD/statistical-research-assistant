"""A figure in black and white, as guides for theses ask for it (docs D38).

RSU and Daugavpils University want the figures in the text of a psychology
thesis black and white, with lines and shades that are easy to tell apart.
Every figure of the program is saved through ``figure_numbers.savefig``; one
drawn inside :func:`black_and_white` leaves it without colour:

* each colour becomes the grey of its lightness;
* series that only their colour told apart in a legend (the outcomes of a
  logistic regression, the groups of an ANCOVA, the lines of a moderation)
  also get a marker, a dash or a hatching of their own, because two colours
  can have the same grey.

No point, line, bar, axis or number moves, and no other text is written.
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from io import BytesIO

_WANTED: ContextVar[bool] = ContextVar("figure_grey", default=False)

GREYS = ("#1A1A1A", "#8C8C8C", "#4D4D4D", "#A6A6A6")        # lines and points
FILLS = ("#6E6E6E", "#E0E0E0", "#A6A6A6", "#F5F5F5")         # bars and areas
DASHES = ("-", "--", ":", "-.")
MARKERS = ("o", "^", "s", "D", "v", "P", "X")
HATCHES = ("", "////", "....", "xxxx")


@contextmanager
def black_and_white(wanted: bool = True):
    """Figures saved in this block are black and white (if ``wanted``)."""
    token = _WANTED.set(wanted)
    try:
        yield
    finally:
        _WANTED.reset(token)


def wanted() -> bool:
    return _WANTED.get()


def grey_png(png: bytes) -> bytes:
    """The same picture without colour, pixel by pixel, with its size and what
    it says of itself. Also for a figure that cannot be drawn again."""
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo

    with Image.open(BytesIO(png)) as image:
        plain = Image.new("RGB", image.size, "white")
        picture = image.convert("RGBA")
        plain.paste(picture, mask=picture.getchannel("A"))
        target, about = BytesIO(), PngInfo()
        for key, words in getattr(image, "text", {}).items():
            about.add_text(key, words)
        size = {"dpi": image.info["dpi"]} if "dpi" in image.info else {}
        plain.convert("L").save(target, format="PNG", pnginfo=about, **size)
    return target.getvalue()


def tell_apart(figure) -> None:
    """Give every series that a legend tells apart by its colour alone a look
    of its own, in the plot and in the legend."""
    for axes in figure.axes:
        legend = axes.get_legend()
        if legend is None:
            continue
        handles = [handle for handle in legend.legend_handles if handle is not None]
        looks: dict[tuple, int] = {}
        for form in dict.fromkeys(map(_form, handles)):
            colours = list(dict.fromkeys(_colour(h) for h in handles if _form(h) == form))
            if len(colours) > 1:
                looks.update({colour: number for number, colour in enumerate(colours)})
        if not looks:
            continue
        series = [(artist, looks[colour]) for artist in
                  [*axes.lines, *axes.collections, *axes.patches, *handles]
                  if (colour := _colour(artist)) in looks]
        lines = {_colour(line): line for line in axes.lines}
        pairs = [(handle, lines.get(_colour(handle))) for handle in handles]
        for artist, number in series:
            _dress(artist, number)
        if all(_form(handle)[0] == "points" and line is not None for handle, line in pairs):
            _name_lines(axes, legend, pairs)


def _name_lines(axes, legend, pairs) -> None:
    """The legend names the points of each group, and its line had the same
    colour; now the line is shown beside them."""
    title = legend.get_title().get_text()
    again = axes.legend(pairs, [text.get_text() for text in legend.get_texts()],
                        prop=legend.prop, handlelength=3, title=title or None,
                        loc=getattr(legend, "_loc", 0))
    again.made_of = pairs           # for figure_page, which makes it once more


def _colour(artist) -> tuple | None:
    """The colour that names a series, without its transparency."""
    from matplotlib.collections import PathCollection, PolyCollection
    from matplotlib.colors import to_rgb
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    if isinstance(artist, Line2D):
        colour = artist.get_color()
    elif isinstance(artist, Patch):
        colour = artist.get_facecolor()
    elif isinstance(artist, (PathCollection, PolyCollection)):
        faces = artist.get_facecolor()
        colour = faces[0] if len(faces) == 1 else None
    else:
        colour = None
    return None if colour is None else tuple(round(part, 3) for part in to_rgb(colour))


def _form(artist) -> tuple:
    """What tells an entry of a legend from another beside its colour."""
    from matplotlib.collections import PathCollection
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    if isinstance(artist, Line2D):
        return "line", str(artist.get_linestyle()), str(artist.get_marker())
    if isinstance(artist, Patch):
        return "area", str(artist.get_hatch() or "")
    if isinstance(artist, PathCollection):
        paths = artist.get_paths()
        return "points", len(paths[0].vertices) if paths else 0
    return type(artist).__name__, ""


def _dress(artist, number: int) -> None:
    from matplotlib.collections import PathCollection
    from matplotlib.lines import Line2D
    from matplotlib.markers import MarkerStyle

    grey, fill = GREYS[number % len(GREYS)], FILLS[number % len(FILLS)]
    if isinstance(artist, Line2D):
        artist.set_color(grey)
        if artist.get_linestyle() not in ("None", "", " "):
            artist.set_linestyle(DASHES[number % len(DASHES)])
        if artist.get_marker() not in ("None", "", " ", None):
            artist.set_marker(MARKERS[number % len(MARKERS)])
    elif isinstance(artist, PathCollection):
        marker = MarkerStyle(MARKERS[number % len(MARKERS)])
        artist.set_paths([marker.get_path().transformed(marker.get_transform())])
        artist.set_facecolor(grey)
        artist.set_edgecolor(grey)
    else:
        artist.set_facecolor(fill)
        artist.set_edgecolor("black")
        artist.set_linewidth(0.6)
        artist.set_hatch(HATCHES[number % len(HATCHES)] or None)
