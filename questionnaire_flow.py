"""From the questions and the way they are shown to a list of screens (docs D57,
S1). The page for participants does the same in ``respondent/flow.mjs``;
``tests/test_questionnaire_flow.py`` holds the two equal on random
questionnaires, as the rules are held equal.

A way of showing decides how many questions stand on a screen and how their
answers are drawn. It never leaves one out, never changes the order, and knows
nothing of answers: which questions a person is asked is the business of
``survey_rules``.
"""

from __future__ import annotations

from dataclasses import dataclass

RATING = {"likert5", "likert7", "rating_scale"}
LONG = 10                        # so many neighbours with the same answers: compact is proposed


@dataclass(frozen=True)
class Block:
    """Neighbours of one section on one page, as they were written."""

    page: int
    section: str
    items: tuple

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(q["key"] for q in self.items)


@dataclass(frozen=True)
class Screen:
    way: str
    page: int
    items: tuple

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(q["key"] for q in self.items)


@dataclass(frozen=True)
class Group:
    """Questions of a screen that are drawn together; ``scale``: with the
    same answers, side by side under one head."""

    scale: bool
    items: tuple

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(q["key"] for q in self.items)


def blocks(questions) -> list[Block]:
    found: list[list] = []
    for q in questions:
        name = q.get("page") or 1, q.get("section") or ""
        if not found or found[-1][0] != name:
            found.append([name, []])
        found[-1][1].append(q)
    return [Block(*name, tuple(items)) for name, items in found]


def screens(questions, presentation: dict) -> list[Screen]:
    """All screens, whoever answers. ``presentation``: as
    ``questionnaire_presentation.checked`` gives it."""
    found: list[Screen] = []
    for block in blocks(questions):
        way = presentation["sections"].get(block.keys[0], presentation["way"])
        if way == "single":
            found += [Screen(way, block.page, (q,)) for q in block.items]
        elif way == "classic" and found and (found[-1].way, found[-1].page) == (way, block.page):
            found[-1] = Screen(way, block.page, (*found[-1].items, *block.items))
        else:
            found.append(Screen(way, block.page, block.items))
    return found


def open_places(all_screens: list[Screen], asked) -> list[int]:
    """The places of the screens that ask this person something."""
    return [place for place, screen in enumerate(all_screens) if any(key in asked for key in screen.keys)]


def _answers(q: dict):
    """What makes two scales the same to a reader: codes, words and reasons."""
    if q["kind"] not in RATING:
        return None
    return (q["kind"] == "rating_scale" or int(q["kind"][-1]), tuple(sorted((q.get("value_labels") or {}).items())),
            q.get("min_label") or "", q.get("max_label") or "", tuple((q.get("missing_options") or {}).items()))


def groups(screen: Screen) -> list[Group]:
    """In the compact way two or more neighbours with the same answers stand
    under one head; everything else stands alone."""
    if screen.way != "compact":
        return [Group(False, (q,)) for q in screen.items]
    runs: list[list] = []
    for q in screen.items:
        same = _answers(q)
        if not runs or same is None or runs[-1][0] != same:
            runs.append([same, []])
        runs[-1][1].append(q)
    return [Group(len(items) > 1, tuple(items)) for _, items in runs]


def goes_on(screen: Screen) -> bool:
    """Whether an answer ends this screen, so that the next one can come by
    itself: one question with one answer to choose."""
    return screen.way == "single" and screen.items[0]["kind"] in {*RATING, "single_choice", "yes_no"}


def proposed(questions) -> dict[str, str]:
    """Sections for which the program proposes another way, by their first
    question. It proposes; the researcher chooses."""
    found = {}
    for block in blocks(questions):
        runs = groups(Screen("compact", block.page, block.items))
        if max((len(run.items) for run in runs if run.scale), default=0) >= LONG:
            found[block.keys[0]] = "compact"
    return found


__all__ = ["Block", "Group", "LONG", "Screen", "blocks", "goes_on", "groups", "open_places", "proposed", "screens"]
