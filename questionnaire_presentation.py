"""How a questionnaire is shown to participants, apart from what it asks
(docs D57, S1): the format ``sayviq-presentation``, version 1.

    {"format": "sayviq-presentation", "format_version": 1,
     "way": "section",                      # section, compact, single or classic
     "sections": {"calm_1": "compact"},     # a section by its first question: its own way
     "auto_advance": false,                 # one question at a time: go on after an answer
     "progress": true,                      # where a person is
     "limits": {}}                          # what a standardised instrument forbids

**It holds no word, no name, no code and no rule of the questionnaire**, and it
cannot change one: the fingerprint of a published version is the same in every
way of showing. What each way draws is in ``respondent/``; which screens there
are is worked out by ``questionnaire_flow`` and ``respondent/flow.mjs`` alike.

Data only. What the format does not know is refused, not left out: a file from
a later program must not lose something in silence.
"""

from __future__ import annotations

FORMAT, VERSION = "sayviq-presentation", 1
# section: a section on a screen, answers as a list. compact: the same, with the
# answers of neighbours that have the same ones side by side. single: one
# question. classic: the pages as they were written.
WAYS = ("section", "compact", "single", "classic")
BEFORE = "classic"                       # how every page looked before D57
NOTE_MOST = 300                          # characters: where a limit is written down


class PresentationError(ValueError):
    """``qlook.error.<reason>``."""

    def __init__(self, reason: str, **values):
        super().__init__(reason)
        self.reason, self.values = reason, values


def checked(data, questions=None) -> dict:
    """The presentation as it is kept, with every value said. ``questions``:
    those it is for; what it says of sections that are not there is left out,
    because a draft changes after its look was chosen."""
    if not isinstance(data, dict) or data.get("format", FORMAT) != FORMAT:
        raise PresentationError("format")
    version = data.get("format_version", VERSION)
    if type(version) is not int or version < 1:
        raise PresentationError("format")
    if version > VERSION:
        raise PresentationError("newer")
    if unknown := set(data) - {"format", "format_version", "way", "sections", "auto_advance", "progress", "limits"}:
        raise PresentationError("unknown", name=str(min(unknown))[:40])
    way, sections = data.get("way", "section"), data.get("sections", {})
    if way not in WAYS:
        raise PresentationError("way", name=str(way)[:40])
    if not isinstance(sections, dict) or not all(isinstance(key, str) and one in WAYS for key, one in sections.items()):
        raise PresentationError("sections")
    for name in ("auto_advance", "progress"):
        if type(data.get(name, False)) is not bool:
            raise PresentationError(name)
    if questions is not None:
        from questionnaire_flow import blocks

        there = {block.keys[0] for block in blocks(questions)}
        sections = {key: one for key, one in sections.items() if key in there}
    return {"format": FORMAT, "format_version": VERSION, "way": way, "sections": dict(sorted(sections.items())),
            "auto_advance": data.get("auto_advance", False), "progress": data.get("progress", True),
            "limits": _limits(data.get("limits", {}))}


# ------------------------------------------------- what an instrument forbids
def _limits(data) -> dict:
    """The rules of a standardised instrument about its look, as its manual or
    its licence says them: ``ways`` that are allowed, ``no_advance``,
    ``no_pictures``, ``source`` (where that is written), and ``opened``: the
    researcher goes beyond them, and the form and the report say so."""
    if not isinstance(data, dict) or set(data) - {"ways", "no_advance", "no_pictures", "source", "opened"}:
        raise PresentationError("limits")
    if not data:
        return {}
    ways, source = data.get("ways", list(WAYS)), data.get("source", "")
    if not isinstance(ways, (list, tuple)) or not ways or not set(ways) <= set(WAYS) or not isinstance(source, str) or \
            len(source) > NOTE_MOST or any(type(data.get(name, False)) is not bool for name in ("no_advance", "no_pictures", "opened")):
        raise PresentationError("limits")
    return {"ways": [way for way in WAYS if way in ways], "no_advance": data.get("no_advance", False),
            "no_pictures": data.get("no_pictures", False), "source": source.strip(), "opened": data.get("opened", False)}


def beyond(presentation: dict, pictures: bool = False) -> list[str]:
    """Which limits of the instrument this look goes beyond: ``ways``,
    ``no_advance``, ``no_pictures``."""
    limits = presentation["limits"]
    if not limits:
        return []
    used = {presentation["way"], *presentation["sections"].values()}
    single = "single" in used
    return [name for name, wrong in (("ways", not used <= set(limits["ways"])),
                                     ("no_advance", limits["no_advance"] and single and presentation["auto_advance"]),
                                     ("no_pictures", limits["no_pictures"] and pictures)) if wrong]


__all__ = ["BEFORE", "FORMAT", "NOTE_MOST", "PresentationError", "VERSION", "WAYS", "beyond", "checked"]
