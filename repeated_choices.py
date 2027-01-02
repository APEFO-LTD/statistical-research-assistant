"""Answer choices printed again after EVERY item (coping-inventory layouts).

Some forms repeat the whole numbered answer set under or beside each item,
so that respondents circle a code::

    1                      ← item number (a line of its own, or "1 During …")
    During the invented …  ← prompt, wrapped over one to three lines
    1                      ← answer code
    NOT AT                 ← its label, possibly wrapped
    ALL
    2
    A SMALL AMOUNT
    3 A FAIR AMOUNT        ← code and label may also share a line
    4
    VERY MUCH
    2                      ← the next item number
    …

Read line by line, the answer codes look exactly like item numbers. This
module finds the repeated block by *consensus* — the same ascending codes
with the same labels after at least three items — removes every copy from
the item text and joins each item number with its prompt (sequence logic,
independent of geometry, so it works for text layers, OCR text and Word
tables alike).

Labels are kept exactly as printed; only whitespace and apostrophe variants
are normalised. Numeric codes are reported only because they are printed.
A block that differs on some items is reported, never silently replaced.
Nothing is scored here.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from difflib import SequenceMatcher
import re
import unicodedata

from form_titles import is_column_head
from response_scales import code_label_pairs

MAX_CATEGORIES = 11
MAX_LABEL_LINES = 4
MAX_LABEL_WORDS = 8
MAX_PROMPT_LINES = 6
MIN_REPEATS = 3

_APOSTROPHES = str.maketrans({"ʼ": "'", "’": "'", "‘": "'", "`": "'", "´": "'", "′": "'"})
_CODE = re.compile(r"^[(\[]?\s*(\d{1,2})\s*[)\].:]?$")
_CODE_LABEL = re.compile(r"^[(\[]?\s*(\d{1,2})\s*(?:[)\].:=]|[-–—](?=\s))?\s+(\S.*)$")
_INLINE_ITEM = re.compile(r"^[(\[]?\s*(\d{1,3})\s*(?:[)\].:,]\s*|\s+)(\S.*)$")
_WAITS = re.compile(r"[?:]\s*$|_{3,}|\.{5,}|[□☐]")       # a question or a field to fill in
_CIRCLED_LEAD = re.compile(r"^([①-⑳⓪⓵-⓾❶-➓])\s*(.*)$")


def printed_label(text: str) -> str:
    """Label as printed: whitespace collapsed, apostrophe variants unified."""
    return " ".join(str(text).translate(_APOSTROPHES).split())


def _key(text: str) -> str:
    return unicodedata.normalize("NFKC", printed_label(text)).casefold()


def _circled_value(char: str) -> int | None:
    try:
        value = unicodedata.numeric(char)
    except (TypeError, ValueError):
        return None
    return int(value) if value == int(value) and 0 <= value <= 20 else None


def code_of(line: str) -> int | None:
    """The answer code / number printed alone on a line (``1``, ``(2)``, ``③``)."""
    text = line.strip()
    if len(text) == 1:
        return int(text) if text.isdecimal() else _circled_value(text)
    match = _CODE.match(text)
    return int(match.group(1)) if match else None


def code_label_of(line: str) -> tuple[int, str] | None:
    """``1 NOT AT ALL`` / ``2 = A SMALL AMOUNT`` / ``③ OFTEN`` → (code, label)."""
    text = line.strip()
    circled = _CIRCLED_LEAD.match(text)
    if circled and circled.group(2) and _circled_value(circled.group(1)) is not None:
        label = circled.group(2).strip()
        if re.search(r"[^\W\d_]", label):
            return _circled_value(circled.group(1)), label
        return None
    match = _CODE_LABEL.match(text)
    if not match or not re.search(r"[^\W\d_]", match.group(2)):
        return None
    return int(match.group(1)), match.group(2).strip()


def item_start(line: str) -> tuple[int, str, str] | None:
    """Item number at the start of a line: (number, rest, kind)."""
    text = line.strip()
    value = code_of(text)
    if value is not None:
        return value, "", "circled" if not text[:1].isdecimal() and text[:1] not in "([" else "standalone"
    circled = _CIRCLED_LEAD.match(text)
    if circled and _circled_value(circled.group(1)) is not None:
        return _circled_value(circled.group(1)), circled.group(2).strip(), "circled"
    match = _INLINE_ITEM.match(text)
    if match and re.search(r"[^\W\d_]{2}", match.group(2)) and match.group(2)[0] != "=":
        return int(match.group(1)), match.group(2).strip(), "inline"
    return None                                 # "0 = never  1 = rarely" explains codes


def _noise(line: str) -> bool:
    """A line without letters or digits ("_", "|", "—"): OCR specks, rules."""
    return not re.search(r"[^\W_]", line)


def _label_like(line: str) -> bool:
    text = line.strip()
    return (
        bool(text) and len(text) <= 60 and len(text.split()) <= MAX_LABEL_WORDS
        and bool(re.search(r"[^\W\d_]", text)) and not text.endswith("?")
        and code_of(text) is None
    )


def preferred_spelling(spellings) -> str:
    """Most frequent spelling; OCR drops spaces far more often than it adds
    them, so a variant with more words wins when it repeats ("A FAIR" over
    "AFAIR" when both occur at least twice or a quarter as often)."""
    spellings = list(spellings)
    best = max(spellings, key=spellings.count)  # ties: first occurrence
    compact = re.sub(r"\s+", "", best).casefold()
    floor = max(2, 0.25 * spellings.count(best))
    spaced = [s for s in dict.fromkeys(spellings)
              if re.sub(r"\s+", "", s).casefold() == compact
              and len(s.split()) > len(best.split()) and spellings.count(s) >= floor]
    return max(spaced, key=lambda s: (len(s.split()), spellings.count(s))) if spaced else best


def _join_label(parts) -> str:
    out = ""
    for part in parts:
        part = printed_label(part)
        if not part:
            continue
        if out.endswith("-") and part[:1].isalpha():
            out += part
        else:
            out = (out + " " + part).strip()
    return out


@dataclass(frozen=True)
class ChoiceBlock:
    """One printed copy of the answer set."""
    codes: tuple[str, ...]
    labels: tuple[str, ...]
    page: int
    start: int = 0           # line index of the block in the input
    end: int = 0
    line_counts: tuple[int, ...] = ()  # printed label lines per choice

    @property
    def key(self) -> tuple[tuple[str, str], ...]:
        return tuple((c, _key(l)) for c, l in zip(self.codes, self.labels))

    @property
    def size(self) -> int:
        return len(self.codes)

    def describe(self) -> str:
        return " / ".join(f"{c} {l}".strip() for c, l in zip(self.codes, self.labels))


@dataclass(frozen=True)
class BlockItem:
    """An item whose answer choices were printed right after it."""
    number: int
    prompt: str
    page: int
    excerpt: str
    block: ChoiceBlock
    number_source: str            # standalone | inline | circled | inferred
    prompt_lines: int
    deviations: tuple[str, ...] = ()   # how this item's block differs from the common one
    notes: tuple[str, ...] = ()


class BlockItemLine(str):
    """A rewritten item line (``"N. prompt"``) carrying its :class:`BlockItem`
    and the :class:`ChoiceLayout` of its list."""
    item: BlockItem
    layout: "ChoiceLayout | None" = None

    def __new__(cls, item: BlockItem):
        line = super().__new__(cls, f"{item.number}. {item.prompt}")
        line.item = item
        return line


@dataclass(frozen=True)
class ChoiceLayout:
    """Summary of a detected repeated-choice layout (review evidence)."""
    template: ChoiceBlock
    items: tuple[BlockItem, ...]
    fuzzy: bool = False
    issues: tuple[str, ...] = field(default=())
    others: tuple["ChoiceLayout", ...] = ()     # of further lists, each numbered from 1

    @property
    def numbers(self) -> tuple[int, ...]:
        return tuple(item.number for item in self.items)

    @property
    def every(self) -> tuple["ChoiceLayout", ...]:
        return (self, *self.others)


def _similar(a: str, b: str) -> float:
    a, b = _key(a), _key(b)
    if a == b:
        return 1.0
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


class _Reader:
    def __init__(self, lines: list[tuple[int, str]]):
        self.pages = [page for page, _ in lines]
        self.text = [" ".join(str(raw).split()) for _, raw in lines]
        self.codes = [code_of(t) for t in self.text]
        self.pairs = [code_label_of(t) if c is None else None for t, c in zip(self.text, self.codes)]
        self.n = len(self.text)

    def is_code(self, i: int) -> bool:
        return self.codes[i] is not None or self.pairs[i] is not None

    def code_at(self, i: int) -> int | None:
        if self.codes[i] is not None:
            return self.codes[i]
        return self.pairs[i][0] if self.pairs[i] else None

    def greedy_block(self, i: int) -> list[tuple[int, str, int]]:
        """Ascending codes with label lines from index ``i`` (no template)."""
        first = self.code_at(i)
        if first not in (0, 1):
            return []
        cats, j, expected = [], i, first
        sizes = []
        while j < self.n and len(cats) < MAX_CATEGORIES and self.code_at(j) == expected:
            label = [self.pairs[j][1]] if self.pairs[j] else []
            j += 1
            while (j < self.n and not self.is_code(j) and len(label) < MAX_LABEL_LINES
                   and (_label_like(self.text[j]) or _noise(self.text[j]))):
                if not _noise(self.text[j]):
                    label.append(self.text[j])
                j += 1
            cats.append((expected, label, j))
            sizes.append(len(label))
            expected += 1
        if len(cats) < 2:
            return []
        # The last label cannot be longer than the longest earlier one: the
        # next item's prompt may follow without a number line.
        code, label, end = cats[-1]
        limit = max(sizes[:-1])
        if len(label) > limit:
            cats[-1] = (code, label[:limit], end - (len(label) - limit))
        return [(code, _join_label(label), end, len(label)) for code, label, end in cats]


def _template(reader: _Reader, fuzzy: bool) -> ChoiceBlock | None:
    candidates = []
    for i in range(reader.n):
        cats = reader.greedy_block(i)
        if cats:
            candidates.append((i, cats))
    if len(candidates) < MIN_REPEATS:
        return None
    for size in range(MAX_CATEGORIES, 1, -1):
        long_enough = [(i, cats[:size]) for i, cats in candidates if len(cats) >= size]
        # OCR loses codes, so there the longest block that repeats is the
        # common one; in a text layer it is that of at least half of them.
        if len(long_enough) < max(MIN_REPEATS, 0 if fuzzy else len(candidates) / 2):
            continue
        # Per-category consensus: the most frequent spelling (OCR: the most
        # frequent group of near-identical spellings) of every label.
        consensus = []
        for k in range(size):
            texts = [printed_label(cats[k][1]) for _, cats in long_enough]
            keys = [_key(t) for t in texts]
            if fuzzy:
                support = {key: sum(1 for other in keys if other == key or _similar(other, key) >= 0.8)
                           for key in dict.fromkeys(keys)}
                # The widest group of near-identical spellings, then the
                # spelling most copies of that group print: a garbled reading
                # can resemble more variants than the printed label does
                # ("NOT AT An" is close to both "ALL" and "AUT.").
                center = max(support, key=lambda key: (support[key], keys.count(key)))
                group = [key for key in support if key == center or _similar(key, center) >= 0.8]
                common = max(group, key=lambda key: (keys.count(key), support[key]))
            else:
                common = max(keys, key=keys.count)
            if fuzzy:
                compact = re.sub(r"\s+", "", common)
                spellings = [t for t, key in zip(texts, keys) if re.sub(r"\s+", "", key) == compact]
                consensus.append(preferred_spelling(spellings))
            else:
                spellings = [t for t, key in zip(texts, keys) if key == common]
                consensus.append(max(spellings, key=spellings.count))

        def agrees(cats) -> bool:
            matches = sum(
                1 for k in range(size)
                if _key(cats[k][1]) == _key(consensus[k])
                or fuzzy and _similar(cats[k][1], consensus[k]) >= 0.8
            )
            # OCR may garble one label of a copy; the others must agree.
            return matches == size or (fuzzy and size >= 3 and matches >= size - 1)

        best = [(i, cats) for i, cats in long_enough if agrees(cats)]
        if len(best) >= MIN_REPEATS and len(best) >= 0.6 * len(long_enough):
            codes = tuple(str(cat[0]) for cat in best[0][1])
            counts = tuple(
                max(c, key=c.count)
                for c in ([cats[k][3] for _, cats in best] for k in range(size))
            )
            return ChoiceBlock(codes, tuple(consensus), reader.pages[best[0][0]],
                               line_counts=counts)
    return None


def _read_block(reader: _Reader, i: int, template: ChoiceBlock, fuzzy: bool):
    """Read one copy of the template at ``i``; returns (block, deviations) or None."""
    codes = [int(c) for c in template.codes]
    if reader.code_at(i) != codes[0]:
        return None
    labels, j = [], i
    for k, code in enumerate(codes):
        if j >= reader.n or reader.code_at(j) != code or not fuzzy and k and (
                _is_next_question(reader, i, j, template.labels[k])):
            if k >= 2:  # a shortened copy of the block
                break
            return None
        parts = [reader.pairs[j][1]] if reader.pairs[j] else []
        j += 1
        last = k == len(codes) - 1
        target = template.labels[k]
        if not last:
            while (j < reader.n and not reader.is_code(j) and len(parts) < MAX_LABEL_LINES
                   and (_label_like(reader.text[j]) or _noise(reader.text[j]))):
                if not _noise(reader.text[j]):
                    parts.append(reader.text[j])
                j += 1
        elif target and _key(_join_label(parts)) != _key(target):
            # The last label ends where the printed template label ends.
            best, best_score = 0, _similar(_join_label(parts), target) if parts else 0.0
            for extra in range(1, MAX_LABEL_LINES + 1):
                if j + extra > reader.n or reader.is_code(j + extra - 1) or not _label_like(
                        reader.text[j + extra - 1]):
                    break
                score = _similar(_join_label(parts + reader.text[j:j + extra]), target)
                if score > best_score + 1e-9:
                    best, best_score = extra, score
                if _key(_join_label(parts + reader.text[j:j + extra])) == _key(target):
                    break
            if best_score < (0.6 if fuzzy else 0.5):
                # A different label: as many label lines as the common block prints.
                best = 0
                limit = template.line_counts[-1] if template.line_counts else 1
                while (best < limit and j + best < reader.n and not reader.is_code(j + best)
                       and _label_like(reader.text[j + best])):
                    best += 1
            parts += reader.text[j:j + best]
            j += best
        labels.append(_join_label(parts))
    if _is_another_list(labels, template):
        return None
    block = ChoiceBlock(tuple(template.codes[:len(labels)]), tuple(labels), reader.pages[i], i, j)
    deviations = []
    if len(labels) < template.size:
        deviations.append(
            f"only {len(labels)} of {template.size} answer choices were found "
            f"(missing {', '.join(template.codes[len(labels):])})"
        )
    for code, label, target in zip(block.codes, block.labels, template.labels):
        if _key(label) == _key(target):
            continue
        if fuzzy and _similar(label, target) >= 0.8:
            deviations.append(f"choice {code} reads “{label}” (OCR variant of “{target}”)")
        else:
            deviations.append(f"choice {code} reads “{label or '(no label)'}” instead of “{target}”")
    return block, tuple(deviations)


def _is_next_question(reader: _Reader, first: int, i: int, target: str) -> bool:
    """Line ``i`` has the number of the next answer after those from line
    ``first`` on, and is the next question: "3. Do you work?" after "1) yes",
    "2) no"."""
    label = reader.pairs[i][1] if reader.pairs[i] else ""
    return bool(label) and _similar(label, target) < 0.8 and (
        label.endswith("?") or _mark(reader.text[i]) != _mark(reader.text[first]))


def _mark(line: str) -> str:
    """What stands around the number: "3)" and "3." are marked differently."""
    match = re.match(r"^([(\[]?)\s*\d{1,3}\s*([)\].:=–—-]?)", line.strip())
    return match[1] + match[2] if match else ""


def _end_of_answers(reader: _Reader, block: ChoiceBlock, back: int, number: int) -> int:
    """Where the answers of question ``number`` (on line ``back``) end: it can
    have more of them than the others, such as "3) I do not know"."""
    code, answers = int(block.codes[-1]) + 1, _mark(reader.text[block.start])
    end = block.end
    while (end < reader.n and reader.pairs[end] is not None
           and reader.pairs[end][0] == code + end - block.end
           and _mark(reader.text[end]) == answers and _label_like(reader.pairs[end][1])):
        end += 1
    # Marked as the questions are, one of these lines can be the next question.
    following = block.end + number + 1 - code
    if (_mark(reader.text[back]) == answers and block.end <= following < end
            and not (end < reader.n and reader.code_at(end) == number + 1)):
        return following
    return end


def _is_like(block: ChoiceBlock, template: ChoiceBlock) -> bool:
    """A copy of the common answers, with a word printed differently maybe."""
    return block.size == template.size and any(
        _similar(label, target) >= 0.8 for label, target in zip(block.labels, template.labels))


def _with_other_answers(read, template: ChoiceBlock, fuzzy_pages: set) -> set[int]:
    """The numbers of the questions that do not share their answers: they
    have more or fewer than the common ones, or others that no second question
    has. OCR loses and garbles answers, so on its pages only more of them
    count; the differences are reported there."""
    others = {item.number for _, end, item in read if end > item.block.end or (
        item.page not in fuzzy_pages and item.block.size != template.size)}
    shared: dict[tuple, list[int]] = {}
    for _, _, item in read:
        if item.number not in others:
            shared.setdefault(template.key if _is_like(item.block, template) else item.block.key,
                              []).append(item.number)
    pages = {item.number: item.page for _, _, item in read}
    return others | {numbers[0] for numbers in shared.values()
                     if len(numbers) == 1 and pages[numbers[0]] not in fuzzy_pages}


def _is_another_list(labels: list[str], template: ChoiceBlock) -> bool:
    """Numbered lines that are no copy of the answer choices, but questions
    or steps of an instruction: none reads like the choice of its number, and
    they are sentences or wait for an answer ("1. Do you work?", "2. Your
    age: ____")."""
    if any(_similar(label, target) >= 0.5 for label, target in zip(labels, template.labels)
           if label or target):
        return False
    return any(_WAITS.search(label) or len(label.split()) > MAX_LABEL_WORDS for label in labels)


def _begins_again(reader: _Reader, blocks, k: int, end: int, number: int) -> bool:
    """Whether another list begins with block ``k``, after item ``number``
    whose answers end before line ``end``: the item above the block has the
    number 1, and the one above the next block the number 2 (docs D53)."""
    def above(k: int, end: int) -> int | None:
        start = blocks[k][0].start
        for back in range(start - 1, max(end, start - MAX_PROMPT_LINES) - 1, -1):
            if found := item_start(reader.text[back]):
                return found[0]
        return None

    return number > 1 and k + 1 < len(blocks) and above(k, end) == 1 \
        and above(k + 1, blocks[k][0].end) == 2


def _together(one: ChoiceLayout | None, two: ChoiceLayout | None) -> ChoiceLayout | None:
    if one is None or two is None:
        return one or two
    return replace(one, others=(*one.others, *(replace(x, others=()) for x in two.every)))


def segment_repeated_choices(
    lines: list[tuple[int, str]], *, fuzzy_pages=(),
) -> tuple[list[tuple[int, str]], ChoiceLayout | None]:
    """Rewrite item + repeated-choice runs into one line per item.

    Returns the new ``(page, line)`` list — every detected item becomes a
    :class:`BlockItemLine` — and the :class:`ChoiceLayout`, or the input
    unchanged and ``None`` when no block repeats after at least three items.
    A question with other answers than the common ones becomes a line with its
    own answers under it ("☐ yes"). ``fuzzy_pages`` (OCR pages) tolerate small
    label differences, which are still reported.

    A document can have several such lists, each numbered from 1 and with
    answers of its own: every one is read by itself. The rows of the second
    table were taken for more items of a longer first one.
    """
    reader = _Reader(lines)
    if reader.n < 3 * MIN_REPEATS:
        return lines, None
    fuzzy_set = set(fuzzy_pages)
    fuzzy = bool(fuzzy_set) and any(page in fuzzy_set for page in reader.pages)
    template = _template(reader, fuzzy)
    if template is None:
        return lines, None
    blocks = []
    i = 0
    while i < reader.n:
        found = _read_block(reader, i, template, fuzzy and reader.pages[i] in fuzzy_set)
        if found is None:
            i += 1
            continue
        blocks.append(found)
        i = max(found[0].end, i + 1)
    if len(blocks) < MIN_REPEATS:
        return lines, None

    read: list[tuple[int, int, BlockItem]] = []         # its first line, and that after it
    previous_end, previous_number = 0, 0
    numbered = 0
    for k, (block, deviations) in enumerate(blocks):
        if _begins_again(reader, blocks, k, previous_end, previous_number):
            first, one = segment_repeated_choices(lines[:previous_end], fuzzy_pages=fuzzy_pages)
            rest, two = segment_repeated_choices(lines[previous_end:], fuzzy_pages=fuzzy_pages)
            return [*first, *rest], _together(one, two)
        segment = range(previous_end, block.start)
        start = None
        for back in range(block.start - 1, max(previous_end, block.start - MAX_PROMPT_LINES) - 1, -1):
            found = item_start(reader.text[back])
            if found is None:
                continue
            number, rest, kind = found
            if previous_number and not previous_number < number <= previous_number + 10:
                continue  # a page number or code, not the next item number
            start = (back, number, rest, kind)
            break
        if start is None:
            prompt_lines = [k for k in segment if reader.text[k]][-3:]
            others = not fuzzy and len(deviations) > 0.5 * block.size
            if not read or not prompt_lines or others or any(
                    is_column_head(reader.text[k]) or len(code_label_pairs(reader.text[k])) > 1
                    for k in prompt_lines):
                # An unnumbered first item cannot be anchored safely. The head
                # of a table is none, and neither is what stands over quite
                # other answers: "1. Work 2. Family" are rows of a table.
                if not others:
                    previous_end = block.end
                continue
            back, number, rest, kind = prompt_lines[0], previous_number + 1, "", "inferred"
            body = [reader.text[k] for k in prompt_lines]
        else:
            back, number, rest, kind = start
            body = ([rest] if rest else []) + [reader.text[k] for k in range(back + 1, block.start)]
            numbered += 1
        body = [line for line in body if line]
        prompt = " ".join(body).strip()
        if not prompt or len(prompt) > 300:
            previous_end = block.end
            continue
        excerpt = reader.text[back] if rest or kind == "inferred" else (
            f"{reader.text[back]} {body[0]}" if body else reader.text[back])
        notes = []
        if kind == "inferred":
            notes.append(f"No item number was recognized before this item; {number} was "
                         "inferred from the order — check the source.")
        if len(body) > 1:
            notes.append(f"Prompt joined from {len(body)} wrapped source lines.")
        end = _end_of_answers(reader, block, back, number)
        read.append((back, end, BlockItem(number, prompt, reader.pages[back], excerpt, block,
                                          kind, len(body), deviations, tuple(notes))))
        previous_end, previous_number = end, number
    # Most items must carry a printed number; OCR often misreads small item
    # numbers, so OCR text needs fewer (the rest are inferred and flagged).
    if len(read) < MIN_REPEATS or numbered < (0.3 if fuzzy else 0.6) * len(read):
        return lines, None
    others = _with_other_answers(read, template, fuzzy_set)
    items = [item for _, _, item in read if item.number not in others]

    out: list[tuple[int, str]] = []
    cursor = 0
    for begin, end, item in read:
        out.extend(lines[cursor:begin])
        if item.number in others:
            answers = [*item.block.labels, *(printed_label(reader.pairs[k][1])
                                             for k in range(item.block.end, end))]
            out.append((item.page, f"{item.number}. {item.prompt}"))
            out.extend((item.page, f"☐ {text}") for text in answers)
        else:
            out.append((item.page, BlockItemLine(item)))
        cursor = end
    out.extend(lines[cursor:])
    if not items:
        return out, None
    issues = []
    differing = [item.number for item in items if item.deviations]
    if differing:
        issues.append(
            "Printed answer choices differ on item(s) "
            + ", ".join(map(str, differing[:15]))
            + "; check them on the source page."
        )
    layout = ChoiceLayout(template, tuple(items), fuzzy, tuple(issues))
    for _, line in out:
        if isinstance(line, BlockItemLine):
            line.layout = layout
    return out, layout


__all__ = [
    "BlockItem", "BlockItemLine", "ChoiceBlock", "ChoiceLayout", "code_label_of",
    "code_of", "item_start", "printed_label", "segment_repeated_choices",
]
