"""SAI mark: one geometry, written as SVG and drawn as PNG and ICO (Phase 2).

    python tools/make_brand_assets.py          # writes brand/ and assets/

The mark is a navy tile with a light normal curve on a baseline, its middle
(within one standard deviation of the mean) filled in teal. It is drawn
from the coordinates below (a 256-unit square), so the SVG and every PNG
show the same shapes. The PNGs are drawn at 16 times their size and
reduced, which keeps the 16 px icon's strokes clean. The palette is the
SAI palette (docs/product/sai): Navy #163A5F, Teal #1D6F5C, Light #F6F7F9.

Outputs (committed; tests/test_sai_brand.py checks them):
- brand/sai-mark.svg
- brand/sai-mark-{16,24,32,48,64,256}.png
- brand/sai.ico (the six sizes, each drawn for its size)
- assets/icon_windows.png (1024 px, the finished Windows icon that
  ``flet build windows`` turns into the executable's icon)
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "brand"
ASSETS = ROOT / "assets"

NAVY = "#163A5F"
TEAL = "#1D6F5C"
LIGHT = "#F6F7F9"
SIZES = (16, 24, 32, 48, 64, 256)
WINDOWS_ICON = 1024

UNITS = 256
TILE = (8, 8, 248, 248)          # left, top, right, bottom
RADIUS = 52
BASELINE = 186.0
PEAK = 118.0                     # the curve's height above the baseline
LEFT, RIGHT = 40.0, 216.0        # the curve spans three standard deviations each side
STROKE = 18.0


def _curve(step: float = 0.1) -> list[tuple[float, float]]:
    """The normal curve from z = -3 to 3, in units."""
    points = []
    count = round(6 / step)
    sigma = (RIGHT - LEFT) / 6
    middle = (LEFT + RIGHT) / 2
    for i in range(count + 1):
        z = -3 + i * step
        points.append((middle + z * sigma, BASELINE - PEAK * math.exp(-z * z / 2)))
    return points


def _band() -> list[tuple[float, float]]:
    """The area under the curve within one standard deviation of the mean."""
    inner = [(x, y) for x, y in _curve(0.05)
             if abs((x - (LEFT + RIGHT) / 2) / ((RIGHT - LEFT) / 6)) <= 1 + 1e-9]
    return [(inner[0][0], BASELINE)] + inner + [(inner[-1][0], BASELINE)]


def svg() -> str:
    def path(points, close=False):
        text = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f} {y:.1f}"
                        for i, (x, y) in enumerate(points))
        return text + (" Z" if close else "")

    left, top, right, bottom = TILE
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" '
        'role="img" aria-labelledby="sai-title">\n'
        '  <title id="sai-title">SAI — Scientific Analysis Interface</title>\n'
        f'  <rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" '
        f'rx="{RADIUS}" fill="{NAVY}"/>\n'
        f'  <path d="{path(_band(), close=True)}" fill="{TEAL}"/>\n'
        f'  <path d="M{LEFT:.1f} {BASELINE:.1f} L{RIGHT:.1f} {BASELINE:.1f}" fill="none" '
        f'stroke="{LIGHT}" stroke-width="{STROKE:g}" stroke-linecap="round"/>\n'
        f'  <path d="{path(_curve())}" fill="none" stroke="{LIGHT}" stroke-width="{STROKE:g}" '
        'stroke-linecap="round" stroke-linejoin="round"/>\n'
        '</svg>\n'
    )


def draw(size: int, oversample: int = 16) -> Image.Image:
    """The mark at ``size`` pixels, drawn large and reduced."""
    scale = size * oversample / UNITS
    canvas = Image.new("RGBA", (size * oversample,) * 2, (0, 0, 0, 0))
    pen = ImageDraw.Draw(canvas)

    def at(points):
        return [(x * scale, y * scale) for x, y in points]

    left, top, right, bottom = TILE
    pen.rounded_rectangle((left * scale, top * scale, right * scale, bottom * scale),
                          radius=RADIUS * scale, fill=NAVY)
    pen.polygon(at(_band()), fill=TEAL)
    width = max(1, round(STROKE * scale))
    radius = STROKE * scale / 2

    def stroke(points):
        pen.line(at(points), fill=LIGHT, width=width, joint="curve")
        for x, y in at([points[0], points[-1]]):         # round caps
            pen.ellipse((x - radius, y - radius, x + radius, y + radius), fill=LIGHT)

    stroke([(LEFT, BASELINE), (RIGHT, BASELINE)])
    stroke(_curve())
    return canvas.resize((size, size), Image.Resampling.LANCZOS)


def main() -> int:
    BRAND.mkdir(exist_ok=True)
    ASSETS.mkdir(exist_ok=True)
    (BRAND / "sai-mark.svg").write_text(svg(), encoding="utf-8", newline="\n")
    images = {}
    for size in SIZES:
        images[size] = draw(size)
        images[size].save(BRAND / f"sai-mark-{size}.png", optimize=True)
    largest = images[max(SIZES)]
    largest.save(BRAND / "sai.ico", format="ICO", sizes=[(s, s) for s in SIZES],
                 append_images=[images[s] for s in SIZES if s != max(SIZES)])
    draw(WINDOWS_ICON, oversample=4).save(ASSETS / "icon_windows.png", optimize=True)
    print("wrote", ", ".join(sorted(p.name for p in BRAND.iterdir())), "and assets/icon_windows.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
