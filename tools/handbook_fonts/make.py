"""Make the fonts of the Handbook's PDF manual from the original font files.

    npm pack @expo-google-fonts/source-serif-4 @expo-google-fonts/source-sans-3 \\
        @expo-google-fonts/source-code-pro        # version 0.4.2 of each, unpacked in FOLDER
    python tools/handbook_fonts/make.py FOLDER    # needs fontTools and brotli

Source Serif 4, Source Sans 3 and Source Code Pro (Adobe, SIL Open Font
License 1.1) are cut to the characters of the three manuals: Latin with
Latvian, Cyrillic, Greek, the arrows and the mathematical signs. A cut font
is a modified version, and the licence reserves the name "Source", so the
results are named Handbook Serif, Handbook Sans and Handbook Code. The
licence text is in OFL.txt. Used only by tools/build_handbook_pdf.py; the
Windows package does not contain them.
"""

from __future__ import annotations

from pathlib import Path
import sys

RANGES = ((0x20, 0x7E), (0xA0, 0x17F), (0x370, 0x3FF), (0x400, 0x45F), (0x490, 0x491),
          (0x2010, 0x2015), (0x2018, 0x201E), (0x2020, 0x2022), (0x2026, 0x2026),
          (0x2030, 0x2030), (0x2032, 0x2033), (0x2039, 0x203A), (0x2070, 0x2089),
          (0x20AC, 0x20AC), (0x2190, 0x2193), (0x2211, 0x2212), (0x221A, 0x221A),
          (0x2248, 0x2248), (0x2260, 0x2260), (0x2264, 0x2265))
FEATURES = ("kern", "liga", "lnum", "tnum", "pnum", "mark", "mkmk", "ccmp", "locl", "case")
STYLES = ("400Regular", "400Regular_Italic", "600SemiBold", "600SemiBold_Italic")
FONTS = (("SourceSerif4", "Handbook Serif", STYLES), ("SourceSans3", "Handbook Sans", STYLES),
         ("SourceCodePro", "Handbook Code", STYLES[:1]))


def make(folder: Path, target: Path) -> None:
    from fontTools.subset import Options, Subsetter
    from fontTools.ttLib import TTFont

    for original, name, styles in FONTS:
        for style in styles:
            found = sorted(folder.rglob(f"{original}_{style}.ttf"))
            if len(found) != 1:
                raise SystemExit(f"{original}_{style}.ttf: found {len(found)} in {folder}")
            font = TTFont(found[0])
            options = Options()
            options.layout_features = list(FEATURES)
            options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
            options.notdef_outline = True
            cut = Subsetter(options)
            cut.populate(unicodes=[c for low, high in RANGES for c in range(low, high + 1)])
            cut.subset(font)
            weight = "SemiBold" if style.startswith("600") else "Regular"
            look = (weight + (" Italic" if style.endswith("Italic") else "")).replace(
                "Regular Italic", "Italic")
            names = {1: name, 2: look, 3: f"{name} {look}; from {original}", 4: f"{name} {look}",
                     6: f"{name.replace(' ', '')}-{look.replace(' ', '')}"}
            for record in list(font["name"].names):
                if record.nameID in names:
                    record.string = names[record.nameID]
                elif record.nameID not in (0, 5, 13, 14):
                    font["name"].names.remove(record)
            font.flavor = "woff2"
            path = target / f"{name.lower().replace(' ', '-')}-{look.lower().replace(' ', '-')}.woff2"
            font.save(path)
            print(path.name, path.stat().st_size)


if __name__ == "__main__":
    make(Path(sys.argv[1]), Path(__file__).resolve().parent)
