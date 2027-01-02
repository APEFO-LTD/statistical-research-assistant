"""The page for participants in every way of showing, look, language and size
(docs D57, section 14), without walking through all combinations.

**The strategy.** Seven things vary: the questionnaire, the way of showing,
the theme, light or dark, the size of the screen, its direction and the
language. All combinations would be 15,000. Nearly every fault of such a
page comes from one of them or from two that meet, so the walks are chosen so
that every value of each meets every value of every other at least once
(``pairs``). The choice is made by a rule without chance: the same walks at
every run. The usual run takes a part of them; all of them:

    SRA_WAYS=all SRA_BROWSERS="chromium,firefox=…,webkit=…" python -m unittest tests.test_page_ways

**What it is not.** The browser is told how large a screen is and that it has
touch. That is no phone, and no person takes part (docs/OWNER_ACCEPTANCE.md).
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import itertools
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "docs" / "measurements" / "d57" / "concept")]

import questionnaire_flow as flow  # noqa: E402
import questionnaire_presentation as qp  # noqa: E402
import questionnaire_theme as qt  # noqa: E402
import questionnaires as invented  # noqa: E402
import respondent_cases as cases  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_form  # noqa: E402
import survey_information as si  # noqa: E402
import survey_responses as sr  # noqa: E402
import survey_storage as ss  # noqa: E402
from test_respondent_page import engines, node_path  # noqa: E402

ALL = os.environ.get("SRA_WAYS") == "all"
COUNTED = ("short", "branching", "likert60", "scales120")
SIZES = ((320, 568), (375, 667), (390, 844), (430, 932), (768, 1024), (1024, 768), (1920, 1080), (568, 320), (844, 390), (1024, 600))
WAYS = (*qp.WAYS, "mixed")


def many(count: int, size: int = 25) -> list[dict]:
    return invented.items(count, "m", invented.AGREE, 1, size=size)


def points() -> list[dict]:
    """Two items for each number of answers from 2 to 11."""
    return [{"key": f"p{n}_{k}", "kind": "rating_scale", "prompt": f"Invented statement {k} with {n} answers.", "section": f"{n} answers", "required": True,
             "value_labels": {str(code): f"word {code}" if code in (0, n - 1) or n < 6 else str(code) for code in range(n)}, "missing_options": {"DK": "I do not know"} if n % 2 else {}}
            for n in range(2, 12) for k in (1, 2)]


QUESTIONNAIRES = {**invented.ALL, "every_kind": cases.every_kind, "points": points, "items200": lambda: many(200)}


# ------------------------------------------------------------- which walks
def pairs(factors: dict[str, tuple]) -> list[dict]:
    """Combinations in which every value of a factor meets every value of each
    other. Greedy, and the same at every run."""
    names = list(factors)
    left = {(a, x, b, y) for a, b in itertools.combinations(names, 2) for x in factors[a] for y in factors[b]}
    chosen = []
    while left:
        a, x, b, y = min(left, key=lambda one: (names.index(one[0]), factors[one[0]].index(one[1]), names.index(one[2]), factors[one[2]].index(one[3])))
        row = {a: x, b: y}
        for name in names:
            if name not in row:
                gain = lambda value, name=name: sum(  # noqa: E731
                    ((name, value, other, row[other]) in left) or ((other, row[other], name, value) in left) for other in row)
                row[name] = max(factors[name], key=lambda value: (gain(value), -factors[name].index(value)))
        chosen.append(row)
        for one, other in itertools.combinations(names, 2):
            left.discard((one, row[one], other, row[other]))
    return chosen


FACTORS = {"questionnaire": tuple(QUESTIONNAIRES), "size": SIZES, "way": WAYS, "theme": tuple(qt.BUILT_IN), "scheme": ("light", "dark"), "language": survey_form.LANGUAGES}


def person(questions: list[dict], number: int) -> dict:
    """Somebody who answers what is asked: every answer that a rule can open."""
    from survey_rules import question_is_visible

    r, given = random.Random(number), {}
    for q in questions:
        if not question_is_visible(q, given):
            continue
        kind = q["kind"]
        if kind in cases.RATING:
            codes = [int(c) for c in q["value_labels"]] if kind == "rating_scale" else list(range(1, int(kind[-1]) + 1))
            given[q["key"]] = r.choice([*codes, *(q.get("missing_options") or ())][:12])
        elif kind in ("single_choice", "yes_no"):
            given[q["key"]] = r.choice(q.get("options") or ["Yes", "No"])
        elif kind == "multiple_choice":
            others = [o for o in q["options"] if o != q.get("none_option")]
            given[q["key"]] = [o for o in others if r.random() < .5] or [others[0]]
        else:
            given[q["key"]] = {"number": r.choice((3, 25, 12.5)), "date": "2026-11-05", "consent": True}.get(kind, r.choice(("Īsa atbilde", "Ответ", "An answer")))
    return given


SCENES = {
    # Six questions, one of each way of answering; the last one has to be answered.
    "advance": [{"key": "one", "kind": "single_choice", "prompt": "Which?", "options": ["a", "b", "c"]}, {"key": "many", "kind": "multiple_choice", "prompt": "Which ones?", "options": ["a", "b", "c"]},
                {"key": "n", "kind": "number", "prompt": "How many?"}, {"key": "w", "kind": "short_text", "prompt": "In a word?"},
                {"key": "r", "kind": "rating_scale", "prompt": "How much?", "value_labels": dict(zip("12345", "abcde"))}, {"key": "y", "kind": "yes_no", "prompt": "Yes?", "required": True}],
    "taps": [{"key": f"t{n}", "kind": "rating_scale", "prompt": f"Invented statement {n}.", "value_labels": dict(zip("12345", ("no", "rather no", "so-so", "rather yes", "yes")))} for n in range(1, 16)],
    "turned": [{"key": f"t{n}", "kind": "rating_scale", "prompt": f"Invented statement {n}.", "value_labels": dict(zip("12345", ("no", "rather no", "so-so", "rather yes", "yes")))} for n in range(1, 12)],
    "list": [{"key": f"l{n}", "kind": "single_choice", "prompt": f"Which one, {n}?", "options": [f"Answer {k}" for k in range(1, 8)]} for n in range(1, 4)],
}
SHOWN = {"advance": ("advance", "single", True), "refused": ("advance", "single", True), "off": ("advance", "single", True), "taps": ("taps", "single", True), "rests": ("taps", "single", True), "hurried": ("taps", "single", False), "keys": ("advance", "single", True), "turned": ("turned", "compact", False),
         "head": ("turned", "compact", False), "large": ("turned", "compact", False), "older": ("turned", "compact", False), "arrows": ("list", "classic", False)}


class Walks:
    """All walks of all engines, made once."""

    def __init__(self):
        folder = tempfile.TemporaryDirectory()
        unittest.addModuleCleanup(folder.cleanup)
        self.root, self.studies = Path(folder.name), {}
        rows = pairs(FACTORS)
        self.count = len(rows)
        self.rows = rows if ALL else [row for n, row in enumerate(rows) if n % 6 == 0]
        choices = {"quote": True, "reuse": False}
        walks = []
        for number, row in enumerate(self.rows):
            survey, collection, _ = self.study(row["questionnaire"])
            questions = list(survey.questions)
            first = [block.keys[0] for block in flow.blocks(questions)]
            way = {"way": "section", "sections": dict(zip(first, itertools.cycle(("single", "compact", "classic", "section"))))} if row["way"] == "mixed" else {"way": row["way"]}
            offered = number % 2 == 0
            page = survey_form.page(survey.title, survey.description, questions, collection=collection, language=row["language"], asks_in="en", returns="To study@example.org",
                                    presentation=qp.checked(way, questions), theme=qt.built_in(row["theme"], row["scheme"]), welcome={"heading": "Welcome"}, end={"text": "Thank you."},
                                    information=cases.INFORMATION if offered else si.checked({**cases.INFORMATION, "choices": []}))
            file = self.root / f"walk_{number}.html"
            file.write_text(page, encoding="utf-8")
            row["given"], row["chosen"] = person(questions, number), choices if offered else {}
            walks.append({"name": f"{number} {row['questionnaire']} {row['way']}", "file": str(file), "questions": questions, "given": row["given"], "chosen": row["chosen"], "language": row["language"],
                          "width": row["size"][0], "height": row["size"][1], "look": number % (1 if ALL else 2) == 0,
                          "picture": str(Path(os.environ["SRA_PICTURES"]) / f"{number:03}_{row['questionnaire']}_{row['way']}_{row['theme']}_{row['scheme']}_{row['size'][0]}.png") if os.environ.get("SRA_PICTURES") else ""})
        scenes = {}
        for name, (questions, way, advance) in SHOWN.items():
            file = self.root / f"scene_{name}.html"
            file.write_text(survey_form.page("An invented survey", "", SCENES[questions], collection=None, presentation=qp.checked({"way": way, "auto_advance": advance})), encoding="utf-8")
            scenes[name] = {"file": str(file)}

        # What docs/measurements/d57 counted on a drawing, now on the page itself.
        measured = {}
        for name in COUNTED:
            questions = QUESTIONNAIRES[name]()
            for way in (*qp.WAYS, *(("advance",) if name == "likert60" else ())):
                file = self.root / f"measured_{name}_{way}.html"
                shown = qp.checked({"way": "single" if way == "advance" else way, "auto_advance": way == "advance"}, questions)
                file.write_text(survey_form.page("An invented survey", "", questions, collection=None, presentation=shown), encoding="utf-8")
                measured[f"{name} {way}"] = {"file": str(file), "questions": ss.validate_questions(questions), "given": person(ss.validate_questions(questions), 1), "language": "en", "advance": way == "advance"}

        def drive(job) -> dict:
            engine, part, of, scenes, counted = job
            there, back = self.root / f"{engine}_{part}.json", self.root / f"{engine}_{part}_told.json"
            mine = [walk for n, walk in enumerate(walks) if n % of == part]
            there.write_text(json.dumps({"engine": engine, "executable": engines()[engine], "axe": os.environ.get("SRA_AXE", ""), "walks": mine, "scenes": scenes, "measured": counted,
                                         "together": 1 if engine == "firefox" else 2}), encoding="utf-8")
            with open(self.root / f"{engine}_{part}.log", "w+", encoding="utf-8") as log:
                try:
                    done = subprocess.run([shutil.which("node"), str(ROOT / "tests" / "page_ways.js"), str(there), str(back)], stdin=subprocess.DEVNULL, stdout=log, stderr=log, timeout=900,
                                          env={**os.environ, "NODE_PATH": node_path()}).returncode
                except subprocess.TimeoutExpired:
                    done = "too long"
                log.seek(0)
                return json.loads(back.read_text(encoding="utf-8")) if done == 0 else {"stopped": f"{done}: {log.read()[-2000:]}"}

        jobs = [(engine, part, 2, scenes if part == 0 else {}, measured if part == 1 else {}) for engine in engines() for part in range(2)]
        # A browser is five to ten programs. Four of them on four processors left
        # one or the other without a turn for half a minute; two do not.
        with ThreadPoolExecutor(max(1, min(4, (os.cpu_count() or 4) // 2))) as pool:
            parts = list(pool.map(drive, jobs))
        self.told = {}
        for (engine, part, of, *_), told in zip(jobs, parts):
            mine = self.told.setdefault(engine, {"walks": {}, "scenes": {}, "measured": {}, "stopped": ""})
            if "stopped" in told:
                mine["stopped"] = told["stopped"]
                continue
            mine["scenes"] |= told["scenes"]
            mine["measured"] |= told["measured"]
            mine["walks"] |= {part + of * n: one for n, one in enumerate(told["walks"])}

    def study(self, name: str):
        if name not in self.studies:
            survey = ss.create_survey(self.root, "An invented survey", "Invented answers only.", QUESTIONNAIRES[name]())
            collection, key = sc.create(self.root, survey)
            self.studies[name] = survey, sc.note(self.root, collection, copy_checked_on="2026-12-30"), key
        return self.studies[name]


@lru_cache(maxsize=1)
def walks() -> Walks:
    return Walks()


class InABrowser:
    engine = ""

    @classmethod
    def setUpClass(cls):
        cls.all = walks()
        cls.told = cls.all.told[cls.engine]
        if cls.told["stopped"]:
            raise AssertionError(cls.told["stopped"])

    def each(self):
        for number, row in enumerate(self.all.rows):
            told = self.told["walks"][number]
            name = {k: v for k, v in row.items() if k not in ("given", "chosen")}
            self.assertNotIn("stopped", told, f"{name}: {told.get('stopped')}")
            yield str(name), row, told

    def scene(self, name: str) -> dict:
        self.assertNotIn("stopped", self.told["scenes"][name], self.told["scenes"][name].get("stopped"))
        return self.told["scenes"][name]

    def test_the_same_answers_in_every_way(self):
        """What comes out of the file is what was given, whatever the page
        looked like."""
        for name, row, told in self.each():
            survey, collection, key = self.all.study(row["questionnaire"])
            item, = sr.examine(self.all.root, survey, [("a", told["content"].encode())], key_of=lambda _: key).items
            self.assertEqual((item.state, item.reason), ("new", ""), name)
            self.assertEqual({k: v for k, v in item.answers.items() if v is not None}, {k: 1 if v is True else v for k, v in row["given"].items()}, name)
            self.assertEqual(item.choices, row["chosen"], name)

    def test_nothing_is_wider_than_the_screen_and_no_target_is_too_small(self):
        for name, _, told in self.each():
            self.assertLessEqual(max(told["wide"], told["end"]), 0, name)
            self.assertEqual((told["small"], told["low"]), ([], []), name)
            self.assertEqual(told["covered"], 0, f"{name}: something lies over what is to be pressed")

    def test_the_rules_of_accessibility(self):
        if not os.environ.get("SRA_AXE"):
            self.skipTest("axe-core is not here")
        for name, _, told in self.each():
            self.assertEqual(told["rules"], [], name)

    def test_what_has_to_be_told_is_seen_in_every_look(self):
        """Who is responsible, why, how long and how to take answers back
        stand on the first screen, unfolded, in every way and theme; and the
        line of the trial on every screen."""
        words = [" ".join(text.split()) for text in cases.INFORMATION["fields"].values()]
        for name, _, told in self.each():
            shown = " ".join(told["informed"].split())
            self.assertEqual([text for text in words if text not in shown], [], name)
            self.assertEqual(told["untold"], 0, name)
            self.assertEqual(told["doubled"], [], name)
            self.assertEqual(told["alone"], 0, f"{name}: a star stands alone in a line")

    def test_nothing_went_wrong_in_silence(self):
        for name, _, told in self.each():
            self.assertEqual(told["said"], [], name)

    def test_one_question_needs_no_scrolling(self):
        """Unless the question itself is taller than the screen."""
        for name, row, told in self.each():
            if row["way"] == "single" and row["questionnaire"] in ("likert60", "items200") and row["size"][1] >= 600:
                self.assertLess(told["scrolled"], .1, name)
                self.assertGreaterEqual(told["screens"], 60, name)

    def test_a_scale_stands_side_by_side_where_it_fits_and_is_a_list_where_not(self):
        for name, row, told in self.each():
            if row["way"] == "compact" and row["questionnaire"] == "items200":
                self.assertGreater(told["compact"], 0, name)
            if row["way"] == "compact" and row["questionnaire"] == "points" and row["size"][0] <= 430:
                self.assertTrue(told["compact"] and told["lists"], f"{name}: eleven answers do not fit on a phone, five do")

    def test_sixty_items_on_a_phone(self):
        """The criteria of docs/QUESTIONNAIRE_EXPERIENCE_D57.md, section 14."""
        told = self.told["measured"]
        self.assertEqual([one["stopped"] for one in told.values() if "stopped" in one], [])
        if os.environ.get("SRA_COUNTED"):
            Path(os.environ["SRA_COUNTED"]).write_text(json.dumps(told, indent=1), encoding="utf-8")
        before, compact, single, advance = (told[f"likert60 {way}"] for way in ("classic", "compact", "single", "advance"))
        self.assertLessEqual(compact["scrolled"], before["scrolled"] / 2)
        self.assertEqual(compact["presses"], 60 + 7, "an answer each, and one press for each of the screens")
        self.assertLess(single["scrolled"], .1)
        self.assertEqual(advance["presses"], 60 + 2, "with the press that begins, and the one that ends")

    def test_the_buttons_work_after_a_quick_way_back(self):
        """The browser's own button within a third of a second after *Next*."""
        self.assertEqual(self.scene("hurried"), {"back": [1], "on": [2]})

    # ------------------------------------------------------- going on by itself
    def test_a_tap_brings_the_next_question_and_nothing_else_does(self):
        out = self.scene("advance")
        self.assertTrue(out["told"], "said before the first question")
        self.assertEqual((out["seen_first"], out["after_a_tap"]), ([[1], True], [2]), "the chosen answer is seen first")
        self.assertEqual((out["several"], out["number"], out["words"]), ([2], [3], [4]))
        self.assertEqual(out["arrows"], [[5], True], "the arrow keys walk over the answers")
        self.assertEqual(out["changed"], [[5], True], "who came back decides when to go on")
        self.assertEqual((out["last"], out["review"], out["from_review"]), ([[6], 0], 6, [1]))
        self.assertEqual(out["pad"], "decimal")

    def test_a_person_can_switch_it_off(self):
        self.assertEqual(self.scene("off"), {"told": False, "stays": [1]})

    def test_no_answer_looks_chosen_before_it_is(self):
        """The next question comes under the finger or the mouse that answered
        the last one: an answer that lit up there would suggest itself."""
        out = self.scene("rests")
        for hand in ("finger", "mouse"):
            self.assertEqual(len(set(out[hand]["comes"])), 1, (hand, out[hand]))
        plain, under = out["moved"][0], out["moved"][3]
        self.assertNotEqual(under, plain, "a mouse that moves is answered")
        self.assertNotEqual(under.rsplit(")", 1)[0].split(")")[0], out["mouse"]["chosen"].split(")")[0], "and not in the colour of a chosen answer")

    def test_two_taps_are_one_and_a_rhythm_loses_nothing(self):
        out = self.scene("taps")
        self.assertEqual((out["next_twice"], out["answer_twice"]), ([1], [2]))
        self.assertEqual(out["rhythm"], [12])
        self.assertEqual(out["answers"][:11], ["4 — rather yes"] * 11)

    def test_a_browser_that_refuses_the_history_stops_nobody(self):
        self.assertEqual(self.scene("refused"), {"on": [2], "back": [[1], True], "said": []})

    # ------------------------------------------------------------ keys and focus
    def test_with_keys_alone_one_question_at_a_time(self):
        out = self.scene("keys")
        self.assertEqual(out["focus"], ["q-1 radio", "q-2 checkbox", "q-3 text", "q-4 text", "q-5 radio", "q-6 radio"])
        self.assertEqual(out["stays"], [1])
        self.assertEqual((out["wrong"], out["mended"], out["end"], out["review"]), ([[6], "summary", True], False, "H1", 6))

    def test_turning_the_phone_loses_nothing(self):
        out = self.scene("turned")
        self.assertEqual([out[name]["row"] for name in ("upright", "side", "narrow", "back")], [True, True, False, True])
        for name in ("side", "narrow", "back"):
            self.assertEqual({k: out[name][k] for k in ("chosen", "focus", "same")}, {k: out["upright"][k] for k in ("chosen", "focus", "same")}, name)
            self.assertLessEqual(out[name]["wide"], 0)
        self.assertEqual(out["upright"]["chosen"], ["q-2 4", "q-5 2"])

    def test_the_head_of_a_scale_stays_and_covers_nothing(self):
        out = self.scene("head")
        self.assertTrue(out["stays"])
        self.assertLessEqual(min(out["places"]), 0)
        self.assertGreater(min(out["across"]), 0, "nothing stood across an edge, and this shows nothing")
        self.assertEqual(out["hidden"], [], "what has the keyboard is in sight as a whole")

    def test_an_arrow_brings_the_whole_answer_into_sight(self):
        out = self.scene("arrows")
        self.assertGreater(min(out["across"]), 0, "nothing stood across an edge, and this shows nothing")
        self.assertEqual((out["hidden"], out["chosen"]), ([], ["Down 5", "Up 3"] * 3))

    def test_letters_twice_as_large(self):
        out = self.scene("large")
        self.assertLessEqual(max(out["start"], out["questions"]), 0)
        self.assertEqual(out["list"], "none", "the list comes back when the codes do not fit any more")

    def test_an_older_browser_shows_a_list(self):
        out = self.scene("older")
        self.assertEqual((out["head"], out["text"].replace("\n", " ").strip(), out["chosen"]), ("none", "1 — no", True))


for _engine in engines():
    _name = f"{_engine.title()}WaysTests"
    globals()[_name] = type(_name, (InABrowser, unittest.TestCase), {"engine": _engine, "__module__": __name__})


class StrategyTests(unittest.TestCase):
    def test_every_value_meets_every_other(self):
        rows = pairs(FACTORS)
        for a, b in itertools.combinations(FACTORS, 2):
            self.assertEqual({(row[a], row[b]) for row in rows}, set(itertools.product(FACTORS[a], FACTORS[b])), (a, b))
        self.assertEqual(rows, pairs(FACTORS), "the same walks at every run")
        self.assertLess(len(rows), 130)
        self.assertGreater(len(list(itertools.product(*FACTORS.values()))), 10_000)

    def test_what_is_varied_is_what_was_asked_for(self):
        self.assertLessEqual({320, 375, 390, 430, 768, 1024, 1920}, {width for width, _ in SIZES})
        self.assertTrue(any(width > height for width, height in SIZES if height < 500), "a phone on its side")
        counts = {name: len(made()) for name, made in QUESTIONNAIRES.items()}
        self.assertLessEqual({60, 120, 200}, set(counts.values()))
        self.assertEqual({len(q["value_labels"]) for q in points()}, set(range(2, 12)))


if __name__ == "__main__":
    unittest.main()
