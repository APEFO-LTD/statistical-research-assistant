"""A rule in the words of the interface (docs D54).

*Left margin: at least 25 mm*, *Type size (headings): 14 pt*: what the program
understood, beside the document's own sentence, which is never translated or
shortened. ``t`` is the interface's text function (``Ui.t``).
"""

from __future__ import annotations

from requirement_apply import ALWAYS, ENDS, OPTIONS, SETTING, UNSUPPORTED, Support, current
from requirement_rules import BETWEEN, IS, KINDS, NAMES, NUMBER, ONE_OF, PARTS, WORDS, Rule

_UNITS = {"size": "pt", "spacing": "lines", "indent": "mm", "decimals": "decimals",
          **{f"margin_{side}": "mm" for side in ("left", "right", "top", "bottom")}}
_KIND_OF = {"size": "font_size", "spacing": "line_spacing", "align": "alignment", "indent": "first_line",
            "grey": "figure_colours", "numbers": "decimal_mark"}


def number(value, language: str) -> str:
    """1.5 as a person writes it: ``1,5`` in Latvian and Russian."""
    text = f"{value:,}".replace(",", "\u00a0") if isinstance(value, int) and value >= 10_000 else f"{value:g}"
    return text if language == "en" else text.replace(".", ",")


def _several(texts: list[str], t) -> str:
    """"Arial, Calibri or Cambria"; "1; 1,15; 1,5 vai 2"."""
    if len(texts) < 2:
        return "".join(texts)
    between = "; " if any("," in text for text in texts) else ", "
    return t("req.or", first=between.join(texts[:-1]), second=texts[-1])


def _one(kind, value, t, language: str) -> str:
    if kind.value == NUMBER:
        return t(f"req.unit.{kind.unit}", n=number(value, language))
    return value if kind.value == NAMES else t(f"req.value.{value}")


def value_text(rule: Rule, t, language: str) -> str:
    """The value with its unit and relation; "" for a rule without one."""
    kind, value = KINDS[rule.kind], rule.value
    if value is None or kind.value == WORDS:
        return ""
    if kind.value == PARTS:
        return ", ".join(t(f"req.part.{part}") for part in value)
    if rule.relation == BETWEEN:
        low, high = (number(end, language) for end in value)
        return t(f"req.unit.{kind.unit}", n=f"{low}–{high}")
    if isinstance(value, list):
        text = _several([_one(kind, one, t, language) for one in value], t)
        return text if rule.relation in (IS, ONE_OF) else t(f"req.relation.{rule.relation}", value=text)
    return t(f"req.relation.{rule.relation}", value=_one(kind, value, t, language))


def name(rule: Rule, t) -> str:
    """What the rule is about: ``Type size (headings)``, ``Length (master's
    thesis)``. The place is left out where there is only one."""
    kind = KINDS[rule.kind]
    about = [t(f"req.place.{rule.place}")] if len(kind.places) > 1 and rule.place != "whole" else []
    about += [t(f"req.work.{work}") for work in rule.works]
    return t(f"req.kind.{rule.kind}") + (f" ({', '.join(about)})" if about else "")


def describe(rule: Rule, t, language: str) -> str:
    value = value_text(rule, t, language)
    return f"{name(rule, t)}: {value}" if value else name(rule, t)


def setting_name(setting: str, t) -> str:
    return t(f"req.kind.{_KIND_OF.get(setting, setting)}")


def setting_value(setting: str, value, t, language: str) -> str:
    if setting in _UNITS:
        return t(f"req.unit.{_UNITS[setting]}", n=number(value, language))
    return value if setting == "font" else t(f"req.value.{value}")


def possible(setting: str, t, language: str) -> str:
    """The values a report can have for a setting."""
    if setting in ENDS:
        low, high = (setting_value(setting, end, t, language) for end in ENDS[setting])
        return t("req.why.range", low=low, high=high)
    return _several([setting_value(setting, value, t, language) for value in OPTIONS[setting]], t)


def why(found: Support, rule: Rule, report, report_language: str, t, language: str) -> str:
    """What the program does with a rule, in a sentence or two."""
    if found.status == SETTING:
        now = current(report, report_language)[found.setting]
        return t("req.why.setting", now=setting_value(found.setting, now, t, language))
    if found.why == "values":
        return t("req.why.values", values=possible(found.setting, t, language))
    if found.why in ("fixed", "as_text_only"):
        kind, value = KINDS[rule.kind], found.values["value"]
        return t(f"req.why.{found.why}", value=_one(kind, value, t, language))
    if found.status in (ALWAYS, UNSUPPORTED):
        return t(f"req.why.{found.why}")
    return t(f"req.why.{found.why or 'check'}")


def page_ranges(pages) -> str:
    """``1–3, 5``."""
    found: list[list[int]] = []
    for page in sorted(set(pages)):
        if found and page == found[-1][1] + 1:
            found[-1][1] = page
        else:
            found.append([page, page])
    return ", ".join(f"{a}" if a == b else f"{a}–{b}" for a, b in found)


def where_text(place: dict, t) -> str:
    """The page of a document, or the heading over the sentence."""
    parts = [t("handbook.page_ref", page=place["page"])] if place.get("page") else []
    heading = place.get("heading", "").rsplit(" / ", 1)[-1]
    if heading:
        parts.append(f"“{heading[:80]}”" if parts else heading[:120])
    return ", ".join(parts)


__all__ = ["describe", "name", "number", "page_ranges", "possible", "setting_name", "setting_value",
           "value_text", "where_text", "why"]
