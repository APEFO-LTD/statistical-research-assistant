"""The requirements of a study programme, chosen by the researcher (docs D38).

``handbook/academic_requirements.json`` holds what the published guides of
Latvian universities say, rule by rule, each with its page. A guide marked
``offered`` there can be chosen on *Reports*. It then fills in the settings the
report has (margins, spacing, the place of a figure's title, black and white,
the decimal comma, two decimals) and the page lists the other rules, beside the researcher's
own numbers where the program knows them.

What a profile is not (design in ``docs/ACADEMIC_REQUIREMENTS.md``):

* it never chooses, changes, runs or hides an analysis, moves α or drops a
  result, and nothing here is given to the engine;
* it does not judge. The guides say *usually* and *preferably*; a number below
  the one they name is shown to be looked at, and never blocks an export;
* it is no approval. No university has reviewed it, and it says so.

Every setting can be changed afterwards. The project keeps the values
themselves, so a report made later looks the same after a guide is read again.
"""

from __future__ import annotations

from dataclasses import dataclass
import datetime
from functools import lru_cache
import re

from decimals import CALCULATED, TWO
from figure_page import LETTERS, WIDTH
from number_style import COMMA, usual
from report_layout import SIDES, ReportLayout

SETS, ALWAYS, CHECK = "sets", "always", "check"         # what the program does with a rule
BLACK_AND_WHITE = "black_and_white"
COMPARISONS = ("groups", "omnibus", "posthoc", "batch_groups", "ancova")
CORRELATIONS = ("correlation", "correlation_table", "batch_correlation", "partial_correlation")
RELIABILITY = ("alpha", "omega", "item_diagnostics")


@lru_cache(maxsize=1)
def _data() -> dict:
    import research_handbook as rh

    return rh.requirements()


@dataclass(frozen=True)
class Rule:
    """One rule of a document, in three languages, with its page or clause."""

    text: dict
    where: dict
    program: str                  # SETS, ALWAYS or CHECK
    own: str                      # the setting it fills in, or which numbers stand beside it
    document: dict                # the entry of the inventory it comes from


@dataclass(frozen=True)
class Programme:
    """A programme and the documents that hold for it: those of its
    university, then its own guide."""

    id: str
    read_on: str
    documents: tuple[dict, ...]

    def name(self, language: str) -> str:
        """Its name in a list: ``RSU: psychology, bachelor’s``."""
        guide = self.documents[-1]
        return f"{guide['university'].upper()}: {guide['short'][language]}"

    def rules(self, program: str) -> tuple[Rule, ...]:
        """The rules of the programme's own guide, then the university's."""
        return tuple(Rule(rule["text"], rule["where"], program, rule.get("own", ""), document)
                     for document in reversed(self.documents) for rule in document["rules"]
                     if rule.get("program") == program)

    def value(self, key: str):
        """What the documents say about a setting; None when they say nothing
        or say different things: then the researcher chooses."""
        said = [d["settings"][key] for d in self.documents if key in d["settings"]]
        return said[0] if said and all(value == said[0] for value in said) else None

    def settings(self) -> dict:
        """The report's settings with the guide's values. The notation is the
        usual one of the report's language, as the guides have it."""
        layout = ReportLayout.from_dict({
            **(self.value("margins_mm") or {}), "spacing": self.value("line_spacing"),
            "figure_title": self.value("figure_title")})
        return {"programme": (self.id, self.read_on), "layout": layout, "numbers": None,
                "decimals": CALCULATED if (self.value("decimals") or TWO) > TWO else None,
                "grey": self.value("figure_colours") == BLACK_AND_WHITE}

    def follows(self, setting: str, report, language: str) -> bool:
        """Whether the report has the guide's value now (``report`` are its
        ``ReportSettings``, ``language`` is the one it is written in)."""
        guide = self.settings()
        mine, theirs = report.layout, guide["layout"]
        if setting == "page":
            return all(getattr(mine, name) == getattr(theirs, name) for name in (*SIDES, "spacing"))
        if setting == "figure_title":
            return mine.figure_title == theirs.figure_title
        if setting in ("grey", "decimals"):
            return getattr(report, setting) == guide[setting]
        return language == "en" or (report.numbers or usual(language)) == COMMA

    def old(self, today: datetime.date | None = None) -> bool:
        """Read more than a year ago: the current document may say otherwise."""
        read = datetime.date.fromisoformat(self.read_on)
        return ((today or datetime.date.today()) - read).days > 365


def offered() -> tuple[Programme, ...]:
    data = _data()
    return tuple(Programme(guide["id"], data["read_on"], tuple(
        document for document in data["profiles"] if document["university"] == guide["university"]
        and document["scope"] == "institution") + (guide,))
        for guide in data["profiles"] if guide.get("offered"))


def find(programme_id: str | None) -> Programme | None:
    return next((p for p in offered() if p.id == programme_id), None)


# --------------------------------------------------------- the researcher's numbers
@dataclass(frozen=True)
class Own:
    """What the report has where a rule asks for something: the key of a text
    and its values. ``look``: worth a look, never a verdict."""

    key: str
    values: dict
    look: bool = False


def group_sizes(entry) -> list[int]:
    """The sizes of the groups a result compares, as the engine saved them."""
    run = entry.run
    if entry.method == "batch_groups":
        return [int(n) for row in getattr(run.result, "rows", ()) for n in getattr(row, "ns", ())]
    if entry.method == "ancova":
        return [int(row[1]) for table in run.tables if tuple(table.columns[:2]) == ("Group", "N")
                for row in table.rows]
    if entry.method in COMPARISONS:
        return [int(n) for n in re.findall(r"^.+: n = (\d+), M = ", run.report or "", re.M)]
    if entry.method == "two_proportions":                               # docs D55
        return [int(n) for _, n in run.result.inputs["counts"]]
    if entry.method == "multiple_response" and _compares(entry):
        return [int(q.value) for q in run.result.diagnostics if re.fullmatch(r"by:\d+", q.key)]
    return []


def _compares(entry) -> bool:
    """Whether the groups on a question with several answers were tested."""
    return (entry.options or {}).get("compare", "none") != "none"


def sample_sizes(entry) -> list[int]:
    """The complete cases of a result, or of each pair of a correlation table."""
    if entry.method in ("correlation_table", "batch_correlation", "partial_correlation"):
        return [int(row[at]) for table in entry.run.tables
                if (at := list(table.columns).index("N") if "N" in table.columns else -1) >= 0
                for row in table.rows if str(row[at]).isdigit()]
    complete = entry.run.evidence().n_complete
    return [] if complete is None else [int(complete)]


def _smallest(entries, sizes, methods=None):
    found = [(min(numbers), entry) for entry in entries
             if (methods is None or entry.method in methods) and (numbers := sizes(entry))]
    return min(found, key=lambda pair: pair[0]) if found else None


def own_numbers(rule: Rule, programme: Programme, entries, *, title, ai: int | None = None,
                width: float = WIDTH) -> tuple[Own, ...]:
    """What stands beside a rule. ``entries`` are the results of the report,
    ``title`` names one of them, ``ai`` is the number of AI requests the
    project recorded (None without a project), ``width`` is that of the text
    on a page, in inches."""
    from workspace_methods import METHODS

    entries = list(entries)
    if rule.own == "sample":
        least = programme.value("minimum_sample") or {}
        per_group, per_pair = (least.get(key, least.get("per_sample", 0))
                               for key in ("per_group", "correlation"))
        found = []
        if "per_sample" in least:
            tested = [e for e in entries if _compares(e) or
                      _kind(METHODS, e) not in ("describe", "measurement")]
            whole = ("sample", _smallest(tested, sample_sizes))
        else:
            whole = ("pairs", _smallest(entries, sample_sizes, CORRELATIONS))
        for (key, smallest), limit in ((whole, per_pair),
                                       (("group", _smallest(entries, group_sizes)), per_group)):
            if smallest is not None:
                n, entry = smallest
                found.append(Own(key, {"n": n, "title": title(entry)}, look=n < limit))
        return tuple(found) or (Own("no_sample", {}),)
    if rule.own == "reliability":
        count = sum(e.method in RELIABILITY for e in entries)
        return (Own("reliability", {"count": count}) if count else
                Own("no_reliability", {}, look=True),)
    if rule.own == "distributions":
        count = sum(e.method == "explore" for e in entries)
        return (Own("distributions", {"count": count}) if count else
                Own("no_distributions", {"method": METHODS["explore"].title}, look=True),)
    if rule.own == "statistics":
        kinds = [_kind(METHODS, e) for e in entries]
        return (Own("statistics", {
            "describe": kinds.count("describe"), "differences": kinds.count("differences"),
            "models": kinds.count("relationships") + kinds.count("models")}),)
    if rule.own == "ai" and ai is not None:
        return (Own("ai", {"count": ai}, look=True) if ai else Own("no_ai", {}),)
    if rule.own == "letters":
        # A figure of the program is drawn for the page (D39); one from Chart
        # Studio may have a size the researcher has set.
        drawn = any(e.run.png and getattr(e.charts, "report", None) is None for e in entries)
        own = [(size, e) for e in entries
               if (size := getattr(e.charts, "report_letters", lambda width: None)(width))]
        small = [(size, e) for size, e in own if size < LETTERS]
        return (*([Own("letters", {"size": f"{LETTERS:g}"})] if drawn or own and not small
                  else []),
                *(Own("small_letters", {"size": f"{size:.1f}".removesuffix(".0"),
                                        "title": title(e)}, look=True) for size, e in small))
    return ()


def _kind(methods, entry) -> str:
    """describe, measurement, differences, relationships or models."""
    from research_workflow import METHOD_ALIASES

    spec = methods.get(METHOD_ALIASES.get(entry.method, entry.method))
    return spec.family if spec is not None else ""
