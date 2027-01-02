"""Method catalog and deterministic guided advisor (no Flet imports).

``METHODS`` describes every classic analysis area once: variable roles,
options and the researcher confirmations the engine requires. The Guided
and All-methods modes both build their forms from it and both execute
through :func:`run_method`, which calls ``analysis_runs`` — the same
calculations the classic screens perform.

:func:`advise` maps a research goal, chosen variables and *researcher-
confirmed* measurement levels to a method. It never reads a p value and
never uses a normality test to choose: the rules follow the design
(independent vs. repeated), the measurement level and the number of
groups, and every recommendation lists alternatives and the checks the
researcher still has to make.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Callable

from lazy_module import OnFirstUse

# Imported when a method first runs (SAI Phase 6): ``analysis_runs`` imports
# every analysis module, and with them SciPy, statsmodels and matplotlib; the
# catalog and the advisor need none of them.
runs = OnFirstUse("analysis_runs")

# ------------------------------------------------------------ catalog model


@dataclass(frozen=True)
class Role:
    key: str
    label: str                     # workspace_text key
    levels: tuple[str, ...]        # accepted confirmed levels
    multiple: bool = False
    minimum: int = 1
    optional: bool = False
    binary: bool = False           # numeric 0/1 required
    maximum: int | None = None     # engine limit for multiple roles
    # Stage 37: the role names a variable already in another role (the two
    # parts of a product term); it is not a second use of that variable.
    refers: bool = False
    # docs D42: only the codes of the variable are read (who was asked a
    # question), so its measurement level does not matter.
    coded: bool = False


@dataclass(frozen=True)
class Option:
    key: str
    label: str                     # classic English label
    choices: tuple[tuple[str, str], ...]
    default: str
    # Stage 37: no default. The researcher chooses (e.g. which path W
    # moderates); Run waits, and ``prompt`` (a text key) says what to choose.
    required: bool = False
    prompt: str = ""
    # docs D55: what the researcher types or picks from the data. "number" is
    # typed (``between``: its limits, themselves out of it); "category" is one
    # of the categories of the variables in the roles ``of``; "expected" says
    # what is expected of each of them, as JSON
    # (``categorical_tests.read_expected``); "references" names one category of
    # each of those variables, as JSON {variable: code}; "variable" is one of
    # the variables themselves. An answer is kept as a text.
    kind: str = "choice"
    of: tuple[str, ...] = ()
    between: tuple[float, float] | None = None
    # A role or an option without which there is nothing to choose here: how to
    # adjust a single test, or the side of a test without a reference value. Of
    # a role of several variables more than one is needed; "option=value" needs
    # that value; "averaged" a category variable that is averaged over, and
    # "measured" a product with a quantitative predictor (docs D55C); of
    # several needs, each.
    needs: str | tuple[str, ...] = ()
    # Part of the question itself: asked in the guided steps too, and not
    # folded away with the options of the method.
    asked: bool = False
    hint: str = ""                 # text key: what the answer means
    present: bool = False          # "category": only one that is in the data


@dataclass(frozen=True)
class Confirmation:
    """What the researcher states before a run (Stage 36.8, K1).

    A *design* confirmation is about how the study was done (independent
    groups, the same participants, items written for one construct) and
    names the roles it speaks about (``about``): it holds while those
    variables are the same. Every other confirmation is a *data*
    confirmation, about what the researcher saw in the data
    (distributions, outliers, group sizes, linearity, recoded items): it
    holds for one table, one set of variables and one method."""

    key: str
    label: str                     # classic English label, shown verbatim
    applies_to: tuple[str, ...] = ()   # option values it is required for ('' = always)
    kind: str = "data"             # "design" or "data"
    about: tuple[str, ...] = ()    # design: the roles the statement is about
    options: tuple[str, ...] = ()  # design: and the options, such as the reference value


@dataclass(frozen=True)
class MethodSpec:
    key: str
    section: str                   # classic screen key
    family: str
    title: str                     # English method title (catalog)
    summary: str
    roles: tuple[Role, ...]
    options: tuple[Option, ...] = ()
    confirmations: tuple[Confirmation, ...] = ()
    runner: Callable | None = field(default=None, compare=False)


# The definition of a question with several answers among the options of its
# analysis (docs D42): not an option with choices, but what was counted.
ANSWERS_SET = "set"

# Procedures for one family of tests, as every method names them.
ADJUSTMENTS = (("holm", "Holm (familywise error)"),
               ("bh", "Benjamini–Hochberg (false discovery rate)"),
               ("bonferroni", "Bonferroni (familywise error)"))
SIDES = (("two-sided", "Two-sided: different"), ("greater", "One-sided: greater"),
         ("less", "One-sided: less"))

ORDERED = ("ordinal", "scale")
CATEGORICAL = ("nominal", "ordinal")
ANY = ("nominal", "ordinal", "scale")


def averaging_option(needs) -> Option:
    """How the categories of the other variables count in an adjusted mean or
    percentage: asked for where there is something to average (docs D55C)."""
    return Option("weights", "How the other categories are averaged",
                  (("equal", "Every combination counts the same"),
                   ("proportional", "As often as they occur in the data")), "", required=True,
                  needs=needs, prompt="option.weights", asked=True, hint="option.weights.hint")


INDEPENDENT = Confirmation(
    "independent", "I confirm that the two groups contain independent observations",
    kind="design", about=("group",))
OMNI_INDEPENDENT = Confirmation(
    "independent", "I confirm the groups contain independent participants",
    kind="design", about=("group",))


def _level(session, name):
    return session.level(name)


def _common_level(session, names):
    levels = {session.level(n) for n in names}
    if len(levels) != 1:
        raise ValueError("Repeated measurements must share one confirmed measurement level.")
    return levels.pop()


def _run_descriptive(df, roles, options, confirms, session):
    return runs.run_descriptive(df, roles["variable"], _level(session, roles["variable"]))


def _run_explore(df, roles, options, confirms, session):
    return runs.run_explore(df, roles["variable"], roles.get("group") or None)


def _run_alpha(df, roles, options, confirms, session):
    return runs.run_alpha(df, roles["items"], confirms.get("construct", False))


def _run_omega(df, roles, options, confirms, session):
    return runs.run_omega(df, roles["items"], confirms.get("construct", False),
                          int(options.get("ci", "0")))


def _run_item_diagnostics(df, roles, options, confirms, session):
    """Reverse keys come only from a confirmed questionnaire definition."""
    from item_diagnostics import confirmed_reverse_keys

    questionnaire = None
    loader = getattr(session, "questionnaire_loader", None)
    if session.dataset_survey_id and loader is not None:
        try:
            questionnaire = loader(session.dataset_survey_id)
        except Exception:
            questionnaire = None
    keys = confirmed_reverse_keys(roles["items"], questionnaire=questionnaire)
    return runs.run_item_diagnostics(df, roles["items"], confirms.get("one_construct", False),
                                     resamples=int(options.get("ci", "300")),
                                     reverse_keyed=keys.items if keys.confirmed else (),
                                     reverse_source=keys.source if keys.confirmed else "",
                                     items_confirmed=confirms.get("items_not_totals", False))


def _run_factor(df, roles, options, confirms, session):
    return runs.run_factor(df, roles["items"], options["method"], int(options["count"]),
                           options["rotation"], confirms.get("design", False))


def _run_correlation(df, roles, options, confirms, session):
    return runs.run_correlation(
        df, roles["x"], roles["y"], options["method"], _level(session, roles["x"]),
        _level(session, roles["y"]), confirms.get("pearson", False))


def _run_batch_correlation(df, roles, options, confirms, session):
    return runs.run_batch_correlation(
        df, roles["x"], list(roles["ys"]), options["method"], options["adjust"],
        options["spearman_p"], confirms.get("pearson", False), language=_language(session))


def _run_batch_groups(df, roles, options, confirms, session):
    outcomes = list(roles["outcomes"])
    scale = "scale" if all(session.level(n) == "scale" for n in outcomes) else "ordinal"
    if not confirms.get("independent", False):
        raise ValueError("Confirm independent participants and group membership.")
    return runs.run_batch_groups(
        df, roles["group"], outcomes, scale=scale, two_group_method=options["two_group_method"],
        adjust=options["adjust"], assumptions_confirmed=confirms.get("assumptions", False),
        language=_language(session))


def _language(session) -> str:
    return getattr(session, "language", "en") or "en"


def _run_matrix(df, roles, options, confirms, session):
    return runs.run_matrix(df, roles["items"], options["method"], confirms.get("scales", False))


def _run_descriptives_many(df, roles, options, confirms, session):
    return runs.run_descriptives_many(df, list(roles["variables"]))


def _run_multiple_response(df, roles, options, confirms, session):
    """Its definition (docs D42) goes with the options as a text, so that a
    result can be calculated again without the page it was made on."""
    from response_sets import ResponseSet

    if not options.get(ANSWERS_SET):
        raise ValueError("Choose a question with several answers first.")
    definition = ResponseSet.from_json(options[ANSWERS_SET])
    if list(roles.get("items") or []) != list(definition.columns):
        raise ValueError("The chosen columns are not those of the question.")
    group = roles.get("group") or None
    compare = options.get("compare", "none") if group else "none"
    if compare != "none" and not confirms.get("independent", False):
        raise ValueError("Confirm independent participants and group membership.")
    return runs.run_multiple_response(
        df, definition, base=options["base"], order=options["order"], group=group,
        labels=_labels(session, group), confirmed=confirms.get("one_question", False),
        compare=compare, adjust=options.get("adjust", "holm"))


def _run_correlation_table(df, roles, options, confirms, session):
    return runs.run_correlation_table(df, list(roles["items"]), options["method"],
                                      options["adjust"], confirms.get("pearson", False),
                                      options.get("missing", "pairwise"))


# ----------------------------------------------------- docs D55: essential methods
def _labels(session, name) -> dict | None:
    """The labels of a variable's codes, as the data document them."""
    info = session.variables.get(name) if name else None
    return info.value_label_map if info is not None else None


def _typed(options, key) -> float | None:
    from scale_register import parse_number

    return parse_number(options.get(key) or "")


def _run_one_sample(df, roles, options, confirms, session):
    return runs.run_one_sample(
        df, roles["variable"], method=options["method"], reference=_typed(options, "reference"),
        scale=_level(session, roles["variable"]), alternative=options["alternative"],
        confirmed=confirms.get("assumptions", False) and confirms.get("reference", False))


def _run_one_proportion(df, roles, options, confirms, session):
    name, reference = roles["variable"], _typed(options, "reference")
    return runs.run_one_proportion(
        df, name, options["category"], reference=reference,
        alternative=options["alternative"] if reference is not None else "two-sided",
        labels=_labels(session, name), confirmed=confirms.get("categorical", False))


def _run_two_proportions(df, roles, options, confirms, session):
    return runs.run_two_proportions(
        df, roles["group"], roles["outcome"], options["category"], test=options["test"],
        alternative=options["alternative"], group_names=_labels(session, roles["group"]),
        outcome_names=_labels(session, roles["outcome"]),
        confirmed=confirms.get("independent", False))


def _run_mcnemar(df, roles, options, confirms, session):
    names = [roles["before"], roles["after"]]
    return runs.run_mcnemar(
        df, *names, options["category"], test=options["test"], alternative=options["alternative"],
        labels={**(_labels(session, names[1]) or {}), **(_labels(session, names[0]) or {})},
        same_people=confirms.get("same_people", False))


def _run_goodness_of_fit(df, roles, options, confirms, session):
    return runs.run_goodness_of_fit(
        df, roles["variable"], options["expected"], p_value=options["p_value"],
        labels=_labels(session, roles["variable"]), confirmed=confirms.get("categorical", False))


def _run_partial_correlation(df, roles, options, confirms, session):
    return runs.run_partial_correlation(
        df, roles["x"], list(roles["ys"]), list(roles["controls"]), method=options["method"],
        adjust=options["adjust"], assumptions_confirmed=confirms.get("pearson", False),
        controls_confirmed=confirms.get("controls", False))


def _run_groups(df, roles, options, confirms, session):
    return runs.run_groups(df, roles["group"], roles["outcome"], options["method"],
                           _level(session, roles["outcome"]),
                           confirms.get("independent", False),
                           confirms.get("assumptions", False))


def _run_paired(df, roles, options, confirms, session):
    names = [roles["before"], roles["after"]]
    return runs.run_paired(df, names[0], names[1], options["method"],
                           _common_level(session, names),
                           confirms.get("same_people", False),
                           confirms.get("assumptions", False))


def _run_chi(df, roles, options, confirms, session):
    return runs.run_chi_square(df, roles["a"], roles["b"], confirms.get("categorical", False))


def _run_omnibus(df, roles, options, confirms, session):
    return runs.run_omnibus(df, roles["group"], roles["outcome"], options["method"],
                            _level(session, roles["outcome"]),
                            confirms.get("independent", False),
                            confirms.get("assumptions", False))


def _run_repeated(df, roles, options, confirms, session):
    items = list(roles["measures"])
    return runs.run_repeated(df, items, options["method"], _common_level(session, items),
                             confirms.get("same_people", False),
                             confirms.get("assumptions", False))


def _run_regression(df, roles, options, confirms, session):
    return runs.run_regression(df, roles["outcome"], list(roles["predictors"]),
                               confirms.get("model", False), options.get("hc3") == "yes")


def _run_logistic(df, roles, options, confirms, session):
    return runs.run_logistic(df, roles["outcome"], list(roles["predictors"]),
                             confirms.get("model", False))


def _run_logistic_model(df, roles, options, confirms, session):
    _require("logistic_model", options, confirms)
    factors = list(roles.get("factors") or [])
    product = tuple(name for name in (roles.get("product_a"), roles.get("product_b")) if name)
    return runs.run_logistic_model(
        df, roles["outcome"], options["event"], predictors=list(roles.get("predictors") or []),
        factors=factors, references=read_references(options["references"]), product=product or None,
        compare=options["compare"] or None, weights=options["weights"], adjust=options["adjust"],
        labels={name: _labels(session, name) for name in (roles["outcome"], *factors)},
        centre=options.get("center") == "yes", confirmed=True)


def _run_factorial(df, roles, options, confirms, session):
    _require("factorial", options, confirms)
    names = (roles["a"], roles["b"])
    return runs.run_factorial(
        df, roles["outcome"], *names, squares=options["squares"], compare=options["compare"],
        focus=options["focus"] or None, weights=options["weights"], adjust=options["adjust"],
        labels={name: _labels(session, name) for name in names}, confirmed=True)


def _run_ancova(df, roles, options, confirms, session):
    return runs.run_ancova(df, roles["outcome"], roles["group"],
                           list(roles.get("covariates") or []), options["mode"],
                           confirms.get("model", False))


# ------------------------------------------------- Stage 37 (Issue #66): models
PROCESS_METHODS = ("mediation", "moderation", "conditional_process")
QUANTITATIVE_OR_CODED = ("scale", "nominal")      # nominal only when coded 0/1 (checked)


def _require(spec_key: str, options: dict, confirms: dict) -> None:
    """Every confirmation the method asks for must be given before the
    engine runs (the researcher's statements are part of the result)."""
    spec = METHODS[spec_key]
    missing = [c.label for c in required_confirmations(spec, options)
               if not confirms.get(c.key)]
    if missing:
        raise ValueError("Confirm first: " + "; ".join(missing))


def _run_linear_model(df, roles, options, confirms, session):
    _require("linear_model", options, confirms)
    product = tuple(name for name in (roles.get("product_a"), roles.get("product_b")) if name)
    return runs.run_linear_model(
        df, roles["outcome"], list(roles.get("predictors") or []),
        list(roles.get("factors") or []), product=product or None,
        reference=options["reference"], center=options["center"] == "yes",
        hc3=options["hc3"] == "yes", confirmed=True)


def _process_runner(model: str | None):
    """The runner of a path-model method; ``None``: the model is the option
    the researcher chose (conditional process: 7 or 14)."""
    def runner(df, roles, options, confirms, session):
        key = {"4": "mediation", "1": "moderation"}.get(model or "", "conditional_process")
        _require(key, options, confirms)
        chosen = model or options.get("method", "")
        if chosen not in ("1", "4", "7", "14"):
            raise ValueError("Choose which path W moderates (Model 7 or Model 14); the "
                             "program does not choose it.")
        return runs.run_process(
            df, model=chosen, x=roles["x"], y=roles["y"],
            mediators=list(roles.get("mediators") or []), w=roles.get("w") or None,
            covariates=list(roles.get("covariates") or []),
            center=options.get("center") == "mean", hc3=options.get("hc3") == "yes",
            resamples=int(options.get("resamples") or 5000),
            sensitivity=int(options.get("sensitivity") or 0), language=_language(session))
    return runner


MEDIATORS_A_PRIORI = Confirmation(
    "mediators_a_priori",
    "I named the mediators from theory or the research plan before seeing results, not by "
    "their p-values", kind="design", about=("mediators",))
CROSS_SECTIONAL = Confirmation(
    "cross_sectional",
    "I understand that cross-sectional data cannot establish causal mediation: an indirect "
    "path is a pattern of conditional associations", kind="design", about=("x", "mediators", "y"))
MODERATOR_A_PRIORI = Confirmation(
    "moderator_a_priori",
    "I named the moderator W from theory or the research plan before seeing results",
    kind="design", about=("w",))
MODEL7_PATH = Confirmation(
    "model7_path", "I chose Model 7 (W moderates X → M) from theory, before seeing results",
    applies_to=("7",), kind="design", about=("x", "mediators", "w"))
MODEL14_PATH = Confirmation(
    "model14_path", "I chose Model 14 (W moderates M → Y) from theory, before seeing results",
    applies_to=("14",), kind="design", about=("mediators", "w", "y"))
PROCESS_ASSUMPTIONS = Confirmation(
    "assumptions",
    "I reviewed linearity, residuals, influential cases, measurement scales and missing data")
HC3_OPTION = Option("hc3", "Use HC3 heteroskedasticity-robust coefficient standard errors",
                    (("no", "No"), ("yes", "Yes")), "no")
RESAMPLES_OPTION = Option("resamples", "Bootstrap resamples (percentile interval)",
                          (("5000", "5000 (default)"), ("10000", "10000"),
                           ("1000", "1000 (quick check only)")), "5000")
CENTER_OPTION = Option("center", "Mean-centre the variables that form products",
                       (("no", "No"), ("mean", "Yes, mean-centre")), "no")
SENSITIVITY_OPTION = Option("sensitivity", "Monte Carlo sensitivity simulation at this N",
                            (("0", "Off"), ("500", "500 replications (assumed effect sizes)")),
                            "0")
MODEL_OPTION = Option("method", "Which path W moderates (structure of PROCESS Model 7 or 14)",
                      (("7", "Model 7 · W moderates X → M (a path)"),
                       ("14", "Model 14 · W moderates M → Y (b path)")), "", required=True,
                      prompt="option.moderated_path")
PROCESS_X = Role("x", "role.process_x", QUANTITATIVE_OR_CODED)
PROCESS_Y = Role("y", "role.process_y", ("scale",))
PROCESS_M = Role("mediators", "role.mediators", ("scale",), multiple=True, minimum=1, maximum=4)
PROCESS_W = Role("w", "role.moderator", QUANTITATIVE_OR_CODED)
PROCESS_COVARIATES = Role("covariates", "role.process_covariates", QUANTITATIVE_OR_CODED,
                          multiple=True, optional=True, maximum=8)


def process_problems(roles: dict, session) -> list[tuple[str, dict]]:
    """X, W and covariates of a path model are quantitative or coded 0/1: a
    nominal variable with more categories needs dummy codes first."""
    problems = []
    for role in ("x", "w", "covariates"):
        for name in _names(roles.get(role)):
            info = session.variables.get(name)
            if info is not None and info.confirmed == "nominal" and not info.binary:
                problems.append(("block.process_nominal", {"name": name}))
    return problems


def linear_problems(roles: dict, session) -> list[tuple[str, dict]]:
    """At least one predictor; a product term names two terms of the model."""
    problems = []
    terms = _names(roles.get("predictors")) + _names(roles.get("factors"))
    if not terms:
        problems.append(("block.linear_no_predictor", {}))
    parts = [roles.get("product_a") or None, roles.get("product_b") or None]
    if any(parts):
        if not all(parts) or parts[0] == parts[1]:
            problems.append(("block.product_pair", {}))
        for name in filter(None, parts):
            if name not in terms:
                problems.append(("block.product_not_in_model", {"name": name}))
    return problems


def category_problems(spec: "MethodSpec", roles: dict, session) -> list[tuple[str, dict]]:
    """How many categories the variables of a model with categories may have
    (docs D55C)."""
    if spec.key == "logistic_model":
        name = roles.get("outcome")
        count = len(session.group_labels(name)) if name in session.variables else 2
        return [] if count == 2 else [("block.two_categories", {"name": name, "count": count})]
    found = [(name, len(session.group_labels(name))) for name in (roles.get("a"), roles.get("b"))
             if name in session.variables]
    return [("block.group_count_factorial", {"name": name, "count": count}) for name, count in found
            if not 2 <= count <= 6]


def read_references(text) -> dict[str, str]:
    """{variable: code} as an option of the kind "references" keeps it."""
    import json

    try:
        found = json.loads(text) if text else {}
    except (TypeError, ValueError):
        return {}
    return {str(k): str(v) for k, v in found.items() if v not in (None, "")} \
        if isinstance(found, dict) else {}


def unchosen_options(spec: "MethodSpec", options: dict, roles: dict | None = None
                     ) -> tuple[Option, ...]:
    """Options without a default that the researcher has not chosen yet, where
    there is something to choose for these variables."""
    return tuple(o for o in relevant_options(spec, roles or {}, options)
                 if o.required and o.kind == "choice"
                 and str((options or {}).get(o.key, o.default) or "") not in
                 {k for k, _ in o.choices})


def needs_of(option: Option) -> tuple[str, ...]:
    return (option.needs,) if isinstance(option.needs, str) else tuple(option.needs)


def relevant_options(spec: "MethodSpec", roles: dict, options: dict) -> tuple[Option, ...]:
    """The options that change anything for these variables and choices: one
    that ``needs`` another is left out while that has no value (or "none"),
    one that needs several variables while there is one, and one about the
    variables of a role while there are none."""
    roles, values = roles or {}, {**default_options(spec), **(options or {})}
    several = {role.key for role in spec.roles if role.multiple}

    def averaged() -> bool:
        """A category variable is left that is neither compared nor, through
        the product, the one within whose categories the others are."""
        focus, product = values.get("compare"), {roles.get("product_a"), roles.get("product_b")}
        return any(name != focus and not {name, focus} <= product
                   for name in _names(roles.get("factors")))

    def met(need: str) -> bool:
        key, _, wanted = need.partition("=")
        if need == "averaged":
            return averaged()
        if need == "measured":
            pair = [roles.get("product_a"), roles.get("product_b")]
            return all(pair) and any(name in _names(roles.get("predictors")) for name in pair)
        if key in several:
            return len(_names(roles.get(key))) > 1
        value = str(roles.get(key) or values.get(key) or "").strip()
        return value == wanted if wanted else value not in ("", "none")

    return tuple(option for option in spec.options if all(map(met, needs_of(option))) and (
        option.kind not in ("references", "variable") or
        any(_names(roles.get(role)) for role in option.of)))


def settled_options(spec: "MethodSpec", options: dict | None, roles: dict | None = None) -> dict:
    """The options with what was typed in one notation, 3,5 as 3.5: so they
    are kept with a result, and so confirmations compare them (docs D55). With
    ``roles``, what has no effect for these variables is not kept: a reference
    category of a variable that left the model, or how to average when there is
    nothing to average (D55C)."""
    out = dict(options or {})
    if roles is not None:
        counted = relevant_options(spec, roles, out)
        out |= {o.key: "" for o in spec.options if o not in counted and out.get(o.key) and (
            o.kind in ("references", "variable") or o.required and not o.default)}
        for option in spec.options:             # nothing was centred without such a product
            if option not in counted and "measured" in needs_of(option):
                out.pop(option.key, None)
    for option in spec.options:
        value = str(out.get(option.key) or "").strip()
        if option.kind == "number" and value:
            from scale_register import parse_number

            number = parse_number(value)
            out[option.key] = value if number is None else f"{number:.10g}"
        elif option.kind == "expected" and value:
            from categorical_tests import settled_expected

            out[option.key] = settled_expected(value)
        elif option.kind == "references" and value:
            import json

            kept = read_references(value)
            if roles is not None:
                there = {name for role in option.of for name in _names(roles.get(role))}
                kept = {name: code for name, code in kept.items() if name in there}
            out[option.key] = json.dumps(dict(sorted(kept.items())), ensure_ascii=False)
    return out


def side_names(spec: "MethodSpec", roles: dict, session) -> dict[str, str]:
    """What the side of a test speaks about, for the words beside its choice:
    the two groups in the order of the result, or the two measurements."""
    if spec.key == "mcnemar":
        return {"first": roles.get("before") or "—", "second": roles.get("after") or "—"}
    if spec.key == "two_proportions" and session.has_data and roles.get("group") in session.df:
        from categorical_tests import categories

        name = roles["group"]
        found = list(categories(session.df[name], session.variables[name].value_label_map).values())
        if len(found) == 2:
            return {"first": found[0], "second": found[1]}
    return {"first": "—", "second": "—"}


def option_categories(option: Option, roles: dict, session) -> dict[str, str]:
    """{code: name} of the categories that an option of the kind "category" or
    "expected" is about: those in the data and those with a label that nobody
    has, but not the codes of a missing answer. For the kind "variable": the
    variables."""
    import pandas as pd

    from categorical_tests import categories

    names = [name for role in option.of for name in _names((roles or {}).get(role))
             if session.has_data and name in session.df.columns]
    if option.kind == "variable":
        return {name: name for name in names}
    if not names:
        return {}
    labels: dict[str, str] = {}
    for name in names:
        info = session.variables[name]
        gone = {code for code in info.missing_codes if isinstance(code, str)}
        labels |= {code: text for code, text in info.value_labels
                   if code not in gone and code not in labels}
    column = pd.concat([session.df[name].astype(object) for name in names], ignore_index=True)
    return categories(column, labels, also=() if option.present else tuple(labels))


def reference_categories(option: Option, roles: dict, session) -> dict[str, dict[str, str]]:
    """{variable: {code: name}} of the categories in the data, for an option of
    the kind "references" (docs D55C)."""
    from response_sets import group_labels

    return {name: group_labels(session.df[name], session.variables[name].value_label_map)
            for role in option.of for name in _names((roles or {}).get(role))
            if session.has_data and name in session.df.columns}


def kept_answers(spec: "MethodSpec", options: dict | None, before: dict | None,
                 now: dict | None) -> dict:
    """``options`` after the variables of the method changed from ``before`` to
    ``now``, without the answers about a variable that is no longer there: a
    category belongs to its variable, so the "1" of one is not the "1" of
    another (docs D55C). A reference category names its variable itself."""
    out = dict(options or {})
    for option in spec.options:
        was, there = ([name for role in option.of for name in _names((roles or {}).get(role))]
                      for roles in (before, now))
        gone = was != there if option.kind in ("category", "expected") else \
            option.kind == "variable" and out.get(option.key) not in there
        if gone:
            out.pop(option.key, None)
    return out


def asked_answers(method: str, options: dict | None) -> dict:
    """What of ``options`` is part of the question of ``method``: the answers
    the guided steps take over when an analysis is opened again (docs D55)."""
    spec = METHODS.get(method)
    return {o.key: options[o.key] for o in (spec.options if spec else ())
            if o.asked and (options or {}).get(o.key)}


def option_problems(spec: "MethodSpec", roles: dict, options: dict, session
                    ) -> list[tuple[str, dict]]:
    """(text key, params) of what is still to be typed or picked for the
    variables chosen, or cannot be used as it is (docs D55)."""
    from scale_register import parse_number

    problems: list[tuple[str, dict]] = []
    values = {**default_options(spec), **(options or {})}
    for option in relevant_options(spec, roles, values):
        value, name = str(values.get(option.key) or "").strip(), option.prompt or option.label
        if option.kind == "number":
            number = parse_number(value)
            if not value:
                if option.required:
                    problems.append(("block.option_type", {"option": name}))
            elif number is None:
                problems.append(("block.option_number", {"option": name, "value": value}))
            elif option.between and not option.between[0] < number < option.between[1]:
                problems.append(("block.option_between", {
                    "option": name, "low": f"{option.between[0]:g}",
                    "high": f"{option.between[1]:g}"}))
        elif option.kind in ("category", "expected"):
            known = option_categories(option, roles, session)
            if not known:
                continue                    # the variable comes first
            if option.kind == "category":
                if value not in known:
                    problems.append(("block.choose_option", {"option": name}))
                continue
            problem = _expected_problem(value, roles[option.of[0]], known, session)
            if problem:
                problems.append(problem)
        elif option.kind == "references":
            chosen = read_references(value)
            problems += [("block.reference", {"name": variable})
                         for variable, known in reference_categories(option, roles, session).items()
                         if chosen.get(variable) not in known]
        elif option.kind == "variable" and (value or option.required):
            if value not in option_categories(option, roles, session):
                problems.append(("block.choose_option", {"option": name}))
    return problems


def _expected_problem(value: str, variable: str, known: dict, session) -> tuple[str, dict] | None:
    from categorical_tests import ExpectedProblem, codes_of, expected_shares, read_expected

    codes = codes_of(session.df[variable])
    counts = codes[codes != ""].value_counts()
    try:
        wanted = read_expected(value)
        unknown = [code for code in (wanted.get("codes") or wanted.get("values") or ())
                   if str(code) not in known]
        if unknown:                         # chosen for another variable
            return ("block.expected.kind", {})
        expected_shares(wanted, {str(code): int(count) for code, count in counts.items()})
    except ExpectedProblem as error:
        params = dict(error.params)
        if "code" in params:
            params["code"] = known.get(params["code"], params["code"])
        return (f"block.expected.{error.key}", params)
    return None


METHODS: dict[str, MethodSpec] = {spec.key: spec for spec in (
    MethodSpec(
        "descriptive", "descriptive", "describe", "Descriptive statistics",
        "Frequencies or mean, median and SD with a chart that suits the measurement level.",
        (Role("variable", "role.variable", ANY),), runner=_run_descriptive),
    MethodSpec(
        "explore", "descriptive", "describe", "Explore distributions (boxplot, Q–Q)",
        "Boxplot, normal Q–Q plot and assumption diagnostics, optionally by group.",
        (Role("variable", "role.variable", ("scale",)),
         Role("group", "role.group_optional", CATEGORICAL, optional=True)),
        runner=_run_explore),
    MethodSpec(
        "alpha", "reliability", "measurement", "Cronbach’s α",
        "Internal consistency of items intended to measure one construct.",
        (Role("items", "role.items", ORDERED, multiple=True, minimum=3),),
        confirmations=(Confirmation(
            "construct",
            "I checked that the items measure one construct and reversed items are recoded"),),
        runner=_run_alpha),
    MethodSpec(
        "omega", "reliability", "measurement", "McDonald’s ω + item analysis",
        "One-factor omega with item–rest correlations, loadings and optional bootstrap CI.",
        (Role("items", "role.items", ORDERED, multiple=True, minimum=3, maximum=12),),
        options=(Option("ci", "Omega 95% bootstrap CI",
                        (("0", "Off (fast)"), ("200", "200 resamples (exploratory)"),
                         ("500", "500 resamples (more stable)")), "0"),),
        confirmations=(Confirmation(
            "construct",
            "I checked that the items measure one construct and reversed items are recoded"),),
        runner=_run_omega),
    MethodSpec(
        "item_diagnostics", "reliability", "measurement", "Scale quality: α, ω and item diagnostics",
        "Cronbach’s α with its interval, one-factor ω and every item: item–total correlation, "
        "α and ω if deleted, distribution, floor and ceiling, possible reverse keying.",
        (Role("items", "role.items", ORDERED, multiple=True, minimum=3, maximum=40),),
        options=(Option("ci", "Omega 95% bootstrap CI",
                        (("0", "Off (fast)"), ("300", "300 resamples")), "300"),),
        confirmations=(Confirmation(
            "one_construct", "I checked that the items are meant to measure one construct",
            kind="design", about=("items",)),),
        runner=_run_item_diagnostics),
    MethodSpec(
        "factor", "factor", "measurement", "Exploratory factor / component analysis",
        "Factorability, retention (scree, parallel analysis) and loadings for EFA or PCA.",
        (Role("items", "role.items", ORDERED, multiple=True, minimum=3, maximum=12),),
        options=(
            Option("method", "Exploratory method",
                   (("efa", "Principal-axis factors (EFA)"),
                    ("pca", "Principal components (PCA)")), "efa"),
            Option("count", "Number of factors/components",
                   tuple((str(n), str(n)) for n in range(1, 6)), "1"),
            Option("rotation", "Factor rotation",
                   (("none", "None"), ("varimax", "Varimax (orthogonal EFA)"),
                    ("oblimin", "Oblimin (correlated factors)")), "none"),
        ),
        confirmations=(Confirmation(
            "design",
            "I checked the study design, measurement scales, independence and suitability"),),
        runner=_run_factor),
    MethodSpec(
        "correlation", "correlation", "relationships", "Correlation (Pearson / Spearman)",
        "Association between two ordinal or quantitative variables, with a scatterplot.",
        (Role("x", "role.x", ORDERED), Role("y", "role.y", ORDERED)),
        options=(Option("method", "Correlation method",
                        (("spearman", "Spearman’s ρ"), ("pearson", "Pearson’s r")),
                        "spearman"),),
        confirmations=(Confirmation(
            "pearson",
            "For Pearson only: I reviewed linearity, outliers, independence and "
            "suitability of the variables", applies_to=("pearson",)),),
        runner=_run_correlation),
    MethodSpec(
        "matrix", "matrix", "relationships", "Correlation matrix",
        "Exploratory pairwise coefficients with pairwise N, as a heatmap (no p values).",
        (Role("items", "role.items", ORDERED, multiple=True, minimum=2, maximum=8),),
        options=(Option("method", "Matrix method",
                        (("spearman", "Spearman’s ρ"), ("pearson", "Pearson’s r")),
                        "spearman"),),
        confirmations=(Confirmation(
            "scales",
            "I confirmed the measurement scales and study assumptions (Pearson: "
            "quantitative and linear; Spearman: ordinal or quantitative)"),),
        runner=_run_matrix),
    # Stage 37 (Fable review §4 item 5): Tables 1 and 2 of a thesis.
    MethodSpec(
        "descriptives_many", "descriptive", "describe", "Descriptive statistics of many variables",
        "One table: N, missing, mean, SD, median, quartiles, minimum and maximum of each "
        "ordinal or quantitative variable.",
        (Role("variables", "role.variables", ORDERED, multiple=True, minimum=2, maximum=60),),
        runner=_run_descriptives_many),
    MethodSpec(
        "multiple_response", "multiple_response", "describe", "Questions with several answers",
        "How many people selected each answer of a question that allows several: counts, "
        "percentages of respondents and of responses, and who is counted; also for each group.",
        (Role("items", "role.answer_columns", ANY, multiple=True, minimum=2, maximum=60),
         Role("asked", "role.asked", ANY, optional=True, coded=True),
         Role("group", "role.by_groups", CATEGORICAL, optional=True)),
        options=(Option("base", "Percentages of respondents are of",
                        (("answered", "Everyone who answered the question"),
                         ("selecting", "Everyone who selected at least one answer (as SPSS)"),
                         ("asked", "Everyone who was asked")), "answered"),
                 Option("order", "Order of the answers",
                        (("listed", "As in the question"), ("frequency", "Most frequent first")),
                        "listed"),
                 Option("compare", "Comparison of the groups",
                        (("none", "Describe only"),
                         ("asymptotic", "Test: χ² with the Rao–Scott correction"),
                         ("permutation", "Test: permutations (small groups too)")), "none",
                        needs="group"),
                 Option("adjust", "Multiple-comparison adjustment", ADJUSTMENTS, "holm",
                        needs="compare")),
        confirmations=(
            Confirmation(
                "one_question",
                "I compared the columns, the answers and their codes with the question: they are the "
                "answers to one question", kind="design", about=("items",)),
            Confirmation("independent", OMNI_INDEPENDENT.label, kind="design", about=("group",),
                         applies_to=("asymptotic", "permutation"))),
        runner=_run_multiple_response),
    # docs D55: one sample against something the researcher knows already.
    MethodSpec(
        "one_sample", "one_sample", "one_sample",
        "One sample against a known value (t / Wilcoxon / sign test)",
        "The mean, the centre or the median of one variable compared with a value that you name, "
        "such as a norm or the middle of a scale.",
        (Role("variable", "role.variable", ORDERED),),
        options=(Option("method", "Test",
                        (("t", "One-sample t test"),
                         ("wilcoxon", "One-sample Wilcoxon signed-rank test"),
                         ("sign", "Sign test")), "", required=True, prompt="option.one_sample_test"),
                 Option("reference", "Reference value", (), "", required=True, kind="number",
                        prompt="option.reference", asked=True, hint="option.reference.hint"),
                 Option("alternative", "Alternative hypothesis", SIDES, "two-sided", asked=True,
                        hint="option.side.value")),
        confirmations=(
            Confirmation("reference",
                         "The reference value comes from outside these data: from theory, a norm or "
                         "an earlier study", kind="design", about=("variable",),
                         options=("reference",)),
            Confirmation("assumptions",
                         "I reviewed the distribution, the outliers and the independence of the "
                         "observations")),
        runner=_run_one_sample),
    MethodSpec(
        "one_proportion", "one_proportion", "one_sample", "One proportion",
        "The percentage of one category with its confidence interval and, if you name a percentage, "
        "an exact test against it.",
        (Role("variable", "role.variable", CATEGORICAL),),
        options=(Option("category", "Category that is counted", (), "", required=True,
                        kind="category", of=("variable",), prompt="option.category", asked=True),
                 Option("reference", "Reference percentage (optional)", (), "", kind="number",
                        between=(0, 100), prompt="option.reference_share", asked=True,
                        hint="option.reference_share.hint"),
                 Option("alternative", "Alternative hypothesis", SIDES, "two-sided", asked=True,
                        needs="reference", hint="option.side.share")),
        confirmations=(Confirmation(
            "categorical",
            "I confirmed a categorical scale and independent observations; a reference percentage "
            "comes from outside these data", kind="design", about=("variable",),
            options=("reference",)),),
        runner=_run_one_proportion),
    MethodSpec(
        "goodness_of_fit", "goodness_of_fit", "one_sample",
        "Distribution against an expected one (chi-square goodness of fit)",
        "The counts of the categories of one variable compared with equal shares or with shares or "
        "counts that you enter.",
        (Role("variable", "role.variable", CATEGORICAL),),
        options=(Option("expected", "Expected distribution", (), "", required=True, kind="expected",
                        of=("variable",), prompt="option.expected", asked=True),
                 Option("p_value", "p-value",
                        (("asymptotic", "χ² distribution"),
                         ("monte_carlo", "Simulation (small expected counts)")), "asymptotic")),
        confirmations=(Confirmation(
            "categorical",
            "I confirmed a categorical scale and independent observations; the expected distribution "
            "comes from outside these data", kind="design", about=("variable",),
            options=("expected",)),),
        runner=_run_goodness_of_fit),
    MethodSpec(
        "correlation_table", "batch_correlation", "relationships",
        "Correlation matrix with CIs and adjusted p",
        "Every pair of 2–16 variables with its N, coefficient, 95% CI and p-value; all "
        "p-values of the table adjusted together as one family.",
        (Role("items", "role.variables", ORDERED, multiple=True, minimum=2, maximum=16),),
        options=(Option("method", "Correlation method",
                        (("pearson", "Pearson’s r"), ("spearman", "Spearman’s ρ")), "pearson"),
                 Option("adjust", "Multiple-comparison adjustment", ADJUSTMENTS, "holm"),
                 Option("missing", "Missing values",
                        (("pairwise", "Pairwise: everyone who has both variables"),
                         ("listwise", "Listwise: only people with every variable")), "pairwise")),
        confirmations=(Confirmation(
            "pearson",
            "For Pearson only: I reviewed linearity, outliers, independence and "
            "suitability of the variables", applies_to=("pearson",)),),
        runner=_run_correlation_table),
    MethodSpec(
        "partial_correlation", "partial_correlation", "relationships", "Partial correlation",
        "Correlation of one variable with one or several others while control variables are held "
        "constant, with its N, interval and p-value.",
        (Role("x", "role.x", ORDERED),
         Role("ys", "role.y_many", ORDERED, multiple=True, minimum=1, maximum=20),
         Role("controls", "role.controls", ANY, multiple=True, minimum=1, maximum=8)),
        options=(Option("method", "Correlation method",
                        (("pearson", "Partial Pearson’s r"), ("spearman", "Partial Spearman’s ρ")),
                        "", required=True, prompt="option.partial_method"),
                 Option("adjust", "Multiple-comparison adjustment",
                        (*ADJUSTMENTS, ("none", "None (raw p only)")), "holm", needs="ys")),
        confirmations=(
            Confirmation("controls",
                         "I named the control variables from theory or the research plan before seeing "
                         "results", kind="design", about=("controls",)),
            Confirmation("pearson",
                         "For Pearson only: I reviewed linearity, outliers, independence and "
                         "suitability of the variables", applies_to=("pearson",))),
        runner=_run_partial_correlation),
    MethodSpec(
        "chi", "chi", "relationships", "Chi-square test of independence",
        "Association between two categorical variables with observed and expected counts.",
        (Role("a", "role.a", CATEGORICAL), Role("b", "role.b", CATEGORICAL)),
        confirmations=(Confirmation(
            "categorical",
            "I confirmed two categorical scales and independent observations",
            kind="design", about=("a", "b")),),
        runner=_run_chi),
    MethodSpec(
        "groups", "groups", "differences", "Two independent groups (Welch t / Mann–Whitney U)",
        "Compare an ordinal or quantitative outcome between two independent groups.",
        (Role("outcome", "role.outcome", ORDERED), Role("group", "role.group", CATEGORICAL)),
        options=(Option("method", "Statistical method",
                        (("mannwhitney", "Mann–Whitney U"), ("welch", "Welch’s independent t")),
                        "mannwhitney"),),
        confirmations=(
            INDEPENDENT,
            Confirmation("assumptions",
                         "For Welch only: I reviewed outcome distributions, outliers and "
                         "suitability of mean comparisons", applies_to=("welch",)),
        ),
        runner=_run_groups),
    MethodSpec(
        "two_proportions", "two_proportions", "differences", "Two independent proportions",
        "The percentage of one category in two groups of different people: the difference, the ratio "
        "and the odds ratio with intervals, and a test.",
        (Role("outcome", "role.outcome", CATEGORICAL), Role("group", "role.group", CATEGORICAL)),
        options=(Option("category", "Category that is counted", (), "", required=True,
                        kind="category", of=("outcome",), prompt="option.category", asked=True),
                 Option("test", "Statistical method",
                        (("fisher", "Fisher’s exact test"),
                         ("z", "z test (χ² without correction)")), "fisher"),
                 Option("alternative", "Alternative hypothesis", SIDES, "two-sided", asked=True,
                        hint="option.side.groups")),
        confirmations=(INDEPENDENT,),
        runner=_run_two_proportions),
    MethodSpec(
        "omnibus", "omnibus", "differences",
        "Three or more groups (ANOVA / Welch ANOVA / Kruskal–Wallis)",
        "Omnibus comparison of 3–8 independent groups, with Holm-adjusted post-hoc pairs.",
        (Role("outcome", "role.outcome", ORDERED), Role("group", "role.group", CATEGORICAL)),
        options=(Option("method", "Omnibus method",
                        (("kruskal", "Kruskal–Wallis H"), ("welch", "Welch ANOVA"),
                         ("anova", "One-way ANOVA")), "kruskal"),),
        confirmations=(
            OMNI_INDEPENDENT,
            Confirmation("assumptions",
                         "I reviewed distributions, outliers and assumptions of the chosen test"),
        ),
        runner=_run_omnibus),
    MethodSpec(
        "paired", "paired", "differences", "Two paired measurements (paired t / Wilcoxon)",
        "Within-person change between two measurements of the same people.",
        (Role("before", "role.x", ORDERED), Role("after", "role.y", ORDERED)),
        options=(Option("method", "Paired test",
                        (("wilcoxon", "Wilcoxon signed-rank"),
                         ("paired_t", "Paired-samples t-test")), "wilcoxon"),),
        confirmations=(
            Confirmation("same_people",
                         "Each row contains two measurements from the SAME participant",
                         kind="design", about=("before", "after")),
            Confirmation("assumptions",
                         "I reviewed difference scores, their symmetry/normality as "
                         "appropriate, outliers and independence between participants"),
        ),
        runner=_run_paired),
    MethodSpec(
        "mcnemar", "mcnemar", "differences", "Change of a share in the same people (McNemar)",
        "The percentage of one of two categories before and after in the same people, and how many "
        "changed in each direction.",
        (Role("before", "role.x", CATEGORICAL), Role("after", "role.y", CATEGORICAL)),
        options=(Option("category", "Category that is counted", (), "", required=True,
                        kind="category", of=("before", "after"), prompt="option.category",
                        asked=True),
                 Option("test", "How p is calculated",
                        (("exact", "Exact binomial test"), ("midp", "Mid-p binomial test"),
                         ("chi2", "χ² without continuity correction"),
                         ("corrected", "χ² with continuity correction")), "exact"),
                 Option("alternative", "Alternative hypothesis", SIDES, "two-sided", asked=True,
                        hint="option.side.pairs")),
        confirmations=(Confirmation("same_people",
                                    "Each row contains two measurements from the SAME participant",
                                    kind="design", about=("before", "after")),),
        runner=_run_mcnemar),
    MethodSpec(
        "repeated", "repeated", "differences",
        "Three or more repeated measurements (RM ANOVA / Friedman)",
        "Change across 3+ occasions of the same people, with Holm-adjusted pairs.",
        (Role("measures", "role.measures", ORDERED, multiple=True, minimum=3, maximum=8),),
        options=(Option("method", "Repeated-measures method",
                        (("friedman", "Friedman test"),
                         ("rm_anova", "Repeated-measures ANOVA")), "friedman"),),
        confirmations=(
            Confirmation("same_people",
                         "Selected columns measure the same construct in the SAME participants",
                         kind="design", about=("measures",)),
            Confirmation("assumptions",
                         "I reviewed measurement scales, difference scores, outliers and "
                         "design assumptions"),
        ),
        runner=_run_repeated),
    MethodSpec(
        "regression", "regression", "models", "Linear regression",
        "Quantitative outcome explained by quantitative predictors, with diagnostics.",
        (Role("outcome", "role.outcome", ("scale",)),
         Role("predictors", "role.predictors", ("scale",), multiple=True, maximum=5)),
        options=(Option("hc3", "Use HC3 heteroskedasticity-robust coefficient standard errors",
                        (("no", "No"), ("yes", "Yes")), "no"),),
        confirmations=(Confirmation(
            "model", "I reviewed linearity, independence, outliers and predictor scales"),),
        runner=_run_regression),
    MethodSpec(
        "logistic", "logistic", "models", "Binary logistic regression",
        "0/1 outcome explained by quantitative predictors: odds ratios, ROC and calibration.",
        (Role("outcome", "role.outcome", ("nominal",), binary=True),
         Role("predictors", "role.predictors", ("scale",), multiple=True, maximum=5)),
        confirmations=(Confirmation(
            "model",
            "I confirmed independent observations, outcome coding, quantitative "
            "predictors and logit-linearity assumptions"),),
        runner=_run_logistic),
    # docs D55C: categories enter a model only against a reference category that
    # the researcher names, and means are averaged only as the researcher says.
    MethodSpec(
        "logistic_model", "logistic_model", "models",
        "Logistic regression with categorical predictors",
        "An outcome with two categories explained by quantitative and categorical predictors: odds "
        "ratios against reference categories that you choose, an optional product term and adjusted "
        "percentages.",
        (Role("outcome", "role.outcome", CATEGORICAL),
         Role("predictors", "role.quantitative_predictors", ("scale",), multiple=True,
              optional=True, maximum=10),
         Role("factors", "role.categorical_predictors", CATEGORICAL, multiple=True, optional=True,
              maximum=5),
         Role("product_a", "role.product_a", ANY, optional=True, refers=True),
         Role("product_b", "role.product_b", ANY, optional=True, refers=True)),
        options=(Option("event", "Event: the category that is explained", (), "", required=True,
                        kind="category", of=("outcome",), prompt="option.event", asked=True,
                        hint="option.event.hint", present=True),
                 Option("references", "Reference categories", (), "", required=True,
                        kind="references", of=("factors",), prompt="option.references", asked=True,
                        hint="option.references.hint"),
                 Option("compare", "Adjusted percentages of (optional)", (), "", kind="variable",
                        of=("factors",), prompt="option.adjusted_of", asked=True,
                        hint="option.adjusted_of.hint"),
                 averaging_option(("compare", "averaged")),
                 Option("center", "Mean-centre the quantitative predictors of the product term",
                        (("no", "No"), ("yes", "Yes")), "no", needs="measured"),
                 Option("adjust", "Multiple-comparison adjustment",
                        (*ADJUSTMENTS, ("none", "None (raw p only)")), "holm", needs="compare")),
        confirmations=(
            Confirmation("planned",
                         "I chose the event, the reference categories and the predictors from theory or "
                         "the research plan, not by their p-values", kind="design",
                         about=("outcome", "predictors", "factors"), options=("event", "references")),
            Confirmation("model",
                         "I reviewed the independence of the observations, outliers and whether each "
                         "quantitative predictor changes the log odds along a straight line")),
        runner=_run_logistic_model),
    MethodSpec(
        "factorial", "factorial", "differences", "Two grouping variables (two-way ANOVA)",
        "A quantitative outcome by two grouping variables and their interaction, with the sums of "
        "squares that you choose, estimated means and their differences.",
        (Role("outcome", "role.outcome", ("scale",)), Role("a", "role.group_first", CATEGORICAL),
         Role("b", "role.group_second", CATEGORICAL)),
        options=(Option("squares", "Sums of squares",
                        (("II", "Type II: each variable after the other, without the interaction"),
                         ("III", "Type III: with the interaction, every combination alike")), "",
                        required=True, prompt="option.squares", asked=True,
                        hint="option.squares.hint"),
                 Option("compare", "Comparison of means",
                        (("none", "No comparison of means"),
                         ("marginal", "Averaged over the other variable"),
                         ("simple", "Within each category of the other variable")), "none",
                        asked=True),
                 Option("focus", "Whose categories are compared", (), "", required=True,
                        kind="variable", of=("a", "b"), needs="compare", prompt="option.focus",
                        asked=True),
                 averaging_option("compare=marginal"),
                 Option("adjust", "Multiple-comparison adjustment",
                        (*ADJUSTMENTS, ("none", "None (raw p only)")), "holm", needs="compare")),
        confirmations=(
            Confirmation("independent",
                         "Every person is in one combination of the two variables, and the observations "
                         "are independent", kind="design", about=("a", "b")),
            Confirmation("assumptions",
                         "I reviewed the distributions, the spreads and the outliers in the "
                         "combinations")),
        runner=_run_factorial),
    MethodSpec(
        "ancova", "ancova", "models", "ANCOVA / general linear model",
        "Group differences adjusted for quantitative covariates (or group × covariate GLM).",
        (Role("outcome", "role.outcome", ("scale",)),
         Role("group", "role.group", CATEGORICAL),
         Role("covariates", "role.covariates", ("scale",), multiple=True, maximum=3)),
        options=(Option("mode", "Model",
                        (("ancova", "ANCOVA (common slopes)"),
                         ("interaction", "GLM (group × covariate interactions)")), "ancova"),),
        confirmations=(Confirmation(
            "model",
            "I reviewed independent observations, quantitative covariates, group design, "
            "covariate timing, linearity and outliers"),),
        runner=_run_ancova),
    MethodSpec(
        "batch_correlation", "batch_correlation", "relationships",
        "Correlations: one variable with several",
        "Pearson, Spearman or Kendall between one variable and several others in one run, "
        "with N per pair, intervals and a multiple-comparison adjustment.",
        (Role("x", "role.x", ORDERED),
         Role("ys", "role.y_many", ORDERED, multiple=True, minimum=2, maximum=40)),
        options=(Option("method", "Correlation method",
                        (("spearman", "Spearman’s ρ"), ("pearson", "Pearson’s r"),
                         ("kendall", "Kendall’s τ-b")), "spearman"),
                 Option("adjust", "Multiple-comparison adjustment",
                        (("holm", "Holm (familywise error)"),
                         ("bh", "Benjamini–Hochberg (false discovery rate)"),
                         ("bonferroni", "Bonferroni (familywise error)"),
                         ("none", "None (raw p only)")), "holm"),
                 Option("spearman_p", "Spearman p-value",
                        (("permutation", "Permutation (as the single analysis)"),
                         ("asymptotic", "t approximation (as SPSS reports)")), "permutation")),
        confirmations=(Confirmation(
            "pearson",
            "For Pearson only: I reviewed linearity, outliers, independence and "
            "suitability of the variables", applies_to=("pearson",)),),
        runner=_run_batch_correlation),
    MethodSpec(
        "batch_groups", "batch_groups", "differences", "Groups compared on several outcomes",
        "Kruskal–Wallis for 3–8 groups or a two-group test, on several outcomes in one run, "
        "with a multiple-comparison adjustment.",
        (Role("group", "role.group", CATEGORICAL),
         Role("outcomes", "role.outcomes", ORDERED, multiple=True, minimum=2, maximum=40)),
        options=(Option("adjust", "Multiple-comparison adjustment",
                        (("holm", "Holm (familywise error)"),
                         ("bh", "Benjamini–Hochberg (false discovery rate)"),
                         ("bonferroni", "Bonferroni (familywise error)"),
                         ("none", "None (raw p only)")), "holm"),
                 Option("two_group_method", "Test for two groups",
                        (("mannwhitney", "Mann–Whitney U"), ("welch", "Welch’s independent t")),
                        "mannwhitney")),
        # 2–8 groups: the confirmation must not speak of "the two groups".
        confirmations=(
            OMNI_INDEPENDENT,
            Confirmation("assumptions",
                         "I reviewed the outcome distributions, outliers and group sizes")),
        runner=_run_batch_groups),
    # Stage 37 (Issue #66): a linear model with categorical covariates (review
    # S3) and the path models. The model, the mediators and the moderated
    # path are stated by the researcher; nothing here chooses them.
    MethodSpec(
        "linear_model", "linear_model", "models", "Linear model with categorical covariates",
        "Quantitative outcome with quantitative predictors, category variables as dummy codes "
        "against a stated reference category, and an optional product term.",
        (Role("outcome", "role.outcome", ("scale",)),
         Role("predictors", "role.quantitative_predictors", ("scale",), multiple=True,
              optional=True, maximum=10),
         Role("factors", "role.factors", ("nominal", "ordinal"), multiple=True, optional=True,
              maximum=4),
         Role("product_a", "role.product_a", ("scale", "nominal", "ordinal"), optional=True,
              refers=True),
         Role("product_b", "role.product_b", ("scale", "nominal", "ordinal"), optional=True,
              refers=True)),
        options=(Option("reference", "Reference category of categorical covariates",
                        (("first", "First category (lowest code)"),
                         ("last", "Last category (highest code)"),
                         ("most_frequent", "Most frequent category")), "first"),
                 Option("center", "Mean-centre the quantitative predictors of the product term",
                        (("no", "No"), ("yes", "Yes")), "no"),
                 HC3_OPTION),
        confirmations=(Confirmation(
            "model", "I reviewed linearity, independence, outliers, every predictor’s "
                     "measurement level and the reference categories"),),
        runner=_run_linear_model),
    MethodSpec(
        "mediation", "mediation", "models", "Mediation (structure of PROCESS Model 4)",
        "X → M → Y with one or several parallel mediators you name, covariates in every "
        "equation and a percentile bootstrap interval of each indirect effect.",
        (PROCESS_X, PROCESS_M, PROCESS_Y, PROCESS_COVARIATES),
        options=(RESAMPLES_OPTION, HC3_OPTION, SENSITIVITY_OPTION),
        confirmations=(MEDIATORS_A_PRIORI, CROSS_SECTIONAL, PROCESS_ASSUMPTIONS),
        runner=_process_runner("4")),
    MethodSpec(
        "moderation", "moderation", "models", "Moderation (structure of PROCESS Model 1)",
        "X × W → Y: the interaction, simple slopes at W = mean ± 1 SD and the 16th/50th/84th "
        "percentiles, and Johnson–Neyman values of W.",
        (PROCESS_X, PROCESS_W, PROCESS_Y, PROCESS_COVARIATES),
        options=(CENTER_OPTION, HC3_OPTION, SENSITIVITY_OPTION),
        confirmations=(MODERATOR_A_PRIORI, PROCESS_ASSUMPTIONS),
        runner=_process_runner("1")),
    MethodSpec(
        "conditional_process", "conditional_process", "models",
        "Conditional process (structure of PROCESS Model 7 or 14)",
        "Moderated mediation: you choose whether W moderates X → M (Model 7) or M → Y "
        "(Model 14); conditional indirect effects and the index of moderated mediation with "
        "bootstrap intervals.",
        (PROCESS_X, PROCESS_M, PROCESS_W, PROCESS_Y, PROCESS_COVARIATES),
        options=(MODEL_OPTION, RESAMPLES_OPTION, CENTER_OPTION, HC3_OPTION,
                 SENSITIVITY_OPTION),
        confirmations=(MEDIATORS_A_PRIORI, MODEL7_PATH, MODEL14_PATH, CROSS_SECTIONAL,
                       PROCESS_ASSUMPTIONS),
        runner=_process_runner(None)),
)}

FAMILIES = ("describe", "measurement", "one_sample", "relationships", "differences", "models")


def default_options(spec: MethodSpec) -> dict[str, str]:
    return {option.key: option.default for option in spec.options}


def required_confirmations(spec: MethodSpec, options: dict) -> tuple[Confirmation, ...]:
    values = set(options.values())
    return tuple(c for c in spec.confirmations if not c.applies_to or values & set(c.applies_to))


def confirmation_scope(confirmation: Confirmation, method: str, roles: dict, options: dict,
                       session) -> dict:
    """What a confirmation is given for (Stage 36.8, K1), as plain JSON data.

    Design: the variables of the roles it speaks about (and, for one that
    applies to an option value such as Model 7, that value). Data: the table on
    screen (the SHA-256 that results record), every variable of the
    analysis with its confirmed level, and the method with all its
    options. Multiple variables of one role are a set."""
    if confirmation.kind == "design":
        scope = {"kind": "design", "variables": {
            role: sorted(_names(roles.get(role))) for role in confirmation.about}}
        if ANSWERS_SET in (options or {}):
            scope["definition"] = str(options[ANSWERS_SET])     # its answers and codes too (D42)
        if confirmation.options:        # a reference value is confirmed as it stands (D55)
            settled = settled_options(METHODS[method], options, roles)
            scope["options"] = {key: str(settled.get(key) or "") for key in confirmation.options}
        if confirmation.applies_to:
            # Review integration F1: a design confirmation of one option
            # value (Model 7, Model 14) is given for that value too, so it
            # does not hold after a switch to another model.
            effective = {**default_options(METHODS[method]), **(options or {})}
            scope["applies"] = sorted({str(v) for v in effective.values()}
                                      & set(confirmation.applies_to))
        return scope
    effective = settled_options(METHODS[method],
                                {**default_options(METHODS[method]), **(options or {})}, roles)
    variables = {role: sorted(_names(value)) for role, value in sorted((roles or {}).items())
                 if _names(value)}
    names = sorted({name for value in variables.values() for name in value})
    return {"kind": "data", "dataset": session.dataset_sha256(), "method": method,
            "options": {key: str(value) for key, value in sorted(effective.items())},
            "variables": variables, "levels": {name: session.level(name) for name in names}}


def method_confirmations(spec: MethodSpec) -> tuple[Confirmation, ...]:
    """Every confirmation a method can ask for (with D5's for reliability)."""
    return spec.confirmations + ((ITEMS_NOT_TOTALS,) if spec.key in RELIABILITY_METHODS else ())


def holding_confirmations(method: str, roles: dict, options: dict, confirms: dict,
                          scopes: dict, session) -> dict[str, dict]:
    """``{key: scope}`` of the ticked confirmations that hold for this
    analysis: given for its variables (design) or for its table, variables
    and method (data). One without a recorded scope — a task saved before
    Stage 36.8 — does not hold: nothing says what it was given for."""
    held = {}
    for confirmation in method_confirmations(METHODS[method]):
        scope = (scopes or {}).get(confirmation.key)
        if (confirms or {}).get(confirmation.key) and scope is not None and scope == \
                confirmation_scope(confirmation, method, roles, options, session):
            held[confirmation.key] = scope
    return held


def settle_confirmations(method: str, roles: dict, options: dict, confirms: dict,
                         scopes: dict, session) -> tuple[dict, dict]:
    """``(holding, kept)`` for the analysis on screen, both ``{key: scope}``.

    ``holding`` are the confirmations that hold for it. ``kept`` is what
    stays given: ``holding`` plus design confirmations this method does not
    ask for (it has no role they speak about, e.g. a chi-square test between
    two comparisons of the same groups). Everything else was given for other
    variables, another table or another method and is cleared."""
    holding = holding_confirmations(method, roles, options, confirms, scopes, session)
    asked = {c.key for c in method_confirmations(METHODS[method])}
    kept = {key: scope for key, scope in (scopes or {}).items()
            if key not in asked and (confirms or {}).get(key)
            and isinstance(scope, dict) and scope.get("kind") == "design"}
    kept.update(holding)
    return holding, kept


def role_problems(spec: MethodSpec, roles: dict, session) -> list[tuple[str, dict]]:
    """(text key, params) for missing or unsuitable variables."""
    problems: list[tuple[str, dict]] = []
    chosen = []
    for role in spec.roles:
        value = roles.get(role.key)
        names = list(value or []) if role.multiple else ([value] if value else [])
        if not names:
            if not role.optional:
                problems.append(("block.choose", {"role": role.label}))
            continue
        if role.multiple and len(names) < role.minimum:
            problems.append(("block.need_items", {"count": role.minimum}))
        if role.multiple and role.maximum and len(names) > role.maximum:
            problems.append(("block.max_items", {"count": role.maximum}))
        for name in names:
            info = session.variables.get(name)
            if not role.refers:
                chosen.append(name)
            if info is None:
                problems.append(("block.unknown_variable", {"name": name}))
            elif info.confirmed == "id" or info.suggested == "id":
                problems.append(("block.identifier", {"name": name}))
            elif role.coded:
                continue
            elif info.confirmed == "unknown":
                problems.append(("design.confirm_level", {"name": name}))
            elif info.confirmed not in role.levels:
                problems.append(("block.level_for_role", {
                    "name": name, "level": f"level.{info.confirmed}", "role": role.label,
                    "allowed": allowed_levels(role.levels)}))
            elif role.binary and not info.binary:
                problems.append(("block.binary", {"name": name}))
    if len(chosen) != len(set(chosen)):
        problems.append(("block.same_variable", {}))
    if spec.key == "omnibus" and roles.get("group") and session.has_data:
        problems += group_count_problems(roles["group"], session)
    if spec.key == "multiple_response" and roles.get("group") and session.has_data:
        from response_sets import MAX_GROUPS, group_labels

        if roles["group"] in session.df.columns:
            count = len(group_labels(session.df[roles["group"]]))
            if count > MAX_GROUPS:
                problems.append(("answers.need.groups", {
                    "name": roles["group"], "count": count, "most": MAX_GROUPS}))
    if spec.key in PROCESS_METHODS:
        problems += process_problems(roles, session)
    if spec.key == "partial_correlation":
        for name in _names(roles.get("controls")):
            info = session.variables.get(name)
            if info is not None and info.confirmed == "nominal" and not info.binary:
                problems.append(("block.control_nominal", {"name": name}))
    if spec.key in ("linear_model", "logistic_model"):
        problems += linear_problems(roles, session)
    if spec.key in ("logistic_model", "factorial") and session.has_data:
        problems += category_problems(spec, roles, session)
    return problems


# Stage 36.3 (D5): reliability needs item responses, not totals.
RELIABILITY_METHODS = ("alpha", "omega", "item_diagnostics")
ITEMS_NOT_TOTALS = Confirmation(
    "items_not_totals",
    "I checked that these columns hold answers to single items, not total or mean scores")


def total_score_problem(spec: MethodSpec, roles: dict, session) -> tuple[str, dict] | None:
    """The D5 explanation when chosen "items" look like totals, else None.

    The guided advice offers no coefficient then. Among all methods the form
    shows the same explanation and asks for ``ITEMS_NOT_TOTALS`` before Run,
    because the heuristic cannot be certain (0–100 visual-analogue items look
    like totals); item diagnostics record that confirmation. EFA/PCA are not
    reliability coefficients and are not checked."""
    if spec.key not in RELIABILITY_METHODS or not roles.get("items") or not session.has_data:
        return None
    from item_diagnostics import item_response_problems

    names = [n for n in roles["items"] if n in session.df.columns]
    totals = [p.name for p in item_response_problems(session.df, names) if p.looks_like_total]
    if not totals:
        return None
    key = "block.totals_not_items" if len(totals) == len(names) else "block.total_among_items"
    return key, {"names": ", ".join(totals)}


def group_count_problems(group: str, session) -> list[tuple[str, dict]]:
    """Explained before Run: a 3–8 group method needs 3–8 groups (Stage 36)."""
    labels = session.group_labels(group)
    if len(labels) == 2:
        return [("block.two_groups_for_omnibus", {"name": group, "labels": ", ".join(labels)})]
    if len(labels) > 8:
        return [("block.group_count", {"name": group, "count": len(labels)})]
    return []


def small_group_note(group: str, outcome: str, session) -> str:
    """Groups with fewer than five complete values for this outcome."""
    from batch_groups import group_sizes

    sizes = group_sizes(session.df, group, outcome)
    return ", ".join(f"{label} ({n})" for label, n in sizes.items() if n < 5)


class RoleProblems(ValueError):
    """Variables that do not suit a method: (text key, params) pairs for the
    interface to explain in the researcher's language (never shown raw)."""

    def __init__(self, problems: list[tuple[str, dict]]):
        self.problems = list(problems)
        super().__init__("; ".join(k for k, _ in self.problems))


def run_method(key: str, session, roles: dict, options: dict, confirms: dict):
    spec = METHODS[key]
    if not session.has_data:
        raise ValueError("Open a dataset first.")
    problems = role_problems(spec, roles, session)
    effective = settled_options(spec, {**default_options(spec), **options}, roles)
    problems += [("block.choose_option", {"option": option.prompt or option.label})
                 for option in unchosen_options(spec, effective, roles)]
    if not problems:
        problems += option_problems(spec, roles, effective, session)
    if problems:
        raise RoleProblems(problems)
    return spec.runner(session.df, roles, effective, confirms, session)


# ------------------------------------------------------------ guided advice
GOALS = ("compare", "change", "known", "relate", "associate", "predict", "process", "scale",
         "structure", "describe")

GOAL_ROLES: dict[str, tuple[Role, ...]] = {
    # Optional covariates turn the comparison into ANCOVA (adjusted means).
    "compare": (Role("outcome", "role.outcomes", ANY, multiple=True),
                Role("group", "role.group", CATEGORICAL),
                # A second one makes it a two-way ANOVA (docs D55C).
                Role("second", "role.group_second_optional", CATEGORICAL, optional=True),
                Role("covariates", "role.adjust_for", ("scale",), multiple=True, optional=True,
                     maximum=3)),
    # Two categories asked twice are a change too: McNemar's test (docs D55).
    "change": (Role("measures", "role.measures", ANY, multiple=True, minimum=2, maximum=8),),
    # One sample against what the researcher knows already: a norm, the middle
    # of a scale, equal shares (docs D55).
    "known": (Role("variable", "role.variable", ANY),),
    # Optional control variables turn the correlation into a partial one (D55).
    "relate": (Role("x", "role.x", ANY), Role("y", "role.y_many", ANY, multiple=True),
               Role("controls", "role.hold_constant", ANY, multiple=True, optional=True,
                    maximum=8)),
    "associate": (Role("a", "role.a", CATEGORICAL), Role("b", "role.b", CATEGORICAL)),
    "predict": (Role("outcome", "role.outcome", ANY),
                Role("predictors", "role.predictors", ANY, multiple=True, maximum=8)),
    # Stage 37 (Issue #66): the researcher names the roles of a path model;
    # mediators and the moderator decide its structure, never the data.
    "process": (Role("x", "role.process_x", QUANTITATIVE_OR_CODED),
                Role("y", "role.process_y", ("scale",)),
                Role("mediators", "role.mediators", ("scale",), multiple=True, optional=True,
                     maximum=4),
                Role("w", "role.moderator", QUANTITATIVE_OR_CODED, optional=True),
                Role("covariates", "role.process_covariates", QUANTITATIVE_OR_CODED,
                     multiple=True, optional=True, maximum=8)),
    "scale": (Role("items", "role.items", ORDERED, multiple=True, minimum=3),),
    "structure": (Role("items", "role.items", ORDERED, multiple=True, minimum=3, maximum=12),),
    "describe": (Role("variable", "role.variable", ANY),
                 Role("group", "role.group_optional", CATEGORICAL, optional=True)),
}


@dataclass(frozen=True)
class Alternative:
    method: str
    options: dict
    note: str          # workspace_text key
    # The variables in the roles of this method, where it names them in another
    # way than the recommended one; then none of its options are taken over.
    roles: dict | None = None


@dataclass(frozen=True)
class Advice:
    method: str | None = None
    options: dict = field(default_factory=dict)
    roles: dict = field(default_factory=dict)        # mapped onto the method's roles
    reasons: tuple[tuple[str, dict], ...] = ()
    alternatives: tuple[Alternative, ...] = ()
    blockers: tuple[tuple[str, dict], ...] = ()
    design_checks: tuple[str, ...] = ()              # confirmation keys to ask in step 3

    @property
    def ready(self) -> bool:
        return self.method is not None and not self.blockers

    def plan(self, method: str, options: dict) -> tuple[str, dict, dict]:
        """(method, options, roles) when ``method`` is chosen in the place of
        the recommended one, with ``options`` over the recommended ones."""
        own = next((a.roles for a in self.alternatives
                    if a.method == method and a.roles is not None), None)
        if method == self.method or own is None:
            return method, {**self.options, **options}, self.roles
        return method, dict(options), own


def _names(value) -> list[str]:
    if not value:
        return []
    return list(value) if isinstance(value, (list, tuple)) else [value]


def shaped(goal: str, selection: dict | None) -> dict:
    """``selection`` with each role in the shape this kind of question uses: a
    list for a role of several variables, one name for the others.

    Two kinds can share a role and not its shape (a comparison has a list of
    outcomes, a prediction one outcome), so a plan whose question became
    another kind, or an analysis started from it, can hold the other shape; a
    name taken for a list came out as its letters. Several names are not
    squeezed into a role of one: which one is meant is the researcher's choice."""
    roles = {role.key: role for role in GOAL_ROLES.get(goal, ())}
    out = {}
    for key, value in (selection or {}).items():
        if key not in roles:
            out[key] = list(value) if isinstance(value, list) else value
        elif roles[key].multiple:
            out[key] = _names(value)
        else:
            names = _names(value)
            out[key] = names[0] if len(names) == 1 else None
    return out


def allowed_levels(levels) -> str:
    """Text keys of the levels a role accepts, joined for the interface."""
    return " / ".join(f"level.{level}" for level in levels)


def _level_blockers(session, names) -> list[tuple[str, dict]]:
    blockers = []
    for name in names:
        info = session.variables.get(name)
        if info is None:
            blockers.append(("block.unknown_variable", {"name": name}))
        elif info.suggested == "id" or info.confirmed == "id":
            blockers.append(("block.identifier", {"name": name}))
        elif info.confirmed == "unknown":
            blockers.append(("design.confirm_level", {"name": name}))
    return blockers


def advise(goal: str, selection: dict, session) -> Advice:
    """Deterministic recommendation from design + confirmed levels only."""
    if goal not in GOALS:
        return Advice(blockers=(("block.goal", {}),))
    roles = GOAL_ROLES[goal]
    names: list[str] = []
    missing = []
    for role in roles:
        chosen = _names(selection.get(role.key))
        if not chosen and not role.optional:
            missing.append(("block.choose", {"role": role.label}))
        if role.multiple and chosen and len(chosen) < role.minimum:
            missing.append(("block.need_items", {"count": role.minimum}))
        if role.multiple and role.maximum and len(chosen) > role.maximum:
            missing.append(("block.max_items", {"count": role.maximum}))
        names += chosen
    if missing:
        return Advice(blockers=tuple(missing))
    if len(names) != len(set(names)):
        return Advice(blockers=(("block.same_variable", {}),))
    blockers = _level_blockers(session, names)
    if blockers:
        return Advice(blockers=tuple(blockers))
    level = session.level
    advice = {
        "compare": _compare, "change": _change, "known": _known, "relate": _relate,
        "associate": _associate, "predict": _predict, "process": _process, "scale": _scale,
        "structure": _structure, "describe": _describe,
    }[goal](selection, session, level)
    if advice.blockers:
        return advice           # the question's own, most specific explanation
    for role in roles:          # each question accepts certain measurement levels
        for name in _names(selection.get(role.key)):
            confirmed = session.variables[name].confirmed
            if confirmed not in role.levels:
                blockers.append(("block.level_for_role", {
                    "name": name, "level": f"level.{confirmed}", "role": role.label,
                    "allowed": allowed_levels(role.levels)}))
    if blockers:
        return Advice(blockers=tuple(blockers))
    if advice.method:
        # Never offer a method its own variable checks would refuse.
        problems = role_problems(METHODS[advice.method], advice.roles, session)
        if problems:
            return replace(advice, blockers=tuple(problems))
    return advice


def _compare(sel, session, level):
    outcomes, group = _names(sel["outcome"]), sel["group"]
    labels = session.group_labels(group)
    count = len(labels)
    if level(group) == "scale":
        return Advice(blockers=(("block.group_quantitative", {"name": group}),))
    if sel.get("second"):
        return _compare_two_ways(outcomes, group, sel["second"], _names(sel.get("covariates")), level)
    if len(outcomes) > 1:
        return _compare_many(outcomes, group, labels, sel, session, level)
    outcome = outcomes[0]
    out_level = level(outcome)
    covariates = _names(sel.get("covariates"))
    if covariates:
        return _compare_adjusted(outcome, group, covariates, labels, out_level)
    if out_level == "nominal":
        return Advice(
            "chi", {}, {"a": group, "b": outcome},
            reasons=(("why.nominal_outcome", {"outcome": outcome}),),
            alternatives=_two_shares(group, outcome, session) if count == 2 else (),
            design_checks=("categorical",))
    if count < 2 or count > 8:
        return Advice(blockers=(("block.group_count", {"name": group, "count": count}),))
    facts = ("design.groups_found", {"name": group, "count": count,
                                     "labels": ", ".join(labels[:8])})
    if count == 2:
        if out_level == "ordinal":
            return Advice(
                "groups", {"method": "mannwhitney"}, {"outcome": outcome, "group": group},
                reasons=(facts, ("why.two_groups", {}), ("why.ordinal_rank", {"outcome": outcome})),
                design_checks=("independent",))
        return Advice(
            "groups", {"method": "welch"}, {"outcome": outcome, "group": group},
            reasons=(facts, ("why.two_groups", {}), ("why.welch", {"outcome": outcome})),
            alternatives=(Alternative("groups", {"method": "mannwhitney"}, "alt.mannwhitney"),),
            design_checks=("independent", "assumptions"))
    small = small_group_note(group, outcome, session)
    if small:
        return Advice(
            "omnibus", {"method": "kruskal"}, {"outcome": outcome, "group": group},
            reasons=(facts, ("why.many_groups", {}), ("why.small_groups_rank",
                                                       {"name": group, "groups": small})),
            design_checks=("independent", "assumptions"))
    if out_level == "ordinal":
        return Advice(
            "omnibus", {"method": "kruskal"}, {"outcome": outcome, "group": group},
            reasons=(facts, ("why.many_groups", {}), ("why.ordinal_rank", {"outcome": outcome})),
            design_checks=("independent", "assumptions"))
    return Advice(
        "omnibus", {"method": "welch"}, {"outcome": outcome, "group": group},
        reasons=(facts, ("why.many_groups", {}), ("why.welch_anova", {"outcome": outcome})),
        alternatives=(Alternative("omnibus", {"method": "anova"}, "alt.anova"),
                      Alternative("omnibus", {"method": "kruskal"}, "alt.kruskal")),
        design_checks=("independent", "assumptions"))



def _compare_two_ways(outcomes, group, second, covariates, level) -> Advice:
    """Two grouping variables in one analysis (docs D55C)."""
    outcome, blockers = outcomes[0], []
    if level(second) == "scale":
        blockers.append(("block.group_quantitative", {"name": second}))
    if len(outcomes) > 1:
        blockers.append(("block.factorial_one_outcome", {}))
    elif level(outcome) != "scale":
        blockers.append(("block.factorial_outcome", {"name": outcome,
                                                     "level": f"level.{level(outcome)}"}))
    if covariates:
        blockers.append(("block.factorial_covariates", {}))
    if blockers:
        return Advice(blockers=tuple(blockers))
    return Advice("factorial", {}, {"outcome": outcome, "a": group, "b": second},
                  reasons=(("why.factorial", {"a": group, "b": second}),),
                  design_checks=("independent", "assumptions"))


def _compare_many(outcomes, group, labels, sel, session, level) -> Advice:
    """The same groups on several outcomes (Stage 36): one family."""
    if _names(sel.get("covariates")):
        return Advice(blockers=(("block.batch_with_covariates", {}),))
    levels = [level(o) for o in outcomes]
    if "nominal" in levels:
        return Advice(blockers=(("block.batch_nominal_outcomes", {}),))
    count = len(labels)
    if count < 2 or count > 8:
        return Advice(blockers=(("block.group_count", {"name": group, "count": count}),))
    roles = {"group": group, "outcomes": list(outcomes)}
    facts = ("design.groups_found", {"name": group, "count": count,
                                     "labels": ", ".join(labels[:8])})
    family = ("why.batch_family", {"count": len(outcomes)})
    if count == 2:
        if "ordinal" in levels:
            return Advice("batch_groups", {"two_group_method": "mannwhitney"}, roles,
                          reasons=(facts, family, ("why.two_groups", {})),
                          design_checks=("independent",))
        return Advice("batch_groups", {"two_group_method": "welch"}, roles,
                      reasons=(facts, family, ("why.two_groups", {})),
                      alternatives=(Alternative("batch_groups", {"two_group_method": "mannwhitney"},
                                                "alt.mannwhitney"),),
                      design_checks=("independent", "assumptions"))
    small = ", ".join(sorted({note for o in outcomes
                              for note in [small_group_note(group, o, session)] if note}))
    reasons = (facts, family, ("why.many_groups", {}), ("why.batch_kruskal", {}))
    if small:
        reasons += (("why.small_groups_rank", {"name": group, "groups": small}),)
    return Advice("batch_groups", {}, roles, reasons=reasons,
                  design_checks=("independent", "assumptions"))

def _compare_adjusted(outcome, group, covariates, labels, out_level) -> Advice:
    """Groups compared on adjusted means (ANCOVA): a hypothesis test whose
    assumptions are about the design, not only about the data."""
    count = len(labels)
    if out_level != "scale":
        return Advice(blockers=(("block.adjust_outcome", {"name": outcome,
                                                          "level": f"level.{out_level}"}),))
    if count < 2 or count > 6:
        return Advice(blockers=(("block.group_count_adjusted", {"name": group, "count": count}),))
    facts = ("design.groups_found", {"name": group, "count": count,
                                     "labels": ", ".join(labels[:8])})
    unadjusted = (Alternative("groups", {"method": "welch"}, "alt.unadjusted") if count == 2 else
                  Alternative("omnibus", {"method": "welch"}, "alt.unadjusted"))
    return Advice(
        "ancova", {"mode": "ancova"},
        {"outcome": outcome, "group": group, "covariates": list(covariates)},
        reasons=(facts, ("why.ancova_adjusted", {"outcome": outcome, "group": group,
                                                "covariates": ", ".join(covariates)}),
                 ("why.ancova_design", {})),
        alternatives=(Alternative("ancova", {"mode": "interaction"}, "alt.interaction"),
                      unadjusted),
        design_checks=("model",))


def _change(sel, session, level):
    items = list(sel["measures"])
    levels = {level(n) for n in items}
    if len(levels) != 1:
        return Advice(blockers=(("block.mixed_levels", {}),))
    common = levels.pop()
    if common == "nominal":
        found = {label for name in items for label in session.group_labels(name)}
        if len(items) != 2 or len(found) > 2:
            return Advice(blockers=(("block.nominal_repeated", {}),))
        return Advice("mcnemar", {}, {"before": items[0], "after": items[1]},
                      reasons=(("why.mcnemar", {}),), design_checks=("same_people",))
    if len(items) == 2:
        roles = {"before": items[0], "after": items[1]}
        if common == "ordinal":
            return Advice("paired", {"method": "wilcoxon"}, roles,
                          reasons=(("why.paired", {}), ("why.wilcoxon", {})),
                          design_checks=("same_people", "assumptions"))
        return Advice("paired", {"method": "paired_t"}, roles,
                      reasons=(("why.paired", {}), ("why.paired_t", {})),
                      alternatives=(Alternative("paired", {"method": "wilcoxon"}, "alt.wilcoxon"),),
                      design_checks=("same_people", "assumptions"))
    roles = {"measures": items}
    if common == "ordinal":
        return Advice("repeated", {"method": "friedman"}, roles,
                      reasons=(("why.repeated", {"count": len(items)}), ("why.friedman", {})),
                      design_checks=("same_people", "assumptions"))
    return Advice("repeated", {"method": "rm_anova"}, roles,
                  reasons=(("why.repeated", {"count": len(items)}), ("why.rm_anova", {})),
                  alternatives=(Alternative("repeated", {"method": "friedman"}, "alt.friedman"),),
                  design_checks=("same_people", "assumptions"))


def _known(sel, session, level):
    """One sample against a value, a share or a distribution that the
    researcher knows from elsewhere (docs D55). The three tests of a value ask
    different questions; which one is meant is said, never decided by the data."""
    name = sel["variable"]
    roles, own = {"variable": name}, level(name)
    ranks = Alternative("one_sample", {"method": "wilcoxon"}, "alt.one_sample_wilcoxon")
    fit = Alternative("goodness_of_fit", {}, "alt.goodness_of_fit", roles)
    if own == "scale":
        return Advice("one_sample", {"method": "t"}, roles,
                      reasons=(("why.one_sample_t", {"name": name}),),
                      alternatives=(ranks, Alternative("one_sample", {"method": "sign"}, "alt.sign")),
                      design_checks=("reference", "assumptions"))
    if own == "ordinal":
        return Advice("one_sample", {"method": "sign"}, roles, reasons=(("why.sign", {"name": name}),),
                      alternatives=(ranks, fit), design_checks=("reference", "assumptions"))
    count = len(session.group_labels(name))
    if count <= 2:
        return Advice("one_proportion", {}, roles, reasons=(("why.one_proportion", {"name": name}),),
                      alternatives=(fit,), design_checks=("categorical",))
    return Advice("goodness_of_fit", {}, roles,
                  reasons=(("why.goodness_of_fit", {"name": name, "count": count}),),
                  alternatives=(Alternative("one_proportion", {}, "alt.one_proportion", roles),),
                  design_checks=("categorical",))


def _two_shares(a, b, session) -> tuple[Alternative, ...]:
    """Two shares compared, beside the χ² test, where ``a`` or else ``b``
    makes two groups."""
    for group, outcome in ((a, b), (b, a)):
        if len(session.group_labels(group)) == 2:
            return (Alternative("two_proportions", {}, "alt.two_proportions",
                                {"outcome": outcome, "group": group}),)
    return ()


def _relate_holding(x, ys, controls, level) -> Advice:
    """The relation with control variables held constant (docs D55)."""
    if "nominal" in (level(x), *map(level, ys)):
        return Advice(blockers=(("block.nominal_relation", {}),))
    roles = {"x": x, "ys": list(ys), "controls": list(controls)}
    reasons = (("why.partial", {"controls": ", ".join(controls)}),)
    if len(ys) > 1:
        reasons = (("why.batch_family", {"count": len(ys)}), *reasons)
    if "ordinal" in (level(x), *map(level, ys)):
        return Advice("partial_correlation", {"method": "spearman"}, roles,
                      reasons=(*reasons, ("why.spearman", {})), design_checks=("controls",))
    return Advice("partial_correlation", {"method": "pearson"}, roles,
                  reasons=(*reasons, ("why.pearson", {})),
                  alternatives=(Alternative("partial_correlation", {"method": "spearman"},
                                            "alt.partial_spearman"),),
                  design_checks=("controls", "pearson"))


def _relate(sel, session, level):
    x, ys = sel["x"], _names(sel["y"])
    if _names(sel.get("controls")):
        return _relate_holding(x, ys, _names(sel["controls"]), level)
    if len(ys) > 1:
        return _relate_many(x, ys, level)
    y = ys[0]
    lx, ly = level(x), level(y)
    if lx == "nominal" or ly == "nominal":
        if lx in CATEGORICAL and ly in CATEGORICAL:
            return Advice("chi", {}, {"a": x, "b": y},
                          reasons=(("why.categories", {}),),
                          alternatives=_two_shares(x, y, session), design_checks=("categorical",))
        return Advice(blockers=(("block.nominal_relation", {}),),
                      alternatives=(Alternative("groups", {}, "alt.compare_instead"),))
    if "ordinal" in (lx, ly):
        return Advice("correlation", {"method": "spearman"}, {"x": x, "y": y},
                      reasons=(("why.spearman", {}),))
    return Advice("correlation", {"method": "pearson"}, {"x": x, "y": y},
                  reasons=(("why.pearson", {}),),
                  alternatives=(Alternative("correlation", {"method": "spearman"}, "alt.spearman"),),
                  design_checks=("pearson",))



def _relate_many(x, ys, level) -> Advice:
    """One variable with several (Stage 36): the same rules as for one pair,
    applied to the whole family; nominal variables need another question."""
    levels = [level(x), *[level(y) for y in ys]]
    if "nominal" in levels:
        return Advice(blockers=(("block.nominal_relation", {}),),
                      alternatives=(Alternative("groups", {}, "alt.compare_instead"),))
    roles = {"x": x, "ys": list(ys)}
    facts = ("why.batch_family", {"count": len(ys)})
    if "ordinal" in levels:
        return Advice("batch_correlation", {"method": "spearman"}, roles,
                      reasons=(facts, ("why.spearman", {})),
                      alternatives=(Alternative("batch_correlation", {"method": "kendall"},
                                                "alt.kendall"),))
    return Advice("batch_correlation", {"method": "pearson"}, roles,
                  reasons=(facts, ("why.pearson", {})),
                  alternatives=(Alternative("batch_correlation", {"method": "spearman"},
                                            "alt.spearman"),
                                Alternative("batch_correlation", {"method": "kendall"},
                                            "alt.kendall")),
                  design_checks=("pearson",))

def _associate(sel, session, level):
    return Advice("chi", {}, {"a": sel["a"], "b": sel["b"]},
                  reasons=(("why.categories", {}),),
                  alternatives=_two_shares(sel["a"], sel["b"], session),
                  design_checks=("categorical",))


def _predict(sel, session, level):
    outcome = sel["outcome"]
    predictors = list(sel["predictors"])
    info = session.variables[outcome]
    quantitative = [p for p in predictors if level(p) == "scale"]
    categorical = [p for p in predictors if level(p) in CATEGORICAL]
    if level(outcome) == "nominal" and len(session.group_labels(outcome)) == 2:
        roles = {"outcome": outcome, "predictors": quantitative, "factors": categorical}
        if info.binary and not categorical and len(quantitative) <= 5:
            return Advice("logistic", {}, {"outcome": outcome, "predictors": quantitative},
                          reasons=(("why.logistic", {"outcome": outcome}),),
                          alternatives=(Alternative("logistic_model", {}, "alt.logistic_model",
                                                    roles),),
                          design_checks=("model",))
        # docs D55C: the event and every reference category are asked for.
        return Advice("logistic_model", {}, roles,
                      reasons=(("why.logistic_model", {"outcome": outcome}),),
                      design_checks=("planned", "model"))
    if level(outcome) != "scale":
        return Advice(blockers=(("block.outcome_scale", {"name": outcome}),))
    if len(categorical) == 1 and quantitative and len(quantitative) <= 3:
        group = categorical[0]
        count = len(session.group_labels(group))
        if 2 <= count <= 6:
            return Advice("ancova", {"mode": "ancova"},
                          {"outcome": outcome, "group": group, "covariates": quantitative},
                          reasons=(("why.ancova", {"group": group}),),
                          alternatives=(Alternative("ancova", {"mode": "interaction"},
                                                    "alt.interaction"),),
                          design_checks=("model",))
    if categorical or len(quantitative) > 5:
        # Stage 37 (review S3): category variables enter a linear model only
        # as dummy codes against a stated reference category.
        reasons = ((("why.linear_model", {"factors": ", ".join(categorical)}),)
                   if categorical else (("why.linear_model_many", {"count": len(quantitative)}),))
        two = len(categorical) == 2 and not quantitative and all(
            2 <= len(session.group_labels(name)) <= 6 for name in categorical)
        return Advice("linear_model", {"reference": "first"},
                      {"outcome": outcome, "predictors": quantitative, "factors": categorical},
                      reasons=reasons, design_checks=("model",), alternatives=(Alternative(
                          "factorial", {}, "alt.factorial",
                          {"outcome": outcome, "a": categorical[0], "b": categorical[1]}),)
                      if two else ())
    return Advice("regression", {"hc3": "no"}, {"outcome": outcome, "predictors": quantitative},
                  reasons=(("why.regression", {"outcome": outcome}),),
                  alternatives=(Alternative("regression", {"hc3": "yes"}, "alt.hc3"),),
                  design_checks=("model",))


def _process(sel, session, level):
    """A path model whose structure the researcher stated through the roles.

    Mediators without a moderator: Model 4. A moderator without mediators:
    Model 1. Both: a conditional process model, where the moderated path
    (Model 7 or 14) is the researcher's theoretical choice: the advice never
    picks one (both are offered as alternatives and Run waits for the
    choice). Mediators are never suggested or screened by p-values."""
    x, y = sel["x"], sel["y"]
    mediators = _names(sel.get("mediators"))
    w = sel.get("w") or None
    covariates = _names(sel.get("covariates"))
    if not mediators and not w:
        return Advice(blockers=(("block.process_structure", {}),))
    base = {"x": x, "y": y, "covariates": covariates}
    stated = ("why.process_stated", {})
    if mediators and not w:
        return Advice("mediation", {}, {**base, "mediators": mediators},
                      reasons=(("why.mediation", {"x": x, "y": y, "m": ", ".join(mediators)}),
                               stated),
                      design_checks=("mediators_a_priori", "cross_sectional", "assumptions"))
    if w and not mediators:
        return Advice("moderation", {}, {**base, "w": w},
                      reasons=(("why.moderation", {"x": x, "y": y, "w": w}), stated),
                      design_checks=("moderator_a_priori", "assumptions"))
    return Advice("conditional_process", {"method": ""}, {**base, "mediators": mediators, "w": w},
                  reasons=(("why.conditional_process", {"m": ", ".join(mediators), "w": w}),
                           stated),
                  alternatives=(Alternative("conditional_process", {"method": "7"}, "alt.model7"),
                                Alternative("conditional_process", {"method": "14"},
                                            "alt.model14")),
                  design_checks=("mediators_a_priori", "cross_sectional", "assumptions"))


def _scale(sel, session, level):
    items = list(sel["items"])
    if session.has_data:
        # Stage 36.3 (D5): reliability needs item responses; a total or derived
        # score (many values, decimals or a wide range) gets no fictitious α/ω.
        from item_diagnostics import item_response_problems

        totals = [p.name for p in item_response_problems(session.df, items)
                  if p.looks_like_total]
        if totals:
            key = ("block.totals_not_items" if len(totals) == len(items)
                   else "block.total_among_items")
            return Advice(blockers=((key, {"names": ", ".join(totals)}),))
    # Stage 36.3 (spec §7): α, ω and every item's statistics in one result;
    # the single coefficients stay one click away.
    if len(items) <= 12:
        return Advice("item_diagnostics", {"ci": "300"}, {"items": items},
                      reasons=(("why.item_diagnostics", {}),),
                      alternatives=(Alternative("omega", {"ci": "0"}, "alt.omega_only"),
                                    Alternative("alpha", {}, "alt.alpha")),
                      design_checks=("one_construct",))
    # The validated one-factor omega accepts 3–12 items.
    return Advice("item_diagnostics", {"ci": "0"}, {"items": items},
                  reasons=(("why.item_diagnostics_many", {"count": len(items)}),),
                  alternatives=(Alternative("alpha", {}, "alt.alpha"),),
                  design_checks=("one_construct",))


def _structure(sel, session, level):
    return Advice("factor", {"method": "efa", "count": "1", "rotation": "none"},
                  {"items": list(sel["items"])},
                  reasons=(("why.efa", {}),),
                  alternatives=(Alternative("factor", {"method": "pca"}, "alt.pca"),),
                  design_checks=("design",))


def _describe(sel, session, level):
    variable = sel["variable"]
    group = sel.get("group") or None
    if level(variable) == "scale" and group:
        return Advice("explore", {}, {"variable": variable, "group": group},
                      reasons=(("why.explore", {}),),
                      alternatives=(Alternative("descriptive", {}, "alt.descriptive"),))
    question = next((d.label for d in getattr(session, "response_sets", ())
                     if variable in d.columns and d.holds), None)
    return Advice("descriptive", {}, {"variable": variable},
                  reasons=(("why.describe", {"level": level(variable)}),
                           *([("why.part_of_question", {"question": question})] if question else [])),
                  alternatives=(() if level(variable) != "scale" else
                                (Alternative("explore", {}, "alt.explore"),)))
