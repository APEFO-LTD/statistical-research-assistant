"""Several questions of a draft at once (docs D53).

What the builder does with the questions that the researcher has chosen in
its list: one answer scale for all of them, the name of the scale they belong
to, reverse-keyed or not, another page, a copy, or out. Every function changes
the draft it is given and says what it did; the page keeps the draft from
before, so that each of them can be undone. A published version is another
file and is not touched.

A rule that is broken by such a change is not repaired in silence:
``questionnaire_logic.problems`` names it. Only the rules about a question
that is deleted go with it, and those questions are returned.
"""

from __future__ import annotations

import copy
from typing import Callable, Iterable, NamedTuple

from questionnaire_logic import RATING


def rating(draft: list[dict], chosen: Iterable[int]) -> list[int]:
    """Those of the chosen questions that are answered on a scale."""
    return [i for i in sorted(chosen) if draft[i].get("kind") in RATING]


def _put(draft: list[dict], places: list[int], **values) -> int:
    """How many questions these values changed."""
    changed = 0
    for i in places:
        before = {name: draft[i].get(name) for name in values}
        draft[i].update(copy.deepcopy(values))
        changed += before != values
    return changed


def set_scale(draft: list[dict], chosen: Iterable[int], spec: dict) -> int:
    """The codes and labels of ``spec`` for the chosen rating questions.
    Questions of another kind stay as they are."""
    return _put(draft, rating(draft, chosen), kind=spec["kind"],
                value_labels=dict(spec["value_labels"]))


def set_scale_name(draft: list[dict], chosen: Iterable[int], name: str) -> int:
    return _put(draft, rating(draft, chosen), scale_id=name.strip())


def set_reverse(draft: list[dict], chosen: Iterable[int], reverse: bool) -> int:
    return _put(draft, rating(draft, chosen), reverse_scored=bool(reverse))


def pages(draft: list[dict]) -> dict[int, str]:
    """{number of a page: its title}"""
    found: dict[int, str] = {}
    for q in draft:
        found.setdefault(q.get("page", 1), q.get("page_title") or "")
    return found


def settle_pages(draft: list[dict]) -> None:
    """The pages follow one another from 1, also when one became empty."""
    numbers: dict[int, int] = {}
    for q in draft:
        numbers.setdefault(q.get("page", 1), len(numbers) + 1)
    if any(old != new for old, new in numbers.items()):
        for q in draft:
            q["page"] = numbers[q.get("page", 1)]


def _on_page(question: dict, page: int, title: str) -> None:
    question["page"] = page
    if title or question.get("page_title"):
        question["page_title"] = title


def to_page(draft: list[dict], chosen: Iterable[int], page: int | None) -> set[int]:
    """The chosen questions, in their order, at the end of ``page`` (None: of
    a new page after the last one). They keep their sections. Returns their
    new places."""
    chosen = set(chosen)
    moving = [q for i, q in enumerate(draft) if i in chosen]
    rest = [q for i, q in enumerate(draft) if i not in chosen]
    titles = pages(draft)
    if page is None:
        page, title, place = max(titles, default=0) + 1, "", len(rest)
    else:
        title = titles.get(page, "")
        place = sum(q.get("page", 1) <= page for q in rest)
    for q in moving:
        _on_page(q, page, title)
    draft[:] = [*rest[:place], *moving, *rest[place:]]
    settle_pages(draft)
    return set(range(place, place + len(moving)))


def duplicate(draft: list[dict], chosen: Iterable[int],
              new_name: Callable[[str], str]) -> set[int]:
    """Copies of the chosen questions after the last one of them, on its page.
    ``new_name``: a name that no question of the draft has. A rule among the
    chosen questions holds among their copies. Returns the places of the
    copies."""
    chosen = sorted(chosen)
    if not chosen:
        return set()
    last, names = draft[chosen[-1]], {}
    first = place = chosen[-1] + 1
    for i in chosen:
        made = copy.deepcopy(draft[i])
        old = str(made.get("key") or "q")
        made["key"] = names[old] = new_name(old)
        _on_page(made, last.get("page", 1), last.get("page_title") or "")
        rule = made.get("condition")
        if rule and rule.get("question") in names:
            rule["question"] = names[rule["question"]]
        draft.insert(place, made)
        place += 1
    return set(range(first, place))


def delete(draft: list[dict], chosen: Iterable[int]) -> list[int]:
    """Take the chosen questions out. Returns the questions that had a rule
    about one of them and are shown to everyone now."""
    chosen = set(chosen)
    gone = {q.get("key") for i, q in enumerate(draft) if i in chosen}
    draft[:] = [q for i, q in enumerate(draft) if i not in chosen]
    gone -= {q.get("key") for q in draft}
    freed = [i for i, q in enumerate(draft)
             if (q.get("condition") or {}).get("question") in gone]
    for i in freed:
        draft[i].pop("condition")
    settle_pages(draft)
    return freed


class Scale(NamedTuple):
    """A scale of the questionnaire: its name, its questions and those of
    them that are reverse-keyed (places in the draft)."""

    name: str
    questions: list[int]
    reverse: list[int]


def scales(draft: list[dict]) -> list[Scale]:
    """What the scales are made of, for a look at all of them: a reverse-keyed
    item that was not marked turns a scale around without a word."""
    found: dict[str, Scale] = {}
    for i in rating(draft, range(len(draft))):
        name = str(draft[i].get("scale_id") or "")
        scale = found.setdefault(name, Scale(name, [], []))
        scale.questions.append(i)
        if draft[i].get("reverse_scored"):
            scale.reverse.append(i)
    return [scale for scale in found.values() if scale.name or scale.reverse]


def numbers(places: Iterable[int]) -> str:
    """The places as the list numbers them, neighbours as a range: "1–4, 9"."""
    runs: list[list[int]] = []
    for i in sorted(places):
        if runs and runs[-1][1] == i - 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    return ", ".join(str(a + 1) if a == b else f"{a + 1}, {b + 1}" if b == a + 1
                     else f"{a + 1}–{b + 1}" for a, b in runs)
