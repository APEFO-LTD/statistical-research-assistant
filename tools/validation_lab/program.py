"""The program's side of a statistical scenario: calculated as the workspace
calculates it, every number with its name (``tools/review_package.py``)."""

from __future__ import annotations

import csv
import hashlib
import io
import os
from pathlib import Path
import sys
import time
import warnings

ROOT = Path(__file__).resolve().parents[2]
for folder in (str(ROOT), str(ROOT / "tools")):
    if folder not in sys.path:
        sys.path.insert(0, folder)
os.environ.setdefault("MPLBACKEND", "Agg")

from validation_lab import designs  # noqa: E402
from validation_lab.analyses import Scenario  # noqa: E402

CATEGORY = {"group", "a", "b", "f", "g", "answer", "asked"}      # columns that hold categories wherever they occur


def made(scenario: Scenario) -> dict:
    """The invented data of a scenario. Some things can be done to them
    afterwards: a word among the numbers of a column (``words``), the same
    value for everybody (``flat``), so many categories (``renamed``), and
    ``then``: ("line", column, other, slope, shift), ("empty", column, from,
    to) for a part of the rows, ("empty where", column, other, value),
    ("but one", column, value) for a column in which one person differs,
    ("first", column, value) or ("second", …) for the cell of that person, and
    ("halves", column, middle) for 0 and 1 in place of a measurement."""
    if not scenario.maker:
        return {}
    given = dict(scenario.given)
    words, flat, renamed, then = given.pop("words", ""), given.pop("flat", {}), given.pop("renamed", {}), given.pop("then", ())
    table = designs.MAKERS[scenario.maker](scenario.seed, **given)
    if words:
        table[words] = ["many", *table[words][1:]]
    for name, value in flat.items():
        table[name] = [value] * len(table[name])
    for name, count in renamed.items():             # so many categories, in turn
        table[name] = [f"k{place % count:02}" for place in range(len(table[name]))]
    for what, name, *more in then:
        if what == "line":
            other, slope, shift = more
            table[name] = [None if v is None else v if slope is None else round(slope * v + shift, 6) for v in table[other]]
        elif what == "empty":
            count = len(table[name])
            table[name] = [None if more[0] * count <= place < more[1] * count else v for place, v in enumerate(table[name])]
        elif what == "empty where":
            table[name] = [None if there == more[1] else v for v, there in zip(table[name], table[more[0]])]
        elif what in ("first", "second"):
            place = ("first", "second").index(what)
            table[name] = [*table[name][:place], more[0], *table[name][place + 1:]]
        elif what == "halves":
            table[name] = [None if v is None else int(v > more[0]) for v in table[name]]
        else:
            table[name] = [table[name][0], *[more[0]] * (len(table[name]) - 1)]
    return table


def as_csv(table: dict) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(table)
    writer.writerows([["" if v is None else v for v in row] for row in zip(*table.values())])
    return out.getvalue()


def fingerprint(table: dict) -> str:
    return hashlib.sha256(as_csv(table).encode("utf-8")).hexdigest()


def _level(scenario: Scenario, name: str, values: list) -> str:
    if name in scenario.levels:
        return scenario.levels[name]
    if name in CATEGORY or any(isinstance(v, str) for v in values):
        return "nominal"
    return "ordinal" if scenario.given.get("scale") and scenario.maker == "items" else "scale"


def session_of(scenario: Scenario, table: dict):
    import pandas as pd

    from workspace_state import ResearchSession

    session = ResearchSession()
    if table and not next(iter(table.values())):                 # nobody: the columns are there all the same
        session.set_dataset(pd.DataFrame({name: pd.Series(dtype=float) for name in table}), "nobody.csv")
    else:
        session.set_dataset(pd.DataFrame(table), "invented.csv")
    for name in session.df.columns:
        session.confirm_level(name, _level(scenario, name, table[name]))
    return session


def _options(scenario: Scenario) -> dict:
    options = dict(scenario.options)
    if scenario.method == "multiple_response":
        from response_sets import Answer, ResponseSet

        columns, none = scenario.roles["items"], options.pop("none", "")
        asked = scenario.roles.get("asked")
        options["set"] = ResponseSet(
            "question", "The question", columns=tuple(columns), none_answer=none,
            answers=tuple(Answer(name, name, name) for name in columns),
            asked={"column": asked, "operator": "equals", "value": "yes"} if asked else None).to_json()
    return options


def run(scenario: Scenario, table: dict | None = None) -> dict:
    """What the program makes of it: ``numbers`` and ``warnings``, or the
    reason why it calculates nothing (``refused``), or ``broken``: an error
    that is no reason in words."""
    import review_package
    from workspace_methods import METHODS, default_options, required_confirmations, run_method

    warnings.simplefilter("ignore")
    table = made(scenario) if table is None else table
    started, out = time.perf_counter(), {"numbers": {}, "warnings": [], "notes": [], "refused": "", "broken": ""}
    try:
        if scenario.method == "planner":
            out["numbers"] = review_package._planned({"options": scenario.options})
        else:
            session, spec = session_of(scenario, table), METHODS[scenario.method]
            chosen = {**default_options(spec), **_options(scenario)}
            confirms = {c.key: c.key not in scenario.confirm if isinstance(scenario.confirm, tuple) else scenario.confirm
                        for c in required_confirmations(spec, chosen)}
            given = run_method(scenario.method, session, scenario.roles, chosen, confirms)
            case = {"method": scenario.method, "roles": scenario.roles,
                    "options": {k: v for k, v in scenario.options.items() if (k, v) != ("ci", "0")}}
            out["numbers"] = review_package.numbers(case, given, session)
            shown = getattr(given.result, "structured", None)               # why one row of a table has no value
            shown = shown() if callable(shown) else given.result
            out["notes"] = sorted({q.note for q in getattr(shown, "quantities", ()) if getattr(q, "status", "ok") != "ok" and q.note})
            out["warnings"] = list(dict.fromkeys([*given.warnings, *(getattr(given.result, "warnings", None) or ())]))
    except ValueError as error:
        out["refused"] = str(error) or type(error).__name__
        out["by"] = type(error).__name__
    except Exception as error:  # noqa: BLE001 - what a researcher would not understand
        out["broken"] = f"{type(error).__name__}: {error}"
    out["seconds"] = round(time.perf_counter() - started, 3)
    return out
