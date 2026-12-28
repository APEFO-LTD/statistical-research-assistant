"""Lines that were read as items and are none (docs D51).

The researcher takes them out: a note under the form ("21. Thank you for your
time"), a row of sums, a heading. The line stays where it stood in the list,
marked as no item, and can be put back as it was, with its wording, its scale
and its place in the source.

The number of such a line is not missing: the researcher has looked at it.
Where the source prints numbers, the others keep theirs; where the program
gave the items the numbers of their places, those after it move up by one.
"""

from __future__ import annotations

from dataclasses import replace
import re

from added_items import _keyed, _stored, is_added
from item_levels import shown_number
from scientific_survey_import import (
    InstrumentCandidate, ScientificDocumentReview, proposed_scheme_question,
    renewed_scheme_notes,
)
from scoring_evidence import DroppedItem

NOT_SHARED = "Researcher marked this item as not a shared scale."


def drop_item(review: ScientificDocumentReview, form_index: int,
              index: int) -> tuple[ScientificDocumentReview, int]:
    """The review without a line that is no item, and the place that the
    line has among those that were taken out."""
    form = review.instruments[form_index]
    if not 0 <= index < len(form.questions) or is_added(form.questions[index]):
        raise ValueError("Only an item that was read can be left out like this.")
    if len(form.questions) < 2:
        raise ValueError("A form keeps at least one item.")
    row, spatial, links = form.questions[index], review.spatial, ()
    if spatial is not None:
        from ocr_layout import question_links, remove_question

        links = question_links(spatial, form_index, index)
        spatial = remove_question(spatial, form_index, index)
    scheme = next((x for x in form.schemes if x.id == row.scheme_id), None)
    alone = scheme is not None and sum(x.scheme_id == scheme.id for x in form.questions) == 1
    dropped = DroppedItem(row, index, scheme, alone, links)
    earlier = [x for x in form.evidence.dropped if x.before <= index]
    later = [replace(x, before=x.before - 1) for x in form.evidence.dropped if x.before > index]
    form = replace(
        form, questions=(*form.questions[:index], *form.questions[index + 1:]),
        schemes=tuple(x for x in form.schemes if not (alone and x is scheme)),
        evidence=replace(form.evidence, dropped=(*earlier, dropped, *later)))
    form = renumbered(form, row.number, index, -1) if form.evidence.by_order else \
        _on_scales(form, lambda n: None if n == row.number else n)
    return _stored(review, form_index, replace(form, questions=tuple(_keyed(form.questions))),
                   spatial), len(earlier)


def put_back(review: ScientificDocumentReview, form_index: int,
             place: int) -> tuple[ScientificDocumentReview, int]:
    """The review with a line that was taken out as an item again, and where
    it is; ``place`` counts the lines that were taken out."""
    form = review.instruments[form_index]
    if not 0 <= place < len(form.evidence.dropped):
        raise ValueError("Only an item that was taken out can be put back.")
    item = form.evidence.dropped[place]
    row, at = item.row, item.before
    read_as = row.read_as or row.number
    if form.evidence.by_order:
        number = form.questions[at].number if at < len(form.questions) else \
            form.questions[-1].number + 1
        form = renumbered(form, number - 1, at, 1)
    else:
        number = item.number or row.number
        if any(x.number == number for x in form.questions):
            raise ValueError(f"Item {shown_number(row)} is there already.")
    if number != row.number:                    # items before it were put in or left out
        named = "" if form.evidence.by_order or shown_number(row) == str(number) else shown_number(row)
        row = replace(row, number=number, source_number=named,
                      read_as=0 if number == read_as else read_as)
    schemes = (*form.schemes, replace(item.scheme, items=(), reverse_items=())) if item.alone \
        else form.schemes
    scheme = next((x for x in schemes if x.id == row.scheme_id), None)
    if scheme is not None:
        row = replace(row, question=proposed_scheme_question(row.question, scheme),
                      notes=renewed_scheme_notes(row.notes, scheme))
        renewed = _with_item(scheme, row.number, _was_reverse(form, item, row.number), item.scheme)
        schemes = tuple(renewed if x is scheme else x for x in schemes)
    elif row.scheme_id is not None:             # meanwhile the scale was given up
        question = {name: value for name, value in row.question.items()
                    if name not in ("options", "value_labels", "scale_id")}
        row = replace(row, scheme_id=None, matrix_row=None, notes=(*row.notes, NOT_SHARED),
                      question={**question, "kind": "short_text", "reverse_scored": False})
    spatial = review.spatial
    if spatial is not None:
        from ocr_layout import put_question_back

        spatial = put_question_back(spatial, form_index, at, item.links)
    others = form.evidence.dropped
    evidence = replace(form.evidence, dropped=(
        *others[:place], *(replace(x, before=x.before + 1) for x in others[place + 1:])))
    rows = _keyed([*form.questions[:at], row, *form.questions[at:]])
    return _stored(review, form_index, replace(
        form, questions=tuple(rows), schemes=schemes, evidence=evidence), spatial), at


def _was_reverse(form: InstrumentCandidate, item: DroppedItem, number: int) -> bool:
    """Whether an item is reverse-keyed: as the researcher had confirmed it,
    else as the source says."""
    if item.scheme.reverse_confirmed or not form.evidence.by_order:
        return item.row.number in item.scheme.reverse_items
    return number in form.scoring.reverse_numbers


def _with_item(scheme, number: int, reverse: bool, then):
    """A scale with an item on it again. A list of reverse items that was
    confirmed without this one has to be confirmed again if it is one."""
    return replace(
        scheme, items=tuple(sorted({*scheme.items, number})),
        reverse_items=tuple(sorted({*scheme.reverse_items, *([number] if reverse else ())})),
        reverse_confirmed=scheme.reverse_confirmed and (then.reverse_confirmed or not reverse))


def renumbered(form: InstrumentCandidate, number: int, index: int,
               step: int) -> InstrumentCandidate:
    """The items from ``index`` on moved by ``step`` places; ``number`` is
    the one before which nothing changes."""
    rows = tuple(row if k < index else replace(row, number=row.number + step, read_as=_read_as(row, step))
                 for k, row in enumerate(form.questions))
    form = replace(form, questions=rows)
    return _on_scales(form, lambda n: n + step if n > number else (
        None if step < 0 and n == number else n))


def _read_as(row, step: int) -> int:
    """The number an item was read with, for one that moves; 0 when it is that
    of the item again, or when it was not read."""
    number = row.read_as or row.number
    return 0 if is_added(row) or number == row.number + step else number


def _on_scales(form: InstrumentCandidate, now) -> InstrumentCandidate:
    """The scales with the numbers that their items have ``now`` (None: it is
    no item any more). Where the source prints no numbers, what it says about
    reverse items counts the items as they are; what the researcher has
    confirmed goes with them."""
    schemes = []
    for scheme in form.schemes:
        items = tuple(n for n in map(now, scheme.items) if n is not None)
        said = form.scoring.reverse_numbers
        unchanged = scheme.reverse_items == tuple(n for n in said if n in scheme.items)
        reverse = tuple(n for n in said if n in items) if (
            form.evidence.by_order and unchanged and not scheme.reverse_confirmed) else tuple(
                n for n in map(now, scheme.reverse_items) if n is not None)
        schemes.append(replace(scheme, items=items, reverse_items=reverse))
    return replace(form, schemes=tuple(schemes))


_ONE = re.compile(r"^(Item )(\d+)(?=, )")
_SEVERAL = re.compile(r"(?<=item\(s\) )\d+(?:, \d+)*")


def said_now(form: InstrumentCandidate, text: str) -> str | None:
    """A note of the importer with the numbers that the items have now; None
    if it is about nothing but lines that were taken out."""
    if not form.evidence.dropped and not any(row.read_as for row in form.questions):
        return text
    now = _numbers_now(form)
    one = _ONE.match(text)
    if one:
        number = now(int(one[2]))
        return None if number is None else f"{one[1]}{number}{text[one.end():]}"
    several = _SEVERAL.search(text)
    if several is None:
        return text
    numbers = [n for n in map(now, map(int, several[0].split(", "))) if n is not None]
    return text[:several.start()] + ", ".join(map(str, numbers)) + text[several.end():] \
        if numbers else None


def _numbers_now(form: InstrumentCandidate):
    """From the number an item was read with to the one it has."""
    now: dict[int, int | None] = {x.row.read_as or x.row.number: None for x in form.evidence.dropped}
    now |= {row.read_as or row.number: row.number for row in form.questions if not is_added(row)}
    return lambda n: now.get(n, n)
