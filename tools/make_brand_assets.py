"""SAI mark: the "Precision Instrument" concept, written as SVG, PNG and ICO.

    python tools/make_brand_assets.py          # writes brand/ and assets/

The brand specification (docs/product/sai/sai_brand_identity_and_migration.md,
"Concept 1 — Precision Instrument") recommends a Prussian Navy square
carrying a white calibration axis and two balanced confidence-interval bars,
drawn on a 256-unit grid and simplified by size. This module is that mark,
drawn from our own coordinates (the mockups in the specification are
illustrative only):

- the master (256 units): a navy tile (corner radius 48), a white axis
  cross and two interval bars, each a stem with a cap at both ends, in
  opposite quadrants. Every edge is a multiple of four units, so the
  64 px, 256 px and 1024 px drawings fall on whole pixels.
- 48, 32 and 24 px: the same shapes placed by hand on whole pixels with
  strokes of at least two pixels (no grey edges inside the tile).
- 16 px: a bold two-pixel cross and two minimal interval ticks.

Outputs (committed; tests/test_sai_brand.py checks them):
- brand/sai-mark.svg (the master) and the high-contrast variants
  brand/sai-mark-contrast-{dark,light}.svg (white on black, black on white)
- brand/sai-mark-{16,24,32,48,64,256}.png
- brand/sai.ico (the six sizes, each drawn for its size, stored as bitmaps
  for the widest compatibility; Setup.exe's icon)
- packaging/windows/brand/wizard-*.bmp and wizard-small-*.bmp: the installer's
  navy side panel with the mark and the name, and its small header image, at
  100, 150 and 200 % (Inno Setup picks the size for the screen)
- assets/icon_windows.png (1024 px, the finished Windows icon that
  ``flet build windows`` turns into the executable's icon)
"""

from __future__ import annotations

from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import app_identity  # noqa: E402  (D25: the name drawn comes from here)
BRAND = ROOT / "brand"
ASSETS = ROOT / "assets"
# Installer art lives beside the installer script, outside the app bundle.
INSTALLER = ROOT / "packaging" / "windows" / "brand"

NAVY = "#163A5F"
WHITE = "#FFFFFF"
SIZES = (16, 24, 32, 48, 64, 256)
WINDOWS_ICON = 1024
WIZARD = {100: (164, 314), 150: (246, 471), 200: (328, 628)}
WIZARD_SMALL = {100: (55, 58), 150: (83, 87), 200: (110, 116)}

UNITS = 256
TILE = (8, 8, 248, 248)          # left, top, right, bottom
RADIUS = 48

# The master glyph: (left, top, right, bottom) in units, all multiples of 4.
AXIS_X = (56, 120, 204, 132)     # the horizontal axis
AXIS_Y = (124, 52, 136, 200)     # the vertical axis; they cross at (130, 126)


def _interval(stem_left: int, top: int, *, stem=12, cap=44, height=48, thick=12):
    """An interval bar: a vertical stem with a cap at each end."""
    cap_left = stem_left + stem // 2 - cap // 2
    return [
        (cap_left, top, cap_left + cap, top + thick),
        (stem_left, top, stem_left + stem, top + height),
        (cap_left, top + height - thick, cap_left + cap, top + height),
    ]


# One interval above right of the cross and its mirror image below left
# (mirrored through the crossing point, so the two are balanced).
MASTER = [AXIS_X, AXIS_Y, *_interval(168, 60), *_interval(80, 144)]

# Small sizes, placed by hand on whole pixels: (left, top, right, bottom),
# right and bottom exclusive. Each is mirrored through its centre.
HINTED = {
    16: (3, [(3, 7, 13, 9), (7, 3, 9, 13),
             (10, 3, 13, 4), (11, 3, 12, 6), (10, 5, 13, 6),
             (3, 10, 6, 11), (4, 10, 5, 13), (3, 12, 6, 13)]),
    24: (4, [(5, 11, 19, 13), (11, 5, 13, 19),
             (14, 4, 19, 5), (16, 4, 17, 10), (14, 9, 19, 10),
             (5, 14, 10, 15), (7, 14, 8, 20), (5, 19, 10, 20)]),
    32: (6, [(7, 15, 25, 17), (15, 7, 17, 25),
             (19, 6, 25, 8), (21, 6, 23, 13), (19, 11, 25, 13),
             (7, 19, 13, 21), (9, 19, 11, 26), (7, 24, 13, 26)]),
    48: (9, [(10, 23, 38, 25), (23, 10, 25, 38),
             (29, 11, 37, 13), (32, 11, 34, 20), (29, 18, 37, 20),
             (11, 28, 19, 30), (14, 28, 16, 37), (11, 35, 19, 37)]),
}


def _rects_svg(rects, colour: str) -> str:
    return "".join(f'  <rect x="{l}" y="{t}" width="{r - l}" height="{b - t}" fill="{colour}"/>\n'
                   for l, t, r, b in rects)


def svg(tile: str = NAVY, glyph: str = WHITE) -> str:
    """The master as SVG; other colours give the high-contrast variants."""
    left, top, right, bottom = TILE
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" '
        'role="img" aria-labelledby="sai-title">\n'
        f'  <title id="sai-title">{app_identity.DISPLAY_NAME}</title>\n'
        f'  <rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
        f'rx="{RADIUS}" fill="{tile}"/>\n'
        + _rects_svg(MASTER, glyph)
        + '</svg>\n'
    )


def _tile(size: int, radius: float, *, inset: float, oversample: int = 16) -> Image.Image:
    """The rounded navy tile with smooth corners (drawn large and reduced)."""
    big = size * oversample
    canvas = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    pen = ImageDraw.Draw(canvas)
    pen.rounded_rectangle((inset * oversample, inset * oversample,
                           big - inset * oversample - 1, big - inset * oversample - 1),
                          radius=radius * oversample, fill=NAVY)
    return canvas.resize((size, size), Image.Resampling.LANCZOS)


def draw(size: int) -> Image.Image:
    """The mark at ``size`` pixels."""
    if size in HINTED:
        radius, rects = HINTED[size]
        image = _tile(size, radius, inset=0)
    else:
        scale = size / UNITS
        if any((v * scale) % 1 for rect in MASTER + [TILE] for v in rect):
            # Other sizes (the installer's images): drawn at least eight times
            # larger, at a multiple of 64 px where every edge is a whole pixel,
            # and reduced, so the edges are smooth.
            big = -(-size * 8 // 64) * 64
            return draw(big).resize((size, size), Image.Resampling.LANCZOS)
        image = _tile(size, RADIUS * scale, inset=TILE[0] * scale, oversample=4)
        rects = [tuple(round(v * scale) for v in rect) for rect in MASTER]
    pen = ImageDraw.Draw(image)
    for left, top, right, bottom in rects:
        pen.rectangle((left, top, right - 1, bottom - 1), fill=WHITE)
    return image


def _font(size: int):
    """The letters of the name, with the space between A and Y that the font
    asks for. Only raqm sets it; Pillow has it on Linux and not everywhere, and
    would draw another name without a word."""
    from PIL import ImageFont, features

    if not features.check("raqm"):
        raise RuntimeError("Pillow has no raqm on this system: make the brand images on Linux")
    import matplotlib

    path = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans-Bold.ttf"
    return ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.RAQM)


def wizard(width: int, height: int) -> Image.Image:
    """The installer's side panel: navy, the mark's glyph and the name in white,
    as large as four fifths of the panel hold."""
    panel = Image.new("RGB", (width, height), NAVY)
    side = round(width * 0.62)
    # The glyph alone on navy (pasting the tile would leave a faint outline
    # where the reduced tile's edge rings against the panel).
    big = -(-side * 8 // 64) * 64
    scale = big / UNITS
    glyph = Image.new("RGB", (big, big), NAVY)
    pen = ImageDraw.Draw(glyph)
    for left, top, right, bottom in MASTER:
        pen.rectangle((left * scale, top * scale, right * scale - 1, bottom * scale - 1),
                      fill=WHITE)
    panel.paste(glyph.resize((side, side), Image.Resampling.LANCZOS),
                ((width - side) // 2, round(height * 0.22)))
    pen = ImageDraw.Draw(panel)
    size = round(width * 0.24)
    while pen.textlength(app_identity.PRODUCT, font=_font(size)) > width * 0.8:
        size -= 1
    font = _font(size)
    left, top, right, bottom = pen.textbbox((0, 0), app_identity.PRODUCT, font=font)
    pen.text(((width - (right - left)) // 2 - left, round(height * 0.22) + side + round(width * 0.08)),
             app_identity.PRODUCT, font=font, fill=WHITE)
    return panel


def wizard_small(width: int, height: int) -> Image.Image:
    """The small image at the top right of the installer's pages."""
    panel = Image.new("RGB", (width, height), WHITE)
    side = min(width, height) - 2 * max(2, width // 14)
    mark = draw(side)
    panel.paste(mark, ((width - side) // 2, (height - side) // 2), mark)
    return panel


def main() -> int:
    BRAND.mkdir(exist_ok=True)
    ASSETS.mkdir(exist_ok=True)
    (BRAND / "sai-mark.svg").write_text(svg(), encoding="utf-8", newline="\n")
    (BRAND / "sai-mark-contrast-dark.svg").write_text(svg("#000000", WHITE), encoding="utf-8",
                                                      newline="\n")
    (BRAND / "sai-mark-contrast-light.svg").write_text(svg(WHITE, "#000000"), encoding="utf-8",
                                                       newline="\n")
    images = {}
    for size in SIZES:
        images[size] = draw(size)
        images[size].save(BRAND / f"sai-mark-{size}.png", optimize=True)
    largest = images[max(SIZES)]
    largest.save(BRAND / "sai.ico", format="ICO", sizes=[(s, s) for s in SIZES],
                 append_images=[images[s] for s in SIZES if s != max(SIZES)],
                 bitmap_format="bmp")
    installer = INSTALLER
    installer.mkdir(exist_ok=True)
    for scale, (width, height) in WIZARD.items():
        wizard(width, height).save(installer / f"wizard-{scale}.bmp")
    for scale, (width, height) in WIZARD_SMALL.items():
        wizard_small(width, height).save(installer / f"wizard-small-{scale}.bmp")
    draw(WINDOWS_ICON).save(ASSETS / "icon_windows.png", optimize=True)
    print("wrote", ", ".join(sorted(p.name for p in BRAND.iterdir())), "and assets/icon_windows.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
