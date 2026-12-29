"""From confirmed rules to a report (docs D54).

What the program does with a rule is one of four things, and the page says
which: it is a *setting* of the report, every report *always* has it, the
researcher has to *check* it, or the program has *no way* to do it. Only
settings can change a report, only from rules the researcher confirmed, and
only when the researcher applies them: ``changes`` lists what would be
different, ``with_changes`` makes the settings.

Rules that contradict each other are a ``Conflict``. None of them reaches a
report until the researcher has chosen one and said why; neither the newest
nor the most detailed document wins by itself. When the rules change, the
question is open again.

Nothing here computes, chooses or hides a result: a setting is how a report
looks and how its numbers are written.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Any

from decimals import CALCULATED
from figure_page import LETTERS
from number_style import COMMA, POINT, usual
import report_layout as rl
from requirement_rules import (
    AT_LEAST, AT_MOST, BETWEEN, CHOICE, CONDITIONAL, CONFIRMED, EXAMPLE, IS, KINDS, NAMES, NOT,
    NUMBER, ONE_OF, OPTIONAL, RECOMMENDED, REJECTED, REQUIRED, Decision, Profile, RequirementError,
    Rule, digest, now, plain,
)

SETTING, ALWAYS, CHECK, UNSUPPORTED = SUPPORTS = ("setting", "always", "check", "unsupported")

# The settings of a report that a rule can fill in, in the order of the page.
SETTINGS = ("font", "size", "spacing", "align", "indent", *(f"margin_{side}" for side in rl.SIDES),
            "page_number", "figure_title", "grey", "numbers", "decimals")
_SETTING_OF = {
    ("font", "text"): "font", ("font_size", "text"): "size", ("line_spacing", "text"): "spacing",
    ("alignment", "text"): "align", ("first_line", "text"): "indent",
    **{(f"margin_{side}", "whole"): f"margin_{side}" for side in rl.SIDES},
    ("page_number", "whole"): "page_number", ("figure_title", "figures"): "figure_title",
    ("figure_colours", "figures"): "grey", ("decimal_mark", "whole"): "numbers",
    ("decimals", "whole"): "decimals", ("decimals", "tables"): "decimals",
}
# What a setting can be: one of these, or any number between two ends.
OPTIONS = {"font": tuple(rl.FONTS), "size": rl.SIZES, "spacing": rl.SPACINGS,
           "align": rl.ALIGNMENTS, "page_number": rl.PAGE_NUMBERS, "figure_title": rl.PLACES,
           "grey": ("colour", "black_and_white"), "numbers": (POINT, COMMA), "decimals": (2, 3)}
ENDS = {"indent": rl.INDENT_MM, **{f"margin_{side}": rl.MARGIN_MM for side in rl.SIDES}}
# What every report has and no setting changes.
_FIXED = {("page_size", "whole"): "a4", ("orientation", "whole"): "portrait",
          ("table_title", "tables"): "above", ("table_borders", "tables"): "horizontal",
          ("numbering", "tables"): "continuous", ("numbering", "figures"): "continuous",
          ("correlation_table", "tables"): "each_once", ("p_decimals", "whole"): 3,
          ("p_notation", "whole"): "exact", ("line_spacing", "tables"): 1,
          ("line_spacing", "footnotes"): 1, ("line_spacing", "figures"): 1,
          ("font_size", "figures"): LETTERS}
# Heads, captions and notes have the type of the text.
_AS_THE_TEXT = {"font": "font", "font_size": "size", "line_spacing": "spacing"}


# ------------------------------------------------------- does a value fit a rule
def allows(rule: Rule, value) -> bool:
    """Whether a report with ``value`` does what the rule says."""
    said = rule.value
    if said is None or value is None:
        return False
    if KINDS[rule.kind].value == NUMBER:
        if rule.relation == ONE_OF:
            return any(_near(value, one) for one in said)
        if rule.relation == NOT:
            return not _near(value, said)
        low, high = _ends(rule)
        return low - 0.05 <= value <= high + 0.05
    named = said if isinstance(said, list) else [said]
    return (value in named) != (rule.relation == NOT)


def _near(one, other) -> bool:
    return abs(one - other) <= 0.05


def _ends(rule: Rule) -> tuple[float, float]:
    said = rule.value
    if rule.relation == BETWEEN:
        return said[0], said[1]
    return (-math.inf if rule.relation == AT_MOST else said,
            math.inf if rule.relation == AT_LEAST else said)


def agree(one: Rule, other: Rule) -> bool:
    """Whether one report can follow both. Rules without a value agree: their
    words are for a person to compare."""
    if one.value is None or other.value is None or KINDS[one.kind].value not in (NUMBER, CHOICE, NAMES):
        return True
    if KINDS[one.kind].value == NUMBER:
        lists = [rule for rule in (one, other) if rule.relation == ONE_OF]
        if lists:
            rest = other if lists[0] is one else one
            return any(allows(rest, value) for value in lists[0].value)
        if NOT in (one.relation, other.relation):
            banned, rest = (one, other) if one.relation == NOT else (other, one)
            return rest.relation != IS or not _near(rest.value, banned.value)
        (a, b), (c, d) = _ends(one), _ends(other)
        return max(a, c) <= min(b, d) + 0.05
    names = [set(rule.value if isinstance(rule.value, list) else [rule.value]) for rule in (one, other)]
    bans = [rule.relation == NOT for rule in (one, other)]
    if all(bans):
        return True
    if any(bans):
        return bool(names[bans.index(False)] - names[bans.index(True)])
    return bool(names[0] & names[1])


# ------------------------------------------------------------- contradictions
@dataclass
class Conflict:
    """Rules about the same thing that no report can follow all at once."""

    kind: str
    place: str
    rules: list[Rule]
    decision: Decision | None = None        # the last one about this
    open: bool = True                       # none, or made when the rules said something else

    @property
    def key(self) -> str:
        return f"{self.kind}/{self.place}"

    @property
    def seen(self) -> str:
        return digest(sorted([rule.id, rule.content()] for rule in self.rules))

    @property
    def chosen(self) -> Rule | None:
        return None if self.open else next(
            (rule for rule in self.rules if rule.id == self.decision.chosen), None)


# "May be 10 pt" and "for example 12 pt" forbid nothing, and a rule with a
# condition holds beside the one it is an exception to.
_NOT_BINDING = (OPTIONAL, EXAMPLE, CONDITIONAL)


def _same_works(one: Rule, other: Rule) -> bool:
    return not one.works or not other.works or bool(set(one.works) & set(other.works))


def _against(rules: list[Rule]) -> set[str]:
    """The rules that contradict another one. A long document can say a thing
    a thousand times: what is said is compared once, and two that contradict
    something already are not compared again."""
    same: dict[tuple, list[Rule]] = {}
    for rule in rules:
        same.setdefault((tuple(sorted(rule.works)), rule.relation, str(rule.value)), []).append(rule)
    ones, against = [group[0] for group in same.values()], set()
    for place, one in enumerate(ones):
        for other in ones[place + 1:]:
            if not (one.id in against and other.id in against) and _same_works(one, other) and not agree(one, other):
                against |= {one.id, other.id}
    return {rule.id for group in same.values() if group[0].id in against for rule in group}


def conflicts(profile: Profile) -> list[Conflict]:
    """Every contradiction between rules that were not rejected: one nobody
    has looked at yet can be the right one."""
    groups: dict[tuple, list[Rule]] = {}
    for rule in profile.active:
        if rule.state != REJECTED and rule.strength not in _NOT_BINDING and rule.value is not None:
            place = "whole" if rule.kind == "decimals" else rule.place
            groups.setdefault((rule.kind, place), []).append(rule)
    found = []
    for (kind, place), rules in groups.items():
        if against := _against(rules):
            conflict = Conflict(kind, place, [rule for rule in rules if rule.id in against])
            conflict.decision = next((d for d in reversed(profile.decisions)
                                      if d.about == conflict.key), None)
            conflict.open = conflict.decision is None or conflict.decision.seen != conflict.seen \
                or conflict.decision.chosen not in against
            found.append(conflict)
    order = list(KINDS)
    return sorted(found, key=lambda c: (order.index(c.kind), c.place))


def settle(profile: Profile, conflict: Conflict, rule_id: str, reason: str) -> None:
    """The researcher chooses one of the rules, with every one of them in
    view, and says why. The chosen rule is confirmed by it; the others keep
    their state and are not used while the choice holds."""
    chosen = next((rule for rule in conflict.rules if rule.id == rule_id), None)
    reason = plain(reason, 1_000).strip()
    if chosen is None or not reason:
        raise RequirementError("reason" if chosen is not None else "rule")
    chosen.decide(CONFIRMED)
    profile.decisions.append(Decision(about=conflict.key, between=[r.id for r in conflict.rules],
                                      seen=conflict.seen, chosen=rule_id, reason=reason, at=now()))


def reopen(profile: Profile, conflict: Conflict) -> None:
    """The question is open again; the earlier answers stay in the history."""
    if conflict.decision is not None:
        profile.decisions.append(Decision(about=conflict.key, between=[r.id for r in conflict.rules]))


def usable(profile: Profile) -> list[Rule]:
    """The confirmed rules a report may follow: no example, none that is part
    of an open contradiction, none that lost a settled one."""
    held = {rule.id for conflict in conflicts(profile) for rule in conflict.rules
            if conflict.chosen is not rule}
    return [rule for rule in profile.active if rule.state == CONFIRMED and rule.id not in held
            and rule.strength != EXAMPLE]


# --------------------------------------------------- what the program can do with it
@dataclass(frozen=True)
class Support:
    """``status`` is one of SUPPORTS, ``why`` the key of a text about it with
    its ``values``; ``setting`` the one of SETTINGS that a rule fills in."""

    status: str
    why: str = ""
    values: dict = field(default_factory=dict)
    setting: str = ""


def current(report, language: str) -> dict[str, Any]:
    """The settings a report has now, in the words of the rules."""
    layout = report.layout
    return {"font": layout.font, "size": layout.size, "spacing": layout.spacing, "align": layout.align,
            "indent": layout.indent, **{f"margin_{side}": getattr(layout, side) for side in rl.SIDES},
            "page_number": layout.page_number, "figure_title": layout.figure_title,
            "grey": "black_and_white" if report.grey else "colour",
            "numbers": report.numbers or usual(language),
            "decimals": 3 if report.decimals == CALCULATED else 2}


def best(setting: str, rules: list[Rule], now_: Any) -> Any:
    """The value of the setting that follows every rule: the one it has, if
    that does; else what the rules name; None when the program has none."""
    def fits(value) -> bool:
        if setting in OPTIONS and value not in OPTIONS[setting]:
            return False
        if setting in ENDS and not ENDS[setting][0] <= value <= ENDS[setting][1]:
            return False
        return all(allows(rule, value) for rule in rules)

    if fits(now_):
        return now_
    named = []
    for rule in rules:
        if rule.relation == IS and not isinstance(rule.value, list):
            named.insert(0, rule.value)
        elif rule.relation != NOT:
            named += rule.value if isinstance(rule.value, list) else [rule.value]
    more = list(OPTIONS.get(setting, ()))
    if setting in ("size", "spacing", "decimals"):
        more.sort(key=lambda value: abs(value - now_))
    return next((value for value in (*named, *more) if fits(value)), None)


def support(rule: Rule, report, language: str) -> Support:
    """What the program does with a rule, for a report with these settings."""
    kind, now_ = KINDS[rule.kind], current(report, language)
    if rule.value is not None and (setting := _SETTING_OF.get((rule.kind, rule.place))):
        if best(setting, [rule], now_[setting]) is None:
            return Support(UNSUPPORTED, "values", {"setting": setting}, setting)
        return Support(SETTING, setting=setting)
    if rule.kind == "software":
        return Support(ALWAYS, "always")
    if rule.value is None or kind.value not in (NUMBER, CHOICE, NAMES):
        return Support(CHECK)
    if rule.kind == "leading_zero":             # part of the notation of numbers
        has = "yes" if now_["numbers"] == COMMA else "no"
        return Support(ALWAYS, "always") if allows(rule, has) else Support(UNSUPPORTED, f"zero_{has}")
    if (fixed := _FIXED.get((rule.kind, rule.place))) is not None:
        return Support(ALWAYS, "always") if allows(rule, fixed) else \
            Support(UNSUPPORTED, "fixed", {"value": fixed})
    if rule.kind in _AS_THE_TEXT and rule.place in ("headings", "captions", "footnotes"):
        has = now_[_AS_THE_TEXT[rule.kind]]
        return Support(ALWAYS, "as_text") if allows(rule, has) else \
            Support(UNSUPPORTED, "as_text_only", {"value": has})
    if (rule.kind, rule.place) == ("font_size", "tables"):
        return Support(CHECK, "table_size")
    return Support(CHECK)


# ------------------------------------------------------------------- the preview
@dataclass(frozen=True)
class Change:
    """One setting of the report beside what the confirmed rules ask for.
    ``ticked``: offered as chosen, because the guide requires or recommends
    it; what it only allows waits for the researcher."""

    setting: str
    now: Any
    then: Any
    rules: tuple[Rule, ...]
    ticked: bool

    @property
    def same(self) -> bool:
        return self.now == self.then


def changes(profile: Profile, report, language: str) -> list[Change]:
    """Every setting that confirmed rules speak about, in the order of
    SETTINGS, also those the report has already."""
    has, about = current(report, language), {}
    for rule in usable(profile):
        if (found := support(rule, report, language)).status == SETTING:
            about.setdefault(found.setting, []).append(rule)
    listed = []
    for setting in SETTINGS:
        if not (rules := about.get(setting)):
            continue
        binding = [rule for rule in rules if rule.strength not in _NOT_BINDING] or rules
        then = best(setting, binding, has[setting])
        if then is not None:
            listed.append(Change(setting, has[setting], then, tuple(rules),
                                 any(rule.strength in (REQUIRED, RECOMMENDED) for rule in binding)))
    return listed


def with_changes(report, chosen: list[Change], language: str) -> dict:
    """The arguments of ``ResearchSession.update_report`` for these changes.
    What nobody chose stays as it is."""
    from dataclasses import replace

    layout, values = {}, {}
    for change in chosen:
        name, value = change.setting, change.then
        if name == "grey":
            values["grey"] = value == "black_and_white"
        elif name == "numbers":
            values["numbers"] = None if value == usual(language) else value
        elif name == "decimals":
            values["decimals"] = CALCULATED if value == 3 else None
        elif name in ("size", "font", "align", "page_number", "figure_title"):
            layout[name] = value
        else:
            layout[name.removeprefix("margin_")] = float(value)
    if layout:
        values["layout"] = replace(report.layout, **layout)
    return values


def follows(rule: Rule, report, language: str) -> bool:
    """Whether the report has now what a rule for a setting asks for."""
    found = support(rule, report, language)
    return found.status == SETTING and allows(rule, current(report, language)[found.setting])


# ------------------------------------------------------ the copy in a project
def snapshot(profile: Profile, chosen: list[Change]) -> dict:
    """What a project keeps of a profile applied to its report: the version,
    every confirmed rule with its words and place, their documents, the
    settled contradictions and what was changed. The project needs nothing
    else to show and to repeat it, whatever happens to the profile later."""
    number = profile.freeze()
    confirmed = [rule for rule in profile.active if rule.state == CONFIRMED]
    used = {rule.source for rule in confirmed}
    data = profile.to_dict()
    ids = {rule.id for rule in confirmed}
    return {**{name: data[name] for name in ("id", "name", "about", "based_on", "created_at", "saved_at")},
            "version": number, "fingerprint": profile.fingerprint(), "applied_at": now(),
            "sources": [source for source in data["sources"] if source["id"] in used],
            "rules": [rule for rule in data["rules"] if rule["id"] in ids],
            "decisions": data["decisions"], "counts": profile.counts(),
            "open": [conflict.key for conflict in conflicts(profile) if conflict.open],
            "changes": [{"setting": c.setting, "from": c.now, "to": c.then,
                         "rules": [rule.id for rule in c.rules]} for c in chosen]}
