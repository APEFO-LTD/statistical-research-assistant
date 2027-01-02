"""What a participant is told before the first question, and what a participant
may refuse and still take part (docs D56C, C1): the format
``sayviq-information``, version 1.

    {"format": "sayviq-information", "format_version": 1,
     "fields": {"responsible": "…", "contact": "…", "purpose": "…", …},
     "kept_until": "2031-12-31",        # the last day on which the answers are kept
     "withdraw_until": "2027-03-31",    # "" when they cannot be taken back
     "choices": [{"id": "quote", "content": "My words may be quoted without my name."}]}

**The program brings the heads and never a sentence.** What a study has to say
is a matter of the researcher, the institution and the law, not of a program;
an empty field stays empty and is not shown. Without the fields in ``NEEDED``
no file for participants is made. Those in ``ASKED_FOR`` are what the GDPR
(Art. 13) asks for when the answers can be traced to a person: the program
cannot know that, so it names the empty ones and stops nobody.

Every change makes the next number of the text (``survey_forms``), and every
response names the one that was shown.
"""

from __future__ import annotations

from datetime import date
import re

FORMAT, VERSION = "sayviq-information", 1
FIELDS = ("responsible", "contact", "office", "purpose", "asked", "basis", "recipients", "kept", "rights", "withdraw", "complaint")
NEEDED = ("responsible", "contact", "purpose", "asked", "kept", "withdraw")
ASKED_FOR = ("office", "basis", "recipients", "rights", "complaint")
MOST = 2000                             # characters of a field
CHOICES_MOST, CHOICE_LEAST, CHOICE_MOST = 5, 5, 300
_CHOICE = re.compile(r"[a-z][a-z0-9_]{0,23}")


class InformationError(ValueError):
    """``qinfo.error.<reason>``."""

    def __init__(self, reason: str, **values):
        super().__init__(reason)
        self.reason, self.values = reason, values


def empty() -> dict:
    return {"format": FORMAT, "format_version": VERSION, "fields": {}, "kept_until": "", "withdraw_until": "", "choices": []}


def checked(data) -> dict:
    """The information as it is kept, complete or not (:func:`missing`)."""
    from survey_collection import is_day

    if not isinstance(data, dict) or data.get("format", FORMAT) != FORMAT or type(data.get("format_version", VERSION)) is not int:
        raise InformationError("format")
    if data.get("format_version", VERSION) > VERSION:
        raise InformationError("newer")
    if set(data) - set(empty()):
        raise InformationError("format")
    fields = data.get("fields", {})
    if not isinstance(fields, dict) or set(fields) - set(FIELDS) or not all(isinstance(text, str) for text in fields.values()):
        raise InformationError("format")
    made = {}
    for name in FIELDS:
        text = _plain(fields.get(name, ""))
        if len(text) > MOST:
            raise InformationError("long", name=name, count=len(text), most=MOST)
        if text:
            made[name] = text
    days = {}
    for name in ("kept_until", "withdraw_until"):
        days[name] = data.get(name, "")
        if days[name] != "" and not is_day(days[name]):
            raise InformationError("day", name=name)
    choices, seen = [], set()
    for one in data.get("choices", []) if isinstance(data.get("choices", []), list) else [None]:
        if not isinstance(one, dict) or set(one) != {"id", "content"} or not isinstance(one["content"], str) or not _CHOICE.fullmatch(str(one["id"])) or one["id"] in seen:
            raise InformationError("choice")
        content = _plain(one["content"])
        if len(content) > CHOICE_MOST:
            raise InformationError("choice_long", most=CHOICE_MOST)
        seen.add(one["id"])
        choices.append({"id": one["id"], "content": content})
    if len(choices) > CHOICES_MOST:
        raise InformationError("choices_many", most=CHOICES_MOST)
    return {"format": FORMAT, "format_version": VERSION, "fields": made, **days, "choices": choices}


def _plain(text: str) -> str:
    """Without spaces around it and without characters that nobody typed."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return "".join(sign for sign in text if sign in "\n\t" or sign.isprintable()).strip()


def missing(information: dict, today: date | None = None) -> list[str]:
    """What keeps a file for participants from being made: names of fields,
    ``kept_until``, ``kept_over`` (that day is over), ``withdraw_late`` (after
    the answers are gone), ``withdraw_over`` and ``choice`` (one without words)."""
    fields, today = information["fields"], (today or date.today()).isoformat()
    found = [name for name in NEEDED if not fields.get(name)]
    kept, withdraw = information["kept_until"], information["withdraw_until"]
    if not kept:
        found.append("kept_until")
    elif kept < today:
        found.append("kept_over")
    if withdraw and kept and withdraw > kept:
        found.append("withdraw_late")
    if withdraw and withdraw < today:
        found.append("withdraw_over")
    if any(len(one["content"]) < CHOICE_LEAST for one in information["choices"]):
        found.append("choice")
    return found


def left_empty(information: dict) -> list[str]:
    """What is asked for when answers can be traced to a person, and is not said."""
    return [name for name in ASKED_FOR if not information["fields"].get(name)]


def for_page(information: dict, fingerprint: str) -> dict:
    """As the page needs it: the fields in their order, and nothing empty."""
    return {"fingerprint": fingerprint, "fields": [{"name": name, "content": information["fields"][name]} for name in FIELDS if name in information["fields"]],
            "kept_until": information["kept_until"], "withdraw_until": information["withdraw_until"], "choices": information["choices"]}


__all__ = ["ASKED_FOR", "CHOICES_MOST", "CHOICE_MOST", "FIELDS", "FORMAT", "InformationError", "MOST", "NEEDED", "VERSION", "checked", "empty",
           "for_page", "left_empty", "missing"]
