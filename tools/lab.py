"""The research validation lab: ``validation/README.md``.

    python tools/lab.py smoke                    # part of every kind, about half a minute
    python tools/lab.py regression               # everything, with the stored reference values
    python tools/lab.py full                     # R calculates the reference values again, then everything
    python tools/lab.py references [BEGINNING]   # only R, for the scenarios whose names begin so
    python tools/lab.py statistics [BEGINNING]   # only these scenarios

``regression`` and ``full`` write ``validation/manifest.json`` and
``validation/COVERAGE.md``. R needs jsonlite, car, emmeans and GPArotation;
R_REFERENCE_LIB can name a folder with them.
"""

from __future__ import annotations

from pathlib import Path
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]

from validation_lab import laboratory  # noqa: E402


def main(arguments: list[str]) -> int:
    command, only = (arguments + ["", ""])[:2]
    if command == "references":
        return laboratory.calculate_references(only)
    if command == "statistics":
        return laboratory.tell(laboratory.statistics("regression", only))
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
