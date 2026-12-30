"""Random questionnaires and people who answer them (docs D56B). Every answer
is invented; the same seed gives the same people."""

from __future__ import annotations

import json
import random

import survey_information as si
import survey_keys as keys
from survey_rules import clean_answers, question_is_visible, validate_questions

KINDS = ("likert5", "likert7", "rating_scale", "single_choice", "multiple_choice", "yes_no",
         "number", "short_text", "long_text", "date", "consent")
RATING = {"likert5", "likert7", "rating_scale"}
PARENTS = RATING | {"single_choice", "yes_no", "number"}
# Names that mean something in JavaScript are variable names like any other.
NAMES = ("constructor", "toString", "valueOf", "hasOwnProperty", "length", "name", "answers")
WORDS = ("Never", "Sometimes", "Often", "Nekad", "Bieži", "Dažreiz", "Никогда", "Часто", "Иногда",
         "None of these", "A, B", "“quoted”", "😀 smile", "<b>bold</b>", "=1+1", "नमस्ते", "שלום", "50 %",
         "Yes", "DK", "3")
TEXTS = ("Mācos vakaros", "Учусь по вечерам", "a <b> & \"c\"", "Line one\nLine two; with, commas",
         "😀 fine", "=HYPERLINK(\"http://x\")", "</script><script>alert(1)</script>", "שלום", "@x", "-5",
         "x" * 500)
JUNK = (None, "", "  ", "x", 0, 6, 8, -4, 2.5, True, False, [], ["x"], "DK", "PNA", "3", "2.50", "1e3", "nan",
        1e13, "2026-02-30", "2026-12-31", "20261231", "0000-01-01", "31.12.2026", "Yes", "yes", "No", {"a": 1},
        "a" * 501, "ж" * 2001, "😀" * 500, "😀" * 501, " text ", "a\x0bb", "a\ud800b", "\ufeff", "\x85", "a\x85",
        "toString", ["Yes", "Yes"], [1], "a\r\nb")


def question(r: random.Random, number: int, before: list[dict]) -> dict:
    kind = r.choice(KINDS)
    name = NAMES[number] if number < len(NAMES) and r.random() < .15 else f"q{number}"
    q = {"key": name, "prompt": f"Question {number}?", "kind": kind, "required": r.random() < .4,
         "page": 1 + number // 4}
    if kind in ("single_choice", "multiple_choice"):
        q["options"] = r.sample(WORDS, r.randint(2, 6))
        if kind == "multiple_choice" and r.random() < .4:
            q["none_option"] = r.choice(q["options"])
    if kind == "rating_scale":
        codes = r.sample(range(-3, 11), r.randint(2, 7))
        q["value_labels"] = {str(code): f"{r.choice(WORDS)} {code}" for code in codes}
    if kind in RATING and r.random() < .4:
        q["missing_options"] = {"DK": "Don't know", "PNA": "Prefer not to say"}
    parents = [p for p in before if p["kind"] in PARENTS]
    if kind == "consent":
        q["required"] = True
    elif parents and r.random() < .5:
        parent = r.choice(parents)
        if parent["kind"] in ("single_choice", "yes_no"):
            operator = r.choice(("equals", "not_equals"))
            value = r.choice(parent["options"] if parent["kind"] == "single_choice" else ("Yes", "No"))
        else:
            operator = r.choice(("equals", "not_equals", "greater", "less"))
            value = r.choice((3, 2.5, 0, -1, 12)) if parent["kind"] == "number" else \
                int(r.choice(list(parent.get("value_labels") or range(1, 6))))
        q["condition"] = {"question": parent["key"], "operator": operator, "value": value}
    return q


def questionnaire(r: random.Random, most: int = 14) -> list[dict]:
    items: list[dict] = []
    for number in range(r.randint(2, most)):
        items.append(question(r, number, items))
    return validate_questions(items)


def every_kind() -> list[dict]:
    """A questionnaire with every kind of question and both ways of a rule."""
    agree = {str(i): text for i, text in enumerate(
        ("Strongly disagree", "Disagree", "Neither", "Agree", "Strongly agree"), 1)}
    return validate_questions([
        {"key": "consent", "prompt": "I have read the information and agree to take part.",
         "kind": "consent", "required": True, "page": 1, "page_title": "Before you begin"},
        {"key": "programme", "prompt": "What do you study?", "kind": "single_choice", "page": 2,
         "options": ["Business", "Engineering", "Mākslas", "Something else"], "required": True,
         "page_title": "About you", "section": "Studies"},
        {"key": "other", "prompt": "Which programme?", "kind": "short_text", "required": True, "page": 2,
         "section": "Studies",
         "condition": {"question": "programme", "operator": "equals", "value": "Something else"}},
        {"key": "works", "prompt": "Do you have a job beside your studies?", "kind": "yes_no",
         "required": True, "page": 2, "section": "Work"},
        {"key": "hours", "prompt": "How many hours a week do you work?", "kind": "number", "page": 2,
         "section": "Work", "condition": {"question": "works", "operator": "equals", "value": "Yes"}},
        {"key": "tired", "prompt": "What makes long hours hard?", "kind": "long_text", "page": 2,
         "section": "Work", "condition": {"question": "hours", "operator": "greater", "value": 20}},
        {"key": "sources", "prompt": "Where did you look for literature last month?",
         "kind": "multiple_choice", "required": True, "page": 3,
         "options": ["University library", "Academic search engine", "Open-access journals",
                     "None of these"], "none_option": "None of these"},
        *({"key": f"calm_{i}", "prompt": text, "kind": "rating_scale", "value_labels": agree,
           "missing_options": {"DK": "I do not know", "PNA": "I prefer not to answer"},
           "required": True, "page": 3, "scale_id": "calm", "reverse_scored": i == 3}
          for i, text in enumerate(("I slept well before the last examination.",
                                    "I knew what to expect.", "I was afraid to fail."), 1)),
        {"key": "mood", "prompt": "How was the last week?", "kind": "likert5", "page": 4,
         "value_labels": {"1": "very bad", "2": "bad", "3": "so-so", "4": "good", "5": "very good"}},
        {"key": "examined", "prompt": "When was the last examination?", "kind": "date", "page": 4},
        {"key": "sure", "prompt": "How sure are you of your answers?", "kind": "likert7",
         "min_label": "not at all", "max_label": "completely", "required": True, "page": 4},
    ])


def answer(r: random.Random, q: dict):
    """An answer as the page writes it, or None."""
    if not q["required"] and r.random() < .2:
        return None
    kind = q["kind"]
    if kind in RATING:
        codes = [int(c) for c in q["value_labels"]] if kind == "rating_scale" else \
            list(range(1, int(kind[-1]) + 1))
        return r.choice([*codes, *codes, *q["missing_options"]])
    if kind == "single_choice":
        return r.choice(q["options"])
    if kind == "multiple_choice":
        none = q.get("none_option")
        if none and r.random() < .2:
            return [none]
        chosen = [o for o in q["options"] if o != none and r.random() < .5]
        return chosen or [next(o for o in q["options"] if o != none)]
    return {"yes_no": lambda: r.choice(("Yes", "No")), "consent": lambda: True,
            "number": lambda: r.choice((0, 12, 38, 2.5, -1, 1000000, 10 ** 12, 0.1, round(r.uniform(-50, 90), 3))),
            "short_text": lambda: r.choice(TEXTS).split("\n")[0],
            "long_text": lambda: r.choice(TEXTS), "date": lambda: f"20{r.randint(10, 26)}-{r.randint(1, 12):02}-"
                                                                  f"{r.randint(1, 28):02}"}[kind]()


def person(r: random.Random, questions: list[dict]) -> dict:
    """What a person answers who sees only the questions that are asked."""
    given, seen = {}, {}
    for q in questions:
        value = answer(r, q) if question_is_visible(q, seen) else None
        seen[q["key"]] = 1 if value is True else value
        if value is not None:
            given[q["key"]] = value
    clean_answers(questions, given, exact=True)      # by construction
    return given


def broken(r: random.Random, questions: list[dict], given: dict) -> dict:
    """The same with one to three answers that may be wrong."""
    made = dict(given)
    for q in r.sample(questions, min(len(questions), r.randint(1, 3))):
        made[q["key"]] = r.choice(JUNK) if r.random() < .8 else answer(r, q)
        if q.get("none_option") and r.random() < .3:
            made[q["key"]] = r.sample(q["options"], 2)      # sometimes "none" beside another
    if r.random() < .05:
        made["not_there"] = 1
    return made


def typed(questions: list[dict], given: dict) -> dict:
    """The same answers as the form of the program gives them: what stands in
    a field is a text."""
    kinds = {q["key"]: q["kind"] for q in questions}
    return {key: str(value) if kinds[key] in RATING | {"number"} else value for key, value in given.items()}


def identifier(r: random.Random) -> str:
    return f"{r.getrandbits(128):032x}"


INFORMATION = si.checked({
    "fields": {"responsible": "An invented researcher, Institute of Made-up Studies", "contact": "study@example.org", "purpose": "To try a page.",
               "asked": "Some questions. Five minutes.", "kept": "On one computer.", "withdraw": "Write to the address above and give the code."},
    "kept_until": "9998-12-31", "withdraw_until": "9998-06-30",
    "choices": [{"id": "quote", "content": "Words of mine may be quoted without my name."}, {"id": "reuse", "content": "My answers may be kept for later research."}]})
SHOWN = {"form": "f" * 64, "information": "e" * 64, "choices": {"quote": True, "reuse": None}}


def response_text(study, given: dict, name: str, *, day: str = "2026-12-30", key: str = "", version: int = 2,
                  bound: bytes | None = None, plain_letters: bool = False, **changed) -> str:
    """A response file as the page writes it (respondent/seal.mjs) for the
    collection ``study``; ``version`` 1: as the page of D56B did; ``changed``
    puts other things into it, as somebody could who builds one by hand."""
    data = {"format": "sayviq-response", "format_version": version, "collection": study.id,
            "questionnaire": study.questionnaire, "response_id": name, "completed_on": day, "page": version,
            **(SHOWN if version > 1 else {}), "answers": given}
    for part, value in changed.items():
        if value is ...:
            data.pop(part)
        else:
            data[part] = value
    plain = json.dumps(data, ensure_ascii=plain_letters, separators=(",", ":"))
    return sealed_text(study, plain.encode("utf-8", "surrogatepass"), key=key, bound=bound, version=version)


def sealed_text(study, plain: bytes, *, key: str = "", bound: bytes | None = None, version: int = 2) -> str:
    full = plain + b" " * (-len(plain) % 2048)
    sealed = keys.seal(key or study.public_key, study.bound(version) if bound is None else bound, full)
    return f"sayviq-response.{version}.{study.id}.{keys.to_text(sealed)}"
