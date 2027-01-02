"""Invented questionnaires of many kinds, people who answer them, and what
the table has to hold afterwards.

The last part is an *oracle*: it works out from the documented rules which
questions a person sees and what stands in every cell, without a line of the
program. What it says and what the program makes are compared, for answers
typed into the program, for encrypted files, and for the exported CSV.

No item is quoted from a published instrument.
"""

from __future__ import annotations

from dataclasses import dataclass
import json

from validation_lab.designs import Chance

RATING = ("likert5", "likert7", "rating_scale")
AGREE = ("Strongly disagree", "Disagree", "Neither agree nor disagree", "Agree", "Strongly agree")
OFTEN = ("Never", "Rarely", "Sometimes", "Often", "Always")
NO_ANSWER = {"DK": "I do not know", "PNA": "I prefer not to answer"}


# ------------------------------------------------------------- how a question is written
def rated(key: str, prompt: str, words=AGREE, *, codes=None, **more) -> dict:
    codes = list(codes) if codes is not None else list(range(1, len(words) + 1))
    return {"key": key, "prompt": prompt, "kind": "rating_scale", "value_labels": dict(zip(map(str, codes), words)), **more}


def scale(name: str, prompts: list, words=AGREE, *, turned: tuple = (), codes=None, **more) -> list[dict]:
    """The items ``name_1``, … of one scale; ``turned``: keyed the other way."""
    return [rated(f"{name}_{k}", prompt, words, codes=codes, scale_id=name, reverse_scored=k in turned, **more)
            for k, prompt in enumerate(prompts, 1)]


def ask(kind: str, key: str, prompt: str, *options, **more) -> dict:
    return {"key": key, "prompt": prompt, "kind": kind, **({"options": list(options)} if options else {}), **more}


def when(question: dict, key: str, operator: str, value) -> dict:
    return {**question, "condition": {"question": key, "operator": operator, "value": value}}


def pages(*groups) -> list[dict]:
    """``(title, questions)`` for each page."""
    return [{**q, "page": number, "page_title": title} for number, (title, questions) in enumerate(groups, 1) for q in questions]


AGREEMENT = ask("consent", "agree", "I have read the information and take part.", required=True)
STEMS = ("I look forward to {}.", "I can rely on {}.", "I often think about {}.", "I would change something about {}.", "I am proud of {}.",
         "{} takes too much of my time.", "I talk with others about {}.", "I know what to expect of {}.")
THINGS = ("my work", "the mornings", "our meetings", "the seminar", "my notes", "the library", "the garden", "our plans", "the evenings",
          "my desk", "the long corridor", "the small questions", "the weekends", "my handwriting", "the choir")


def statements(count: int, first: int = 0) -> list[str]:
    """Different harmless sentences, as many as are wanted."""
    found = []
    for k in range(first, first + count):
        stem, thing = STEMS[k % len(STEMS)], THINGS[(k // len(STEMS) + k) % len(THINGS)]
        found.append(f"{stem.format(thing)[0].upper()}{stem.format(thing)[1:]}" + (f" ({k + 1})" if k >= 120 else ""))
    return found


@dataclass(frozen=True)
class Form:
    id: str
    family: str
    questions: tuple
    language: str = "en"
    why: str = ""

    def structure(self) -> str:
        """What it is without its words: two forms that differ in words only
        have one structure."""
        def one(q: dict) -> list:
            rule = q.get("condition")
            place = {x["key"]: k for k, x in enumerate(self.questions)}
            return [q["kind"], len(q.get("options") or ()), bool(q.get("none_option")), sorted(map(int, q.get("value_labels") or ())),
                    sorted(q.get("missing_options") or ()), bool(q.get("required")), q.get("page", 1), bool(q.get("section")),
                    q.get("scale_id", ""), bool(q.get("reverse_scored")), [place[rule["question"]], rule["operator"]] if rule else None]
        return json.dumps([one(q) for q in self.questions])


# ------------------------------------------------------------- the families
def forms() -> list[Form]:
    found: list[Form] = []

    def add(family: str, name: str, questions: list, why: str = "", language: str = "en") -> None:
        found.append(Form(f"{family}/{name}", family, tuple(questions), language, why))

    # --- counselling
    helped = ask("yes_no", "helped", "Did you talk with somebody about it?", required=True)
    add("counselling", "first-meeting", pages(
        ("Before you begin", [AGREEMENT]),
        ("What brings you here", [
            ask("multiple_choice", "topics", "What would you like to talk about?", "Studies", "Sleep", "Family", "Money", "Something else", "None of these",
                none_option="None of these", required=True),
            rated("weight", "How heavy does it feel today?", tuple(f"step {k}" for k in range(11)), codes=range(11), missing_options=NO_ANSWER),
            helped, when(ask("single_choice", "whom", "With whom?", "A friend", "A relative", "A professional"), "helped", "equals", "Yes"),
            when(rated("use", "How much did it help?", ("not at all", "a little", "much")), "whom", "equals", "A professional"),
            when(ask("long_text", "why_not", "What kept you from it?"), "helped", "equals", "No")])), "three levels of branching")
    add("counselling", "after-a-meeting", scale("bond", statements(12), turned=(4, 9)) + [ask("long_text", "words", "Anything else?")])
    add("counselling", "one-line", [rated("today", "How is today?", ("bad", "so-so", "good"))], "one question")
    add("counselling", "weekly", scale("calm", statements(5), OFTEN, codes=range(5), missing_options=NO_ANSWER) + [ask("date", "day", "Which day?")], "codes from 0")

    # --- psychometrics
    four = [q for row in zip(*(scale(name, statements(5, 5 * k), turned=(2, 5) if k % 2 else ()) for k, name in enumerate(("order", "ease", "care", "wit")))) for q in row]
    add("psychometrics", "four-scales-mixed", four, "items of four scales in turn, some keyed the other way")
    add("psychometrics", "sixty-items", pages(*((f"Part {p + 1}", scale("long", statements(60))[20 * p:20 * p + 20]) for p in range(3))), "60 items")
    add("psychometrics", "right-or-wrong", [ask("yes_no", f"task_{k}", f"Is {k} times {k + 1} equal to {k * (k + 1) + (k % 3 == 0)}?", required=True) for k in range(1, 21)])
    add("psychometrics", "seven-points", [{"key": f"pair_{k}", "prompt": text, "kind": "likert7", "min_label": "not at all", "max_label": "completely",
                                          "scale_id": "pair", "reverse_scored": k == 3} for k, text in enumerate(statements(8), 1)], "only the ends have words")
    add("psychometrics", "two-points", scale("fit", statements(6), ("does not fit", "fits"), codes=(0, 1)))

    # --- organisations
    add("organisation", "engagement", pages(
        ("Your work", scale("drive", statements(3), OFTEN) + scale("bond", statements(3, 3), OFTEN)),
        ("Your team", [ask("single_choice", "unit", "Where do you work?", *(f"Unit {letter}" for letter in "ABCDEFGH")), ask("number", "years", "For how many years?"),
                       when(ask("yes_no", "leads", "Do you lead a team?"), "years", "greater", 2),
                       when(ask("number", "team", "How many people are in it?"), "leads", "equals", "Yes")])))
    add("organisation", "climate-by-section", [{**q, "section": name} for name, first in (("Rooms", 0), ("Rules", 4), ("Routes", 8)) for q in
                                               scale(name.lower(), statements(4, first), missing_options={"DK": "Cannot say"})])
    add("organisation", "short-pulse", [rated("pulse", "How likely are you to be here in a year?", tuple(map(str, range(11))), codes=range(11)),
                                        ask("short_text", "one_word", "One word for this month")])

    # --- education
    add("education", "course", pages(
        ("The course", [ask("single_choice", "form", "How did you attend?", "On site", "Online", "Both", "Not at all", required=True),
                        when(ask("multiple_choice", "used", "What did you use?", "Slides", "Recordings", "Book", "Exercises"), "form", "not_equals", "Not at all")]),
        ("Your view", [when(q, "form", "not_equals", "Not at all") for q in scale("clear", statements(6), turned=(6,))])), "a section that some never see")
    add("education", "exam-week", [ask("number", "hours", "How many hours did you study?", required=True), when(rated("tired", "How tired were you?", OFTEN), "hours", "greater", 20),
                                   when(rated("relaxed", "How relaxed were you?", OFTEN), "hours", "less", 5), ask("date", "when_", "When was the examination?")], "a number decides")
    add("education", "reading-log", [ask("short_text", f"title_{k}", f"Title of book {k}") for k in range(1, 6)] + [ask("number", "pages_read", "Pages in all")])

    # --- experiments
    for name, groups in (("two-groups", ("Room with music", "Room without music")), ("four-groups", ("A1", "A2", "B1", "B2"))):
        add("experiment", name, [ask("single_choice", "group", "Which group were you given?", *groups, required=True),
                                 rated("effort", "How much effort did it take?", tuple(f"{k}" for k in range(-3, 4)), codes=range(-3, 4), required=True),
                                 ask("number", "seconds", "How many seconds did you need?", required=True),
                                 ask("yes_no", "noticed", "Did you notice anything unusual?"), when(ask("long_text", "what", "What was it?"), "noticed", "equals", "Yes")], "codes from −3 to 3")
    add("experiment", "vignettes", [ask("single_choice", f"case_{k}", f"What would the gardener in story {k} do?", "Wait", "Ask", "Leave") for k in range(1, 9)])

    # --- before and after
    add("before-after", "same-scale-twice", pages(("Before the course", scale("t1", statements(5), turned=(3,))), ("After the course", scale("t2", statements(5), turned=(3,)))))
    add("before-after", "yes-no-twice", [ask("yes_no", "before", "Did you cycle to work before the campaign?", required=True), ask("yes_no", "after", "Do you now?", required=True),
                                         when(ask("single_choice", "why", "What made the difference?", "The new path", "The weather", "Friends"), "after", "equals", "Yes")])
    add("before-after", "three-times", [rated(f"load_{t}", f"How heavy was the load in {t}?", OFTEN, required=True) for t in ("autumn", "winter", "spring")])

    # --- people at work
    add("people-analytics", "exit", pages(
        ("Leaving", [ask("multiple_choice", "reasons", "Why are you leaving?", "Pay", "Place", "Team", "Tasks", "Family", "Health", "None of these", none_option="None of these"),
                     rated("again", "Would you come back?", ("no", "perhaps", "yes"), codes=(-1, 0, 1), missing_options=NO_ANSWER)]),
        ("Afterwards", [when(ask("short_text", "where", "Where to?"), "again", "less", 1), ask("date", "last_day", "Your last day")])), "negative and zero codes")
    add("people-analytics", "salary", [ask("single_choice", "band", "Which band?", "up to 1 000", "1 001–1 500", "1 501–2 000", "over 2 000", "no answer"),
                                       ask("number", "share", "Which share of it do you save, in per cent?"), *scale("fair", statements(4))], "labels with numbers and spaces")

    # --- how something is used
    add("ux", "ten-items", scale("ease", statements(10), turned=(2, 4, 6, 8, 10), required=True))
    add("ux", "tasks", pages(*((f"Task {t}", [ask("yes_no", f"done_{t}", "Did you finish it?", required=True), when(ask("number", f"steps_{t}", "In how many steps?"), f"done_{t}", "equals", "Yes"),
                                              when(ask("long_text", f"stuck_{t}", "Where did you get stuck?"), f"done_{t}", "equals", "No")]) for t in range(1, 6))), "five pages with the same branch")
    add("ux", "recommend", [rated("tell", "How likely are you to tell a friend?", tuple(map(str, range(11))), codes=range(11), required=True),
                            when(ask("long_text", "low", "What is missing?"), "tell", "less", 7), when(ask("long_text", "high", "What do you like most?"), "tell", "greater", 8)])

    # --- markets
    add("market", "drinks", [ask("multiple_choice", "known", "Which of these do you know?", "Caf\u00e9 Cr\u00e8me", "Cafe Creme", "Caf\u00e9 Creme", "CAFE CREME", "Tea", "None of these", none_option="None of these"),
                             ask("single_choice", "best", "Which one do you like best?", "Caf\u00e9 Cr\u00e8me", "Cafe Creme", "CAFE CREME"), ask("number", "price", "What may it cost?")], "labels that differ in accents and capitals only")
    add("market", "signs-in-labels", [ask("multiple_choice", "sizes", "Which sizes do you buy?", "0,5 l", "0.5 l", "1; 2 l", "[1] l", '"XL"', "a|b", "=1+1", "-1"),
                                      ask("single_choice", "pick", "And today?", "A;B", "A, B", "A|B", "A/B")], "every sign that separates answers elsewhere")
    add("market", "intent", [rated("buy", "Will you buy it?", ("surely not", "perhaps not", "perhaps", "surely"), codes=(1, 2, 4, 8)), ask("yes_no", "owner", "Do you own one?")], "codes with gaps: 1, 2, 4, 8")

    # --- over time
    add("longitudinal", "week", pages(*((f"Day {d}", [rated(f"mood_{d}", "How was the day?", OFTEN, codes=range(-2, 3)), ask("number", f"steps_{d}", "How many steps?"), ask("short_text", f"note_{d}", "A note")])
                                        for d in range(1, 8))), "21 questions on seven pages")
    add("longitudinal", "dates", [ask("date", f"visit_{k}", f"Date of visit {k}") for k in range(1, 5)] + [ask("number", "visits", "How many visits in all?")])

    # --- who somebody is
    add("demographic", "short", [ask("number", "age", "How old are you?"), ask("single_choice", "gender", "Which describes you?", "Woman", "Man", "Another", "No answer"),
                                 ask("single_choice", "school", "Your highest degree?", "Primary", "Secondary", "Bachelor", "Master", "Doctorate")], "all optional")
    add("demographic", "household", [ask("number", "people", "How many people live with you?", required=True), when(ask("number", "children", "How many of them are children?"), "people", "greater", 0),
                                     when(ask("multiple_choice", "ages", "How old are the children?", "0–2", "3–6", "7–12", "13–17"), "children", "greater", 0)])

    # --- languages
    for language, title, words, no in (
            ("lv", ("Pirms sākat", "Piekrītu piedalīties.", "Kuras garšas jums patīk?", ("Ķiršu", "Kīršu", "Šokolādes", "Neviena"), "Kā jūtaties?"), ("slikti", "tā nekas", "ļoti labi"), {"DK": "Nezinu"}),
            ("ru", ("Перед началом", "Соглашаюсь участвовать.", "Какие вкусы вам нравятся?", ("Вишнёвый", "Вишневый", "Шоколадный", "Никакой"), "Как вы себя чувствуете?"), ("плохо", "средне", "отлично"), {"PNA": "Не хочу отвечать"}),
            ("en", ("Before you begin", "I take part.", "Which flavours do you like?", ("Crème brûlée", "Creme brulee", "Jalapeño", "None"), "How do you feel?"), ("bad", "so-so", "great"), NO_ANSWER)):
        add("multilingual", language, pages((title[0], [ask("consent", "agree", title[1], required=True)]), (title[4], [
            ask("multiple_choice", "taste", title[2], *title[3], none_option=title[3][-1]), rated("feel", title[4], words, missing_options=no), ask("long_text", "more", "…?")])),
            "letters with marks, labels that differ in one of them", language)
    add("multilingual", "four-scripts", [ask("single_choice", "greeting", "Which greeting is yours?", "Labdien", "Здравствуйте", "नमस्ते", "שלום", "你好", "😀"), ask("short_text", "own", "Write your own")], "six scripts")

    # --- several answers
    twelve = [f"Reason {k}: {thing}" for k, thing in enumerate(THINGS[:12], 1)]
    add("several-answers", "twelve", [ask("multiple_choice", "reasons", "What speaks for it?", *twelve), ask("multiple_choice", "against", "And against it?", *twelve[:11], "Nothing", none_option="Nothing")], "twelve options, the most there can be")
    add("several-answers", "five-questions", [ask("multiple_choice", f"media_{k}", f"What did you use on day {k}?", "Radio", "Paper", "Screen", required=k % 2 == 0) for k in range(1, 6)])
    add("several-answers", "branched", [ask("yes_no", "reads", "Do you read?", required=True), when(ask("multiple_choice", "what", "What?", "Novels", "Poems", "News", "None of these", none_option="None of these", required=True), "reads", "equals", "Yes")])
    add("several-answers", "names-that-meet", [ask("multiple_choice", "a", "First?", "x", "y"), ask("number", "a_1", "Something else, with the name of a column"), ask("multiple_choice", "a_", "Second?", "x", "y", "z")], "names of columns that would meet")

    # --- many scales
    add("many-scales", "six-kinds", pages(
        ("One", scale("two", statements(3), ("no", "yes"), codes=(0, 1)) + scale("three", statements(3, 3), ("less", "same", "more"), codes=(-1, 0, 1), turned=(2,))),
        ("Two", scale("five", statements(4, 6), turned=(1, 4), missing_options=NO_ANSWER) + scale("wide", statements(3, 10), tuple(map(str, range(11))), codes=range(11))),
        ("Three", scale("gaps", statements(3, 13), ("none", "one", "some", "many"), codes=(0, 1, 3, 9), turned=(3,)) + scale("far", statements(2, 16), ("low", "middle", "high"), codes=(-100, 0, 100)))), "six kinds of codes, also with gaps")
    add("many-scales", "120-items", pages(*((f"Part {p + 1}", [q for k in range(3) for q in scale(f"s{3 * p + k}", statements(10, 30 * p + 10 * k), turned=(3, 7))]) for p in range(4))), "120 items of twelve scales")

    # --- words and numbers
    add("mixed", "interview", pages(("Numbers", scale("trust", statements(5), missing_options=NO_ANSWER)), ("Words", [ask("long_text", f"story_{k}", f"Tell us about moment {k}.") for k in range(1, 4)]),
                                    ("You", [ask("short_text", "nick", "A name we may use"), ask("number", "since", "Since which year?")])))
    add("mixed", "every-kind", [AGREEMENT, ask("single_choice", "one", "One?", "a", "b"), ask("multiple_choice", "many", "Many?", "a", "b", "c"), ask("yes_no", "yes", "Yes?"), ask("number", "n", "How many?"),
                                ask("short_text", "short", "Short?"), ask("long_text", "long", "Long?"), ask("date", "day", "When?"), rated("r", "How much?"), {"key": "l5", "prompt": "Five?", "kind": "likert5"},
                                {"key": "l7", "prompt": "Seven?", "kind": "likert7", "min_label": "low", "max_label": "high", "missing_options": {"DK": "?"}}], "every kind of question once")

    # --- the limits
    add("limits", "one-question", [ask("yes_no", "only", "Is this all?")])
    add("limits", "200-questions", [rated(f"i{k}", text, scale_id="all", reverse_scored=k % 7 == 0) for k, text in enumerate(statements(200), 1)], "the most questions there can be")
    add("limits", "20-pages", pages(*((f"Page {p}", [ask("number", f"n{p}", f"Number {p}?")]) for p in range(1, 21))), "the most pages there can be")
    deep = [ask("yes_no", "d0", "Go on?", required=True)]
    for k in range(1, 10):
        deep.append(when(ask("yes_no", f"d{k}", f"And on? ({k})", required=True), f"d{k - 1}", "equals", "Yes"))
    add("limits", "ten-levels", deep, "each question hangs on the one before")
    add("limits", "long-words", [ask("single_choice", "long", "x" * 300, *("y" * 118 + f"{k:02}" for k in range(12))), rated("ends", "Ends?", ("z" * 100, "w" * 100), codes=(-100, 100)),
                                 {"key": "k" * 64, "prompt": "A long name", "kind": "number"}], "every text as long as it may be")
    add("limits", "never-seen", [rated("five", "How much?"), when(ask("long_text", "impossible", "Nobody sees this."), "five", "greater", 5), ask("number", "after", "And then?")], "a branch that no answer opens")
    add("limits", "gates", [ask("single_choice", "way", "Which way?", "left", "right", required=True)] + [
        when(ask("number", f"{side}_{k}", f"{side} {k}?", required=k == 1), "way", "equals", side) for side in ("left", "right") for k in range(1, 6)], "two halves, everybody sees one")
    return found


# ------------------------------------------------------------- definitions that have to be refused
def wrong_definitions() -> list[tuple]:
    """``(name, questions, the reason as the check names it)``, and the title
    and the description where they are what is wrong."""
    ok, r = ask("yes_no", "a", "First?"), rated
    number = ask("number", "n", "How many?")
    many = lambda *o, **m: [ask("multiple_choice", "m", "Which?", *o, **m)]  # noqa: E731
    return [
        ("no-question", [], "none"), ("201-questions", [ask("number", f"q{k}", "How many?") for k in range(201)], "many"),
        ("no-words", [ask("yes_no", "a", "")], "prompt_short"), ("one-sign", [ask("yes_no", "a", "?")], "prompt_short"), ("301-signs", [ask("yes_no", "a", "x" * 301)], "prompt_long"),
        ("unknown-kind", [ask("slider", "a", "How much?")], "kind"), ("name-with-space", [ask("yes_no", "a b", "First?")], "key"), ("name-begins-with-digit", [ask("yes_no", "1a", "First?")], "key"),
        ("name-of-the-program", [ask("yes_no", "response_id", "First?")], "key"), ("65-letters", [ask("yes_no", "k" * 65, "First?")], "key"), ("name-in-cyrillic", [ask("yes_no", "вопрос", "First?")], "key"),
        ("same-name-twice", [ok, ask("number", "a", "Second?")], "key_taken"), ("one-option", many("x"), "options_count"), ("13-options", many(*map(str, range(13))), "options_count"),
        ("empty-option", many("x", " "), "option_empty"), ("option-of-121", many("x" * 121, "y"), "option_long"), ("option-twice", many("x", "y", "x"), "option_twice"),
        ("options-differ-in-spaces", many("A B", "A  B"), "options_alike"), ("options-differ-in-a-hard-space", many("A B", "A\u00a0B"), "options_alike"),
        ("options-differ-in-an-alphabet", many("A", "\u0410"), "options_alike"), ("options-differ-in-a-dash", many("1-2", "1\u20132"), "options_alike"),
        ("options-differ-in-composition", many("\u0101", "a\u0304"), "options_alike"), ("options-of-a-number", [ask("number", "n", "How many?", "1", "2")], "options_extra"),
        ("none-is-no-option", many("x", "y", none_option="z"), "none_option"), ("none-of-a-single-choice", [ask("single_choice", "s", "Which?", "x", "y", none_option="y")], "none_option"),
        ("consent-optional", [ask("consent", "c", "I agree.")], "consent_required"), ("consent-with-a-rule", [ok, when(ask("consent", "c", "I agree.", required=True), "a", "equals", "Yes")], "consent_rule"),
        ("first-page-is-2", [{**ok, "page": 2}], "page_order"), ("page-left-out", [ok, {**number, "page": 3}], "page_order"), ("back-to-page-1", [ok, {**number, "page": 2}, {**ask("number", "k", "And?"), "page": 1}], "page_order"),
        ("21-pages", [{**ask("number", f"n{p}", "How many?"), "page": p} for p in range(1, 22)], "page_order"), ("two-titles-on-a-page", [{**ok, "page_title": "One"}, {**number, "page_title": "Two"}], "page_title_differs"),
        ("title-of-81", [{**ok, "page_title": "x" * 81}], "page_title_long"), ("section-of-81", [{**ok, "section": "x" * 81}], "section_long"),
        ("one-code", [r("r", "How much?", ("x",))], "codes_count"), ("12-codes", [r("r", "How much?", tuple(map(str, range(12))))], "codes_count"), ("code-of-101", [r("r", "How much?", ("x", "y"), codes=(1, 101))], "code"),
        ("code-with-decimals", [{**r("r", "How much?"), "value_labels": {"1": "x", "1.5": "y"}}], "code"), ("code-in-words", [{**r("r", "How much?"), "value_labels": {"1": "x", "two": "y"}}], "code"),
        ("code-with-a-zero-in-front", [{**r("r", "How much?"), "value_labels": {"1": "x", "02": "y"}}], "code"), ("empty-label", [r("r", "How much?", ("x", ""))], "label"), ("label-of-101", [r("r", "How much?", ("x", "y" * 101))], "label"),
        ("labels-the-same", [r("r", "How much?", ("x", "x"))], "labels_same"), ("labels-alike", [r("r", "How much?", ("very much", "very  much"))], "labels_alike"),
        ("label-and-reason-alike", [r("r", "How much?", ("no", "I do not know"), missing_options={"DK": "I do not know"})], "labels_alike"),
        ("four-of-five-labels", [{"key": "l", "prompt": "How much?", "kind": "likert5", "value_labels": {"1": "a", "2": "b", "3": "c", "4": "d"}}], "labels_missing"),
        ("unknown-reason", [r("r", "How much?", missing_options={"NA": "Not for me"})], "missing_options"), ("reasons-the-same", [r("r", "How much?", missing_options={"DK": "?", "PNA": "?"})], "missing_options"),
        ("reason-of-a-number", [{**number, "missing_options": {"DK": "?"}}], "missing_options"), ("name-of-a-reason", [r("r", "How much?", missing_options={"DK": "?"}), ask("number", "r__missing_reason", "And?")], "missing_key"),
        ("reverse-without-scale", [r("r", "How much?", reverse_scored=True)], "reverse_scale"), ("reverse-of-a-number", [{**number, "scale_id": "s", "reverse_scored": True}], "reverse_kind"), ("scale-name", [r("r", "How much?", scale_id="a b")], "scale_id"),
        ("anchor-of-81", [{"key": "l", "prompt": "How much?", "kind": "likert7", "min_label": "x" * 81}], "anchor_long"), ("rule-about-nobody", [when(ok, "z", "equals", "Yes")], "rule_parent"),
        ("rule-about-a-later-one", [when(ok, "n", "greater", 1), number], "rule_parent"), ("rule-about-itself", [when(ok, "a", "equals", "Yes")], "rule_parent"), ("rule-about-a-text", [ask("short_text", "t", "Words?"), when(ok, "t", "equals", "x")], "rule_kind"),
        ("greater-than-a-choice", [ok, when(number, "a", "greater", "Yes")], "rule_operator"), ("unknown-comparison", [ok, when(number, "a", "contains", "Yes")], "rule_operator"),
        ("rule-with-an-answer-that-is-none", [ok, when(number, "a", "equals", "Maybe")], "rule_value"), ("rule-with-a-code-that-is-none", [r("r", "How much?"), when(number, "r", "equals", 6)], "rule_value"),
        ("rule-with-words-for-a-number", [number, when(ok, "n", "equals", "ten")], "rule_value"), ("half-a-rule", [ok, {**number, "condition": {"question": "a", "operator": "equals"}}], "rule"),
        ("six-of-five-labels", [{"key": "l", "prompt": "How much?", "kind": "likert5", "value_labels": dict(zip("123456", "abcdef"))}], "labels_missing"),
        ("labels-of-yes-and-no", [{**ok, "value_labels": {"1": "x", "2": "y"}}], "labels_extra"),
        ("title-of-one-sign", [ok], "title_short", "A"), ("title-of-161", [ok], "title_long", "x" * 161), ("description-of-5001", [ok], "description_long", "A study", "x" * 5001)]


# ------------------------------------------------------------- people
WORDS = ("yes and no", "Mācos vakaros", "Учусь по вечерам", "a <b> & \"c\"", "one; two, three", "=1+1", "-5", "@x", "😀 fine", "x" * 480)


def seen(q: dict, given: dict) -> bool:
    """The documented rule, written once more: a question is asked when its
    condition holds for the answer to an earlier one. No answer, a question
    that was not asked, and a reason instead of a number open nothing."""
    rule = q.get("condition")
    if not rule:
        return True
    answer, wanted = given.get(rule["question"]), rule["value"]
    if answer is None:
        return False
    number = isinstance(answer, (int, float)) and not isinstance(answer, bool)
    if not isinstance(wanted, str):
        if not number:
            return False
        return {"equals": answer == wanted, "not_equals": answer != wanted, "greater": answer > wanted, "less": answer < wanted}[rule["operator"]]
    return (answer == wanted) == (rule["operator"] == "equals")


def _answer(c: Chance, q: dict, habit: str, edges: tuple = ()):
    """``edges``: numbers at which a rule about this question changes."""
    kind = q["kind"]
    if not q.get("required") and (habit == "skips" or habit == "mixed" and c.share() < 0.2):
        return None
    if kind in RATING:
        codes = [int(x) for x in q["value_labels"]] if kind == "rating_scale" else list(range(1, int(kind[-1]) + 1))
        reasons = list(q.get("missing_options") or ())
        if reasons and (habit == "unsure" or habit == "mixed" and c.share() < 0.12):
            return reasons[c.pick(len(reasons))]
        return {"lowest": min(codes), "highest": max(codes)}.get(habit, sorted(codes)[c.pick(len(codes))])
    if kind == "single_choice":
        return q["options"][{"lowest": 0, "highest": -1}.get(habit, c.pick(len(q["options"])))]
    if kind == "multiple_choice":
        none = q.get("none_option")
        others = [x for x in q["options"] if x != none]
        if none and (habit == "lowest" or c.share() < 0.15):
            return [none]
        if habit == "highest":
            return others
        return [x for x in others if c.share() < 0.4] or [others[c.pick(len(others))]]
    if kind == "yes_no":
        return {"lowest": "No", "highest": "Yes"}.get(habit, ("Yes", "No")[c.pick(2)])
    if kind == "number":
        usual = (0, 1, 3, 6, 12, 25, 2.5, -1, 1000000)
        return {"lowest": 0, "highest": 40}.get(habit, edges[c.pick(len(edges))] if edges and c.share() < 0.5 else usual[c.pick(9)])
    if kind == "consent":
        return True
    if kind == "date":
        return f"20{10 + c.pick(16)}-{1 + c.pick(12):02}-{1 + c.pick(28):02}"
    return WORDS[c.pick(len(WORDS))]


HABITS = ("highest", "lowest", "skips", "unsure")


def people(form: Form, count: int, seed: int = 0) -> list[dict]:
    """What ``count`` people answer who see only the questions that are asked
    to them. The first ones have a habit: all high, all low, only what is
    required, always unsure."""
    import hashlib

    c = Chance(seed + int(hashlib.sha256(form.id.encode()).hexdigest()[:8], 16))
    found, edges = [], {}
    for q in form.questions:
        rule = q.get("condition")
        if rule and not isinstance(rule["value"], str):
            edges[rule["question"]] = (*edges.get(rule["question"], ()), rule["value"], rule["value"] + 1, rule["value"] - 1, rule["value"] + 0.5)
    for k in range(count):
        habit, given = HABITS[k] if k < len(HABITS) else "mixed", {}
        for q in form.questions:
            given[q["key"]] = _answer(c, q, habit, edges.get(q["key"], ())) if seen(q, given) else None
        found.append({key: value for key, value in given.items() if value is not None})
    return found


# ------------------------------------------------------------- what the table has to hold
def expected(form: Form, answers: list[dict]) -> dict:
    """``{column: [cell, …]}`` in the documented order: a column for each
    question, the reasons for no answer, then 1 and 0 for each option of the
    questions that allow several. A number is a float, an empty cell None."""
    table: dict[str, list] = {}
    for q in form.questions:
        key, reasons = q["key"], q.get("missing_options") or {}
        cells = []
        for given in answers:
            value = given.get(key)
            if value is None or value in list(reasons) and isinstance(value, str):
                cells.append(None)
            elif q["kind"] == "multiple_choice":
                cells.append("[" + ", ".join(json.dumps(x, ensure_ascii=False) for x in value) + "]")
            elif q["kind"] in (*RATING, "number", "consent"):
                cells.append(float(value))
            else:
                cells.append(value)
        table[key] = cells
    for q in form.questions:
        if q.get("missing_options"):
            table[f"{q['key']}__missing_reason"] = [given.get(q["key"]) if given.get(q["key"]) in list(q["missing_options"]) else None for given in answers]
    for q in form.questions:
        if q["kind"] != "multiple_choice":
            continue
        for place, option in enumerate(q["options"], 1):
            table[_free(f"{_stem(q['key'])}_{place}", table)] = [
                None if given.get(q["key"]) is None else float(option in given[q["key"]]) for given in answers]
    return table


def _stem(key: str) -> str:
    return key[:40].strip("_")


def _free(name: str, taken) -> str:
    """A name that is in use gets a number: docs, question with several answers."""
    used, number, found = {x.casefold() for x in taken}, 2, name
    while found.casefold() in used:
        found, number = f"{name[:40].strip('_')}_{number}", number + 1
    return found


def expected_scores(form: Form, answers: list[dict]) -> dict:
    """``{scale: (items, turned, low, high, [mean of what was answered])}``: a
    turned item is low + high − x; a mean needs one answer at least."""
    out = {}
    for name in dict.fromkeys(q["scale_id"] for q in form.questions if q.get("scale_id")):
        mine = [q for q in form.questions if q.get("scale_id") == name]
        codes = [int(x) for q in mine for x in (q.get("value_labels") or range(1, int(q["kind"][-1]) + 1 if q["kind"][-1].isdigit() else 2))]
        low, high, means = min(codes), max(codes), []
        for given in answers:
            values = [low + high - v if q.get("reverse_scored") else v for q in mine
                      if isinstance(v := given.get(q["key"]), (int, float)) and not isinstance(v, bool)]
            means.append(sum(values) / len(values) if values else None)
        out[name] = ([q["key"] for q in mine], [q["key"] for q in mine if q.get("reverse_scored")], low, high, means)
    return out


__all__ = ["Form", "expected", "expected_scores", "forms", "people", "seen", "wrong_definitions"]
