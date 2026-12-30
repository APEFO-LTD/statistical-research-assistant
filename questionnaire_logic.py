"""What a questionnaire still needs, question by question, and its rules
(docs D45).

``survey_storage.validate_new`` decides whether a questionnaire can be
published, and stops at the first fault with a sentence in English. The page
needs all of them, each at its question and in the researcher's language, while
the questionnaire is being written. :func:`problems` finds none exactly when
the validator accepts the questionnaire; a test compares the two.

:func:`never_shown` looks at the rules (*Show only when*): a question whose
rule no answer can fulfil is allowed, and nobody would ever see it.
"""

from __future__ import annotations

import math
import re
from typing import NamedTuple

import same_look
from survey_storage import ALLOWED_TYPES, CONDITION_OPS, NAME_PATTERN

RESERVED = {"response_id", "submitted_at", "survey_id"}
CHOICE = {"single_choice", "multiple_choice"}
RATING = {"likert5", "likert7", "rating_scale"}
PARENTS = {"single_choice", "yes_no", "number", *RATING}
SIGNS = {"equals": "=", "not_equals": "≠", "greater": ">", "less": "<"}
TITLE = (3, 120)
DESCRIPTION = 2000
_CODE = re.compile(r"-?(0|[1-9][0-9]*)")


class Problem(NamedTuple):
    """``index``: the question, None for the title and the information."""

    index: int | None
    key: str                    # its text is ``qcheck.<key>``
    values: dict


class Rule(NamedTuple):
    """The question ``index`` is shown only if ``parent`` was answered so."""

    index: int
    parent: int | None          # None: the rule names no earlier question
    operator: str
    value: object


def said(problem: Problem, t) -> str:
    """The sentence of a problem; ``t`` gives the text of a key."""
    values = dict(problem.values)
    if "reason" in values:              # why two answers look the same
        values["reason"] = t(f"qcheck.alike.{values['reason']}")
    return t(f"qcheck.{problem.key}", **values)


def _text(question: dict, name: str) -> str:
    return str(question.get(name) or "").strip()


def problems(questions: list[dict], title: str | None = None,
             description: str = "") -> list[Problem]:
    """Everything that keeps the questionnaire from being published, in the
    order of its questions. ``title`` None: the title is not looked at."""
    found: list[Problem] = []
    if title is not None:
        size = len(title.strip())
        if size < TITLE[0]:
            found.append(Problem(None, "title_short", {"least": TITLE[0]}))
        elif size > TITLE[1]:
            found.append(Problem(None, "title_long", {"most": TITLE[1], "count": size}))
        if len(description.strip()) > DESCRIPTION:
            found.append(Problem(None, "description_long", {
                "most": DESCRIPTION, "count": len(description.strip())}))
    if not questions:
        found.append(Problem(None, "none", {}))
    elif len(questions) > 200:
        found.append(Problem(None, "many", {"count": len(questions), "most": 200}))
    earlier: dict[str, dict] = {}
    page_titles: dict[int, str] = {}
    keys = [_text(q, "key") for q in questions]
    previous = 1
    for index, q in enumerate(questions):
        previous = _check(found, index, q, earlier, page_titles, previous)
        if f"{keys[index]}__missing_reason" in keys and q.get("missing_options"):
            found.append(Problem(index, "missing_key", {"key": f"{keys[index]}__missing_reason"}))
        earlier.setdefault(keys[index], q)
    return found


def _check(found, index: int, q: dict, earlier: dict, page_titles: dict, previous: int) -> int:
    def say(name: str, /, **values) -> None:
        found.append(Problem(index, name, values))

    kind, key = _text(q, "kind"), _text(q, "key")
    page = q.get("page", 1)
    if isinstance(page, bool) or not isinstance(page, int) or not 1 <= page <= 20 or \
            (index == 0 and page != 1) or not previous <= page <= previous + 1:
        say("page_order", page=page)
        page = previous
    if not NAME_PATTERN.fullmatch(key) or key.lower() in RESERVED:
        say("key", key=key)
    elif key in earlier:
        say("key_taken", key=key)
    size = len(_text(q, "prompt"))
    if size < 2:
        say("prompt_short")
    elif size > 300:
        say("prompt_long", count=size, most=300)
    if kind not in ALLOWED_TYPES:
        say("kind", kind=kind)
    _check_choices(say, q, kind)
    if kind == "consent" and not q.get("required"):
        say("consent_required")
    if len(_text(q, "section")) > 80:
        say("section_long", most=80)
    title = _text(q, "page_title")
    if len(title) > 80:
        say("page_title_long", most=80)
    if title:
        if page_titles.get(page, title) != title:
            say("page_title_differs", page=page, title=page_titles[page])
        page_titles.setdefault(page, title)
    _check_scale(say, q, kind)
    for pair in same_look.in_questions([q]):
        if pair.part == "options" and kind in CHOICE or pair.part == "labels" and kind in RATING:
            say(f"{pair.part}_alike", first=pair.first, second=pair.second,
                label=same_look.look(pair.texts[0])[:60], reason=pair.reason)
    condition = q.get("condition")
    if condition:
        _check_rule(say, condition, earlier)
        if kind == "consent":
            say("consent_rule")
    return page


def _check_choices(say, q: dict, kind: str) -> None:
    options = [str(x).strip() for x in q.get("options") or []]
    if kind in CHOICE:
        if not 2 <= len(options) <= 12:
            say("options_count", count=len(options), least=2, most=12)
        if any(not x for x in options):
            say("option_empty")
        long = [x for x in options if len(x) > 120]
        if long:
            say("option_long", option=long[0][:40], most=120)
        twice = [x for x in dict.fromkeys(options) if x and options.count(x) > 1]
        if twice:
            say("option_twice", option=twice[0])
    elif options:
        say("options_extra")
    none = _text(q, "none_option")
    if none and (kind != "multiple_choice" or none not in options):
        say("none_option", option=none)


def _check_scale(say, q: dict, kind: str) -> None:
    scale_id, reverse = _text(q, "scale_id"), q.get("reverse_scored", False)
    if scale_id and not NAME_PATTERN.fullmatch(scale_id):
        say("scale_id", name=scale_id)
    if reverse and kind not in RATING or not isinstance(reverse, bool):
        say("reverse_kind")
    elif reverse and not scale_id:
        say("reverse_scale")
    labels = q.get("value_labels") or {}
    if labels and kind not in RATING:
        say("labels_extra")
    elif kind == "rating_scale":
        if not 2 <= len(labels) <= 11:
            say("codes_count", count=len(labels), least=2, most=11)
        for code in labels:
            if not isinstance(code, str) or not _CODE.fullmatch(code) or \
                    not -100 <= int(code) <= 100:
                say("code", code=code)
    elif labels and set(labels) != {str(n) for n in range(1, int(kind[-1]) + 1)}:
        say("labels_missing", count=kind[-1])
    if kind in RATING:
        texts = [str(x).strip() if isinstance(x, str) else "" for x in labels.values()]
        for code, label in zip(labels, texts):
            if not 1 <= len(label) <= 100:
                say("label", code=code, most=100)
        same = [x for x in dict.fromkeys(texts) if x and texts.count(x) > 1]
        if same:
            say("labels_same", label=same[0])
    missing = q.get("missing_options") or {}
    if missing:
        texts = [str(x).strip() if isinstance(x, str) else "" for x in missing.values()]
        if kind not in RATING or set(missing) - {"DK", "PNA"} or \
                any(not 1 <= len(x) <= 100 for x in texts) or len(set(texts)) != len(texts):
            say("missing_options")
    if any(len(_text(q, name)) > 80 for name in ("min_label", "max_label")):
        say("anchor_long", most=80)


def _check_rule(say, rule: dict, earlier: dict) -> None:
    if not isinstance(rule, dict) or set(rule) != {"question", "operator", "value"}:
        say("rule")
        return
    parent = earlier.get(str(rule["question"]))
    if parent is None:
        say("rule_parent", question=str(rule["question"]))
        return
    kind, operator, value = _text(parent, "kind"), str(rule["operator"]), rule["value"]
    if kind not in PARENTS:
        say("rule_kind", question=str(rule["question"]))
    elif operator not in CONDITION_OPS or \
            kind in {"single_choice", "yes_no"} and operator not in {"equals", "not_equals"}:
        say("rule_operator")
    elif kind in {"single_choice", "yes_no"}:
        if str(value) not in answers_of(parent):
            say("rule_value", value=str(value))
    else:
        number = as_number(value)
        if number is None or kind.startswith("likert") and not 1 <= number <= int(kind[-1]) or \
                kind == "rating_scale" and (not number.is_integer() or str(int(number)) not in
                                            (parent.get("value_labels") or {})):
            say("rule_value", value="" if value is None else str(value))


def as_number(value) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def answers_of(question: dict) -> list[str]:
    """What a respondent can choose, as a rule compares it; empty for a
    question that is answered with a number or a text."""
    kind = question.get("kind")
    if kind == "yes_no":
        return ["Yes", "No"]
    if kind == "single_choice":
        return [str(x).strip() for x in question.get("options") or []]
    if kind == "rating_scale":
        return sorted(question.get("value_labels") or {}, key=lambda code: as_number(code) or 0)
    if kind in RATING:
        return [str(n) for n in range(1, int(kind[-1]) + 1)]
    return []


def rules(questions: list[dict]) -> list[Rule]:
    """Every rule, in the order of the questions."""
    place, found = {}, []
    for index, q in enumerate(questions):
        rule = q.get("condition")
        if rule:
            found.append(Rule(index, place.get(rule.get("question")), rule.get("operator", ""),
                              rule.get("value")))
        place.setdefault(q.get("key"), index)
    return found


def dependants(questions: list[dict], key: str) -> list[int]:
    """The questions whose rule is about the answer to ``key``."""
    return [index for index, q in enumerate(questions)
            if (q.get("condition") or {}).get("question") == key]


def usable(questions: list[dict]) -> list[dict]:
    """The questions as they can be tried while they are written: every one has
    a name of its own, and a rule that cannot be followed yet is left out."""
    wrong = {p.index for p in problems(questions) if p.key.startswith("rule")}
    seen, found = set(), []
    for index, question in enumerate(questions):
        q = {**question}
        if not q.get("key") or q["key"] in seen:
            q["key"] = f"_question_{index + 1}"
        seen.add(q["key"])
        rule = q.pop("condition", None)
        if rule and index not in wrong:
            number = as_number(rule["value"])
            parent = next(p for p in questions if p.get("key") == rule["question"])
            q["condition"] = {**rule, "value": number if parent["kind"] in RATING | {"number"}
                              else str(rule["value"])}
        found.append(q)
    return found


def complete(questions: list[dict]) -> list[dict]:
    """The questions that could be published as they are, for a preview beside
    the writing: one without words or without answers is left out until it has
    them, and so is a rule about it. The order stays, and the pages are counted
    anew."""
    wrong = {p.index for p in problems(questions) if p.index is not None and not p.key.startswith(("rule", "page", "consent_rule"))}
    kept = [q for index, q in enumerate(usable(questions)) if index not in wrong]
    earlier, found, page, last, title = set(), [], 0, None, ""
    for q in kept:
        if (q.get("page") or 1) != last:
            page, last, title = page + 1, q.get("page") or 1, ""
        title = title or str(q.get("page_title") or "")
        found.append({**{k: v for k, v in q.items() if k not in ("condition", "page_title") or k == "condition" and v["question"] in earlier},
                      "page": page, **({"page_title": title} if title else {})})
        earlier.add(q["key"])
    return found


def never_shown(questions: list[dict]) -> dict[int, int | None]:
    """{question: the question that is never shown either and on which it
    depends, or None when no answer fulfils its own rule}."""
    found: dict[int, int | None] = {}
    for rule in rules(questions):
        if rule.parent is None:
            continue
        if rule.parent in found:
            found[rule.index] = rule.parent
        elif not _possible(questions[rule.parent], rule.operator, rule.value):
            found[rule.index] = None
    return found


def _possible(parent: dict, operator: str, value) -> bool:
    """Whether some answer to ``parent`` fulfils the rule."""
    answers = answers_of(parent)
    if parent.get("kind") == "number" or not answers:
        return True                       # any number can be typed
    if parent.get("kind") in {"single_choice", "yes_no"}:
        if operator == "equals":
            return str(value) in answers
        return any(answer != str(value) for answer in answers)
    number = as_number(value)
    if number is None:
        return False
    codes = [float(answer) for answer in answers]
    return any({"equals": code == number, "not_equals": code != number, "greater": code > number,
                "less": code < number}.get(operator, False) for code in codes)
