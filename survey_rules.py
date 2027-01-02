"""The rules of a questionnaire: what it may hold, which question is asked, and
what a valid answer is (docs D45, D56B).

Nothing here reads a file, a database or a screen, and nothing needs a library.
``survey_storage`` keeps questionnaires and responses by these rules. The page
for respondents has the same ones in JavaScript (``respondent/rules.js``), and
``tests/test_respondent_rules.py`` holds the two equal with random
questionnaires. The rules here have the last word: a response that comes as a
file is checked by them again (:func:`clean_answers`).
"""

from __future__ import annotations

from datetime import date
import math
import re
from typing import Any

NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,63}$")
ALLOWED_TYPES = {
    "likert5", "likert7", "single_choice", "multiple_choice", "yes_no",
    "number", "short_text", "long_text", "date", "consent", "rating_scale",
}
CONDITION_OPS = {"equals", "not_equals", "greater", "less"}
TEXT_LIMITS = {"short_text": 500, "long_text": 2000}         # characters
# Characters that no text has, and that a Word file or a database cannot keep:
# control characters except the tab and the new line, and halves of characters.
_UNWRITABLE = re.compile("[\x00-\x08\x0b-\x1f\x7f\ud800-\udfff]")


def _check_condition(condition, earlier: dict[str, dict]) -> dict | None:
    if condition is None or condition == {}:
        return None
    if not isinstance(condition, dict):
        raise ValueError("Visibility condition must be a structured rule.")
    if set(condition) != {"question", "operator", "value"}:
        raise ValueError("Use question, operator, value for a conditional rule.")
    parent = str(condition["question"])
    if parent not in earlier:
        raise ValueError(
            "Conditional question must depend on an EARLIER question "
            "(not itself or a later question)."
        )
    kind = earlier[parent]["kind"]
    op = str(condition["operator"])
    if op not in CONDITION_OPS:
        raise ValueError("Unsupported visibility condition operator.")
    if kind not in {"single_choice", "yes_no", "likert5", "likert7", "rating_scale", "number"}:
        raise ValueError("Conditions require a choice or numeric earlier question.")
    if kind in {"single_choice", "yes_no"}:
        if op not in {"equals", "not_equals"}:
            raise ValueError("Choice conditions support equals / not_equals only.")
        allowed = earlier[parent]["options"] if kind == "single_choice" else ["Yes", "No"]
        value = str(condition["value"])
        if value not in allowed:
            raise ValueError("Conditional value must be a listed answer option.")
    else:
        try:
            value = float(condition["value"])
        except (TypeError, ValueError) as err:
            raise ValueError("Numeric conditional value is invalid.") from err
        if not math.isfinite(value):
            raise ValueError("Numeric conditional value must be finite.")
        if kind.startswith("likert") and not (1 <= value <= int(kind[-1])):
            raise ValueError("Likert conditional value is outside response scale.")
        if (kind == "rating_scale" and
                (not value.is_integer() or
                 str(int(value)) not in earlier[parent]["value_labels"])):
            raise ValueError("Conditional rating value must be a defined scale code.")
    return {"question": parent, "operator": op, "value": value}


def validate_questions(questions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not 1 <= len(questions) <= 200:
        raise ValueError("Create between 1 and 200 questions.")
    normalized: list[dict[str, Any]] = []
    earlier = {}
    page_titles: dict[int, str] = {}
    previous_page = 1
    for item in questions:
        if not normalized and item.get("page", 1) != 1:
            raise ValueError("The questionnaire must start on page 1.")
        key = str(item.get("key", "")).strip()
        prompt = str(item.get("prompt", "")).strip()
        kind = str(item.get("kind", "")).strip()
        required = bool(item.get("required", False))
        if not NAME_PATTERN.fullmatch(key) or key.lower() in {
            "response_id", "submitted_at", "survey_id",
        }:
            raise ValueError(f"Invalid question variable: {key}")
        if key in earlier:
            raise ValueError(f"Duplicate question variable: {key}")
        if not 2 <= len(prompt) <= 300:
            raise ValueError(f"Question {key} needs a prompt of 2–300 characters.")
        if kind not in ALLOWED_TYPES:
            raise ValueError(f"Unsupported question type: {kind}")
        options = [str(x).strip() for x in item.get("options", [])]
        if kind in {"single_choice", "multiple_choice"}:
            if not 2 <= len(options) <= 12:
                raise ValueError("Choice questions need 2–12 options.")
            if any(not v or len(v) > 120 for v in options):
                raise ValueError("Choice labels must be 1–120 characters.")
            if len(options) != len(set(options)):
                raise ValueError("Choice options must be unique.")
        elif options:
            raise ValueError("Only choice questions may specify options.")
        # "None of these" (docs D42): one of the options that excludes the rest.
        none_option = str(item.get("none_option") or "").strip()
        if none_option and kind != "multiple_choice":
            raise ValueError("Only a question with several answers can have an answer "
                             "that excludes the others.")
        if none_option and none_option not in options:
            raise ValueError("The answer that excludes the others must be one of the options.")
        if kind == "consent" and not required:
            raise ValueError("Consent questions must be required.")
        section = str(item.get("section", "")).strip()
        if len(section) > 80:
            raise ValueError("Section name must be no longer than 80 characters.")
        page = item.get("page", 1)
        if isinstance(page, bool) or not isinstance(page, int) or not 1 <= page <= 20:
            raise ValueError("Page must be an integer from 1 to 20.")
        if page < previous_page or page > previous_page + 1:
            raise ValueError("Question pages must be consecutive and in order.")
        previous_page = page
        page_title = str(item.get("page_title", "")).strip()
        if len(page_title) > 80:
            raise ValueError("Page title must be 80 characters or shorter.")
        if page_title:
            if page_titles.get(page, page_title) != page_title:
                raise ValueError("Questions on the same page must share a page title.")
            page_titles[page] = page_title
        scale_id = str(item.get("scale_id", "")).strip()
        if scale_id and not NAME_PATTERN.fullmatch(scale_id):
            raise ValueError("Scale ID must be a valid variable-style name.")
        reversed_key = item.get("reverse_scored", False)
        if not isinstance(reversed_key, bool):
            raise ValueError("Reverse-scored flag must be True or False.")
        if reversed_key and kind not in {"likert5", "likert7", "rating_scale"}:
            raise ValueError("Only numeric rating items can be marked reverse-scored.")
        if reversed_key and not scale_id:
            raise ValueError("Assign a scale ID to reverse-scored items.")
        raw_labels = item.get("value_labels") or {}
        if not isinstance(raw_labels, dict):
            raise ValueError("Value labels must map numeric codes to text.")
        value_labels: dict[str, str] = {}
        if raw_labels:
            if kind not in {"likert5", "likert7", "rating_scale"}:
                raise ValueError("Value labels are supported for numeric scales only.")
            if kind == "rating_scale":
                if not 2 <= len(raw_labels) <= 11:
                    raise ValueError("Custom rating scales need 2–11 labeled values.")
                for code, label in raw_labels.items():
                    if (not isinstance(code, str) or
                            not re.fullmatch(r"-?(0|[1-9][0-9]*)", code) or
                            not -100 <= int(code) <= 100):
                        raise ValueError("Rating codes must be unique integers from -100 to 100.")
                    if not isinstance(label, str) or not 1 <= len(label.strip()) <= 100:
                        raise ValueError("Value labels must be 1–100 characters.")
                    value_labels[code] = label.strip()
                value_labels = dict(sorted(value_labels.items(), key=lambda x: int(x[0])))
            else:
                expected = {str(n) for n in range(1, int(kind[-1]) + 1)}
                if set(raw_labels) != expected:
                    raise ValueError("Provide a label for every numeric Likert code.")
                for n in range(1, int(kind[-1]) + 1):
                    label = raw_labels[str(n)]
                    if not isinstance(label, str) or not 1 <= len(label.strip()) <= 100:
                        raise ValueError("Value labels must be 1–100 characters.")
                    value_labels[str(n)] = label.strip()
            if len(set(value_labels.values())) != len(value_labels):
                raise ValueError("Numeric scale value labels must be distinct.")
        if kind == "rating_scale" and not value_labels:
            raise ValueError("Custom rating scales require labeled numeric codes.")
        raw_missing = item.get("missing_options") or {}
        if not isinstance(raw_missing, dict):
            raise ValueError("Missing options must be a code-to-label mapping.")
        if raw_missing and kind not in {"likert5", "likert7", "rating_scale"}:
            raise ValueError("Missing options are supported on numeric scales only.")
        if set(raw_missing) - {"DK", "PNA"}:
            raise ValueError("Missing option codes must be DK and/or PNA.")
        if any(not isinstance(label, str) or not 1 <= len(label.strip()) <= 100
               for label in raw_missing.values()):
            raise ValueError("Missing option labels must be 1–100 characters.")
        missing_options = {code: raw_missing[code].strip()
                           for code in ("DK", "PNA") if code in raw_missing}
        if len(set(missing_options.values())) != len(missing_options):
            raise ValueError("Missing option labels must be distinct.")
        anchors = [
            str(item.get("min_label", "")).strip(),
            str(item.get("max_label", "")).strip(),
        ]
        if any(len(v) > 80 for v in anchors):
            raise ValueError("Scale anchor labels must be at most 80 characters.")
        condition = _check_condition(item.get("condition"), earlier)
        if kind == "consent" and condition is not None:
            raise ValueError("Consent questions cannot be conditional.")
        normalized_item = {
            "key": key, "prompt": prompt, "kind": kind,
            "required": required, "options": options,
            "section": section, "page": page, "page_title": page_title,
            "scale_id": scale_id, "reverse_scored": reversed_key,
            "min_label": anchors[0], "max_label": anchors[1],
            "value_labels": value_labels, "missing_options": missing_options,
            "condition": condition,
        }
        if none_option:             # a questionnaire without one stays as it was
            normalized_item["none_option"] = none_option
        normalized.append(normalized_item)
        earlier[key] = normalized_item
    # A reason column must never overwrite an actual question variable.
    keys = {q["key"] for q in normalized}
    for q in normalized:
        if q["missing_options"] and q["key"] + "__missing_reason" in keys:
            raise ValueError("Missing reason column conflicts with a question key.")
    # A page heading is shared by every question, even if entered only once.
    for q in normalized:
        q["page_title"] = page_titles.get(q["page"], "")
    return normalized


def likert_choices(question: dict[str, Any]) -> list[tuple[int, str]]:
    """Numeric-valued respondent choices; missing options are handled separately."""
    kind = question["kind"]
    if kind not in {"likert5", "likert7", "rating_scale"}:
        raise ValueError("Only numeric rating questions have score labels.")
    labels = question.get("value_labels") or {}
    codes = (sorted((int(code) for code in labels))
             if kind == "rating_scale" else range(1, int(kind[-1]) + 1))
    result = []
    for number in codes:
        label = labels.get(str(number), "")
        if not label and number == 1:
            label = question.get("min_label", "")
        if not label and kind.startswith("likert") and number == int(kind[-1]):
            label = question.get("max_label", "")
        result.append((number, f"{number} — {label}" if label else str(number)))
    return result


def question_is_visible(question: dict, answers: dict[str, Any]) -> bool:
    """Safe non-executable visibility evaluation on already cleaned prior answers."""
    rule = question.get("condition")
    if not rule:
        return True
    parent = answers.get(rule["question"])
    if parent is None:
        return False  # Includes prior hidden questions: cascading visibility.
    op, compare = rule["operator"], rule["value"]
    # DK/PNA are explicit missing selections, not numeric scores; neither
    # equals nor not_equals may activate a numeric branch on those strings.
    if isinstance(compare, (int, float)) and (
        isinstance(parent, bool) or not isinstance(parent, (int, float))
    ):
        return False
    if op == "equals":
        return parent == compare
    if op == "not_equals":
        return parent != compare
    if isinstance(parent, bool) or not isinstance(parent, (int, float)):
        return False
    return parent > compare if op == "greater" else parent < compare


def context_value(question: dict[str, Any], value):
    """An answer as a form holds it, as a condition compares it: the code of
    a scale and a number are numbers, as in the stored response. None: no
    answer (yet), or none that can be compared."""
    if value is None or value == "":
        return None
    if question["kind"] in {"likert5", "likert7", "rating_scale"}:
        try:
            return int(value)
        except (ValueError, TypeError):
            return None
    if question["kind"] == "number":
        try:
            return float(value)
        except (ValueError, TypeError):
            return None
    return value


def questions_asked(questions: list[dict[str, Any]], answers: dict[str, Any]) -> set[str]:
    """The keys of the questions a respondent sees after ``answers``. A
    question that is not asked has no answer, so one that depends on it is
    not asked either (as :func:`submit_response` stores them)."""
    earlier: dict[str, Any] = {}
    asked = set()
    for question in questions:
        key = question["key"]
        if question_is_visible(question, earlier):
            asked.add(key)
            earlier[key] = context_value(question, answers.get(key))
        else:
            earlier[key] = None
    return asked


class AnswerError(ValueError):
    """An answer that the questionnaire does not allow: at which question, and
    why. The page for respondents names the same reasons."""

    def __init__(self, message: str, question: str, reason: str):
        super().__init__(message)
        self.question, self.reason = question, reason


def clean_answer(question: dict[str, Any], answer: Any) -> Any:
    """``answer`` as it is stored, or an :class:`AnswerError`."""
    kind, key = question["kind"], str(question.get("key", ""))
    if answer is None or (isinstance(answer, str) and not answer.strip()) or (
        kind == "multiple_choice" and answer == []
    ):
        if question["required"]:
            raise AnswerError(f"Required question not answered: {key}", key, "required")
        return None
    if kind in {"likert5", "likert7", "rating_scale"}:
        if isinstance(answer, str) and answer in question.get("missing_options", {}):
            return answer  # Keep the reason in SQLite; export score as NaN.
        valid = (
            {str(n) for n in range(1, int(kind[-1]) + 1)}
            if kind.startswith("likert") else set(question["value_labels"])
        )
        if isinstance(answer, bool) or str(answer) not in valid:
            if kind.startswith("likert"):
                raise AnswerError(f"Choose 1–{int(kind[-1])} for {key}.", key, "code")
            raise AnswerError(f"Choose a listed numeric score for {key}.", key, "code")
        return int(answer)
    if kind == "single_choice":
        if not isinstance(answer, str) or answer not in question["options"]:
            raise AnswerError(f"Choose a listed option for {key}.", key, "option")
        return answer
    if kind == "multiple_choice":
        if not isinstance(answer, list) or len(answer) != len(set(map(str, answer))):
            raise AnswerError(f"Choose distinct listed options for {key}.", key, "distinct")
        if any(not isinstance(v, str) or v not in question["options"] for v in answer):
            raise AnswerError(f"Choose listed options for {key}.", key, "option")
        if question.get("none_option") in answer and len(answer) > 1:
            raise AnswerError(f"“{question['none_option']}” excludes the other answers of "
                              f"{key}.", key, "none")
        return answer
    if kind == "yes_no":
        if answer not in ("Yes", "No"):
            raise AnswerError(f"Choose Yes or No for {key}.", key, "option")
        return answer
    if kind == "number":
        if isinstance(answer, bool):
            raise AnswerError(f"Numeric answer required for {key}.", key, "number")
        try:
            number = float(str(answer).strip())
        except (TypeError, ValueError) as err:
            raise AnswerError(f"Numeric answer required for {key}.", key, "number") from err
        if not math.isfinite(number) or abs(number) > 1e12:
            raise AnswerError(f"Invalid numeric answer for {key}.", key, "number")
        return number
    if kind in {"short_text", "long_text"}:
        if not isinstance(answer, str) or len(answer.strip()) > TEXT_LIMITS[kind]:
            raise AnswerError(f"Text too long or invalid for {key}.", key, "text")
        return answer.strip()
    if kind == "date":
        if not isinstance(answer, str):
            raise AnswerError(f"Valid ISO date required for {key}.", key, "date")
        try:
            return date.fromisoformat(answer.strip()).isoformat()
        except ValueError as err:
            raise AnswerError(f"Valid ISO date required for {key}.", key, "date") from err
    if kind == "consent":
        if answer is not True:
            raise AnswerError("Consent must be explicitly confirmed before submission.",
                              key, "consent")
        return 1
    raise AnswerError(f"Unknown question type: {kind}", key, "kind")


def clean_answers(questions, answers: dict[str, Any], *, exact: bool = False) -> dict[str, Any]:
    """The answers of one person as they are stored: every question in its
    order, None for one that was not asked. What breaks a rule raises.

    ``exact``: the answers come from elsewhere, in a file (docs D56B). Nothing
    is put right then. An answer to a question that was not asked is refused
    instead of being left out, and so is one that the rules would write in
    another way ("4" for 4, a text with spaces around it): what is stored is
    what was sent."""
    known = {q["key"] for q in questions}
    if not isinstance(answers, dict) or set(answers) - known:
        name = next((str(key) for key in answers if key not in known), "") \
            if isinstance(answers, dict) else ""
        raise AnswerError("Response includes unknown fields.", name, "unknown")
    cleaned: dict[str, Any] = {}
    for question in questions:
        key = question["key"]
        given = answers.get(key)
        if question_is_visible(question, cleaned):
            cleaned[key] = clean_answer(question, given)
            if exact and not _same(question, given, cleaned[key]):
                raise AnswerError(f"{key} is not written as the page writes it.", key, "form")
        else:
            # Never treat a skipped question as zero, and do not trust stale UI
            # values sent for a field that is currently hidden.
            if exact and given is not None:
                raise AnswerError(f"{key} was not asked and has an answer.", key, "not_asked")
            cleaned[key] = None
    return cleaned


def _same(question: dict[str, Any], given, stored) -> bool:
    """Whether the rules kept ``given`` as it is, and as the page writes it.
    The consent is given as true and stored as 1; a whole number is the same
    number with decimals; several answers stand in the order of the
    questionnaire."""
    kind = question["kind"]
    if stored is None:
        return given is None
    if kind == "consent":
        return given is True
    if kind == "number":
        return type(given) in (int, float)
    if kind == "multiple_choice":
        return given == [option for option in question["options"] if option in given]
    if kind in TEXT_LIMITS and _UNWRITABLE.search(given):
        return False
    return type(given) is type(stored) and given == stored


def choose_answer(question: dict[str, Any], chosen, option: str, value: bool) -> list[str]:
    """The answers to a question that allows several, after ``option`` was
    ticked or unticked, in the order of the questionnaire. "None of these"
    unticks the others, and any other answer unticks it."""
    options, none = question.get("options", []), question.get("none_option")
    kept = {answer for answer in chosen or () if answer != option}
    if value:
        kept = {option} if option == none else {option, *(kept - {none})}
    return [answer for answer in options if answer in kept]


def validate_page_answers(
    questions: list[dict[str, Any]], answers: dict[str, Any], current_page: int
) -> None:
    """Validate current and preceding pages before navigating forward."""
    cleaned: dict[str, Any] = {}
    for q in questions:
        if q.get("page", 1) > current_page:
            break
        if question_is_visible(q, cleaned):
            cleaned[q["key"]] = clean_answer(q, answers.get(q["key"]))
        else:
            cleaned[q["key"]] = None
