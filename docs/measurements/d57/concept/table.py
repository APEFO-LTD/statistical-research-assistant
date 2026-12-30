"""table.py <numbers of walk.js>: the tables of ../README.md."""

import json
import sys

WALKS = {(w["name"].rsplit("-", 1)[0], w["name"].rsplit("-", 1)[1], w["width"]): w
         for w in json.load(open(sys.argv[1], encoding="utf-8"))}
WAYS = ("today", "section", "compact", "focus")


def cell(walk: dict) -> str:
    return f"{walk['taps']} · {walk['scrolled'] / walk['height']:.1f}"


for name in ("short", "branching", "about_you", "languages", "long_words", "likert60", "scales120"):
    print("|", name, "|", " | ".join(cell(WALKS[name, way, 390]) for way in WAYS), "|")
print()
for width in (320, 375, 390, 430, 768, 1024, 1920):
    print("|", width, "|", " | ".join(cell(WALKS["likert60", way, width]) for way in WAYS), "|")
drawn = [w for w in WALKS.values() if w["answers"] is not None]
print("\nwider than the screen:", max(w["wide"] for w in WALKS.values()), "| smallest target of the drawings:",
      min(w["least"] for w in drawn), "| the same answers in every way:",
      all(len({json.dumps(w["answers"], sort_keys=True) for w in drawn if w["name"].startswith(f"{name}-")}) == 1
          for name in {key[0] for key in WALKS}))
