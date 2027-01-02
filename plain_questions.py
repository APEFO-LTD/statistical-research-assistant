"""Questions that the source prints without a number (docs D53).

"Your age: ______", "Do you work?  □ yes  □ no": the ordinary questions of a
questionnaire often have no numbers, and stand before the table of its
statements. The importer reads by numbers and by tables, so they were lost,
and nothing said so. They are found here by the place that the source leaves
for the answer: a line to write on, boxes to tick, or a question among such
lines.

Such a line is not certain to be a question ("Date: ______"), so none of them
is taken into a form by itself. The researcher sees them at their places and
takes them, one by one or all together; only a document that has nothing else
becomes a form made of them, and each of its items has to be compared.

:func:`printed_choices` gives the answers of a question that stand in its own
line, as they are printed.
"""

from __future__ import annotations

from dataclasses import dataclass
import re

BOXES = "□☐▢◻◽⬜❍○◯◦❏❑❒"
MIN_ALONE = 3               # questions that make a form of a document without another
LONGEST_LABEL = 80          # characters of a printed answer
MOST_CHOICES = 12

_BOX = re.compile(rf"[{BOXES}]|\[\s{{0,3}}\](?!\w)|(?<![\w)])\(\s{{1,3}}\)")
_BLANK = re.compile(r"_{3,}|…{2,}|\.{6,}")
_ONLY_BLANK = re.compile(r"[\s_.…]*")
_OPTION_LINE = re.compile(rf"^\s*(?:[{BOXES}●•▪]|\[\s{{0,3}}\]|\(\s{{1,3}}\)|[A-Ha-hА-Еа-е]\s?[).])\s*(?P<text>\S.*)$")
_LETTERS = re.compile(r"(?:(?<=\s)|^)([A-Ha-hА-Еа-е])\)\s*")
_ASKS = re.compile(r"[?:]\s*$")
_WORD = re.compile(r"[^\W\d_]{2,}")
_NUMBERED = re.compile(r"^\W*\d{1,3}(?:\.\d{1,2})?\s*[.):]?\s+\S")
_SLASHES = re.compile(r"^(?P<stem>[^:?]{2,80}[:?])\s*(?P<text>[^\d/:?]{1,30}(?:\s*/\s*[^\d/:?]{1,30}){1,5})$")
_HOW_TO_ANSWER = re.compile(
    r"\b(?:tick|mark|choose|select|circle|check|cross|please|answers?|options?|atzīmē\w*|izvēl\w*|apvel\w*|"
    r"instructions?|norād\w*|инструкци\w*|lūdz\w*|atbild\w*|variant\w*|отмет\w*|выб[ие]р\w*|обвед\w*|пожалуйста|ответ\w*|вариант\w*)\b", re.I)
_SEEMS_TO_ASK = re.compile(r"^\W*[^\W\d_a-zа-яёā-ž][^:?]{2,120}[:?]")
# Fields about the paper itself; no question of a study asks for a signature.
_SIGNATURE = re.compile(r"\b(?:signatures?|signed|parakst\w*|подпис\w*)\b", re.I)


@dataclass(frozen=True)
class PlainQuestion:
    """A line without a number that waits for an answer, and where it stands."""
    page: int
    text: str                           # as the document has it
    prompt: str                         # without the printed answers
    options: tuple[str, ...] = ()       # as printed; none: the answer is written
    form: int = 0                       # the form that it stands in, before or after
    before: int = 0                     # how many items of that form stand before it


def printed_choices(text: str) -> tuple[str, tuple[str, ...]] | None:
    """The question and its answers when both stand in one line:
    "Your gender:  □ female  □ male" or "Your gender: a) female b) male"."""
    text = " ".join(text.split())
    boxes = list(_BOX.finditer(text))
    if len(boxes) >= 2:
        parts = [text[a:b].strip() for a, b in zip(
            [0, *(m.end() for m in boxes)], [*(m.start() for m in boxes), len(text)])]
        if parts[-1]:                                       # □ female  □ male
            return _choice(parts[0], parts[1:])
        stem, _, first = _divided(parts[0])                 # female □  male □
        return _choice(stem, [first, *parts[1:-1]]) if first else None
    letters = list(_LETTERS.finditer(text))
    for alphabet in ("abcdefgh", "абвгде"):
        if len(letters) >= 2 and "".join(m[1].casefold() for m in letters) == alphabet[:len(letters)]:
            ends = [*(m.start() for m in letters[1:]), len(text)]
            return _choice(text[:letters[0].start()].strip(),
                           [text[m.end():end].strip() for m, end in zip(letters, ends)])
    return None


def _divided(text: str) -> tuple[str, str, str]:
    """"Your gender: female" as the question and its first answer."""
    match = re.match(r"^(.*[?:])\s*([^?:]*)$", text)
    return (match[1], "", match[2].strip()) if match else (text, "", "")


def _choice(stem: str, labels) -> tuple[str, tuple[str, ...]] | None:
    # A line to write on belongs to "other: ____", not to its name.
    labels = [_BLANK.sub(" ", label).strip(" ,;") for label in labels]
    labels = [" ".join(label.split()) for label in labels]
    if not _WORD.search(stem) or not 2 <= len(labels) <= MOST_CHOICES or \
            len(set(labels)) != len(labels) or all(x.isdigit() for x in labels) or \
            not all(re.search(r"\w", x) and len(x) <= LONGEST_LABEL for x in labels):
        return None
    return stem.rstrip(" _"), tuple(labels)


def option_line(line: str) -> str | None:
    """The answer of a line of its own: "□ female"; None if it is none."""
    match = _OPTION_LINE.match(line)
    if match is None or len(_BOX.findall(line)) > 1:
        return None
    text = _BLANK.sub(" ", match["text"]).strip(" ,;")
    return " ".join(text.split()) if re.search(r"\w", text) and len(text) <= LONGEST_LABEL else None


def _to_write(line: str) -> bool:
    """The line leaves room for an answer: "Your age: ______ years". The dots
    of a table of contents lead to a number."""
    match = _BLANK.search(line)
    if match is None or not _WORD.search(line[:match.start()]):
        return False
    after = _BLANK.sub(" ", line[match.end():]).strip(" .")
    return not re.match(r"\d", after) and len(after.split()) <= 12


def asks_by_itself(line: str) -> bool:
    """The line is a whole question with its answers or the room for one, and
    not the end of the statement above it."""
    first = re.search(r"[^\W\d_]", line)
    return first is not None and first[0].isupper() and (
        printed_choices(line) is not None or _to_write(line) and ":" in line or bool(
            re.search(r"\?\s*(?:_{3,}|…{2,}|\.{6,})", line)))


def tells_how(line: str) -> bool:
    """"Please tick one box": it says how to answer the question above it."""
    return len(line.split()) <= 12 and _HOW_TO_ANSWER.search(line) is not None


def begins_a_question(line: str) -> bool:
    """The line can be a question whose answers stand under it, and no word of
    it says how to answer the one above ("Please tick one box:")."""
    first = re.search(r"[^\W\d_]", line)
    return bool(first and first[0].isupper() and _ASKS.search(line) and len(line.split()) <= 25
                and not _HOW_TO_ANSWER.search(line))


def questions_of(lines, is_own, scanned=lambda page: False) -> list[tuple[int, int, str, str, tuple[str, ...]]]:
    """``(first line, page, text, prompt, options)`` of the questions without
    a number among ``lines`` (``(page, text)``); ``is_own(k)``: line ``k`` is
    already part of a form, a legend or a reference. On a page that was
    ``scanned`` a line that asks is enough: OCR reads a box as "[]", "0" or
    "П", and a line to write on as nothing."""
    found: list[tuple[int, int, str, str, tuple[str, ...]]] = []
    texts = [" ".join(str(line).split()) for _, line in lines]
    free = [bool(text) and not is_own(k) and not _NUMBERED.match(text) and not _SIGNATURE.search(text)
            for k, text in enumerate(texts)]
    taken: set[int] = set()
    for k, (page, _) in enumerate(lines):
        text = texts[k]
        if not free[k] or k in taken or option_line(text) is not None or _ONLY_BLANK.fullmatch(text):
            continue
        choices = printed_choices(text)
        if choices is None and (match := _SLASHES.match(text)):
            choices = _choice(match["stem"], match["text"].split("/"))
        if choices is not None:
            found.append((k, page, text, *choices))
            continue
        below = []
        for n in range(k + 1, min(len(lines), k + 1 + MOST_CHOICES)):
            label = option_line(texts[n]) if free[n] else None
            if label is None:
                break
            below.append(label)
        if len(below) >= 2 and len(set(below)) == len(below) and _WORD.search(text) and len(text) <= 300:
            taken.update(range(k + 1, k + 1 + len(below)))
            found.append((k, page, text, text, tuple(below)))
        elif _to_write(text):
            pieces = _pieces(text)
            found += [(k, page, piece, piece, ()) for piece in pieces]
    # "What do you study?" has no place for an answer that can be seen; it is
    # one of them where it stands among them.
    places = {k for k, *_ in found} | taken
    asked = [k for k, text in enumerate(texts) if free[k] and k not in places
             and re.search(r"\w\s*\?\s*$", text) and len(text) <= 300 and _WORD.search(text)]
    for k in asked:
        near = [n for n in range(k - 2, k + 3) if n in places]
        if any(n < k for n in near) and any(n > k for n in near) or len(near) >= 2:
            found.append((k, lines[k][0], texts[k], texts[k], ()))
    places = {k for k, *_ in found} | taken
    found += [(k, page, texts[k], texts[k], ()) for k, (page, _) in enumerate(lines)
              if free[k] and k not in places and scanned(page) and _SEEMS_TO_ASK.match(texts[k])
              and option_line(texts[k]) is None and not _HOW_TO_ANSWER.search(texts[k])]
    return sorted(found, key=lambda x: x[0])


def _pieces(text: str) -> list[str]:
    """"Age: ____ Gender: ____" are two questions."""
    blanks = list(_BLANK.finditer(text))
    if len(blanks) < 2:
        return [text]
    cuts = [0, *(m.end() for m in blanks)]
    parts = [text[a:b].strip(" ,;") for a, b in zip(cuts, cuts[1:])]
    if all(re.search(r"[^\W\d_]{2}[^_]*:\s*(?:_|\.|…)", part) for part in parts):
        rest = text[cuts[-1]:].strip(" ,;")
        return [*parts[:-1], f"{parts[-1]} {rest}".strip()]
    return [text]


def by_place(count: int) -> str:
    """The note of a form that is made of such questions."""
    return (f"The source prints no numbers at its {count} questions: they were found by the place "
            f"for the answer and numbered 1–{count} in their order. Check that no question is missing, "
            "and compare each one with the source.")


__all__ = ["MIN_ALONE", "PlainQuestion", "asks_by_itself", "begins_a_question", "by_place", "option_line",
           "printed_choices", "questions_of", "tells_how"]
