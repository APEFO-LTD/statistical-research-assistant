"""Several forms of one document as one questionnaire (docs D52).

A student questionnaire often has parts that each count from 1: questions
about the respondent, a scale, questions about the day. The import reads and
reviews them as forms of their own (docs D51). Here the reviewed parts become
one questionnaire: each is a page of it with the heading that it has in the
document, in the order of the document. Every part counts from 1, so the names
of its questions and scales get the number of the page.

Nothing is joined unless the researcher takes the parts together. Two forms
that look like versions of one instrument are pointed out.
"""

from __future__ import annotations

from collections import Counter
import re
from typing import Sequence

from scientific_survey_import import DEFAULT_SECTION, InstrumentCandidate, named_by_its_file
from survey_storage import validate_questions

MOST_QUESTIONS, MOST_PARTS = 200, 20        # of a questionnaire (survey_storage)
_PREFIX = "import_"
_WORD = re.compile(r"[^\W\d_]{2,}")


def too_many(counts: Sequence[int]) -> tuple[str, dict] | None:
    """Why so many questions or parts cannot be one questionnaire."""
    if len(counts) > MOST_PARTS:
        return "too_many_parts", {"count": len(counts), "most": MOST_PARTS}
    if sum(counts) > MOST_QUESTIONS:
        return "too_many", {"count": sum(counts), "most": MOST_QUESTIONS}
    return None


def heading_of(form: InstrumentCandidate, source_name: str, title: str = "") -> str:
    """What stands above the questions of the part: its heading in the
    document, and nothing where it has only the name of the file or the
    ``title`` of the whole questionnaire."""
    return "" if form.title == title or named_by_its_file(form.title, source_name) else form.title


def _on_page(name: str, page: int) -> str:
    """"import_q003" of the second part is "import_p2_q003"."""
    return f"{_PREFIX}p{page}_{name.removeprefix(_PREFIX)}"


def join(parts: Sequence[tuple[str, list[dict]]]) -> list[dict]:
    """One questionnaire of the reviewed questions of ``parts``, each with its
    heading."""
    joined = []
    for page, (heading, questions) in enumerate(parts, 1):
        names = {q["key"]: _on_page(q["key"], page) for q in questions}
        for question in questions:
            q = {**question, "key": names[question["key"]], "page": page,
                 "page_title": heading[:80]}
            if q.get("section") == DEFAULT_SECTION:
                q["section"] = ""               # the heading of the page says it
            if q.get("scale_id"):
                q["scale_id"] = _on_page(q["scale_id"], page)
            if q.get("condition"):
                q["condition"] = {**q["condition"], "question": names[q["condition"]["question"]]}
            joined.append(q)
    return validate_questions(joined)


def _own_words(form: InstrumentCandidate) -> list[frozenset]:
    """The words of each statement without those that most of them begin with
    ("In general I …")."""
    texts = [frozenset(_WORD.findall(row.question.get("prompt", "").casefold()))
             for row in form.questions]
    times = Counter(word for text in texts for word in text)
    common = {word for word, count in times.items() if count > 0.6 * len(texts)}
    return [text - common or text for text in texts]


def _alike(one: list[frozenset], other: list[frozenset]) -> bool:
    """Most statements of the shorter form stand in the other one too, with
    most of their words."""
    small, large = sorted((one, other), key=len)
    if len(small) < 5 or len(large) > 1.5 * len(small):
        return False
    places: dict[str, list[int]] = {}
    for k, words in enumerate(large):
        for word in words:
            places.setdefault(word, []).append(k)
    others = 0
    for words in small:
        shared = Counter(k for word in words for k in places.get(word, ()))
        if not any(count >= 0.6 * (len(words) + len(large[k]) - count)
                   for k, count in shared.items()):
            others += 1
            if others > 0.4 * len(small):       # most forms are told apart early
                return False
    return True


def are_versions(one: InstrumentCandidate, other: InstrumentCandidate) -> bool:
    """Two forms with mostly the same statements: "in general" and "in this
    situation", the original and the revised one. A study takes one of them."""
    return _alike(_own_words(one), _own_words(other))


def versions_among(forms: Sequence[InstrumentCandidate]) -> bool:
    words = [_own_words(form) for form in forms]
    return any(_alike(a, b) for i, a in enumerate(words) for b in words[i + 1:])
