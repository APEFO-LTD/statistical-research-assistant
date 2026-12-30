"""The inventory of what there is to check, the manifest of what was checked,
and the report that puts the two next to each other.

``validation/manifest.json``   every scenario with its result, for programs
``validation/inventory.json``  every option, check, refusal and feature, and the scenarios that reach it
``validation/COVERAGE.md``     the same for people

What no scenario reaches is listed, not left out.
"""

from __future__ import annotations

import ast
from collections import Counter
from datetime import date
import json
import re

from validation_lab import laboratory
from validation_lab.laboratory import AGREES, ALONE, GOOD, LAB, MANIFEST, REFUSED, REPORT
from validation_lab.program import ROOT

INVENTORY = LAB / "inventory.json"
# The modules that calculate or refuse, and what of them a researcher cannot
# reach with data: a wrong argument of a function, a role or an option that the
# page does not offer.
ENGINE = ("stat_results", "explore_analysis", "cronbach", "reliability", "omega_analysis", "omega_bootstrap", "item_diagnostics", "factor_exploration",
          "correlation", "correlation_matrix", "variable_tables", "response_sets", "response_tests", "one_sample", "categorical_tests", "partial_correlation",
          "chi_square", "group_comparison", "omnibus_analysis", "paired_analysis", "repeated_analysis", "regression_analysis", "logistic_analysis",
          "logistic_model", "factorial_anova", "ancova_analysis", "batch_correlation", "batch_groups", "linear_model", "process_models", "posthoc_analysis",
          "model_design", "sample_planning")
INSIDE = re.compile(r"^(Choose|Select|Confirm|Unknown|Identifiers|An identifier|State the model|Seed|The seed|Bootstrap re|Bootstrap ind|Confidence level|"
                    r"Use at least|At most|Invalid (quant|obli|uniq)|Oblimin|alpha and|The interval level|A (predictor|variable) was (selected|chosen)|"
                    r"The outcome cannot also|A variable has more|Outcome, group|Group labels|List the|Reverse-keyed|Chosen values|The bootstrap interval|"
                    r"Unsupported|p-values|The same product|A product needs|Model \{|The reference category rule|Spearman p|Run the|Unknown rule|A missing quantity|"
                    r"\{self|\{what|\{name\} is (in a product|an identifier)|\{name\} looks like|One or more selected variables are missing|A percentile bootstrap|"
                    r"The answers of one question are tested|“\{code\}” is not a category|Enter (a|the) reference|Model [14] has no|\{compare\} is no category|"
                    r"\{name\} holds text, not numbers \(an identifier|(design|question|way|side|test|level|number|calculation)$|"
                    r"The answers and the rows|This question was defined|The chosen columns|The batch group|The lowest possible|\{explicit|\{factor\} is not|At least 20 repl)")
# Results that no data can be made for here: a guard for a failure of the arithmetic itself.
GUARD = re.compile(r"finite|non-finite|did not (finish|converge)|could not (be|produce)|Could not|Cannot calculate|failed|invalid p-value|not estimable|zero standard|rank deficient|"
                   r"outside \[0|could not be fitted|unavailable|Too many model|Not in the list|needs a status")
CHECKS = {"Shapiro–Wilk on what is left over": r"^W$|shapiro", "Levene (Brown–Forsythe)": r"levene", "Breusch–Pagan (Koenker)": r"breusch", "Cook's distance": r"cook", "Leverage": r"leverage",
          "VIF and GVIF": r"vif", "KMO": r"^kmo", "Bartlett's test": r"^bartlett", "Parallel analysis": r"parallel", "Greenhouse–Geisser ε": r"^epsilon$",
          "Expected counts": r"expected|smallest", "Largest residual of a factor model": r"largest_residual", "Equal slopes (ANCOVA)": r"^interaction:", "Johnson–Neyman": r"johnson",
          "Skewness and kurtosis": r"skewness|kurtosis", "Floor and ceiling": r"floor|ceiling", "Unequal spreads corrected (HC3)": r"robust"}


def _text(node) -> str | None:
    if isinstance(node, ast.Constant):
        return node.value if isinstance(node.value, str) else None
    if isinstance(node, ast.JoinedStr):
        return "".join(part.value if isinstance(part, ast.Constant) else "{" + ast.unparse(part.value) + "}" for part in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = _text(node.left), _text(node.right)
        return None if left is None or right is None else left + right
    return None


def refusals() -> list[dict]:
    """Every sentence with which the engine refuses, from its source."""
    found = {}
    for module in ENGINE:
        for node in ast.walk(ast.parse((ROOT / f"{module}.py").read_text(encoding="utf-8"))):
            if not (isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and node.exc.args):
                continue
            name = getattr(node.exc.func, "id", getattr(node.exc.func, "attr", ""))
            text = _text(node.exc.args[0])
            if text is None or name not in ("ValueError", "Problem"):
                continue
            field = _text(node.exc.args[1]) if name == "Problem" and len(node.exc.args) > 1 else ""
            found.setdefault((module, text, field or ""), {"module": module, "text": text, "field": field or "", "problem": name == "Problem"})
    return list(found.values())


def _tested() -> dict[str, str]:
    return {path.name: path.read_text(encoding="utf-8") for path in sorted((ROOT / "tests").glob("test_*.py"))}


def _in_a_test(one: dict, tests: dict[str, str]) -> str:
    """A test of the program that names this sentence, by its longest fixed part."""
    parts = [part.strip() for part in re.split(r"\{.*?\}(?=[^}]|$)", one["text"])]
    longest = max(parts, key=len)
    for size in (len(longest), 45, 28):
        piece = longest[:size].strip()
        if len(piece) >= 16:
            for name, text in tests.items():
                if piece in text:
                    return name
    return ""


def _pattern(one: dict) -> re.Pattern:
    if one["problem"]:                      # "sd: missing"
        field = re.escape(one["field"]) if one["field"] and "{" not in one["field"] else r"\w*"
        return re.compile(rf"^({field}: )?{re.escape(one['text'])}$")
    parts = re.split(r"\{.*?\}(?=[^}]|$)", one["text"])
    return re.compile(".*?".join(map(re.escape, parts)), re.S)


def _normal(sentence: str) -> str:
    return re.sub(r"[“'].*?[”']", "“…”", re.sub(r"\d+(?:[.,]\d+)*", "#", sentence))[:200]


def _effective(record: dict) -> dict:
    from workspace_methods import METHODS, default_options

    return {**(default_options(METHODS[record["method"]]) if record["method"] in METHODS else {}), **record["options"]}


def inventory(records: list[dict]) -> dict:
    """Everything there is to reach, with the scenarios that reach it."""
    from workspace_methods import METHODS

    import questionnaire_logic
    import survey_rules

    counted = [r for r in records if r["kind"] in ("statistics", "review package")]
    methods = {}
    for key, spec in METHODS.items():
        mine = [r for r in counted if r["method"] == key]
        given = [(r, _effective(r)) for r in mine]
        options = {}
        for option in spec.options:
            for value, _ in option.choices:
                options[f"{option.key} = {value}"] = [r["id"] for r, o in given if o.get(option.key) == value]
            if not option.choices:
                options[f"{option.key} (typed or picked)"] = [r["id"] for r, _ in given if r["options"].get(option.key)]
        for role in spec.roles:
            if role.optional:
                options[f"role {role.key}"] = [r["id"] for r in mine if r["roles"].get(role.key)]
        methods[key] = {
            "title": spec.title, "scenarios": [r["id"] for r in mine], "options": options,
            "results": sum(r["classification"] in (AGREES, ALONE) for r in mine), "refusals": sum(r["classification"] == REFUSED for r in mine),
            "compared": sum(r["compared"] for r in mine), "confirmations": [c.key for c in spec.confirmations],
            "without_confirmation": [r["id"] for r in mine if r["id"].endswith(("nothing-confirmed", "not-confirmed", "clustered"))],
            "people": sorted({r["data"].get("people", 0) for r in mine})}
    said = [text for r in records for text in (r["said"], *r.get("notes", ())) if text]
    failures, tests = [], _tested()
    for one in refusals():
        pattern = _pattern(one)
        failures.append({**one, "reached": sum(bool(pattern.search(text)) for text in said), "test": _in_a_test(one, tests),
                         "kind": "inside" if INSIDE.search(one["text"]) else "guard" if GUARD.search(one["text"]) else "data"})
    warnings: Counter = Counter()
    for r in counted:
        warnings.update({_normal(w) for w in r["warnings"]})
    checks = {name: sum(any(re.search(pattern, q) for q in r.get("quantities", ())) for r in counted) for name, pattern in CHECKS.items()}
    forms = [r for r in records if r["kind"] == "questionnaire"]
    kinds = {kind: sum(kind in r["questionnaire"]["kinds"] for r in forms) for kind in sorted(survey_rules.ALLOWED_TYPES)}
    source = ast.parse((ROOT / "questionnaire_logic.py").read_text(encoding="utf-8"))
    reasons = {node.args[0].value for node in ast.walk(source) if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "say" and node.args and isinstance(node.args[0], ast.Constant)}
    reasons |= {node.args[1].value for node in ast.walk(source) if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Problem" and len(node.args) > 1 and isinstance(node.args[1], ast.Constant)}
    reasons |= {"options_alike", "labels_alike"}
    reached = {reason: [r["id"] for r in records if r["kind"] == "invalid questionnaire" and reason in r["expected"]["says"]] for reason in sorted(reasons)}
    assert questionnaire_logic
    return {"methods": methods, "refusals": failures, "warnings": dict(sorted(warnings.items(), key=lambda one: (-one[1], one[0]))), "checks": checks, "question_kinds": kinds,
            "reasons_why_a_questionnaire_is_not_published": reached}


def review_cases() -> list[dict]:
    """The cases of the package for a statistician, which were there before
    the lab: they are counted beside its own."""
    import review_package

    out = []
    told = {case["id"]: case for case in review_package.cases()}
    names: dict[str, set] = {}
    for row in review_package._rows(review_package.REVIEW / "program" / "results.csv"):
        names.setdefault(row["case"], set()).add(row["quantity"])
    for row in review_package.summary():
        case = told[row["case"]]
        fine = not row["differ"]
        out.append({
            "id": f"review/{row['case']}", "kind": "review package", "design": case["kind"], "questionnaire": None, "method": case["method"], "options": case["options"], "roles": case["roles"],
            "data": {"generator": f"file {case['data']}", "told": {}, "seed": None, "people": 0}, "configuration": json.dumps([case["method"], case["data"], case["roles"], case["options"]], sort_keys=True),
            "expected": {"outcome": "refusal" if row["program_refuses"] else "result", "says": []}, "reference": ["review/reference, held by tests/test_review_package.py"],
            "tolerance": "that of the reference value", "limits": "", "why": case["why"], "classification": "differs from the reference" if not fine else REFUSED if row["program_refuses"] else AGREES,
            "compared": row["agree"], "metrics": {}, "fewest_digits": row["fewest_digits"] or None, "wrong": [], "said": row["program_refuses"], "warnings": [], "seconds": 0, "broken": "",
            "quantities": sorted(names.get(row["case"], ()))})
    return out


def everything(suite: str) -> list[dict]:
    from validation_lab import invariants, questionnaires

    records = [*questionnaires.records(suite), *laboratory.statistics(suite), *invariants.records(suite)]
    return records if suite == "smoke" else [*records, *review_cases()]


def numbers(records: list[dict]) -> dict:
    """What is counted, each on its own."""
    of = lambda *kinds: [r for r in records if r["kind"] in kinds]  # noqa: E731
    ended = Counter(r["classification"] for r in records)
    return {
        "distinct questionnaire structures": len({r["configuration"] for r in of("questionnaire")}),
        "definitions of questionnaires that have to be refused": len(of("invalid questionnaire")),
        "distinct research designs": len({r["design"] for r in of("statistics")}),
        "distinct statistical configurations": len({r["configuration"] for r in of("statistics", "review package")}),
        "relations that have to hold when the data change": len(of("invariant")),
        "generated data sets": len({r["data"].get("sha256") for r in of("statistics") if r["data"].get("sha256")}),
        "invented participants in statistical data": sum(r["data"].get("people", 0) for r in of("statistics")),
        "invented participants who answer questionnaires": sum(r["data"].get("people", 0) for r in of("questionnaire")),
        "numbers compared with a reference": sum(r["compared"] for r in of("statistics", "review package")),
        "numbers compared by a relation": sum(r["compared"] for r in of("invariant")),
        "cells and counts of questionnaires compared with the oracle": sum(r["compared"] for r in of("questionnaire")),
        "valid calculations": ended[AGREES] + ended[ALONE], "expected refusals": ended[REFUSED],
        "unexpected failures": sum(n for name, n in ended.items() if name not in GOOD)}


def write(records: list[dict], suite: str) -> dict:
    about, found = numbers(records), inventory(records)
    slim = []
    for r in records:
        r = {name: value for name, value in r.items() if name not in ("broken", "quantities") or value and name == "broken"}
        r["wrong"] = r["wrong"][:4]
        slim.append(r)
    data = {"format": "sayviq-validation-manifest", "format_version": 1, "suite": suite, "calculated_on": date.today().isoformat(), "machine": laboratory.machine(),
            "numbers": about, "scenarios": slim}
    MANIFEST.write_text(json.dumps(data, ensure_ascii=False, indent=None, separators=(",", ":"), default=str).replace('},{"id"', '},\n{"id"') + "\n", encoding="utf-8", newline="\n")
    INVENTORY.write_text(json.dumps(found, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    REPORT.write_text(report(records, about, found, suite), encoding="utf-8", newline="\n")
    return about


# ------------------------------------------------------------------ for people
def report(records: list[dict], about: dict, found: dict, suite: str) -> str:
    out = ["# What the validation lab covers", "",
           "Written by `python tools/lab.py regression`; the explanation is in `README.md`, every single scenario in `manifest.json`, the inventory in `inventory.json`. "
           "All data are invented. Agreement with R says that the program calculates what the definitions say. **It does not say that a method suits a study, and nobody outside the project has reviewed it.**", "",
           f"Suite: {suite}. {date.today().isoformat()}. " + "; ".join(laboratory.machine()["reference"][:1]) + ".", "", "## What is counted", "",
           "Seeds, people and compared numbers are no scenarios: a scenario is counted once for what is different about it.", "", "| | |", "|---|---:|"]
    out += [f"| {name[0].upper()}{name[1:]} | {value:,} |" for name, value in about.items()]
    out += ["", "## How the scenarios ended", "", "| | Scenarios |", "|---|---:|"]
    out += [f"| {name[0].upper()}{name[1:]} | {n} |" for name, n in Counter(r["classification"] for r in records).most_common()]
    bad = [r for r in records if r["classification"] not in GOOD]
    out += ["", *(f"- **{r['id']}**: {r['classification']}. {r['said'] or r['wrong'][:2]}" for r in bad)] if bad else []
    out += ["", "## Methods and their options", "", "The scenarios of the lab and the cases of `review/`. *Refusals* are data that the method has to refuse. An option in **bold** is reached by no scenario.", "",
            "| Method | Results | Refusals | Numbers compared | Options and optional roles: scenarios |", "|---|---:|---:|---:|---|"]
    for key, m in found["methods"].items():
        options = "; ".join(f"{name}: {len(ids)}" if ids else f"**{name}: 0**" for name, ids in m["options"].items()) or "no option"
        out.append(f"| `{key}` {m['title']} | {m['results']} | {m['refusals']} | {m['compared']:,} | {options} |")
    planner = [r for r in records if r["method"] == "planner"]
    out.append(f"| `planner` How many people | {sum(r['classification'] in (AGREES, ALONE) for r in planner)} | {sum(r['classification'] == REFUSED for r in planner)} | {sum(r['compared'] for r in planner):,} | designs, ways and questions: see `manifest.json` |")
    out += ["", "## Checks of assumptions, and what is said about them", "", "| Check | Scenarios in which its number is compared |", "|---|---:|", *(f"| {name} | {n} |" for name, n in found["checks"].items()), "",
            f"{len(found['warnings'])} different sentences of warning and advice came with the results (`inventory.json`). That a check notices something does not make a method right for such data.", ""]
    data = [f for f in found["refusals"] if f["kind"] == "data"]
    there, missing = [f for f in data if f["reached"]], [f for f in data if not f["reached"]]
    elsewhere, missing = [f for f in missing if f["test"]], [f for f in missing if not f["test"]]
    out += ["## Refusals", "", f"The engine has {len(found['refusals'])} sentences with which it refuses. {len([f for f in found['refusals'] if f['kind'] == 'inside'])} are about a role, an option or an argument, which the page does not offer in that way; "
            f"{len([f for f in found['refusals'] if f['kind'] == 'guard'])} guard against a failure of the arithmetic for which no data are known. Of the {len(data)} about data, the lab reaches {len(there)}; {len(elsewhere)} more are in a test of the program (`inventory.json` names it).", ""]
    out += ["Reached by neither:", "", *(f"- `{f['module']}`: {(f['field'] + ': ') if f['field'] else ''}{f['text'][:160]}" for f in missing)] if missing else []
    kinds, reasons = found["question_kinds"], found["reasons_why_a_questionnaire_is_not_published"]
    out += ["", "## Questionnaires", "", "| Family | Forms | Questions | Why |", "|---|---:|---|---|"]
    forms = [r for r in records if r["kind"] == "questionnaire"]
    for family in dict.fromkeys(r["design"] for r in forms):
        mine = [r for r in forms if r["design"] == family]
        out.append(f"| {family} | {len(mine)} | {', '.join(str(r['questionnaire']['questions']) for r in mine)} | {'; '.join(r['why'] for r in mine if r['why'])} |")
    out += ["", "Kinds of question, and in how many forms: " + ", ".join(f"{k} {n}" for k, n in kinds.items()) + ".", "",
            f"Reasons why a questionnaire is not published: {sum(bool(v) for v in reasons.values())} of {len(reasons)} are reached" + (
                f"; not reached: {', '.join(k for k, v in reasons.items() if not v)}." if not all(reasons.values()) else "."), ""]
    kept = [r for r in records if r["limits"]]
    out += ["## Known limits of the comparison", "", *(f"- `{r['id']}`: {r['limits']}" for r in kept), ""]
    return "\n".join(out)


__all__ = ["everything", "inventory", "numbers", "refusals", "report", "review_cases", "write"]
