"""What a project keeps of a sample plan, and how it is written (docs D55B).

A record is plain data: the assumptions as they were stated, the answer, where
the assumption comes from, the number of people the researcher decided on with
the reason, the versions that calculated it, and how many tests the project had
already seen. Words are made when it is shown, in the language of the reader.
A record never changes; a new decision is a new record, and one that is
withdrawn stays in the history of the project.
"""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
import platform
import uuid

from number_style import NumberStyle, usual
import planning_text as pt
import sample_planning as sp

FORMAT = 1
TEXT_LIMIT = 2000


class RecordError(ValueError):
    """A record that cannot be read or is not complete."""


def _versions() -> dict:
    import numpy
    import scipy

    from app_identity import build_info

    return {"program": build_info().version, "scipy": scipy.__version__, "numpy": numpy.__version__,
            "python": platform.python_version()}


def make(planning: sp.Planning, *, source: str, source_text: str, people: int, reason: str,
         minimum: list[dict] | None = None, hypothesis: str = "",
         tests_before: int | None = None, at: str | None = None) -> dict:
    """The record of a decision. Without a source and a reason there is none.
    ``tests_before``: how many tests the project had seen; None without one."""
    if source not in sp.SOURCES or not source_text.strip() or not reason.strip():
        raise RecordError("source and reason")
    if not isinstance(people, int) or not 1 <= people <= 10_000_000:
        raise RecordError("people")
    effect = planning.effect
    return {
        "format": FORMAT, "id": uuid.uuid4().hex[:12],
        "at": at or datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "assumptions": asdict(planning.assumptions),
        "answer": {
            "groups": list(planning.groups), "recruit": list(planning.recruit),
            "power": planning.power, "width": planning.width, "likely": planning.likely,
            "detect": dict(planning.detect), "notes": list(planning.notes),
            "effect": None if effect is None else {
                "name": effect.name, "size": effect.size, "unit": effect.unit,
                "spreads": list(effect.spreads), "shares": list(effect.shares)}},
        "source": {"kind": source, "text": source_text.strip()[:TEXT_LIMIT]},
        "decision": {"people": people, "reason": reason.strip()[:TEXT_LIMIT]},
        "minimum": [dict(rule) for rule in minimum or ()], "hypothesis": str(hypothesis or ""),
        "tests_before": None if tests_before is None else int(tests_before),
        "calculated_with": _versions()}


def read(record: dict) -> sp.Planning:
    """The answer as it was saved, not calculated again: another version of a
    library may give another last digit."""
    try:
        if int(record["format"]) > FORMAT:
            raise RecordError("newer")
        a, answer = dict(record["assumptions"]), record["answer"]
        assumed = answer.get("effect")
        effect = None if assumed is None else sp.Effect(
            assumed["name"], assumed["size"], assumed["unit"], tuple(assumed["spreads"]),
            tuple(assumed["shares"]))
        assumptions = sp.Assumptions(**a)
        sp.check(assumptions)
        return sp.Planning(
            assumptions, tuple(answer["groups"]), tuple(answer["recruit"]), effect, answer["power"],
            answer["width"], answer["likely"], dict(answer["detect"]),
            tuple(n for n in answer["notes"] if f"planner.note.{n}" in pt.TEXTS))
    except RecordError:
        raise
    except (KeyError, TypeError, ValueError) as error:
        raise RecordError("damaged") from error


def same_again(record: dict) -> bool:
    """Whether the saved assumptions give the saved answer today."""
    before = read(record)
    now = sp.plan(before.assumptions)
    close = lambda x, y: x == y or (x is not None and y is not None and abs(x - y) < 1e-6)  # noqa: E731
    return now.groups == before.groups and close(now.power, before.power) and \
        close(now.width, before.width) and set(now.detect) == set(before.detect) and \
        all(close(value, before.detect[key]) for key, value in now.detect.items())


def day(record: dict) -> str:
    return str(record.get("at") or "")[:10]


def line(language: str, record: dict) -> str:
    """One line for a list: the number of people and what for."""
    return pt.say(language, "planner.records.line", people=record["decision"]["people"],
                  design=pt.say(language, f"planner.design.{record['assumptions']['design']}"))


# ================================================================ in a report
def items(record: dict, language: str = "en", numbers: NumberStyle | None = None, *,
          hypothesis: int | None = None, grey: bool = False) -> list:
    """The items of ``research_report`` for one record: what was assumed, what
    follows, what was decided and why. The researcher's own words are not
    touched by the notation of numbers."""
    from planning_chart import power_chart
    from research_report import Item

    write = numbers or NumberStyle(usual(language))
    planning = read(record)
    a, tests = planning.assumptions, record.get("tests_before")
    say = lambda key, **values: pt.say(language, key, **values)  # noqa: E731
    made = [Item("warning" if tests else "note", say(
        "planner.report.late" if tests else "planner.report.date" if tests is None else
        "planner.report.when", date=day(record), count=tests))]
    if hypothesis:
        made.append(Item("note", say("planner.report.hypothesis", number=hypothesis)))
    made += [Item("paragraph", write(f"{label}: {value}."))
             for label, value in pt.headline(language, planning)]
    made += [Item("paragraph", write(text)) for text in pt.explanation(language, planning)]
    made.append(Item("paragraph", say(
        "planner.report.source", source=say(f"planner.source.{record['source']['kind']}"),
        text=record["source"]["text"])))
    made.append(Item("paragraph", say("planner.report.decided", people=record["decision"]["people"],
                                      reason=record["decision"]["reason"])))
    for rule in record.get("minimum") or ():
        made.append(Item("paragraph", minimum_text(language, rule) + " " + say("planner.minimum.body")))
    made.append(Item("table", title=say("planner.report.assumptions"),
                     columns=(say("planner.report.assumption"), say("planner.report.value")),
                     rows=tuple((name, write(value)) for name, value in
                                pt.assumptions_table(language, a))))
    heads, rows = pt.table(language, planning)
    if rows:
        made.append(Item("table", title=say("planner.whatif"), columns=heads,
                         rows=tuple(tuple(write(cell) for cell in row) for row in rows)))
    picture = power_chart(planning, language, write, grey=grey)
    if picture:
        made.append(Item("figure", title=say("planner.chart.title"), image=picture,
                         note=say("planner.chart.note")))
    made += [Item("note", write(text)) for text in pt.remarks(language, planning)]
    versions = record.get("calculated_with") or {}
    from app_identity import PRODUCT

    made.append(Item("note", say("planner.report.software", program=PRODUCT,
                                 version=versions.get("program", "—"), scipy=versions.get("scipy", "—"))))
    return made


def minimum_text(language: str, rule: dict) -> str:
    return pt.say(language, f"planner.minimum.{rule['per']}", name=rule["name"], n=rule["n"])


def document(record: dict, language: str = "en", numbers: NumberStyle | None = None):
    """A plan as a report of its own (``report_docx.build_research_docx``)."""
    from research_report import ReportPlan, Section

    title = pt.say(language, "planner.title")
    return ReportPlan(title, "", language, (Section("sample_plan", pt.say(language, "planner.report"),
                                                    tuple(items(record, language, numbers))),), (), 0)
