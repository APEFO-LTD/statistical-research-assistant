"""The page for participants: one HTML file made from a published version
(docs D56B).

The file holds the questions as they were published, the public key of the
collection, and a small program that reads them (``respondent/``). It needs no
network and asks for none: its security policy names its one script and its
one style by their SHA-256 and forbids everything else. It is made without a
library, and the same questionnaire gives the same file, byte for byte.

What a participant does not need stays out of it: which scale an item belongs
to, which items are reversed, where the questionnaire comes from, who may use
it, and everything of the project.

The questions are drawn in the way and with the look of a form (docs D57):
``questionnaire_presentation`` and ``questionnaire_theme`` give values, and
``respondent/`` draws. The same page is the file for participants and the
preview of it.
"""

from __future__ import annotations

import base64
from functools import lru_cache
import hashlib
import html
import json
from pathlib import Path
import re

import app_identity
from collection_text import PAGE
import questionnaire_presentation as qp
import questionnaire_theme as qt
from survey_collection import Collection
import survey_forms
import survey_information as si
from survey_rules import validate_questions

SOURCES = Path(__file__).resolve().parent / "respondent"
PAGE_VERSION = 2                                # a response names the page that wrote it
MODULES = ("rules.mjs", "seal.mjs", "flow.mjs", "parts.mjs", "ways.mjs", "page.mjs")
# Compact scales: so many answers need so much width (respondent/page.css).
ROWS = ((".n2, .n3, .n4, .n5", 13.75), (".n6", 16.5), (".n7", 19.25), (".n8, .n9", 24.75), (".n10, .n11", 30.25))
LANGUAGES = ("en", "lv", "ru")                  # of the page's own words
RETURNS_MOST = 500                              # characters: how to give the file back
SUFFIX = ".html"
# Until the gate of docs/REMOTE_COLLECTION_SECURITY.md, section 7, is passed,
# every page says that it is for invented answers.
TRIAL = True
# What the page needs of a question. The rest is for the researcher.
ASKED = ("key", "prompt", "kind", "required", "options", "none_option", "section", "page", "page_title",
         "min_label", "max_label", "value_labels", "missing_options", "condition")

_MARK = ('<svg viewBox="0 0 256 256" aria-hidden="true"><path fill="#163a5f" d="M56 8h144a48 48 0 0 1 48 48v144a48 '
         '48 0 0 1-48 48H56a48 48 0 0 1-48-48V56A48 48 0 0 1 56 8z"/><path fill="#fff" d="M56 120h148v12H56zM124 '
         '52h12v148h-12zM152 60h44v12h-16v24h16v12h-44V96h16V72h-16zM64 144h44v12H92v24h16v12H64v-12h16v-24H64z"/>'
         '</svg>')


def _sha256(text: str) -> str:
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode("ascii") + "'"


@lru_cache(maxsize=1)
def script() -> str:
    """The parts of the program as one script. They are modules, so that the
    tests can take them one by one; a file cannot load modules."""
    parts = []
    for name in MODULES:
        source = (SOURCES / name).read_text(encoding="utf-8")
        source = re.sub(r'^import \{[^}]*\} from "\./\w+\.mjs";\n', "", source, flags=re.M)
        parts.append(re.sub(r"^export (?=(async )?function|const|class)", "", source, flags=re.M))
    whole = '(() => {\n"use strict";\n' + "\n".join(parts) + "\n})();\n"
    if re.search(r"^\s*(import|export)\b", whole, re.M) or "</script" in whole.lower() or "<!--" in whole:
        raise RuntimeError("the page's program cannot stand in a page")
    return whole


@lru_cache(maxsize=1)
def style() -> str:
    """The style that every look has; ``questionnaire_theme.css`` adds the
    values of one."""
    source = (SOURCES / "page.css").read_text(encoding="utf-8")
    rule = re.search(r"^@container scale \(min-width: WIDTH\) \{\n.*?^\}\n", source, re.S | re.M)[0]
    return source.replace(rule, "".join(rule.replace("ROWS", rows).replace("WIDTH", f"{width}rem") for rows, width in ROWS))


def texts(language: str) -> dict[str, str]:
    """The page's own words in one language, without their prefix."""
    place = LANGUAGES.index(language)
    return {name.removeprefix("rp."): row[place].replace("{product}", app_identity.PRODUCT)
            for name, row in PAGE.items()}


def asked(questions) -> list[dict]:
    """The questions as the page needs them; what says nothing is left out."""
    made = []
    for question in validate_questions(list(questions)):
        made.append({name: question[name] for name in ASKED
                     if question.get(name) not in (None, "", [], {}, False) or name == "required"})
    return made


def _data(content: dict) -> str:
    """JSON that can stand in a page: no "<" ends the element it stands in."""
    text = json.dumps(content, ensure_ascii=False, separators=(",", ":"))
    return text.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def page(title: str, description: str, questions, *, collection: Collection | None, language: str = "en",
         asks_in: str = "", returns: str = "", presentation: dict | None = None, theme: dict | None = None,
         welcome: dict | None = None, end: dict | None = None, information: dict | None = None) -> str:
    """The file for participants (:func:`made` without its form)."""
    return made(title, description, questions, collection=collection, language=language, asks_in=asks_in, returns=returns,
                presentation=presentation, theme=theme, welcome=welcome, end=end, information=information)[0]


def made(title: str, description: str, questions, *, collection: Collection | None, language: str = "en",
         asks_in: str = "", returns: str = "", presentation: dict | None = None, theme: dict | None = None,
         welcome: dict | None = None, end: dict | None = None, information: dict | None = None) -> tuple[str, dict]:
    """The file for participants and the form that it shows (``survey_forms``).
    ``collection`` None: a preview, which saves nothing. ``language``: of the
    page's own words; ``asks_in``: the code of the questionnaire's language, if
    it is known; ``returns``: how the file is to be given back, in the words of
    the researcher; ``information``: what participants are told. Without it, or
    with a gap in it, only a preview is made."""
    if language not in LANGUAGES:
        raise ValueError(f"no words in {language!r}")
    returns = returns.strip()
    if len(returns) > RETURNS_MOST:
        raise ValueError("too long")
    if collection is not None:
        if not collection.ready:
            raise ValueError("the copy of the key was not checked")
        if information is None or si.missing(information):
            raise ValueError("what participants have to be told is not complete")
        if theme and qt.unreadable(theme):
            raise ValueError("the colours of the look cannot be read")
        if presentation and qp.beyond(presentation, bool(theme and (theme["logo"] or theme["background"]))) and not presentation["limits"]["opened"]:
            raise ValueError("the look goes beyond the rules of the instrument")
    words = texts(language)
    told = si.for_page(information, survey_forms.fingerprint(information)) if information else None
    form = survey_forms.make(page=PAGE_VERSION, language=language, asks_in=asks_in, returns=returns, presentation=presentation, theme=theme,
                             welcome=welcome, end=end, information=told["fingerprint"] if told else "")
    theme = form["theme"]
    study = {"page": PAGE_VERSION, "preview": collection is None, "title": title, "description": description,
             "language": asks_in, "returns": returns, "form": survey_forms.fingerprint(form),
             "presentation": {name: form["presentation"][name] for name in ("way", "sections", "auto_advance", "progress")},
             "progress": theme["progress"], "logo": {"image": theme["logo"]["image"], "says": theme["logo"]["says"]} if theme["logo"] else None,
             "welcome": form["welcome"], "end": form["end"], "information": told,
             "collection": collection.definition() if collection else None,
             "questions": asked(questions), "texts": words}
    look = style() + qt.css(theme)
    policy = (f"default-src 'none'; script-src {_sha256(script())}; style-src {_sha256(look)}; img-src data:; "
              "form-action 'none'; base-uri 'none'")
    icon = "data:image/svg+xml," + _MARK.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ').replace(
        "#", "%23").replace('"', "'")
    ribbon = words["ribbon.preview"] if collection is None else words["ribbon.trial"] if TRIAL else ""
    safe = {name: html.escape(text) for name, text in {
        "title": title, "ribbon": ribbon, "still": words["still.title"], "body": words["still.body"],
        "footer": words["footer"]}.items()}
    shape = theme["shape"]
    return f"""<!doctype html>
<html lang="{language}" translate="no" data-answers="{shape["answers"]}" data-buttons="{shape["buttons"]}"{" data-picture" if theme["background"] else ""}>
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{policy}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta name="robots" content="noindex, nofollow">
<meta name="google" content="notranslate">
<meta name="format-detection" content="telephone=no, email=no, address=no, date=no">
<meta name="generator" content="{app_identity.PRODUCT} {app_identity.build_info().version}">
<link rel="icon" href="{icon}">
<title>{safe["title"]}</title>
<style>{look}</style>
</head>
<body>
{f'<header class="ribbon">{safe["ribbon"]}</header>' if ribbon else ""}
<main>
<h1>{safe["still"]}</h1>
<p>{safe["body"]}</p>
</main>
<footer>{_MARK}{safe["footer"]}</footer>
<script type="application/json" id="study">{_data(study)}</script>
<script>{script()}</script>
</body>
</html>
""", form


def file_name(title: str, version: int) -> str:
    """A name that Windows accepts."""
    name = re.sub(r"[^\w\-]+", "_", title, flags=re.UNICODE).strip("_")[:60] or "questionnaire"
    return f"{name}_v{version}{SUFFIX}"
