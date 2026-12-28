"""Item numbers of two levels: 1.1, 1.2, 1.3, 2.1 … (docs D53).

The importer reads a questionnaire by the sequence 1, 2, 3. A list that counts
its items within its parts has none, and was lost or read wrongly ("1. Your
rest" as an item, its items as nothing). :func:`with_levels` gives such a list
the numbers of its order. Every item keeps the number that the source prints
beside it (``source_number``), and the line that names a part ("2. Your rest")
becomes the heading of its items.

Only what counts like such a list is taken: it begins with n.1, goes on with
the next number, and its items wait for an answer or stand under a legend of
answers. Decimals ("1.5 hours"), dates ("12.05."), the sections of a text and
the entries of a bibliography do not, and stay as they were.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Callable, Iterable

from form_parts import PartHeading

MIN_ITEMS = 3
MAX_SKIPPED = 2             # numbers that may be missing between two items
LONGEST_SECTION = 80        # characters of the name of a section

_ITEM = re.compile(
    r"^[\s_]*\*?\s*(\d{1,2})\.(\d{1,2})\s*[.):]?\s+(?P<text>[^\W\d_“\"«(].*|[“\"«(]\s*[^\W\d_].*)$")
_PART = re.compile(r"^[\s_]*\*?\s*(\d{1,2})\s*[.):]?\s+(?P<text>[^\W\d_“\"«(].*)$")
_CELL = re.compile(r"\s*(\d{1,2})\.(\d{1,2})\s*[.):]?\s*\*?\s*$")
_WAITS = re.compile(r"\?\s*$|:\s*$|_{3,}|\.{5,}|[□☐○◯]")


class LevelLine(str):
    """An item of such a list with the number of its order: "5. I sleep well"."""

    number: int
    group: str                      # one list, whatever other lists stand beside it
    printed: str                    # the line as the document has it
    source_number: str              # "2.1"
    notes: tuple[str, ...]

    def __new__(cls, number: int, source_number: str, text: str, printed: str, group: str = "", notes=()):
        line = super().__new__(cls, f"{number}. {text}")
        line.number, line.group, line.printed = number, group, printed
        line.source_number, line.notes = source_number, tuple(notes)
        return line


@dataclass
class _Entry:
    position: int
    part: int
    item: int | None                # None: an item of the first level ("4. Where do you live?")
    text: str


@dataclass
class _List:
    entries: list[_Entry] = field(default_factory=list)
    skipped: int = 0

    def takes(self, part: int, item: int) -> bool:
        """The number can follow those of the list."""
        last = self.entries[-1]
        return part == last.part and 1 <= item - last.item <= 1 + MAX_SKIPPED \
            or last.part < part <= last.part + 5 and item == 1

    @property
    def counts(self) -> bool:
        parts = [entry.part for entry in self.entries]
        return len(parts) >= MIN_ITEMS and max(map(parts.count, parts)) >= 2 \
            and self.skipped <= 0.25 * len(parts)


def _lists(lines, is_reference) -> list[_List]:
    found, current = [], None
    for position, (_, line) in enumerate(lines):
        match = _ITEM.match(line) if isinstance(line, str) else None
        if match is None or is_reference(line) or not re.search(r"[^\W\d_]{2}", match["text"]):
            continue
        entry = _Entry(position, int(match[1]), int(match[2]), match["text"].strip())
        if current is not None and current.takes(entry.part, entry.item):
            last = current.entries[-1]
            current.skipped += entry.part == last.part and entry.item > last.item + 1
            current.entries.append(entry)
        elif entry.item == 1:
            current = _List([entry])
            found.append(current)
        else:
            current = None
    return [x for x in found if x.counts]


def with_levels(lines: Iterable[tuple[int, str]], *, is_reference: Callable[[str], bool],
                has_cells: Callable[[str], bool], explains_answers: Callable[[str], bool]
                ) -> list[tuple[int, str]]:
    """The lines with every such list numbered in its order."""
    lines = list(lines)
    for count, found in enumerate(_lists(lines, is_reference), 1):
        if not _waits_for_answers(lines, found, has_cells, explains_answers):
            continue
        entries, headings = _with_first_level(lines, found)
        number, before = 0, None
        for entry in entries:
            skipped = entry.item - before.item - 1 if (
                before is not None and None not in (before.item, entry.item)
                and entry.part == before.part) else 0
            number, before = number + 1 + skipped, entry
            page, printed = lines[entry.position]
            named = f"{entry.part}.{entry.item}" if entry.item is not None else str(entry.part)
            heading = headings.get(entry.part) if entry.item == 1 else None
            notes = (long_heading(heading[1]),) if heading and len(heading[1]) > LONGEST_SECTION else ()
            lines[entry.position] = (page, LevelLine(
                number, named, entry.text, str(printed), f"levels-{count}", notes))
        for position, text in headings.values():
            lines[position] = (lines[position][0], PartHeading(text))
    return lines


def _waits_for_answers(lines, found: _List, has_cells, explains_answers) -> bool:
    """Its items ask, or have cells; or a legend of answers stands above them."""
    positions = [entry.position for entry in found.entries]
    asked = 0
    for start, end in zip(positions, [*positions[1:], len(lines)]):
        for k in range(start, min(end, start + 6)):
            line = str(lines[k][1])
            if k > start and _PART.match(line):
                break                       # what stands under the next number is not its own
            if has_cells(line) or _WAITS.search(line):
                asked += 1
                break
    above = lines[max(0, positions[0] - 15):positions[-1]]
    return asked >= 0.3 * len(positions) or any(explains_answers(str(line)) for _, line in above)


def _with_first_level(lines, found: _List) -> tuple[list[_Entry], dict[int, tuple[int, str]]]:
    """The items in their order, with those of the first level between the
    parts ("2. Do you work?"), and the lines that name the parts:
    ``{part: (position, text)}``."""
    parts = {entry.part for entry in found.entries}
    first, last = found.entries[0].position, found.entries[-1].position
    taken = {entry.position for entry in found.entries}
    entries, headings = list(found.entries), {}
    expected = found.entries[0].part
    # The name of the first part stands above its first item.
    for position in range(max(0, first - 6), len(lines)):
        line = lines[position][1]
        match = _PART.match(line) if type(line) is str or hasattr(line, "table") else None
        if position in taken:
            entry = next(x for x in found.entries if x.position == position)
            expected = max(expected, entry.part + 1)
            continue
        if match is None:
            continue
        part, text = int(match[1]), match["text"].strip()
        if part in parts:
            opens = next(x.position for x in found.entries if x.part == part)
            if part not in headings and position < opens and not any(
                    position < x.position < opens for x in found.entries):
                headings[part] = (position, " ".join(line.split()))
        elif first < position and part == expected and (position < last or _WAITS.search(text)):
            entries.append(_Entry(position, part, None, text))
            expected += 1
    return sorted(entries, key=lambda x: x.position), headings


def level_cell(text: str) -> str | None:
    """"2.1" when the cell of a table holds the number of such an item."""
    match = _CELL.fullmatch(text)
    return f"{int(match[1])}.{int(match[2])}" if match else None


def level_text(text: str) -> tuple[str, str] | None:
    """``("2.1", "I sleep well")`` of "2.1. I sleep well"."""
    match = _ITEM.match(" ".join(text.split()))
    return (f"{int(match[1])}.{int(match[2])}", match["text"].strip()) if match else None


def counts_up(numbers: Iterable[str]) -> bool:
    """These numbers are those of one list, in its order."""
    found = _List()
    for text in numbers:
        part, item = map(int, text.split("."))
        if not found.entries:
            if item != 1:
                return False
        elif not found.takes(part, item):
            return False
        else:
            found.skipped += part == found.entries[-1].part and item > found.entries[-1].item + 1
        found.entries.append(_Entry(len(found.entries), part, item, ""))
    return found.counts


def in_order(numbers: Iterable[str]) -> list[int]:
    """1, 2, 3 … for "1.1", "1.2", "2.1"; a number that is left out keeps its place."""
    out: list[int] = []
    before = None
    for text in numbers:
        part, item = map(int, text.split("."))
        skipped = item - before[1] - 1 if before is not None and before[0] == part else 0
        out.append((out[-1] if out else 0) + 1 + max(0, skipped))
        before = (part, item)
    return out


def numbered_in_levels(first: str, last: str) -> str:
    """The note of a form whose source numbers its items in two levels."""
    return (f"The source numbers its items in two levels ({first} to {last}); they are counted in "
            "their order here, and each keeps the number of the source.")


def shown_number(row) -> str:
    """The number of an item as the source prints it."""
    return row.source_number or str(row.number)


def missing_name(rows, number: int) -> str:
    """The number that the source has for a missing item: "1.3" after "1.2"."""
    before = max((row for row in rows if row.number < number), key=lambda row: row.number, default=None)
    if before is None or "." not in before.source_number:
        return str(number)
    part, item = before.source_number.split(".")
    return f"{part}.{int(item) + number - before.number}"


def long_heading(text: str) -> str:
    """The note of an item that begins a part with a long heading."""
    return (f"The source introduces this item and those after it with “{text}”; a name in the "
            "questionnaire has only its beginning. Compare it with the source page.")


def place_for(rows, text: str) -> tuple[int, str] | None:
    """``(number, "1.5")`` for an item that the source calls 1.5: the number of
    its place among ``rows``, which another item can have; None if the text is
    no number."""
    text = text.strip().rstrip(".)")
    if not re.fullmatch(r"\d{1,2}(\.\d{1,2})?", text):
        return None
    levels = lambda name: tuple(map(int, name.split(".")))  # noqa: E731
    own = levels(text)
    before = [row for row in rows if row.source_number and levels(row.source_number) < own]
    after = [row.number for row in rows if row.source_number and levels(row.source_number) >= own]
    if not before:
        return 1, text
    last = max(before, key=lambda row: row.number)
    said = levels(last.source_number)
    skipped = own[1] - said[1] - 1 if len(own) == len(said) == 2 and own[0] == said[0] else 0
    number = last.number + 1 + skipped
    return (min(number, min(after)) if after else number), text


__all__ = ["LevelLine", "counts_up", "in_order", "level_cell", "level_text", "long_heading",
           "missing_name", "numbered_in_levels", "place_for", "shown_number", "with_levels"]
