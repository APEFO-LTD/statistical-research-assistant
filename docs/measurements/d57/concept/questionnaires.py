"""Seven invented questionnaires that stand for what researchers write (docs
D57). Every sentence is made up for this file; no instrument is quoted."""

AGREE = {str(i): t for i, t in enumerate(
    ("Strongly disagree", "Disagree", "Neither agree nor disagree", "Agree", "Strongly agree"), 1)}
OFTEN = {str(i): t for i, t in enumerate(("Never", "Seldom", "Often", "Always"))}
LV = {str(i): t for i, t in enumerate(
    ("Pilnīgi nepiekrītu", "Drīzāk nepiekrītu", "Ne piekrītu, ne nepiekrītu", "Drīzāk piekrītu", "Pilnīgi piekrītu"), 1)}
RU = {str(i): t for i, t in enumerate(
    ("Совершенно не согласен(на)", "Скорее не согласен(на)", "Ни то ни другое", "Скорее согласен(на)", "Полностью согласен(на)"), 1)}
WHO = ("my fictional neighbours", "the people in the next room", "my invented colleagues", "the choir of this town",
       "the friends I made up")
WHAT = ("I feel rested when I think of {}.", "It is easy for me to talk to {}.", "I would rather be alone than with {}.",
        "In the evening I tell {} about my day.", "I worry about what {} may think of me.",
        "I plan my week together with {}.")


def items(count: int, prefix: str, labels: dict, section: int, page: int = 1, size: int = 10) -> list[dict]:
    """``count`` items of one kind, ``size`` of them on a page."""
    return [{"key": f"{prefix}{n + 1:03d}", "kind": "rating_scale", "prompt": WHAT[n % 6].format(WHO[n % 5]),
             "value_labels": labels, "required": True, "section": f"Part {section + n // size}", "page": page + n // size}
            for n in range(count)]


def short() -> list[dict]:
    return [
        {"key": "visit", "kind": "single_choice", "prompt": "What brought you to the invented library today?",
         "options": ["A book", "A quiet place", "An event", "Something else"], "required": True},
        {"key": "again", "kind": "yes_no", "prompt": "Would you come again?", "required": True},
        {"key": "calm", "kind": "likert5", "prompt": "It was easy to find what I needed.", "value_labels": AGREE, "required": True},
        {"key": "minutes", "kind": "number", "prompt": "About how many minutes did you stay?"},
        {"key": "words", "kind": "short_text", "prompt": "One thing that we could do better:"}]


def branching() -> list[dict]:
    """Twenty questions; how many a person sees depends on four answers."""
    made = [{"key": "works", "kind": "yes_no", "prompt": "Do you have a job beside your studies?", "required": True}]
    made += [{"key": f"job{n}", "kind": "likert5", "prompt": WHAT[n].format("the people at work"), "value_labels": AGREE,
              "condition": {"question": "works", "operator": "equals", "value": "Yes"}, "required": True} for n in range(5)]
    made += [{"key": "hours", "kind": "number", "prompt": "How many hours a week?",
              "condition": {"question": "works", "operator": "equals", "value": "Yes"}},
             {"key": "tired", "kind": "long_text", "prompt": "What makes long weeks hard?",
              "condition": {"question": "hours", "operator": "greater", "value": 20}},
             {"key": "travel", "kind": "single_choice", "prompt": "How do you get to the university?", "required": True, "page": 2,
              "options": ["On foot", "By bicycle", "By bus or train", "By car", "I study at home"]}]
    made += [{"key": f"bus{n}", "kind": "likert5", "prompt": WHAT[n].format("the other passengers"), "value_labels": AGREE, "page": 2,
              "condition": {"question": "travel", "operator": "equals", "value": "By bus or train"}, "required": True} for n in range(5)]
    made += [{"key": "clubs", "kind": "multiple_choice", "prompt": "Which of these did you visit last month?", "page": 3, "required": True,
              "options": ["Choir", "Chess", "Theatre", "None of these"], "none_option": "None of these"},
             {"key": "sure", "kind": "likert7", "prompt": "How sure are you of your answers?", "min_label": "not at all",
              "max_label": "completely", "page": 3, "required": True}]
    made += [{"key": f"low{n}", "kind": "short_text", "prompt": f"What was hard to remember? ({n + 1})", "page": 3,
              "condition": {"question": "sure", "operator": "less", "value": 3}} for n in range(4)]
    return made


def likert() -> list[dict]:
    return items(60, "item_", AGREE, 1)


def scales() -> list[dict]:
    """Four scales of thirty items with their own answers."""
    made = items(30, "a", AGREE, 1) + items(30, "b", OFTEN, 4, 4)
    made += items(30, "c", {str(n): {-3: "not at all like me", 3: "very much like me"}.get(n, f"step {n + 4}")
                           for n in range(-3, 4)}, 7, 7)
    return made + items(30, "d", {str(n): {0: "never", 10: "all the time"}.get(n, str(n)) for n in range(11)}, 10, 10)


def about_you() -> list[dict]:
    no = "I prefer not to answer"
    return [
        {"key": "age", "kind": "number", "prompt": "How old are you?"},
        {"key": "gender", "kind": "single_choice", "prompt": "How do you describe yourself?",
         "options": ["Woman", "Man", "In another way", no], "required": True},
        {"key": "other", "kind": "short_text", "prompt": "If you like, in your own words:",
         "condition": {"question": "gender", "operator": "equals", "value": "In another way"}},
        {"key": "study", "kind": "single_choice", "prompt": "What is the highest level of education that you have finished?",
         "options": ["Basic", "Secondary", "Vocational", "Bachelor", "Master", "Doctorate", no], "required": True},
        {"key": "place", "kind": "single_choice", "prompt": "Where do you live?",
         "options": ["In the capital", "In another town", "In the country", no], "required": True},
        {"key": "born", "kind": "date", "prompt": "When did you move there?"},
        {"key": "languages", "kind": "multiple_choice", "prompt": "Which languages do you use at home?",
         "options": ["Latvian", "Russian", "Ukrainian", "English", "Another one"], "required": True}]


def languages() -> list[dict]:
    """One set of statements in three languages, a part for each."""
    said = ((LV, "Latviešu", ("Es jūtos atpūties, domājot par saviem izdomātajiem kaimiņiem.",
                              "Man ir viegli sarunāties ar cilvēkiem blakus istabā.",
                              "Vakaros es stāstu izdomātajiem kolēģiem, kā man ir gājis.")),
            (RU, "Русский", ("Мне спокойно, когда я думаю о своих вымышленных соседях.",
                             "Мне легко разговаривать с людьми из соседней комнаты.",
                             "По вечерам я рассказываю выдуманным коллегам, как прошёл день.")),
            (AGREE, "English", tuple(WHAT[n].format(WHO[n]) for n in (0, 1, 3))))
    return [{"key": f"{'lre'[p]}{n}", "kind": "rating_scale", "prompt": text, "value_labels": labels, "required": True,
             "section": name, "page": p + 1} for p, (labels, name, texts) in enumerate(said) for n, text in enumerate(texts)]


def long_words() -> list[dict]:
    """Nearly as long as a questionnaire may have them."""
    most = ("Thinking of the last two weeks and of everything that happened between the invented holiday and the invented "
            "examination, how much do you agree that the people around you, whether you had met them before or not, gave you "
            "enough time to answer questions that were longer than this one?")
    labels = {str(i): f"{t}, and I would say so again if somebody asked me next month" for i, t in enumerate(AGREE.values(), 1)}
    return [{"key": f"long{n}", "kind": "rating_scale", "prompt": most, "value_labels": labels, "required": True} for n in range(3)] + [
        {"key": "pick", "kind": "single_choice", "prompt": most, "required": True, "options": [
            "The first of several long answers, which explains itself at length and does not stop before the end of the line",
            "Another one", "A third answer that is only a little shorter than the first one and still needs three lines"]}]


ALL = {"short": short, "branching": branching, "likert60": likert, "scales120": scales, "about_you": about_you,
       "languages": languages, "long_words": long_words}
