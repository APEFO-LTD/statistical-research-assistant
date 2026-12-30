"""make.py <folder>: the drawings of docs/QUESTIONNAIRE_EXPERIENCE_D57.md as
pages. Throwaway: see README.md beside this folder."""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
for path in (str(ROOT), str(HERE)):
    sys.path.insert(0, path)

import questionnaires as q  # noqa: E402
import survey_form  # noqa: E402
import themes  # noqa: E402


def script() -> str:
    parts = [(ROOT / "respondent" / "rules.mjs").read_text(encoding="utf-8"), (HERE / "concept.mjs").read_text(encoding="utf-8")]
    parts = [re.sub(r"^export (?=function|const|class)", "", re.sub(r"^import .*\n", "", p, flags=re.M), flags=re.M) for p in parts]
    return "(() => {\n" + "\n".join(parts) + "\n})();"


def page(questions: list[dict], mode: str, theme: str = "default", dark: bool = False, sections=None, advance=True, words=None) -> str:
    study = {"questions": survey_form.asked(questions), "mode": mode, "sections": sections or {}, "advance": advance,
             "words": words or {}}
    data = json.dumps(study, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>A drawing of D57</title><style>{themes.css(theme, dark)}
{(HERE / "concept.css").read_text(encoding="utf-8")}</style><main></main>
<script type="application/json" id="study">{data}</script><script>{script()}</script></html>"""


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, made in q.ALL.items():
        for mode in ("focus", "section", "compact", "classic"):
            (out / f"{name}-{mode}.html").write_text(page(made(), mode), encoding="utf-8")
        # The page of the program as it is, to compare with.
        (out / f"{name}-today.html").write_text(survey_form.page(
            "An invented questionnaire", "", made(), collection=None), encoding="utf-8")
    # Each part in its own way: questions about the person one at a time, the scale compact.
    mixed = [{**one, "section": "About you", "page": 1} for one in q.short()[:2]] + [
        {**one, "page": one["page"] + 1} for one in q.likert()[:20]] + [{**q.short()[4], "section": "At the end", "page": 4}]
    (out / "mixed.html").write_text(page(mixed, "section", sections={"About you": "focus", "Part 1": "compact", "Part 2": "compact"}), encoding="utf-8")
    for theme in themes.BUILT_IN:
        for dark in (False, True):
            (out / f"theme-{theme}-{'dark' if dark else 'light'}.html").write_text(page(q.short(), "section", theme, dark), encoding="utf-8")
    print(len(list(out.glob("*.html"))), "pages")
