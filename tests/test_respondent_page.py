"""The page for participants (docs D56B): what the file holds, what it does in
a browser, and that the answers of a person come out of it as they were given.

The browser part needs node with Playwright and answers the page as a person
would (``tests/respondent_browser.js``), in every engine that is here:

    SRA_BROWSERS="chromium,firefox=/path/to/firefox,webkit=/path/to/pw_run.sh"
    SRA_AXE=/path/to/axe.min.js         # accessibility rules, if axe-core is here

A phone is imitated by its size and touch. That is no test on a phone.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from functools import lru_cache
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / "tests"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import questionnaire_presentation as qp  # noqa: E402
import questionnaire_theme as qt  # noqa: E402
import respondent_cases as cases  # noqa: E402
import survey_collection as sc  # noqa: E402
import survey_form as form  # noqa: E402
import survey_information as si  # noqa: E402
import survey_keys as keys  # noqa: E402
import survey_responses as sr  # noqa: E402
import survey_storage as ss  # noqa: E402
from collection_text import PAGE  # noqa: E402

NODE = shutil.which("node")
RANDOM = int(os.environ.get("SRA_RANDOM_PAGES", 6))         # random questionnaires for each engine
LIMIT = 150                                                # seconds for one engine
GIVEN = {"consent": True, "programme": "Something else", "other": "Datu zinātne 😀", "works": "Yes", "hours": 25.5,
         "tired": "Long days\nand short nights; =1+1", "sources": ["University library", "Open-access journals"],
         "calm_1": 4, "calm_2": "DK", "calm_3": 2, "examined": "2026-12-18", "sure": 6}
# Everything as long as a questionnaire may have it, with a word that has no place to break.
WORD = "Elektroencefalogrāfijasizmeklējuma"
LONG = [
    {"key": "one", "prompt": (WORD + " " + "a question that goes on for several lines, " * 7)[:300], "kind": "single_choice",
     "required": True, "options": [(WORD * 4)[:120], ("An answer that explains itself at length, " * 3)[:119], "No"],
     "section": WORD * 2, "page_title": WORD * 2},
    {"key": "many", "prompt": WORD * 4, "kind": "multiple_choice", "options": [WORD * 3, "b " * 60, "None"],
     "none_option": "None"},
    {"key": "scale", "prompt": "How often?", "kind": "rating_scale", "page": 2, "missing_options": {"DK": WORD * 2},
     "value_labels": {str(code): f"{WORD * 2} {code}" for code in range(11)}},
    {"key": "text", "prompt": WORD * 3, "kind": "long_text", "page": 2},
    {"key": "count", "prompt": WORD * 3, "kind": "number", "page": 2}]
LONG_GIVEN = {"one": LONG[0]["options"][0], "many": [WORD * 3], "scale": 10, "text": WORD * 20, "count": 123456789.25}
HOSTILE = "</script><script>window.attacked=1</script><img src=x onerror=\"window.attacked=1\">"


@lru_cache(maxsize=1)
def node_path() -> str:
    npm = shutil.which("npm")                        # on Windows a .cmd, which is found by its whole name only
    return subprocess.run([npm, "root", "-g"], capture_output=True, text=True).stdout.strip() if npm else ""


@lru_cache(maxsize=1)
def engines() -> dict[str, str]:
    """{engine: its program, or "" for the one Playwright finds itself}."""
    if not NODE or subprocess.run([NODE, "-e", "require('playwright')"], capture_output=True,
                                  env={**os.environ, "NODE_PATH": node_path()}).returncode:
        return {}
    found = os.environ.get("SRA_BROWSERS", "chromium")
    return dict((*one.split("=", 1), "")[:2] for one in found.split(",") if one)


class Folder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)

    @classmethod
    def study(cls, questions, title="An invented survey", description="Invented answers only.\nThree minutes."):
        survey = ss.create_survey(cls.root, title, description, questions, about={
            "source": {"instrument": "Secret instrument", "sha256": "e" * 64}, "origin": "C:\\Users\\anna\\thesis.docx"})
        collection, key = sc.create(cls.root, survey)
        return survey, sc.note(cls.root, collection, copy_checked_on="2026-12-30"), key

    @classmethod
    def page(cls, survey, collection, **more) -> str:
        return form.page(survey.title, survey.description, survey.questions, collection=collection,
                         **{"information": cases.INFORMATION, **more})


class FileTests(Folder):
    """What stands in the file."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.survey, cls.collection, cls.key = cls.study(cases.every_kind())
        cls.text = cls.page(cls.survey, cls.collection, language="lv", asks_in="en", returns="To anna@example.org")
        cls.data = json.loads(re.search(r'id="study">(.*?)</script>', cls.text, re.S)[1])

    def test_only_what_a_participant_needs(self):
        self.assertEqual(set(self.data), {"page", "preview", "title", "description", "language", "returns", "collection",
                                          "questions", "texts", "form", "presentation", "progress", "logo", "welcome", "end", "information"})
        self.assertEqual(set(self.data["presentation"]), {"way", "sections", "auto_advance", "progress"})
        self.assertEqual(self.data["collection"], self.collection.definition())
        names = {name for question in self.data["questions"] for name in question}
        self.assertLessEqual(names, set(form.ASKED))
        for secret in ("scale_id", "reverse_scored", '"calm"', "Secret instrument", "thesis", "e" * 64,
                       keys._scalar(self.key), str(self.root), "copy_checked", "published_at"):
            self.assertFalse(secret in self.text, secret)

    def test_the_questions_are_those_that_were_published(self):
        for asked, published in zip(self.data["questions"], self.survey.questions, strict=True):
            self.assertEqual(asked, {name: published[name] for name in form.ASKED if name == "required" or
                                     published.get(name) not in (None, "", [], {}, False)})
        self.assertEqual(self.data["collection"]["questionnaire"]["fingerprint"], self.survey.about["fingerprint"])

    def test_the_policy_names_the_script_and_the_style_and_nothing_else(self):
        policy = re.search(r'Content-Security-Policy" content="([^"]+)"', self.text)[1]
        parts = dict(part.strip().split(" ", 1) for part in policy.split(";"))
        self.assertEqual(parts["default-src"], "'none'")
        self.assertEqual((parts["form-action"], parts["base-uri"], parts["img-src"]), ("'none'", "'none'", "data:"))
        scripts = re.findall(r"<script>(.*?)</script>", self.text, re.S)
        styles = re.findall(r"<style>(.*?)</style>", self.text, re.S)
        self.assertEqual((len(scripts), len(styles)), (1, 1))
        for name, content in (("script-src", scripts[0]), ("style-src", styles[0])):
            made = base64.b64encode(hashlib.sha256(content.encode()).digest()).decode()
            self.assertEqual(parts[name], f"'sha256-{made}'")
        self.assertNotIn("connect-src", policy)                 # default-src forbids it

    def test_it_asks_nobody_and_keeps_nothing(self):
        self.assertEqual(set(re.findall(r"https?://[^\s\"'<>)]+", self.text)), {"http://www.w3.org/2000/svg"})
        for word in ("fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "EventSource", "importScripts",
                     "localStorage", "sessionStorage", "indexedDB", "document.cookie", "caches.", "serviceWorker",
                     "innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function",
                     "console.", "navigator.userAgent", "navigator.language", "screen.width", "geolocation"):
            self.assertNotIn(word, form.script(), word)

    def test_the_same_questionnaire_gives_the_same_file(self):
        again = self.page(self.survey, self.collection, language="lv", asks_in="en", returns=" To anna@example.org ")
        self.assertEqual(self.text, again)
        self.assertLess(len(self.text.encode()), 100_000, "without pictures")

    def test_the_line_endings_of_a_checkout_change_nothing(self):
        """A browser reads every line ending as one sign before it compares
        the SHA-256 of the script with the policy: a checkout on Windows must
        not make a page that never starts."""
        self.assertNotIn("\r", form.script() + form.style())
        with tempfile.TemporaryDirectory() as folder:
            for source in form.SOURCES.iterdir():
                (Path(folder) / source.name).write_bytes(source.read_bytes().replace(b"\n", b"\r\n"))
            fresh = [form.script.__wrapped__, form.style.__wrapped__]
            with mock.patch.object(form, "SOURCES", Path(folder)), \
                    mock.patch.object(form, "script", fresh[0]), mock.patch.object(form, "style", fresh[1]):
                self.assertEqual(self.page(self.survey, self.collection, language="lv", asks_in="en",
                                           returns="To anna@example.org"), self.text)

    def test_it_says_that_it_is_a_trial(self):
        """Until the gate of docs/REMOTE_COLLECTION_SECURITY.md is passed."""
        self.assertTrue(form.TRIAL)
        for place, language in enumerate(form.LANGUAGES):
            self.assertIn(PAGE["rp.ribbon.trial"][place], self.page(self.survey, self.collection, language=language))
        self.assertIn(PAGE["rp.ribbon.preview"][0], self.page(self.survey, None))

    def test_a_page_without_a_checked_copy_of_the_key_is_not_made(self):
        fresh, _ = sc.create(self.root, self.survey)
        gap = si.checked({**cases.INFORMATION, "fields": {k: v for k, v in cases.INFORMATION["fields"].items() if k != "contact"}})
        pale = qt.checked({**qt.built_in(), "light": {**qt.built_in()["light"], "text": "#eeeeee"}})
        for wrong in ({"collection": fresh}, {"collection": self.collection, "returns": "x" * 501},
                      {"collection": self.collection, "language": "de"}, {"collection": self.collection, "information": None},
                      {"collection": self.collection, "information": gap}, {"collection": self.collection, "theme": pale},
                      {"collection": self.collection, "information": {**cases.INFORMATION, "kept_until": "2020-01-01"}}):
            with self.assertRaises(ValueError, msg=str(wrong)[:80]):
                form.page(self.survey.title, "", self.survey.questions, **{"information": cases.INFORMATION, **wrong})

    def test_words_that_are_html_stay_words(self):
        survey, collection, _ = self.study(cases.every_kind()[:2], title="<b>" + HOSTILE[:80], description=HOSTILE)
        text = self.page(survey, collection, returns=HOSTILE)
        self.assertEqual(len(re.findall(r"<script", text)), 2)
        self.assertEqual(len(re.findall(r"</script>", text)), 2)
        self.assertNotIn("<img", text)
        self.assertIn("<title>&lt;b&gt;&lt;/script&gt;", text)

    def test_every_word_of_the_page_is_there_and_used(self):
        source = "".join((form.SOURCES / name).read_text(encoding="utf-8") for name in form.MODULES)
        used = set(re.findall(r'\btext\((?:[\w.]+ \? )?"([\w.]+)"', source)) | set(
            re.findall(r'text\([^)]*\? "([\w.]+)" : "([\w.]+)"\)', source) and
            [name for pair in re.findall(r'\? "([\w.]+)" : "([\w.]+)"\)', source) for name in pair])
        used |= {"start." + name for name in ("offline", "sealed", "back", "keep")}
        used |= {f"error.{reason}" for reason in ("required", "number", "thousands", "date", "text", "option")}
        used |= {f"told.{name}" for name in si.FIELDS} | {"place", "page_name", "page"}
        used |= {"ribbon.trial", "ribbon.preview", "still.title", "still.body", "footer"}       # survey_form.py
        self.assertEqual({name.removeprefix("rp.") for name in PAGE}, used)
        for name, row in PAGE.items():
            places = [sorted(re.findall(r"\{\w+\}", text)) for text in row]
            self.assertEqual(places[0], places[1], name)
            self.assertEqual(places[0], places[2], name)


class Walk:
    """Invented people who answer the page in every engine that is here, all
    engines at the same time; made once for all tests."""

    def __init__(self):
        folder = tempfile.TemporaryDirectory()
        unittest.addModuleCleanup(folder.cleanup)
        self.root, self.studies, self.people, r = Path(folder.name), {}, [], random.Random(20261230)
        for language, view in (("en", "desktop"), ("lv", "phone"), ("ru", "small")):
            self.add(f"all_{language}", cases.every_kind(), GIVEN, language, view, looked=True)
        for language, view in (("lv", "small"), ("ru", "phone")):
            self.add(f"long_{language}", LONG, LONG_GIVEN, language, view, looked=True, title=WORD + " " + "Long title " * 5,
                     description=f"{WORD * 4}. " + "A long description of the study. " * 30, returns=f"{WORD * 3}@example.org")
        self.ways(r)
        for number in range(RANDOM):
            questions = cases.questionnaire(r, 10)
            self.add(f"random_{number}", questions, cases.person(r, questions), form.LANGUAGES[number % 3],
                     ("desktop", "phone", "small")[number % 3])
        hostile = self.add("hostile", [
            {"key": "one", "prompt": f"Which? {HOSTILE}", "kind": "single_choice", "required": True,
             "options": [HOSTILE, "<b>b</b>"], "section": "<i>Section</i>"},
            {"key": "constructor", "prompt": "Text", "kind": "short_text", "section": "<i>Section</i>"},
            {"key": "toString", "prompt": "Rate", "kind": "rating_scale", "section": "<i>Section</i>",
             "value_labels": {"0": "<style>*{display:none}</style>", "1": "&amp;"}}], {},
            title="<script>alert(1)</script> study", description=HOSTILE, returns=HOSTILE)
        self.people.remove(hostile)
        preview = self.root / "preview.html"
        survey = self.studies["all_en"][0]
        preview.write_text(form.page(survey.title, survey.description, survey.questions, collection=None,
                                     returns="To anna@example.org"), encoding="utf-8")
        free = self.root / "free.html"
        free.write_text("<!doctype html><title>x</title><body>", encoding="utf-8")
        one = {name: self.people[0][name] for name in ("file", "questions", "given")}
        what = {"people": self.people, "axe": os.environ.get("SRA_AXE", ""), "scenes": {
            **{name: one for name in ("mistakes", "hidden", "history", "keyboard", "broken", "ending")},
            "network": {**one, "free": str(free)}, "preview": {**one, "file": str(preview)}, "hostile": hostile}}

        def drive(engine: str) -> dict:
            there, back = self.root / f"{engine}.json", self.root / f"{engine}_told.json"
            # Firefox gives what is typed to the window in front: one after the other there.
            there.write_text(json.dumps({**what, "engine": engine, "executable": engines()[engine], "together": 1 if engine == "firefox" else 4}), encoding="utf-8")
            # Into a file: a helper of a browser can hold a pipe open for ever.
            with open(self.root / f"{engine}.log", "w+", encoding="utf-8") as log:
                try:
                    done = subprocess.run([NODE, str(ROOT / "tests" / "respondent_browser.js"), str(there), str(back)],
                                          stdin=subprocess.DEVNULL, stdout=log, stderr=log, timeout=LIMIT,
                                          env={**os.environ, "NODE_PATH": node_path()}).returncode
                except subprocess.TimeoutExpired:
                    done = f"more than {LIMIT} seconds"
                log.seek(0)
                return json.loads(back.read_text(encoding="utf-8")) if done == 0 else \
                    {"stopped": f"{done}: {log.read()[-2500:]}"}

        with ThreadPoolExecutor(4) as pool:
            self.told = dict(zip(engines(), pool.map(drive, engines())))

    def ways(self, r) -> None:
        """The same questionnaire in every way of showing, and in looks that
        are not the usual one; for each engine another choice of them."""
        for number, (way, look, scheme) in enumerate((("section", "modern", "light"), ("compact", "contrast", "dark"), ("single", "academic", "light"),
                                                      ("compact", "minimal", "device"), ("single", "modern", "dark"))):
            self.add(f"way_{way}_{look}", cases.every_kind(), GIVEN, form.LANGUAGES[number % 3], ("phone", "small", "desktop")[number % 3], looked=True,
                     presentation=qp.checked({"way": way}), theme=qt.built_in(look, scheme), welcome={"heading": "Welcome <b>", "text": "Two\nlines"},
                     end={"heading": "Thank you", "text": "It helped."}, chosen={"quote": True, "reuse": False})

    def add(self, name, questions, given, language="en", view="desktop", looked=False, title="An invented survey",
            description="Invented answers only.\nThree minutes.", returns="", chosen=None, **look) -> dict:
        survey = ss.create_survey(self.root, title, description, questions)
        collection, key = sc.create(self.root, survey)
        collection = sc.note(self.root, collection, copy_checked_on="2026-12-30")
        file = self.root / f"{name}.html"
        information = cases.INFORMATION if chosen else si.checked({**cases.INFORMATION, "choices": []})
        file.write_text(form.page(title, description, survey.questions, collection=collection, language=language,
                                  asks_in="en", returns=returns, information=information, **look), encoding="utf-8")
        self.studies[name] = survey, key
        self.people.append({"file": str(file), "questions": list(survey.questions), "given": given,
                            "language": language, "view": view, "looked": looked, "study": name, "chosen": chosen or {}})
        return self.people[-1]


@lru_cache(maxsize=1)
def walk() -> Walk:
    return Walk()


class InABrowser:
    """The tests of one engine; the classes are made at the end of the file."""

    engine = ""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.walk = walk()
        cls.told = cls.walk.told[cls.engine]
        if "stopped" in cls.told:
            raise AssertionError(cls.told["stopped"])

    def scene(self, name: str) -> dict:
        self.assertNotIn("stopped", self.told[name], self.told[name].get("stopped"))
        return self.told[name]

    def opened(self, name: str, content: str) -> sr.Item:
        """What the program makes of a file that a browser saved."""
        survey, key = self.walk.studies[name]
        item, = sr.examine(self.walk.root, survey, [("answers.txt", content.encode())], key_of=lambda _: key).items
        self.assertEqual((item.state, item.reason, item.values), ("new", "", {}))
        return item

    def test_the_answers_arrive_as_they_were_given(self):
        told = self.told
        for one, back in zip(self.walk.people, told["people"], strict=True):
            item = self.opened(one["study"], back["content"])
            given = {**one["given"], **{k: 1 for k, v in one["given"].items() if v is True}}
            self.assertEqual({k: v for k, v in item.answers.items() if v is not None}, given)
            self.assertEqual((item.day, item.page), (date.today().isoformat(), form.PAGE_VERSION))
            self.assertEqual(back["name"], f"sayviq-answers-{item.response_id[:8]}.txt")
            self.assertEqual(back["code"].replace("-", "").lower(), item.response_id[:16])
            self.assertEqual(back["text"], back["content"])
            self.assertEqual(item.choices, one["chosen"])

    def test_the_receipt_has_the_code_and_none_of_the_answers(self):
        """What a person keeps, to be able to take the answers back."""
        for one, back in zip(self.walk.people, self.told["people"], strict=True):
            receipt, place = back["receipt"], form.LANGUAGES.index(one["language"])
            with self.subTest(study=one["study"]):
                self.assertEqual(receipt["name"], back["name"].replace("answers", "receipt"))
                self.assertIn(back["code"], receipt["text"])
                self.assertEqual(receipt["lines"], 1, "the code stands in one line")
                self.assertEqual([value for value in one["given"].values() if isinstance(value, str) and len(value) > 5 and value in receipt["text"]], [])
                self.assertIn(PAGE["rp.receipt.until"][place].split("{day}")[0].strip(), receipt["text"], "until when, with this code")
                self.assertNotRegex(receipt["text"], r"[^.]\.\.(?!\.)")

    def test_the_questions_that_a_person_sees(self):
        told = self.told
        for one, back in zip(self.walk.people, told["people"], strict=True):
            typed = cases.typed(one["questions"], one["given"])
            self.assertEqual(set(back["asked"]), ss.questions_asked(one["questions"], typed))
            self.assertEqual(len(back["review"]), len(back["asked"]) + len(one["chosen"]))

    def test_nothing_is_kept_and_nobody_is_asked(self):
        for back in self.told["people"]:
            self.assertEqual({one.split(":", 1)[0] for one in back["requests"]} - {"file", "data", "blob"}, set())
            self.assertLessEqual(sum(one.startswith("file:") for one in back["requests"]), 1)   # the page itself
            self.assertEqual((back["messages"], back["dialogs"]), ([], []))
            # A browser writes what is typed into a form to its own files, to bring
            # the page back after a crash, unless the field forbids it.
            self.assertEqual(back["remembered"], [])
            kept = back["kept"]
            if "refused" not in kept:
                self.assertEqual((kept["local"], kept["session"], kept["cookie"], kept["databases"], kept["address"]),
                                 (0, 0, "", 0, ""))
                self.assertRegex(kept["state"], r'^\{"at":\d+\}$')

    def test_the_policy_lets_nothing_out(self):
        """A script in the page tries nine ways. From a page without the
        policy a server on this computer hears them, from this one nothing."""
        out = self.scene("network")
        self.assertGreaterEqual(set(out["free"]["heard"]), {"/fetch", "/image", "/script", "/style", "/frame"})
        self.assertEqual(out["free"]["told"]["inline"], "run")
        self.assertEqual(out["page"]["heard"], [])
        self.assertEqual((out["page"]["told"]["fetch"], out["page"]["told"]["request"], out["page"]["told"]["inline"]),
                         ("blocked",) * 3)

    def test_it_fits_a_small_phone_and_the_accessibility_rules(self):
        told = self.told
        for one, back in zip(self.walk.people, told["people"], strict=True):
            for screen, look in enumerate(back["looks"]):
                self.assertLessEqual(look["wide"], 0, f"{one['study']}, screen {screen}")
                self.assertFalse(look["axe"], f"{one['study']}, screen {screen}: {look['axe']}")

    def test_the_longest_words_wrap(self):
        """In Latvian on the narrowest screen, in Russian on a phone."""
        for one, back in zip(self.walk.people, self.told["people"], strict=True):
            if one["study"].startswith("long_"):
                self.assertEqual([look["wide"] for look in back["looks"]], [0] * 5, one["study"])

    def test_what_is_missing_is_said_at_its_place(self):
        words = form.texts("en")
        out = self.scene("mistakes")
        self.assertEqual((out["consent"], out["focus"], out["described"], out["linked"]),
                         (words["error.consent"], "summary", True, "q-1-field"))
        self.assertEqual(out["taken_back"], ["", 0])
        self.assertEqual(out["required"], [words["error.required"]] * 2 + [2])
        self.assertEqual(out["one_left"], ["", True, 1])
        self.assertEqual(out["numbers"], {
            "many": words["error.number"], "1,000": words["error.thousands"], "25 h": words["error.number"],
            "2000000000000": words["error.large"], "-4": "taken", "12 500": "taken", "38": "taken"})
        self.assertEqual((out["count"], out["long"], out["whole"]), (
            "2001 of 2000 characters", words["error.text"].format(count=2001, most=2000), 2001))
        self.assertTrue(out["next_page"])
        self.assertEqual(out["messages"], [])

    def test_a_question_that_is_not_asked_sends_nothing(self):
        out = self.scene("hidden")
        self.assertEqual((out["gone"], out["back"], out["cascade"]), (True, "Kept text", [False, False]))
        self.assertEqual(out["none"], [False, False, False, True])
        self.assertEqual((out["clear"], out["cleared"]), (True, 0))
        self.assertNotIn("Which programme?", out["listed"])
        self.assertEqual((out["on_question"], out["label"], out["asked_again"]),
                         ("q-2", form.texts("en")["review.return"], True))
        answers = self.opened("all_en", out["content"]).answers
        self.assertEqual({k: v for k, v in answers.items() if v is not None}, {
            "consent": 1, "programme": "Something else", "other": "Data science", "works": "No",
            "sources": ["None of these"], "calm_1": 3, "calm_2": 3, "calm_3": 3, "sure": 7})

    def test_the_buttons_of_the_browser_lose_nothing(self):
        out = self.scene("history")
        self.assertEqual((out["back"], out["further"], out["forward"], out["not_past"]),
                         (True, True, True, [True, True]))

    def test_with_the_keyboard_alone(self):
        out = self.scene("keyboard")
        self.assertEqual((out["first"], out["stays"], out["reached"], out["again"]), (True, True, True, True))
        self.assertEqual(out["outline"], [True, True, True])
        self.assertEqual((out["heading"], out["review"], out["end"]), ("unseen H1".split()[1],) * 3
                         if out["heading"] == "H1" else (out["heading"],) * 3)
        answers = {k: v for k, v in self.opened("all_en", out["content"]).answers.items() if v is not None}
        self.assertEqual(answers["other"], "Datu zinātne")
        self.assertEqual(answers["tired"], "Long\ndays")
        self.assertEqual(answers["hours"], 21)

    def test_words_of_the_questionnaire_do_nothing(self):
        out = self.scene("hostile")
        self.assertEqual(out["title"], "<script>alert(1)</script> study")
        self.assertEqual((out["about"], out["returns"]), (HOSTILE, HOSTILE))
        self.assertIn(HOSTILE, out["prompt"])
        self.assertEqual((out["options"], out["section"]), ([HOSTILE, "<b>b</b>"], "<i>Section</i>"))
        self.assertEqual(out["elements"], {"img": 0, "frames": 0, "scripts": 2, "attacked": False})
        self.assertEqual((out["dialogs"], out["messages"]), ([], []))
        self.assertEqual(self.opened("hostile", out["content"]).answers, {
            "one": "<b>b</b>", "constructor": "<img src=x onerror=alert(1)>", "toString": 0})

    def test_a_browser_that_cannot_encrypt(self):
        words = form.texts("en")
        out = self.scene("broken")
        self.assertIn(words["nocrypto.title"], out["none"])
        self.assertEqual(out["no_button"], 0)
        self.assertIn(words["still.title"], out["still"])
        self.assertEqual(out["failed"], words["failed"].format(reason="OperationError"))
        self.assertEqual(out["files"], 0)
        self.assertGreater(out["answers"], 10)
        self.opened("all_en", out["content"])               # the second attempt

    def test_the_preview_saves_nothing(self):
        out, words = self.scene("preview"), form.texts("en")
        self.assertEqual((out["ribbon"], out["files"], out["sealed"], out["messages"]), (words["ribbon.preview"], 0, 0, []))
        self.assertIn(words["preview.end"], out["end"])
        self.assertIn("To anna@example.org", out["end"])

    def test_the_end_gives_one_file_in_every_way(self):
        out = self.scene("ending")
        name, content = out["first"]
        words = form.texts("en")
        # Saved is not the same as given back, and the page says so first.
        self.assertEqual((out["title"], out["not_sent"], out["order"]),
                         (words["done.title"], words["done.not_sent"], ["not-sent", "how"]))
        self.assertIn("has sent nothing", out["not_sent"])
        self.assertEqual(out["again"], [name, content])
        self.assertEqual(out["shared"], [name, "text/plain", content])
        self.assertEqual(out["text"], content)
        self.assertIn(out["said"], (form.texts("en")["done.copied"], form.texts("en")["done.copy_failed"]))
        self.assertEqual((out["stays"], out["fields"]), (True, 0))


for _engine in engines():
    _name = f"{_engine.title()}Tests"
    globals()[_name] = type(_name, (InABrowser, unittest.TestCase), {"engine": _engine, "__module__": __name__})


@unittest.skipIf(engines(), "a browser is here")
class NoBrowserTests(unittest.TestCase):
    def test_the_page_in_a_browser(self):
        self.skipTest("node with Playwright is not installed: the page was not opened in any browser")


if __name__ == "__main__":
    unittest.main()
