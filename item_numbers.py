"""Item numbers that a font or a scan has spoiled (docs D50).

A questionnaire is read by its numbers. Two things happen to them:

* the number can still be told: ``l4.``, ``1 4.`` or ``14`` without its full
  stop stands between items 13 and 15. It is taken for the number its place
  gives it, with a note for the researcher (:func:`restore_numbers`);
* the number cannot be read at all. The numbers after it show that the form
  goes on (:func:`running_on`), and what stands in its place is kept as text
  for that item (:func:`unread_items`). Nothing is made an item of its own
  without a number: the researcher adds it.

A number inside a wrapped line ("14 days before today") and the letter of an
answer ("B) now and then") are no item numbers: only the next number of the
sequence counts, and only when the numbers around it agree.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Callable, Iterable

# How many numbers in a row may be unreadable before a form is given up.
MAX_UNREAD = 10
_LOOK_AHEAD = 40            # marks after a spoiled one, among which its follower stands

_DIGIT = r"[0-9lI|OoSBZ]"
_NUMBER = rf"{_DIGIT}(?:\s?{_DIGIT}){{0,2}}"
_WORDS = r"(?P<text>\S.*)$"
_WITH_STOP = re.compile(rf"^\s*(?P<mark>(?P<number>{_NUMBER})\s*[.):,])\s*{_WORDS}")
_WITHOUT_STOP = re.compile(rf"^\s*(?P<mark>(?P<number>{_DIGIT}{{1,3}}))\s+{_WORDS}")
_LIKE_DIGITS = str.maketrans("lI|OoSBZ", "11100582")
_PRINTED = re.compile(r"^[\s_]*\*?\s*(\d{1,3})(?:\s*[.):]|(?=\s{2,}))\s*\S")
_WORD = re.compile(r"[^\W\d_]{3}")
_ALONE = re.compile(r"^\s*(\d{1,3})\s*[.)]\s*$")
_BOXES = re.compile(r"(?:\s*[□☐◯○●◻▢])+\s*$")
_FIRST_LETTER = re.compile(r"[^\W\d_]")


@dataclass(frozen=True)
class Mark:
    """What stands before a statement and looks like a number."""

    value: int
    printed: str            # as the document has it: "l4."
    text: str               # the statement after it
    has_stop: bool
    has_digit: bool


@dataclass(frozen=True)
class UnreadItem:
    """What the source has where the number of an item cannot be read."""

    number: int             # the number that is missing there
    page: int
    text: str               # the statement, without its mark and answer cells
    printed: str            # its first line, as the document has it


class RenumberedLine(str):
    """An item line whose number was told from its place in the sequence."""

    printed: str            # the line as the document has it
    mark: str               # what stands there for the number

    def __new__(cls, mark: Mark, printed: str):
        line = super().__new__(cls, f"{mark.value}. {mark.text}")
        line.printed, line.mark = printed, mark.printed
        return line


def spoiled_number(line: str) -> Mark | None:
    """The mark before a statement that can be a spoiled number, or None."""
    match = _WITH_STOP.match(line)
    has_stop = match is not None
    if match is None or not _WORD.search(match["text"]):
        match, has_stop = _WITHOUT_STOP.match(line), False
    if match is None or not _WORD.search(match["text"]):
        return None
    number = re.sub(r"\s", "", match["number"])
    has_digit = any(char.isdigit() for char in number)
    if not has_digit and not (has_stop and len(number) > 1 and set(number) <= set("lI|")):
        return None                         # "I laugh often", "B) now and then"
    value = int(number.translate(_LIKE_DIGITS))
    if value < 2:
        return None
    return Mark(value, match["mark"].strip(), match["text"].strip(), has_stop, has_digit)


def _printed_number(line, is_reference: Callable[[str], bool]) -> int | None:
    number = getattr(getattr(line, "item", line), "number", None)
    if number is not None:                  # a row that arrives with its number
        return number
    match = _PRINTED.match(line)
    return int(match[1]) if match and not is_reference(line) else None


def item_positions(lines: Iterable[tuple[int, str]], *,
                   is_reference: Callable[[str], bool]) -> list[tuple[int, int]]:
    """(position, number) of every numbered line."""
    found = ((position, _printed_number(line, is_reference))
             for position, (_, line) in enumerate(lines))
    return [(position, number) for position, number in found if number is not None]


def numbers_with_text(lines: Iterable[tuple[int, str]], *,
                      is_reference: Callable[[str], bool]) -> list[tuple[int, str]]:
    """An item number that has a line of its own, together with the line after
    it: a table that prints its numbers in the middle of the rows gives "10."
    and then the first words of the statement (docs D53). Only a number that
    has its neighbour before or after it in the text; a line that was made
    from a table already stays as it is."""
    lines = list(lines)
    alone: dict[int, int] = {}
    found: list[tuple[int, int]] = []
    for position, (_, line) in enumerate(lines):
        if match := _ALONE.match(line):
            following = lines[position + 1][1] if position + 1 < len(lines) else ""
            if _WORD.search(following) and spoiled_number(following) is None \
                    and _printed_number(following, is_reference) is None:
                alone[position] = int(match[1])
                found.append((position, alone[position]))
        elif (number := _printed_number(line, is_reference)) is not None:
            found.append((position, number))
    joined = set()
    for k, (position, value) in enumerate(found):
        around = [v for _, v in found[max(0, k - 1):k]] + [v - 2 for _, v in found[k + 1:k + 2]]
        if position in alone and value - 1 in around:
            joined.add(position)
    out: list[tuple[int, str]] = []
    for position, (page, line) in enumerate(lines):
        if position - 1 in joined:
            continue
        out.append((page, f"{alone[position]}. {lines[position + 1][1]}") if position in joined
                   else (page, line))
    return out


def restore_numbers(lines: Iterable[tuple[int, str]], *, is_reference: Callable[[str], bool],
                    stated: int | None = None) -> list[tuple[int, str]]:
    """The lines with the numbers that can be told put in their place.

    A spoiled mark is a number only when it is the next one and the one after
    it follows. At the end of a form, where nothing follows, it needs its full
    stop, or the item count the document states (``stated``).
    """
    lines = list(lines)
    found: list[tuple[int, int, Mark | None]] = []
    for position, (_, line) in enumerate(lines):
        number = _printed_number(line, is_reference)
        if number is not None:
            found.append((position, number, None))
            continue
        mark = spoiled_number(line)
        if mark is not None and not is_reference(line):
            found.append((position, mark.value, mark))
    before = None
    for k, (position, value, mark) in enumerate(found):
        if mark is not None:
            after = next((v for _, v, m in found[k + 1:k + 1 + _LOOK_AHEAD]
                          if m is None or v == value + 1), None)
            follows = after == value + 1 or after is None and (
                mark.has_stop and mark.has_digit or stated == value)
            if before is None or before != value - 1 or not follows:
                continue
            page, line = lines[position]
            lines[position] = (page, RenumberedLine(mark, str(line)))
        before = value
    return lines


def running_on(numbers: list[tuple[int, int]], stated: int | None = None) -> dict[int, int]:
    """The numbered lines whose numbers go on after them (in small steps, as
    others can be unreadable too), so that a jump to one of them is a gap in a
    form and not a number in some text."""
    found = {}
    for k, (position, value) in enumerate(numbers):
        steps = [b - a for (_, a), (_, b) in zip(numbers[k:k + 2], numbers[k + 1:k + 3])]
        if all(1 <= step <= 3 for step in steps) and (steps or stated == value):
            found[position] = value
    return found


def starts_anew(line: str) -> bool:
    """Whether a line can be the beginning of a statement: it has a mark, or
    its first letter is a capital one. A wrapped line goes on in small letters."""
    letter = _FIRST_LETTER.search(line)
    return spoiled_number(line) is not None or bool(letter and letter.group().isupper())


def unread_items(numbers: Iterable[int], lines: list[tuple[int, str]],
                 statement: Callable[[str], str]) -> list[UnreadItem]:
    """The lines that stand where ``numbers`` are missing, a statement for
    each number as far as they go; ``statement`` takes the answer cells off."""
    numbers = tuple(numbers)
    starts = [k for k, (_, line) in enumerate(lines) if starts_anew(line)][:len(numbers)]
    found = []
    for number, begin, end in zip(numbers, starts, [*starts[1:], len(lines)]):
        part = [lines[begin], *(line for line in lines[begin + 1:end] if _FIRST_LETTER.search(line[1]))]
        texts = [_BOXES.sub("", statement(line)) for _, line in part]
        mark = spoiled_number(texts[0])
        if mark is not None:
            texts[0] = mark.text
        # The answer cells can stand beside any line of a wrapped statement.
        text = " ".join(_BOXES.sub("", statement(" ".join(texts))).split())
        if _WORD.search(text):
            found.append(UnreadItem(number, part[0][0], text[:300], part[0][1][:300]))
    return found
