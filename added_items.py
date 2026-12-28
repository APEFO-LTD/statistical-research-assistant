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

from item_levels import missing_name
from item_numbers import UnreadItem
from scientific_survey_import import (
    LATE_START, MAX_QUESTIONS, Candidate, InstrumentCandidate, ScientificDocumentReview,
    missing_warning, not_recognized, numbered_by_order, proposed_scheme_question, rows_by_order,
    sequence_gaps,
)
from survey_storage import validate_questions

ADDED = "Added by the researcher; compare with the source."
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
    page = known.page if known else rows[max(0, at - 1)].page if rows else form.first_page
    if review.spatial is None:
        return page, None
    from ocr_layout import free_line_like, question_ref

    if known:
        line = free_line_like(review.spatial, page, known.printed)
        if line is not None:
            return page, line.box
    around = [region.box for index in (at - 1, at) if 0 <= index < len(rows)
              for region in review.spatial.regions(question_ref(form_index, index))
              if region.page == page]
    if not around:
        return page, None
    left, right = min(box[0] for box in around), max(box[2] for box in around)
    if len(around) > 1 and around[-1][1] - around[0][3] > 0.012:
        return page, (left, around[0][3], right, around[-1][1])
    return page, (left, min(box[1] for box in around), right, max(box[3] for box in around))


def counts_places(form: InstrumentCandidate) -> bool:
    """The numbers of the items are those of their places: the source prints
    none, or prints others (2.1). An item can be put in between two of them."""
    return form.evidence.by_order or any(row.source_number for row in form.questions)


def _moved(form: InstrumentCandidate, number: int, step: int) -> InstrumentCandidate:
    """The items from ``number`` on one place further (``step`` 1), or one
    back; and the missing numbers after it with them."""
    from dropped_items import renumbered

    at = next((k for k, row in enumerate(form.questions) if row.number >= number), len(form.questions))
    form = renumbered(form, number - 1 if step > 0 else number, at, step)
    now = lambda n: n + step if n >= number else n  # noqa: E731
    return replace(form, evidence=replace(
        form.evidence, missing_items=tuple(map(now, form.evidence.missing_items)),
        unread=tuple(replace(x, number=now(x.number)) for x in form.evidence.unread)))


def add_item(review: ScientificDocumentReview, form_index: int, number: int, prompt: str,
             source_number: str = "") -> tuple[ScientificDocumentReview, int]:
    """The review with an item put in, and the place it has now. Where the
    numbers are those of the places, the items from ``number`` on move down.
    ``source_number``: what the source prints for it, "2.5"."""
    form = review.instruments[form_index]
    if isinstance(number, bool) or not isinstance(number, int) or \
            not 1 <= number <= HIGHEST_NUMBER:
        raise ValueError("The number of an item is 1 to 999.")
    if source_number and any(row.source_number == source_number for row in form.questions):
        raise ValueError(f"Item {source_number} is there already.")
    if len(form.questions) >= MAX_QUESTIONS:
        raise ValueError("One instrument exceeds the 200-item limit.")
    if form.evidence.by_order:                  # there is no place 30 after 12 items
        number = min(number, max(row.number for row in form.questions) + 1)
    if any(row.number == number for row in form.questions):
        if not counts_places(form):
            raise ValueError(f"Item {number} is there already.")
        form = _moved(form, number, 1)
    source_number = source_number or (
        named if "." in (named := missing_name(form.questions, number)) else "")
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
    rows = _keyed([*form.questions[:at], row, *form.questions[at:]])
    validate_questions([x.question for x in rows])
    spatial = review.spatial
    if spatial is not None:
        from ocr_layout import insert_question, question_ref

        pages = range((before or after)[0].page, (after or before)[0].page + 1)
        spatial = insert_question(spatial, form_index, at, rows[at], pages)
        found = spatial.regions(question_ref(form_index, at))
        if found and not rows[at].excerpt:      # the wording was typed: this is its line
            line = spatial.page(found[0].page).line(found[0].line_ids[0])
            rows[at] = replace(rows[at], page=found[0].page, excerpt=line.text[:300])
    schemes = tuple(replace(x, items=tuple(sorted({*x.items, number}))) if x is scheme else x
                    for x in form.schemes)
    evidence = replace(
        form.evidence, missing_items=tuple(n for n in form.evidence.missing_items if n != number),
        dropped=tuple(replace(x, before=x.before + (x.before > at or (
            x.before == at and x.row.number >= number))) for x in form.evidence.dropped))
    return _stored(review, form_index, replace(
        form, questions=tuple(rows), schemes=schemes, evidence=evidence), spatial), at


def remove_item(review: ScientificDocumentReview, form_index: int,
                index: int) -> ScientificDocumentReview:
    """The review without an item that the researcher had added."""
    form = review.instruments[form_index]
    if not 0 <= index < len(form.questions) or not is_added(form.questions[index]):
        raise ValueError("Only an item that you added can be taken out.")
    number = form.questions[index].number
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
    if counts_places(form) and not _leaves_a_gap(rows, index):
        return _stored(review, form_index, _moved(form, number, -1), spatial)
    missing = {*form.evidence.missing_items, *sequence_gaps([row.number for row in rows])}
    if number < max((row.number for row in rows), default=0):
        missing.add(number)
    return _stored(review, form_index, replace(form, evidence=replace(
        form.evidence, missing_items=tuple(sorted(missing)))), spatial)


def _leaves_a_gap(rows, index: int) -> bool:
    """The numbers of the source leave one out between the items around the
    place ``index``: 1.2 and 1.4."""
    if not 0 < index < len(rows):
        return False
    before, after = (row.source_number.split(".") for row in rows[index - 1:index + 1])
    return len(before) == len(after) == 2 and before[0] == after[0] and int(after[1]) > int(before[1]) + 1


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
    others = [_counted_anew(w, len(form.questions)) if form.evidence.by_order else w
              for w in form.warnings if w not in about and not w.startswith("Item number(s) ")]
    at = next((k for k, w in enumerate(form.warnings)
               if w in about or w.startswith("Item number(s) ")), len(others))
    now = [LATE_START] if numbers and min(numbers) > 1 else []
    if form.evidence.missing_items:
        now.append(missing_warning(rows, form.evidence.missing_items))
    return (*others[:at], *now, *others[at:])
