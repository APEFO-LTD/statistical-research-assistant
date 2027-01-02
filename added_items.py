"""Items that the source has and the import missed (docs D50).

The researcher puts them in: the number, and the wording as the source has it.
The importer kept what stands where a number could not be read
(``ReviewEvidence.unread``), and that is offered as the wording; it is never
made an item by itself.

An added item is answered like the items around it: on their shared scale, or
with their own options when both have the same. Where they differ it is a text
question, and its answers are set in the draft. It is a proposal like every
item that was read, with a note that the researcher added it, and it can be
taken out again. An item that was read from the document cannot.
"""

from __future__ import annotations

from dataclasses import replace
import re

from item_levels import NO_NUMBER, missing_name, shown_number
from item_numbers import UnreadItem
from scientific_survey_import import (
    DEFAULT_SECTION, LATE_START, MAX_QUESTIONS, MULTIPLE, Candidate, InstrumentCandidate,
    ScientificDocumentReview,
    missing_warning, not_recognized, numbered_by_order, proposed_scheme_question, rows_by_order,
    sequence_gaps,
)
from survey_storage import validate_questions

ADDED = "Added by the researcher; compare with the source."
HAS_NO_NUMBER = "The source prints no number at this question."
HIGHEST_NUMBER = 999
_ANSWERS = ("kind", "options", "value_labels", "scale_id", "reverse_scored")


def is_added(row: Candidate) -> bool:
    return ADDED in row.notes


def missing_numbers(form: InstrumentCandidate) -> tuple[int, ...]:
    """The numbers the sequence lacks, those that were added taken off."""
    have = {row.number for row in form.questions}
    return tuple(n for n in form.evidence.missing_items if n not in have)


def next_number(form: InstrumentCandidate) -> int:
    """The number an added item most likely has: the first that is missing,
    else the one after the last item."""
    missing = missing_numbers(form)
    return missing[0] if missing else max((row.number for row in form.questions), default=0) + 1


def offered(form: InstrumentCandidate, number: int) -> UnreadItem | None:
    """What the source has where ``number`` is missing, if that is known."""
    return next((x for x in form.evidence.unread if x.number == number), None)


def place_of(form: InstrumentCandidate, number: int) -> int:
    """Where an item with ``number`` stands among the items."""
    return next((k for k, row in enumerate(form.questions) if row.number > number),
                len(form.questions))


def answers_like(form: InstrumentCandidate, number: int) -> Candidate | None:
    """The neighbour whose answers an added item gets; None when the items on
    both sides are answered in different ways, or when there are none."""
    at = place_of(form, number)
    around = [row for row in (*form.questions[max(0, at - 1):at], *form.questions[at:at + 1])]
    if not around:
        return None
    ways = {(row.scheme_id, *(str(row.question.get(name)) for name in _ANSWERS)) for row in around}
    # Two items of one shared scale can differ in what is reversed, not here.
    shared = {row.scheme_id for row in around}
    same = len(ways) == 1 or len(shared) == 1 and None not in shared
    return around[0] if same else None


def source_place(review: ScientificDocumentReview, form_index: int,
                 number: int) -> tuple[int, tuple[float, float, float, float] | None]:
    """Where in the source to look for a missing item: the page, and its line
    or the room between the items around it (None: the place is not known)."""
    form, at = review.instruments[form_index], place_of(review.instruments[form_index], number)
    rows, known = form.questions, offered(form, number)
    around = _pages_around(review, form_index, at)
    page = around[0] if around else form.first_page
    if known and not (around and _is_word(review)):
        page, around = known.page, range(known.page, known.page + 1)
    if review.spatial is None:
        return page, None
    from ocr_layout import free_line_like, question_ref

    if known:
        for shown in around:
            line = free_line_like(review.spatial, shown, known.printed)
            if line is not None:
                return shown, line.box
    around = [region.box for index in (at - 1, at) if 0 <= index < len(rows)
              for region in review.spatial.regions(question_ref(form_index, index))
              if region.page == page]
    if not around:
        return page, None
    left, right = min(box[0] for box in around), max(box[2] for box in around)
    if len(around) > 1 and around[-1][1] - around[0][3] > 0.012:
        return page, (left, around[0][3], right, around[-1][1])
    return page, (left, min(box[1] for box in around), right, max(box[3] for box in around))


def _is_word(review: ScientificDocumentReview) -> bool:
    return review.spatial is not None and any(x.source == "word_structure" for x in review.spatial.pages)


def _pages_around(review: ScientificDocumentReview, form_index: int, at: int) -> range:
    """From the page of the item before the place ``at`` to that of the one
    after it; for a Word document, the parts of its text."""
    from ocr_layout import question_ref

    rows, pages = review.instruments[form_index].questions, []
    for k in (at - 1, at):
        if 0 <= k < len(rows):
            regions = review.spatial.regions(question_ref(form_index, k)) if review.spatial is not None else ()
            pages.append(regions[0].page if regions else rows[k].page)
    return range(pages[0], max(pages[-1], pages[0]) + 1) if pages else range(0)


def counts_places(form: InstrumentCandidate) -> bool:
    """The numbers of the items are those of their places: the source prints
    none, or prints others (2.1). An item can be put in between two of them."""
    return form.evidence.by_order or any(row.source_number for row in form.questions)


def _moved(form: InstrumentCandidate, number: int, step: int) -> InstrumentCandidate:
    """The items from ``number`` on one place further (``step`` 1), or one
    back; and with them the missing numbers after it, and the lines that were
    left out. Each keeps the number that the source prints."""
    from dropped_items import renumbered

    ordered = form.evidence.by_order
    if not ordered:
        form = replace(form, questions=tuple(
            replace(row, source_number=shown_number(row)) for row in form.questions))
    at = next((k for k, row in enumerate(form.questions) if row.number >= number), len(form.questions))
    form = renumbered(form, number - 1 if step > 0 else number, at, step)
    now = lambda n: n + step if n >= number else n  # noqa: E731
    return replace(
        form, questions=tuple(replace(row, source_number="") if row.source_number == str(row.number)
                              else row for row in form.questions),
        scoring=form.scoring if ordered else replace(
            form.scoring, reverse_numbers=tuple(map(now, form.scoring.reverse_numbers))),
        evidence=replace(
            form.evidence, missing_items=tuple(map(now, form.evidence.missing_items)),
            unread=tuple(replace(x, number=now(x.number)) for x in form.evidence.unread),
            dropped=form.evidence.dropped if ordered else tuple(
                replace(x, number=now(x.number or x.row.number)) for x in form.evidence.dropped)))


def add_item(review: ScientificDocumentReview, form_index: int, number: int, prompt: str,
             source_number: str = "") -> tuple[ScientificDocumentReview, int]:
    """The review with an item put in, and the place it has now. Where the
    numbers are those of the places, the items from ``number`` on move down.
    ``source_number``: what the source prints for it, "2.5"."""
    form = review.instruments[form_index]
    if isinstance(number, bool) or not isinstance(number, int) or \
            not 1 <= number <= HIGHEST_NUMBER:
        raise ValueError("The number of an item is 1 to 999.")
    if source_number and any(shown_number(row) == source_number for row in form.questions):
        raise ValueError(f"Item {source_number} is there already.")
    if len(form.questions) >= MAX_QUESTIONS:
        raise ValueError("One instrument exceeds the 200-item limit.")
    if form.evidence.by_order:                  # there is no place 30 after 12 items
        number = min(number, max(row.number for row in form.questions) + 1)
    if any(row.number == number for row in form.questions):
        if not counts_places(form):
            raise ValueError(f"Item {number} is there already.")
        form = _moved(form, number, 1)
    if any(row.source_number for row in form.questions):
        source_number = source_number or missing_name(form.questions, number)
    source_number = "" if source_number == str(number) else source_number
    at = place_of(form, number)
    known, like = offered(form, number), answers_like(form, number)
    before, after = form.questions[at - 1:at] or form.questions[:1], form.questions[at:at + 1]
    question = {"prompt": " ".join(str(prompt).split()), "kind": "short_text", "required": False,
                "section": (before or after)[0].question.get("section", ""), "page": 1}
    scheme = None
    if like is not None:
        scheme = next((x for x in form.schemes if x.id == like.scheme_id), None)
        if scheme is not None:
            question = proposed_scheme_question(question, scheme)
        else:
            question.update({name: like.question[name] for name in _ANSWERS
                             if name in like.question})
            question["reverse_scored"] = False
    row = Candidate(number, question, known.page if known else (before or after)[0].page,
                    known.printed if known else "", "review", (ADDED,),
                    scheme.id if scheme else None, source_number=source_number)
    schemes = tuple(replace(x, items=tuple(sorted({*x.items, number}))) if x is scheme else x
                    for x in form.schemes)
    # A line that was left out here stands before the item if its number does.
    later = [x.before > at or x.before == at and x.row.number >= number for x in form.evidence.dropped]
    return _put_in(review, form_index, replace(form, schemes=schemes), at, row, later), at


def _put_in(review: ScientificDocumentReview, form_index: int, form: InstrumentCandidate, at: int,
            row: Candidate, later: list[bool]) -> ScientificDocumentReview:
    """The review with ``row`` at the place ``at`` of a form whose numbers have
    made room for it; ``later``: which of the lines that were left out stand
    after it."""
    pages = _pages_around(review, form_index, at)
    rows = _keyed([*form.questions[:at], row, *form.questions[at:]])
    validate_questions([x.question for x in rows])
    spatial = review.spatial
    if spatial is not None:
        from ocr_layout import insert_question, question_ref

        word = _is_word(review)                 # its items have no page
        spatial = insert_question(spatial, form_index, at, replace(
            rows[at], page=pages[0]) if word and pages else rows[at], pages)
        found = spatial.regions(question_ref(form_index, at))
        if found and not rows[at].excerpt:      # the wording was typed: this is its line
            line = spatial.page(found[0].page).line(found[0].line_ids[0])
            rows[at] = replace(rows[at], page=rows[at].page if word else found[0].page,
                               excerpt=line.text[:300])
    evidence = replace(
        form.evidence, missing_items=tuple(n for n in form.evidence.missing_items if n != row.number),
        dropped=tuple(replace(x, before=x.before + after) for x, after in zip(form.evidence.dropped, later)))
    return _stored(review, form_index, replace(
        form, questions=tuple(rows), evidence=evidence), spatial)


# ------------------------------------------ questions that have no number
def plain_left(review: ScientificDocumentReview, form_index: int) -> list[tuple[int, int]]:
    """``(which, place)`` of the questions without a number that the document
    has beside a form and that are not in it: which of ``review.plain``, and
    the place among the items of the form where it stands."""
    form = review.instruments[form_index]
    taken = [(row.page, row.excerpt) for row in form.questions if is_added(row)]
    left = []
    for k, x in enumerate(review.plain):
        if x.form == form_index:
            if (x.page, x.text) in taken:
                taken.remove((x.page, x.text))
            else:
                left.append((k, _place_of_plain(review, k)[0]))
    return left


def _place_of_plain(review: ScientificDocumentReview, which: int) -> tuple[int, list[bool]]:
    """Where such a question stands among the items of its form as they are
    now, and which of the lines that were left out stand after it. Counted are
    the items that were read; a question that was taken before stays on its
    side of this one."""
    found = review.plain[which]
    form = review.instruments[found.form]
    order = {(x.page, x.text): k for k, x in enumerate(review.plain) if x.form == found.form}
    at = read = 0                       # read: the items and the lines that were left out
    later = [False] * len(form.evidence.dropped)
    ended = False
    for k in range(len(form.questions) + 1):
        for i, x in enumerate(form.evidence.dropped):
            if x.before == k:
                later[i] = read >= found.before
                read += 1
        if k == len(form.questions) or ended:
            continue
        row = form.questions[k]
        if is_added(row):
            own = order.get((row.page, row.excerpt))
            ended = read > found.before or own is not None and own > which and read >= found.before
        else:
            ended = read >= found.before
            read += 1
        if not ended:
            at = k + 1
    return at, later


def _with_room(form: InstrumentCandidate, at: int, later: list[bool]) -> tuple[InstrumentCandidate, int]:
    """The form with a free number for a new item at the place ``at``, and
    that number: the one of the item or the line after it, which moves on."""
    left_out = form.evidence.dropped
    after = [row.number for row in form.questions[at:at + 1]]
    before = [row.number for row in form.questions[:at]]
    if not form.evidence.by_order:
        after += [x.number or x.row.number for x, own in zip(left_out, later) if own]
        before += [x.number or x.row.number for x, own in zip(left_out, later) if not own]
    if after:
        return _moved(form, min(after), 1), min(after)
    return form, max(before) + 1


def add_plain(review: ScientificDocumentReview, which: int) -> tuple[ScientificDocumentReview, int, int]:
    """The review with a question without a number in its form, at its place:
    ``(review, form, place)``. Its answers are those that its line has; it is
    on no scale."""
    if not 0 <= which < len(review.plain):
        raise ValueError("Only a line of the document can be taken as a question.")
    found = review.plain[which]
    form = review.instruments[found.form]
    if which not in [k for k, _ in plain_left(review, found.form)]:
        raise ValueError("This question is there already.")
    if len(form.questions) >= MAX_QUESTIONS:
        raise ValueError("One instrument exceeds the 200-item limit.")
    at, later = _place_of_plain(review, which)
    around = [row.question.get("section", "") for row in
              (*form.questions[max(0, at - 1):at], *form.questions[at:at + 1])]
    inside = len(around) == 2 and around[0] == around[1] or set(around) == {DEFAULT_SECTION}
    question = {"prompt": found.prompt, "kind": "short_text", "required": False,
                "section": around[0] if inside else "", "page": 1}
    if found.options:
        question.update(kind="multiple_choice" if MULTIPLE.search(found.prompt) else "single_choice",
                        options=list(found.options))
    form, number = _with_room(form, at, later)
    named = "" if form.evidence.by_order else NO_NUMBER
    row = Candidate(number, question, found.page, found.text, "review", (ADDED, HAS_NO_NUMBER),
                    source_number=named)
    return _put_in(review, found.form, form, at, row, later), found.form, at


def remove_item(review: ScientificDocumentReview, form_index: int,
                index: int) -> ScientificDocumentReview:
    """The review without an item that the researcher had added."""
    form = review.instruments[form_index]
    if not 0 <= index < len(form.questions) or not is_added(form.questions[index]):
        raise ValueError("Only an item that you added can be taken out.")
    taken = form.questions[index]
    number = taken.number
    rows = _keyed([*form.questions[:index], *form.questions[index + 1:]])
    spatial = review.spatial
    if spatial is not None:
        from ocr_layout import remove_question

        spatial = remove_question(spatial, form_index, index)
    schemes = tuple(replace(x, items=tuple(n for n in x.items if n != number))
                    for x in form.schemes)
    dropped = tuple(replace(x, before=x.before - (x.before > index)) for x in form.evidence.dropped)
    form = replace(form, questions=tuple(rows), schemes=schemes,
                   evidence=replace(form.evidence, dropped=dropped))
    if form.evidence.by_order or taken.source_number == NO_NUMBER or (
            counts_places(form) and not _leaves_a_gap(form, number)):
        return _stored(review, form_index, _moved(form, number, -1), spatial)
    there = _numbers_there(form)                # a line that was left out is not missing
    missing = {*form.evidence.missing_items, *sequence_gaps(sorted(there))}
    if number < max(there, default=0):
        missing.add(number)
    return _stored(review, form_index, replace(form, evidence=replace(
        form.evidence, missing_items=tuple(sorted(missing)))), spatial)


def _numbers_there(form: InstrumentCandidate) -> dict[int, str]:
    """The numbers of the items and of the lines that were left out, with the
    numbers that the source prints for them."""
    return {**{x.number or x.row.number: shown_number(x.row) for x in form.evidence.dropped},
            **{row.number: shown_number(row) for row in form.questions}}


def _leaves_a_gap(form: InstrumentCandidate, number: int) -> bool:
    """The source has a number of its own at the place ``number``: 1.3 between
    1.2 and 1.4."""
    named = {n: name for n, name in _numbers_there(form).items() if name != NO_NUMBER}
    before = named.get(max((n for n in named if n < number), default=0))
    after = named.get(min((n for n in named if n > number), default=0))
    if before is None or after is None:
        return False
    before, after = before.split("."), after.split(".")
    return before[:-1] == after[:-1] and int(after[-1]) > int(before[-1]) + 1


def _keyed(rows) -> list[Candidate]:
    """The items with the names the importer gives them: by their place."""
    return [replace(row, question={**row.question, "key": f"import_q{k:03d}"})
            for k, row in enumerate(rows, 1)]


def _stored(review: ScientificDocumentReview, form_index: int, form: InstrumentCandidate,
            spatial) -> ScientificDocumentReview:
    forms = list(review.instruments)
    forms[form_index] = replace(form, warnings=_warnings(form))
    return replace(review, instruments=tuple(forms), spatial=spatial)


def _counted_anew(warning: str, count: int) -> str:
    """How many rows of a table have the number of their place."""
    table = re.match(r"(?:Word table|The table on page) (\d+) prints no item numbers: ", warning)
    if table is None:
        return warning
    return (numbered_by_order if warning.startswith("Word") else rows_by_order)(int(table[1]), count)


def _warnings(form: InstrumentCandidate) -> tuple[str, ...]:
    """The warnings of a form, those about its numbers as they are now. The
    number of a line that was taken out is not missing: it was looked at."""
    rows = (*form.questions, *(x.row for x in form.evidence.dropped))
    numbers = [row.number for row in rows]
    about = {not_recognized(n) for n in range(1, HIGHEST_NUMBER + 1)} | {LATE_START}
    count = sum(1 for row in form.questions if HAS_NO_NUMBER not in row.notes)
    others = [_counted_anew(w, count) if form.evidence.by_order else w
              for w in form.warnings if w not in about and not w.startswith("Item number(s) ")]
    at = next((k for k, w in enumerate(form.warnings)
               if w in about or w.startswith("Item number(s) ")), len(others))
    now = [LATE_START] if numbers and min(numbers) > 1 else []
    if form.evidence.missing_items:
        now.append(missing_warning(rows, form.evidence.missing_items))
    return (*others[:at], *now, *others[at:])
