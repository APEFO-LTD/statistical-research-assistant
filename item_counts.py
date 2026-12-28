"""What became of the items of a document on their way into a questionnaire
(docs D53).

The program reads; the researcher compares. The two are counted apart, once,
for the review, the confirmation, the draft, the published version and the
questionnaire file, so that every place says the same:

    read - left out + added = taken into the questionnaire

``compared`` counts what the researcher marked as compared with the source,
one by one. That the program has no note on an item is never counted as that:
it can have misread what it is sure of.
"""

from __future__ import annotations

from dataclasses import dataclass, fields

from added_items import is_added, missing_numbers


@dataclass(frozen=True)
class ItemCounts:
    read: int = 0               # lines that the program read as items
    left_out: int = 0           # of them: no items, the researcher left them out
    added: int = 0              # items that the researcher put in
    compared: int = 0           # items in the list, marked as compared one by one
    to_check: int = 0           # with a note of the program, and not compared yet
    missing: int = 0            # numbers that the sequence lacks and nobody explained
    absent: int = 0             # numbers that the source leaves out as well, as was confirmed
    unnumbered: int = 0         # lines like questions without a number that were not taken

    @property
    def taken(self) -> int:
        """The items that go into the questionnaire."""
        return self.read - self.left_out + self.added

    def __add__(self, other: "ItemCounts") -> "ItemCounts":
        return ItemCounts(*(getattr(self, x.name) + getattr(other, x.name) for x in fields(self)))

    def record(self) -> dict[str, int]:
        """What the questionnaire keeps of it. What was still open stopped no
        one from going on, and is kept too."""
        return {"read": self.read, "left_out": self.left_out, "added": self.added, "taken": self.taken,
                "compared": self.compared, "not_compared": self.taken - self.compared,
                "absent": self.absent, "not_taken": self.unnumbered}


def counts_of(form, reviewed, checks, flagged, unnumbered: int = 0) -> ItemCounts:
    """The counts of one form: ``reviewed``, the places that the researcher
    marked as compared; ``checks``, what was confirmed for all of it;
    ``flagged``, the places with a note of the program."""
    added = sum(map(is_added, form.questions))
    left_out = len(form.evidence.dropped)
    gaps, confirmed = len(missing_numbers(form)), bool(checks.get("items"))
    reviewed = {i for i in reviewed if 0 <= i < len(form.questions)}
    return ItemCounts(
        read=len(form.questions) - added + left_out, left_out=left_out, added=added,
        compared=len(reviewed), to_check=len(set(flagged) - reviewed),
        missing=0 if confirmed else gaps, absent=gaps if confirmed else 0, unnumbered=unnumbered)


__all__ = ["ItemCounts", "counts_of"]
