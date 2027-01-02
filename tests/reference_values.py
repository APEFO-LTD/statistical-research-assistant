"""The reference values that R calculated for the methods of D55
(tests/reference/d55_reference.R says how) and for the research planner
(d55b_reference.R), for the tests that compare the engine with them. No R is
needed to run the tests."""

from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path

FOLDER = Path(__file__).resolve().parent / "reference"


@lru_cache(maxsize=4)
def reference(name: str = "d55") -> dict:
    return json.loads((FOLDER / f"{name}_reference.json").read_text(encoding="utf-8"))


def cases(test: str, name: str = "d55") -> list[dict]:
    found = [row for row in reference(name)["results"] if row["test"] == test]
    assert found, f"no reference for {test}"
    return found


def number(value) -> float:
    """A number of the file; where one of a list is infinite, R writes words."""
    return float(value)


SIDES = {"two.sided": "two-sided", "greater": "greater", "less": "less"}
