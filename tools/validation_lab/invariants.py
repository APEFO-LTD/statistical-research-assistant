"""What has to stay the same, or change in a known way, when the data change
in a known way.

No reference value is needed here: the program is compared with itself, but on
other data, for which mathematics says what has to come out. Each relation
names the methods for which it holds; that it does not hold elsewhere is no
fault (ranks do not follow a change of unit of the mean, a bootstrap follows
the order of the rows).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import json
import math
import re

from validation_lab import designs, program
from validation_lab.analyses import Scenario, scenarios
from validation_lab.designs import Chance

DRAWN = r"bootstrap|permutation|:(low|high|se)$"        # what is drawn at random follows the order of the rows


@dataclass(frozen=True)
class Relation:
    id: str
    says: str                       # the relation, in words
    base: str                       # the scenario it starts from
    change: object                  # table, options -> table, options
    expect: object                  # name, value -> value, or None where the relation says nothing
    within: float = 1e-8            # relative


def _reordered(table: dict, options: dict):
    order = Chance(20261231).order(list(range(len(next(iter(table.values()))))))
    return {name: [values[i] for i in order] for name, values in table.items()}, options


def _names(table: dict, columns, rename) -> dict:
    return {name: [None if v is None else rename(v) for v in values] if name in columns else values
            for name, values in table.items()}


def _moved(columns, by: float, times: float = 1.0):
    """Another unit: a zero elsewhere, a size elsewhere. The numbers are
    written with the digits that the new unit needs."""
    def change(table, options):
        return _names(table, columns, lambda v: round(v * times + by, 12) if times >= 1e-6 else v * times + by), options
    return change


def _with(change, **more):
    def both(table, options):
        table, options = change(table, options)
        return table, {**options, **more}
    return both


def _same(name, value):
    return value


def _only(pattern: str):
    return lambda name, value: value if re.search(pattern, name) else None


def _turned(pattern: str, others: str = ""):
    """The sign changes; the limits change places with it."""
    def expect(name, value):
        if re.search(pattern, name):
            return -value
        return value if others and re.search(others, name) else None
    expect.limits = pattern
    return expect


# ------------------------------------------------------------------ the relations
ORDERLESS = ("descriptive/skewed-gaps", "explore/uneven-groups", "alpha/unlike-items", "omega/two-factors", "item_diagnostics/ordinal",
             "correlation/pearson-gaps", "matrix/pearson-gaps", "correlation_table/pearson-holm-pairwise", "partial_correlation/three-holm",
             "descriptives_many/gaps", "chi/3x4", "goodness_of_fit/unequal", "one_proportion/greater", "two_proportions/fisher-two-sided",
             "mcnemar/midp-greater", "multiple_response/compared-holm", "one_sample/wilcoxon-ties", "one_sample/t-less", "groups/welch-skewed-gaps",
             "groups/mannwhitney-ties", "omnibus/kruskal-ties", "omnibus/anova-uneven", "omnibus/welch-uneven", "paired/wilcoxon-ties",
             "paired/paired_t-gaps", "repeated/rm_anova-fading", "repeated/friedman-ties", "regression/five-gaps", "regression/uneven-hc3",
             "logistic/four-gaps", "logistic_model/product-category", "factorial/III-marginal-a", "ancova/three-two-covariates",
             "linear_model/product-category-hc3", "moderation/covariates-gaps", "batch_groups/two-welch")


def relations() -> list[Relation]:
    found = []

    def says(name: str, text: str, base: str, change, expect=_same, within: float = 1e-8) -> None:
        found.append(Relation(f"{name}/{base.replace('/', '-')}", text, base, change, expect, within))

    for base in ORDERLESS:
        says("rows-in-another-order", "The order of the people says nothing", base, _reordered,
             lambda name, value: None if re.search(r"omega:|parallel", name) else value, 1e-6)

    # Another unit: thousandths, billions, and a zero elsewhere.
    y = ("y",)
    for base, columns in (("groups/welch-uneven", y), ("groups/mannwhitney-balanced", y), ("omnibus/anova-3", y), ("omnibus/kruskal-3", y),
                          ("omnibus/welch-uneven", y), ("paired/paired_t-change", ("before", "after")), ("paired/wilcoxon-change", ("before", "after")),
                          ("repeated/rm_anova-3", ("t1", "t2", "t3")), ("repeated/friedman-3", ("t1", "t2", "t3")), ("correlation/pearson-positive", ("x", "y")),
                          ("batch_groups/three-groups-holm", ("y1", "y2", "y3")), ("partial_correlation/pearson-one", ("x", "y", "z1")),
                          ("alpha/unlike-items", ("q1", "q2", "q3", "q4")), ("explore/two-groups", y), ("ancova/two-groups", y),
                          ("factorial/III-marginal-a", y), ("regression/two", y), ("moderation/numbers", y), ("linear_model/reference-first", y)):
        free = _only(r"(^|[:_ ])(p|p_adjusted|p_uncorrected|r|statistic|t|F|H|effect|epsilon|eta2p?|df\d?|n|alpha|W|levene|chi2|z)(:p|:low|:high)?$|^(f|eta):|robust_[Fp]$")
        test = lambda name, value, free=free: None if re.search(r"^y\d?:(difference|low|high)|:(difference|adjusted|mean|median)", name) else free(name, value)  # noqa: E731
        if base.startswith(("regression", "linear_model", "moderation")):
            test = lambda name, value: value if re.search(r":(t|p|F|df\d?|vif|beta|r2_change|f2)$|^(F|r2|n)\b|breusch|cook|leverage", name) and not re.search(  # noqa: E731
                r"^(Intercept|Constant)|const\b|johnson", name) else None
        for unit, times in (("thousandths", 1e-3), ("millions", 1e6)):
            says(f"in-{unit}", "A test does not depend on the unit of the measurement", base, _moved(columns, 0, times), test, 1e-6)
        if not base.startswith("alpha"):
            says("zero-elsewhere", "A test of differences does not depend on where the zero is", base, _moved(columns, 1000), test, 1e-6)

    # Turned round: high is low.
    says("turned-round", "Turning the scale round turns the difference round", "groups/welch-balanced", _moved(y, 100, -1),
         _turned(r"^(difference|statistic|effect)(:|$)", r"^p$|^df$|:n$|:sd$"))
    says("turned-round", "Turning the scale round turns the difference round", "groups/mannwhitney-uneven", _moved(y, 100, -1), _turned(r"^effect(:|$)", r"^p$|:n$"))
    says("turned-round", "Turning one variable round turns the correlation round", "correlation/pearson-positive", _moved(("x",), 100, -1), _turned(r"^r(:|$)", r"^p$|^n$"))
    says("turned-round", "Turning every item round changes nothing about the scale", "alpha/unlike-items", _moved(("q1", "q2", "q3", "q4"), 6, -1), _same)
    says("turned-round", "Turning a predictor round turns its coefficient round", "regression/two", _moved(("x1",), 100, -1),
         _turned(r"^x1:(b|t|low|high)$", r"^x2:|^r2|^F|^x1:(se|p|vif)$|breusch|shapiro|cook"))
    says("change-of-order", "After minus before is before minus after with the other sign", "paired/paired_t-change",
         lambda t, o: ({"before": t["after"], "after": t["before"]}, o), _turned(r"^(change|change:median|statistic|effect)(:low|:high)?$", r"^p$|^df$|^n$|^unchanged$"))
    says("change-of-order", "x with y is y with x", "correlation/pearson-gaps", lambda t, o: ({"x": t["y"], "y": t["x"]}, o))
    says("change-of-order", "x with y is y with x", "correlation/spearman-ties", lambda t, o: ({"x": t["y"], "y": t["x"]}, o), _only(r"^r$|^n$"))
    says("change-of-order", "Rows and columns can change places", "chi/3x4", lambda t, o: ({"a": t["b"], "b": t["a"]}, o), _only(r"^(n|chi2|df|p|V.*|fisher:p)$"))

    # Other names for the same categories.
    swap = {"a": "b", "b": "a"}
    says("other-names", "The names of the groups say nothing: exchanged, the difference is turned round", "groups/welch-uneven",
         lambda t, o: (_names(t, ("group",), swap.get), o), _turned(r"^(difference|statistic|effect)(:|$)", r"^p$|^df$"))
    longer = {"a": "Alpha", "b": "Beta", "c": "Gamma"}
    for base in ("omnibus/anova-3", "omnibus/kruskal-3"):
        says("other-names", "The names of the groups say nothing", base, lambda t, o: (_names(t, ("group",), longer.get), o),
             _only(r"^(n|statistic|df\d|p|effect.*)$"))
    says("other-names", "Which category is called the event decides the sign only", "logistic/two",
         lambda t, o: (_names(t, ("y",), lambda v: 1 - v), o), _turned(r":(b|z|low|high)$", r"^(chi2|chi2:p|mcfadden|aic|auc|n)$|:(se|p)$"), 1e-5)

    # Two roads to one number.
    return found


# ------------------------------------------------------------------ two methods, one number
@dataclass(frozen=True)
class Road:
    id: str
    says: str
    pairs: object                   # -> [(name, one number, the other)]
    within: float = 1e-8


def _run(key: str, maker: str, given: dict, roles: dict, /, *, seed: int = 4711, levels: dict | None = None, table: dict | None = None, **options) -> dict:
    scenario = Scenario("road", key, "", maker, given, roles, options, levels=levels or {}, seed=seed)
    found = program.run(scenario, table)
    if found["refused"] or found["broken"]:
        raise ValueError(f"{key}: {found['refused'] or found['broken']}")
    return found["numbers"]


def roads() -> list[Road]:
    found = []

    def road(name: str, text: str, within: float = 1e-8):
        def keep(work):
            found.append(Road(f"two-roads/{name}", text, work, within))
            return work
        return keep

    group = {"outcome": "y", "group": "group"}

    @road("r2-is-r-squared", "With one predictor R² of the regression is the square of Pearson's r, with the same p")
    def _():
        given = {"n": 60, "effects": (.6,)}
        a = _run("regression", "model", given, {"outcome": "y", "predictors": ["x1"]})
        b = _run("correlation", "model", given, {"x": "x1", "y": "y"}, method="pearson")
        return [("R²", a["r2"], b["r"] ** 2), ("p", a["x1:p"], b["p"]), ("p of F", a["F:p"], b["p"])]

    @road("two-groups-as-a-model", "A category with two values in a linear model gives the difference of the means and Student's t, whose square is the F of the ANOVA")
    def _():
        given = {"sizes": [20, 30], "shifts": [0, .6]}
        a = _run("linear_model", "groups", given, {"outcome": "y", "factors": ["group"]})
        b = _run("groups", "groups", given, group, method="welch")
        return [("difference", a["group = b (vs a):b"], -b["difference"]), ("F = t²", a["F"], a["group = b (vs a):t"] ** 2)]

    @road("anova-as-a-model", "One-way ANOVA is a linear model with one category variable")
    def _():
        given = {"sizes": [15, 25, 20], "shifts": [0, .5, 1]}
        a, b = _run("omnibus", "groups", given, group, method="anova"), _run("linear_model", "groups", given, {"outcome": "y", "factors": ["group"]})
        return [("F", a["statistic"], b["F"]), ("p", a["p"], b["F:p"]), ("η² = R²", a["effect"], b["r2"])]

    @road("ancova-as-a-model", "ANCOVA is a linear model with the group and the covariate")
    def _():
        given = {"n": 90, "effects": (.5,), "group": (0, 3, 5)}
        a = _run("ancova", "model", given, {"outcome": "y", "group": "group", "covariates": ["x1"]}, mode="ancova")
        b = _run("linear_model", "model", given, {"outcome": "y", "predictors": ["x1"], "factors": ["group"]})
        return [("F of the group", a["group:F"], b["block group:F"]), ("p", a["group:p"], b["block group:p"]), ("R²", a["r2"], b["r2"])]

    @road("moderation-as-a-model", "A moderation is a linear model with a product")
    def _():
        given, columns = {"n": 150, "on_c": .4}, {"outcome": "y", "predictors": ["x", "w"], "product_a": "x", "product_b": "w"}
        a, b = _run("moderation", "paths", given, {"x": "x", "w": "w", "y": "y"}), _run("linear_model", "paths", given, columns)
        return [("b of the product", a["interaction:value"], b["x × w:b"]), ("p", a["interaction:p"], b["x × w:p"]), ("ΔR²", a["product x × w on y:r2_change"], b["block x × w:r2_change"])]

    @road("logistic-twice", "Both logistic models give one odds ratio for the same predictors", 1e-6)
    def _():
        given = {"n": 200, "effects": (.7, -.4)}
        a = _run("logistic", "events", given, {"outcome": "y", "predictors": ["x1", "x2"]}, levels={"y": "nominal"})
        b = _run("logistic_model", "events", given, {"outcome": "y", "predictors": ["x1", "x2"]}, levels={"y": "nominal"}, event="1", references="{}")
        return [("odds ratio", a["x1:odds"], b["or:x1"]), ("its lower limit", a["x1:odds_low"], b["or:x1:low"]), ("p", a["x2:p"], b["or:x2:p"]), ("χ²", a["chi2"], b["chi2"])]

    @road("z-squared-is-chi-squared", "The z of two shares, squared, is the χ² of their table, with the same p")
    def _():
        table = designs.shares(5, [28, 15], [40, 44])
        a = _run("two_proportions", "shares", {}, {"outcome": "answer", "group": "group"}, table=table, category="yes", test="z")
        b = _run("chi", "shares", {}, {"a": "group", "b": "answer"}, table=table)
        return [("χ² = z²", a["z"] ** 2, b["chi2"]), ("p", a["z:p"], b["p"])]

    @road("fisher-twice", "Fisher's test of two shares is that of their table")
    def _():
        table = designs.shares(6, [9, 3], [11, 10])
        a = _run("two_proportions", "shares", {}, {"outcome": "answer", "group": "group"}, table=table, category="yes", test="fisher")
        return [("p", a["difference:p"], _run("chi", "shares", {}, {"a": "group", "b": "answer"}, table=table)["fisher:p"])]

    @road("equal-shares-twice", "Goodness of fit with two categories is the z test of one share, squared; McNemar's χ² is that of gains against losses")
    def _():
        table = designs.changes(7, 20, 21, 9, 25)
        a = _run("mcnemar", "changes", {}, {"before": "before", "after": "after"}, table=table, category="yes", test="chi2")
        b = _run("goodness_of_fit", "categories", {"counts": {"gained": 21, "lost": 9}}, {"variable": "y"},
                 expected=json.dumps({"kind": "share", "values": {"gained": 50, "lost": 50}}))
        return [("χ²", a["chi2"], b["chi2"]), ("p", a["change:p"], b["chi2:p"])]

    @road("mcnemar-is-a-sign-test", "McNemar's exact test is the sign test of those who changed")
    def _():
        table = designs.changes(8, 12, 11, 4, 9)
        a = _run("mcnemar", "changes", {}, {"before": "before", "after": "after"}, table=table, category="yes", test="exact")
        code = {("yes", "no"): -1, ("no", "yes"): 1}
        change = {"y": [code.get((b, c), 0) for b, c in zip(table["before"], table["after"])]}
        return [("p", a["change:p"], _run("one_sample", "one", {}, {"variable": "y"}, table=change, method="sign", reference="0")["share:p"])]

    @road("pairs-as-one-sample", "A paired test is a one-sample test of the changes against 0")
    def _():
        table = designs.pairs(9, 30, missing=.05)
        change = {"y": [None if a is None or b is None else round(b - a, 1) for a, b in zip(table["before"], table["after"])]}
        roles = {"before": "before", "after": "after"}
        a = _run("paired", "pairs", {}, roles, table=table, method="paired_t")
        b = _run("one_sample", "one", {}, {"variable": "y"}, table=change, method="t", reference="0")
        return [("t", a["statistic"], b["t"]), ("p", a["p"], b["t:p"]), ("d", a["effect"], b["d"]), ("limit of d", a["effect:low"], b["d:low"])]

    @road("two-times-as-pairs", "The comparisons after a repeated-measures ANOVA are paired t tests")
    def _():
        table = designs.waves(10, 25, [0, .4, .9])
        a = _run("repeated", "waves", {}, {"measures": ["t1", "t2", "t3"]}, table=table, method="rm_anova")
        b = _run("paired", "pairs", {}, {"before": "t1", "after": "t3"}, table=table, method="paired_t")
        return [("t", a["t1 - t3:statistic"], b["statistic"]), ("p", a["t1 - t3:p"], b["p"]), ("d", a["t1 - t3:effect"], b["effect"])]

    @road("a-table-and-one-by-one", "A table of correlations holds what the correlations give one by one")
    def _():
        table = designs.cloud(11, 60, others=2, missing=.1)
        a = _run("correlation_table", "cloud", {}, {"items": ["x", "y", "z1", "z2"]}, table=table, method="pearson", adjust="holm")
        b = _run("batch_correlation", "cloud", {}, {"x": "x", "ys": ["y", "z1", "z2"]}, table=table, method="pearson", adjust="holm")
        out = []
        for name in ("y", "z1", "z2"):
            one = _run("correlation", "cloud", {}, {"x": "x", "y": name}, table=table, method="pearson")
            out += [(f"r with {name}", a[f"x~{name}"], one["r"]), (f"r with {name}, at once", b[f"{name}:r"], one["r"]),
                    (f"p with {name}", a[f"x~{name}:p_unadjusted"], one["p"]), (f"p with {name}, at once", b[f"{name}:p"], one["p"])]
        return out

    @road("partial-as-two-regressions", "A partial correlation tests the same as the coefficient in a regression with the control variables")
    def _():
        table = designs.cloud(12, 70, others=2)
        a = _run("partial_correlation", "cloud", {}, {"x": "x", "ys": ["y"], "controls": ["z1", "z2"]}, table=table, method="pearson")
        b = _run("regression", "cloud", {}, {"outcome": "y", "predictors": ["x", "z1", "z2"]}, table=table)
        return [("p", a["x~y:p"], b["x:p"]), ("t", a["x~y"] * math.sqrt(a["df:x~y"] / (1 - a["x~y"] ** 2)), b["x:t"])]

    @road("scale-twice", "Alpha and omega are the same from the page of the scale and from the page of its items", 1e-9)
    def _():
        table, roles = designs.items(13, 120, [[.8], [.7], [.6], [.5]], scale=7), {"items": ["q1", "q2", "q3", "q4"]}
        a, b, c = (_run(m, "items", {"scale": 7}, roles, table=table) for m in ("item_diagnostics", "alpha", "omega"))
        return [("alpha", a["alpha"], b["alpha"]), ("omega", a["omega"], c["omega"]), ("alpha without q2", a["q2:alpha_without"], b["alpha_without:q2"])]

    @road("total-of-effects", "In a mediation the total effect is the direct one and the indirect ones together")
    def _():
        a = _run("mediation", "paths", {"n": 150}, {"x": "x", "mediators": ["m1", "m2"], "y": "y"}, resamples="1000")
        return [("total", a["total:value"], a["direct:value"] + a["indirect:m0:value"] + a["indirect:m1:value"]), ("a·b", a["indirect:m0:value"], a["a:m0:value"] * a["b:m0:value"])]

    @road("balanced-types", "In a balanced design the sums of squares of type II and III are one")
    def _():
        table, roles = designs.cells(14, [[8, 8, 8], [8, 8, 8]], main_a=[0, 2], together=1), {"outcome": "y", "a": "a", "b": "b"}
        a, b = (_run("factorial", "cells", {}, roles, table=table, squares=t) for t in ("II", "III"))
        return [(name, a[name], b[name]) for name in ("f:a", "f:b", "f:a × b", "f:a:p")]
    return found


# ------------------------------------------------------------------ carrying them out
def check(relation: Relation, scenario: Scenario) -> dict:
    """The names that do not fit: (name, expected, found)."""
    table = program.made(scenario)
    before = program.run(scenario, table)
    after_table, options = relation.change(table, scenario.options)
    after = program.run(replace(scenario, options=options), after_table)
    wrong, compared = [], 0
    if before["refused"] or before["broken"] or after["refused"] or after["broken"]:
        wrong.append(("refused", before["refused"] or before["broken"], after["refused"] or after["broken"]))
    limits = getattr(relation.expect, "limits", "")
    for name, value in before["numbers"].items():
        there = name
        if limits and re.search(limits, name):              # the limits change places
            there = re.sub("(low|high)$", lambda end: {"low": "high", "high": "low"}[end[0]], name)
        expected = relation.expect(name, value)
        if expected is None:
            continue
        compared += 1
        got = after["numbers"].get(there)
        if got is None or not math.isclose(got, expected, rel_tol=relation.within, abs_tol=1e-9 if not name.endswith("p") else 1e-300):
            wrong.append((name, expected, got))
    return {"compared": compared, "wrong": wrong, "seconds": round(before.get("seconds", 0) + after.get("seconds", 0), 3), "warnings": after["warnings"]}


def _go(job):
    kind, one, scenario = job
    if kind == "relation":
        return one.id, check(one, scenario)
    try:
        pairs = one.pairs()
    except Exception as error:  # noqa: BLE001 - told in the report
        return one.id, {"compared": 0, "wrong": [("stopped", None, f"{type(error).__name__}: {error}")], "seconds": 0, "warnings": []}
    wrong = [(name, a, b) for name, a, b in pairs if not math.isclose(a, b, rel_tol=one.within, abs_tol=1e-10)]
    return one.id, {"compared": len(pairs), "wrong": wrong, "seconds": 0, "warnings": []}


def _by_id(name: str):
    known = {s.id: s for s in scenarios()}
    for relation in relations():
        if relation.id == name:
            return _go(("relation", relation, known[relation.base]))
    return _go(("road", next(r for r in roads() if r.id == name), None))


def records(suite: str = "regression", only: str = "") -> list[dict]:
    from concurrent.futures import ProcessPoolExecutor

    from validation_lab.laboratory import WORKERS

    known, all_of_them = {s.id: s for s in scenarios()}, [*relations(), *roads()]
    wanted = [one for one in all_of_them if one.id.startswith(only)]
    if suite == "smoke":
        wanted = [one for k, one in enumerate(wanted) if k % 4 == 0]
    with ProcessPoolExecutor(WORKERS) as pool:
        found = dict(pool.map(_by_id, [one.id for one in wanted], chunksize=2))
    out = []
    for one in wanted:
        scenario, came = known.get(getattr(one, "base", "")), found[one.id]
        out.append({
            "id": one.id, "kind": "invariant", "design": one.says, "questionnaire": None,
            "method": scenario.method if scenario else "several", "options": scenario.options if scenario else {},
            "roles": scenario.roles if scenario else {}, "data": {"generator": scenario.maker, "told": scenario.given, "seed": scenario.seed}
            if scenario else {"generator": "in tools/validation_lab/invariants.py", "told": {}, "seed": 4711},
            "expected": {"outcome": "result", "says": [one.says]}, "configuration": one.id, "reference": ["what mathematics says of the change"],
            "tolerance": f"{one.within:g} relative", "limits": "", "why": "", "metrics": {}, "fewest_digits": None, "said": "", "broken": "",
            "classification": "not as expected" if came["wrong"] or not came["compared"] else "agrees with the reference",
            "compared": came["compared"], "wrong": came["wrong"][:12], "warnings": came["warnings"], "seconds": came["seconds"]})
    return out
