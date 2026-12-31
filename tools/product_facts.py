"""What the program is and can do, as one file for the website (docs D47).

    python tools/product_facts.py --out product_facts.json      # with its commit
    python tools/product_facts.py --check                       # the registry against the code

The lists come from the program's own registries: methods and their options,
languages, question types, formats, Handbook articles, names shown on screen.
What the code cannot say of itself, a status with its evidence and limits,
is read from ``docs/product/capabilities.json``. The format is described in
``docs/product/PRODUCT_FACTS.md``. Nothing about a person, a path or a study is
in it, and no website is changed by it.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
for _path in (ROOT, ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

FORMAT, VERSION = "sayviq-product-facts", 1
CAPABILITIES = ROOT / "docs" / "product" / "capabilities.json"
REPOSITORY = "https://github.com/APEFO-LTD/statistical-research-assistant"
CHANNELS = ("source", "preview", "stable")
README = ROOT / "README.md"
BEGIN, END = "<!-- The table: python tools/product_facts.py --readme -->", "<!-- The end of the table. -->"
WORDS = {"verified": "Implemented, and checked by the project", "implemented": "Implemented", "partial": "Partly there",
         "experimental": "Experimental", "planned": "Planned"}
# Texts by which the website speaks of the program: a page that is renamed
# there has to be renamed here.
NAMES = ("app.name", "app.long_name", "nav.", "q.mode.", "presentation.", "analyze.mode.",
         "q.template.", "kind.")


def digest(value) -> str:
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def registry() -> dict:
    return json.loads(CAPABILITIES.read_text(encoding="utf-8"))


def journeys() -> list[str]:
    import windows_gui_e2e as e2e

    return list(e2e.JOURNEYS)


def problems() -> list[str]:
    """What in the registry does not hold: an unknown status, evidence that is
    not there, a limit that is missing, a method that one side does not know."""
    from workspace_methods import METHODS

    data, found, walked = registry(), [], set(journeys())
    known = data["statuses"]
    entries = [(item["id"], item) for item in data["capabilities"]]
    entries += [(f"method {key}", item) for key, item in data["methods"].items() if key != "_"]
    twice = [name for name, count in Counter(name for name, _ in entries).items() if count > 1]
    found += [f"{name}: listed twice" for name in twice]
    for name, item in entries:
        if item["status"] not in known:
            found.append(f"{name}: unknown status {item['status']!r}")
        if item["status"] in ("partial", "experimental") and not item.get("limits"):
            found.append(f"{name}: {item['status']} without its limits")
        if not item["evidence"]:
            found.append(f"{name}: no evidence")
        if item["status"] == "verified" and not any(
                e.startswith(("tests/", "journey:")) for e in item["evidence"]):
            found.append(f"{name}: verified by a document only")
        for evidence in item["evidence"]:
            there = evidence[8:] in walked if evidence.startswith("journey:") else \
                (ROOT / evidence).is_file()
            if not there:
                found.append(f"{name}: {evidence} is not there")
    listed = {key for key in data["methods"] if key != "_"}
    found += [f"method {key}: not in the registry" for key in METHODS if key not in listed]
    found += [f"method {key}: not in the program" for key in sorted(listed - set(METHODS))]
    there = {item["id"] for item in data["capabilities"]} | {f"method:{key}" for key in listed}
    for entry in data["independent_validation"]["entries"]:
        document = Path(entry.get("document", ""))
        for name, right in (("who", bool(entry.get("who", "").strip())),
                            ("date", bool(re.fullmatch(r"\d{4}-\d\d-\d\d", entry.get("date", "")))),
                            ("commit", bool(re.fullmatch(r"[0-9a-f]{40}", entry.get("commit", "")))),
                            ("scope", bool(entry.get("scope")) and set(entry["scope"]) <= there),
                            ("document", document.parts[:1] == ("review",) and (ROOT / document).is_file())):
            if not right:
                found.append(f"independent validation: {name} is not right in {entry.get('who') or 'an entry'!r}")
    return found


def status_table(data: dict) -> str:
    """The registry for a reader of the README: whose check stands behind
    each part of the program, and what nobody has looked at."""
    rows = ["| | What it means | What it is |", "|---|---|---|"]
    for status, words in WORDS.items():
        titles = [item["title"] for item in data["capabilities"] if item["status"] == status]
        rows.append(f"| **{words}** ({len(titles)}) | {data['statuses'][status]} | {'; '.join(titles)} |")
    outside = data["independent_validation"]
    said = "; ".join(f"{one['who']}, {one['date']}, [{', '.join(one['scope'])}]({one['document']})" for one in outside["entries"])
    rows.append(f"| **Independently validated** | {outside['_'].split('. ')[0]}. | {said or '**Nothing yet.**'} |")
    return "\n".join([*rows, "", "What nobody has done yet:", "", *(f"- {one['text']}" for one in data["not_verified"])])


def with_table(text: str) -> str:
    """The README with the table of the registry as it is now."""
    before, rest = text.split(BEGIN, 1)
    return f"{before}{BEGIN}\n{status_table(registry())}\n{END}{rest.split(END, 1)[1]}"


def methods(data: dict) -> list[dict]:
    import research_handbook as rh
    from workspace_methods import METHODS
    from workspace_text import label

    made = []
    for m in METHODS.values():
        known = data["methods"][m.key]
        made.append({
            "id": m.key, "family": m.family,
            "title": {lang: label(lang, m.title) for lang in ("en", "lv", "ru")},
            "article": rh.article_for(method=m.key),
            "roles": [{"id": r.key, "levels": list(r.levels), "several": r.multiple,
                       "least": r.minimum, "most": r.maximum, "optional": r.optional}
                      for r in m.roles],
            "options": [{"id": o.key, "title": o.label, "choices": [c[1] for c in o.choices],
                         "default": o.default} for o in m.options],
            "status": known["status"], "limits": known.get("limits", ""),
            "evidence": known["evidence"]})
    return made


def handbook() -> dict:
    import research_handbook as rh

    books = {}
    for lang in ("en", "lv", "ru"):
        book = rh.load(lang)
        books[lang] = {
            "version": book.version, "date": book.date, "digest": book.digest,
            "articles": [{"id": a.id, "title": a.title, "part": a.part,
                          "digest": digest([a.title, a.summary, repr(a.blocks)])}
                         for a in book.articles.values()]}
    return books


def questionnaires() -> dict:
    import questionnaire_file as qf
    import questionnaire_logic as logic
    from survey_storage import ALLOWED_TYPES
    from workspace_questionnaires import KINDS, TEMPLATES

    if set(KINDS) != set(ALLOWED_TYPES):
        raise SystemExit("the page and the storage know different question types")
    return {"question_types": list(KINDS), "templates": list(TEMPLATES),
            "rule_operators": list(logic.SIGNS), "most_questions": 200,
            "file": {"format": qf.FORMAT, "version": qf.VERSION, "suffix": qf.SUFFIX}}


def formats() -> dict:
    import chart_studio
    import requirement_file
    import workspace_export
    import workspace_requirements_page
    import workspace_shell

    return {"open_data": list(workspace_shell.DATA_EXTENSIONS),
            "open_documents": list(workspace_shell.DOCUMENT_EXTENSIONS),
            "open_requirements": list(workspace_requirements_page.DOCUMENTS),
            "requirement_profile": [requirement_file.SUFFIX.removeprefix(".")],
            "save": {what: list(kinds) for what, kinds in workspace_export.FORMATS.items()},
            "figures": list(chart_studio.FORMATS), "report": ["docx"]}


def names() -> dict:
    from workspace_text import T

    return {key: dict(zip(("en", "lv", "ru"), value)) for key, value in T.items()
            if key.startswith(NAMES) and "." not in key.removeprefix(
                next(n for n in NAMES if key.startswith(n)))}


def documents(data: dict) -> list[dict]:
    """The documents that the registry names as evidence, with their titles."""
    named = [e for item in (*data["capabilities"], *(m for key, m in data["methods"].items()
                                                     if key != "_")) for e in item["evidence"]]
    made = []
    for path in sorted({e for e in named if e.startswith("docs/") and e.endswith(".md")}):
        first = next(line for line in (ROOT / path).read_text(encoding="utf-8").splitlines()
                     if line.startswith("# "))
        made.append({"path": path, "title": first[2:].strip()})
    return made


def facts(*, source: dict | None = None) -> dict:
    import app_identity
    import user_settings as us
    from project_store import SCHEMA_VERSION
    from workspace_scenarios import SCENARIOS

    data = registry()
    build = app_identity.build_info()
    return {
        "format": FORMAT, "format_version": VERSION,
        "product": {"name": app_identity.PRODUCT, "descriptor": app_identity.PRODUCT_LONG,
                    "developer": "APEFO LTD", "licence": "MIT", "version": app_identity.VERSION,
                    "channel": build.channel if build.channel in CHANNELS else "source",
                    "project_format": SCHEMA_VERSION},
        "source": source or {},
        "platforms": [{"id": "windows-x64", "least": "Windows 10", "installer": True,
                       "signed": bool(build.signed)}],
        "languages": {"interface": list(us.LANGUAGES), "report": list(us.LANGUAGES),
                      "handbook": list(us.LANGUAGES)},
        "statuses": data["statuses"],
        "capabilities": data["capabilities"], "not_verified": data["not_verified"],
        "independent_validation": data["independent_validation"]["entries"],
        "methods": methods(data), "questionnaires": questionnaires(), "formats": formats(),
        "handbook": handbook(), "documents": documents(data), "names": names(),
        "scenes": [name for name in SCENARIOS if not name.startswith("classic")],
        "journeys": journeys(),
    }


def provenance() -> dict:
    """The commit that is described. Files that were changed and not committed
    make it another program than the commit names."""
    def git(*words) -> str:
        return subprocess.run(["git", "-C", str(ROOT), *words], capture_output=True, text=True,
                              check=True).stdout.strip()

    if git("status", "--porcelain", "--", "*.py", "handbook", "docs/product/capabilities.json"):
        raise SystemExit("There are changes that are not committed: the facts could not name "
                         "the commit they describe.")
    return {"repository": REPOSITORY, "commit": git("rev-parse", "HEAD"),
            "date": git("log", "-1", "--format=%cs")}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--readme", action="store_true", help="write the table of the registry into README.md")
    options = parser.parse_args(argv)
    if options.readme:
        README.write_text(with_table(README.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    found = problems()
    for line in found:
        print("  ", line)
    if options.check or found or not options.out:
        print("the registry holds" if not found else f"{len(found)} thing(s) to correct")
        return 1 if found else 0
    made = facts(source=provenance())
    made["made_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    text = json.dumps(made, ensure_ascii=False, indent=1) + "\n"
    if re.search(r"[A-Za-z]:\\\\|/home/|/Users/|[\w.]+@[\w.]+\.\w+", text):
        raise SystemExit("a path or an address is among the facts")
    options.out.write_text(text, encoding="utf-8", newline="\n")
    print(options.out, len(text), "characters,", made["source"]["commit"][:12])
    return 0


if __name__ == "__main__":
    sys.exit(main())
