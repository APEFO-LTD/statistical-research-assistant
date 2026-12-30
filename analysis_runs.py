"""UI-independent runs of the validated statistical engine.

Each ``run_*`` function performs exactly the calculation, chart and report
composition that the classic workspace callbacks in ``research_app.py``
perform, and returns one :class:`AnalysisRun`. The Stage 33 workspace uses
these functions, so the new interface cannot drift from validated results:
``tests/test_analysis_runs.py`` drives the classic callbacks and these runs
on the same data and requires identical reports and result values.

Nothing here formats numbers on its own; numbers come from the engine's
reporting modules. Tables mirror the classic on-screen tables.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from functools import partial
from typing import Any, Callable

import pandas as pd

from correlation import analyze_correlation
from correlation_charts import make_correlation_chart
from correlation_matrix import analyze_correlation_matrix
from correlation_matrix_charts import make_correlation_matrix_chart
from correlation_reporting import apa_p_value, format_correlation_report
from decimals import at_most, cell, number, p_value, size, wanted
from descriptive_charts import make_descriptive_chart
from effect_intervals import without_interval
from explore_analysis import explore_quantitative, format_explore_report, make_explore_chart
from factor_charts import make_factor_chart
from factor_exploration import analyze_factor_exploration, as_written
from factor_reporting import factor_main, format_factor_report
from group_comparison import compare_independent_groups
from group_comparison_charts import make_group_comparison_chart
from group_comparison_reporting import format_group_comparison
from interpretation_wizard import AnalysisEvidence, build_analysis_evidence
from logistic_analysis import binary_logistic_regression
from logistic_charts import make_logistic_chart
from logistic_reporting import format_logistic_report, logistic_brief, logistic_main
from omega_analysis import analyze_omega
from omega_bootstrap import bootstrap_omega
from omega_charts import make_omega_chart
from omega_reporting import format_omega_report, omega_summary
from omnibus_analysis import analyze_omnibus
from omnibus_charts import make_omnibus_chart
from omnibus_reporting import format_omnibus_report, format_omnibus_summary, interpret_omnibus
from paired_analysis import analyze_paired
from paired_charts import make_paired_chart
from paired_presentation import paired_descriptives, paired_interpretation, paired_main_result
from paired_reporting import format_paired_report
from posthoc_analysis import analyze_posthoc
from posthoc_reporting import format_posthoc_report
from regression_analysis import analyze_regression
from regression_charts import make_regression_chart
from regression_reporting import format_regression_report, regression_brief
from reliability import analyze_cronbach
from stat_results import describe_categorical, describe_quantitative
from reliability_charts import make_reliability_chart
from reliability_reporting import ALPHA_GUIDE, apa_reliability_report
from repeated_analysis import analyze_repeated
from repeated_charts import make_repeated_chart
from repeated_reporting import format_repeated_report, repeated_brief, repeated_main
from ancova_analysis import analyze_ancova
from ancova_charts import make_ancova_chart
from ancova_reporting import ancova_brief, ancova_main, format_ancova_report
from chi_square import analyze_chi_square
from chi_square_charts import make_chi_square_chart
from chi_square_reporting import format_chi_square_report, interpret_chi_square, summarize_chi_square
from variable_rules import looks_like_identifier


@dataclass(frozen=True)
class ResultTable:
    """A table exactly as the classic workspace displays it."""

    title: str
    columns: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class AnalysisRun:
    """One completed calculation with everything needed to present it."""

    section: str                       # classic screen key, e.g. "groups"
    title: str                         # classic output title
    report: str                        # classic report text (copy/TXT/Word source)
    png: bytes | None
    result: Any = None                 # engine result object (verified values)
    summary: str = ""                  # classic "main result" line(s)
    interpretation: str = ""           # classic plain-language brief
    descriptives: str = ""
    guide: str = ""
    warnings: tuple[str, ...] = ()
    tables: tuple[ResultTable, ...] = ()
    inputs: dict = field(default_factory=dict)  # provenance: variables, options
    # Draws ``png`` again from the same result (None for a run read from a
    # project): a report with a decimal comma needs it in the figure too.
    draw: Callable[[], bytes] | None = field(default=None, repr=False, compare=False)
    # Writes the run again from the same result (None for a run read from a
    # project): a report has fewer decimals than the engine gives (docs D40).
    write: Callable[[], AnalysisRun] | None = field(default=None, repr=False, compare=False)
    decimals: int | None = field(default=None, repr=False, compare=False)
    # The report of the same result as an earlier version wrote it, where this
    # one writes a number more exactly: a saved run may have that.
    earlier: str = field(default="", repr=False, compare=False)
    # Writes the run as the version before docs D55 did, where this one tells
    # more (an interval of the effect size, means beside correlations). A
    # result saved by such a version stays word for word what it was; the new
    # numbers come with a new calculation that the researcher asks for.
    older: Callable[[], AnalysisRun] | None = field(default=None, repr=False, compare=False)

    def evidence(self) -> AnalysisEvidence:
        """Interpretation evidence pulled from the verified result object."""
        with at_most(self.decimals):
            return build_analysis_evidence(
                self.section, self.title, self.report, self.png, self.result,
            )

    def with_decimals(self, most: int | None) -> AnalysisRun:
        """The run written with at most ``most`` decimals, but for p, each
        number rounded once from its exact value. Nothing is calculated; a run
        that cannot be written again stays as it is."""
        if self.write is None or most == self.decimals:
            return self
        with at_most(most):
            return _written(self.write, self.older)

    def as_before(self) -> AnalysisRun | None:
        """This result as the version before docs D55 wrote it, or None where
        nothing was added since."""
        if self.older is None:
            return None
        with at_most(self.decimals):
            return _written(self.older)


def _drawn(make: Callable[..., bytes], *args) -> tuple[bytes, Callable[[], bytes]]:
    """The figure of a result, and the way to draw it again."""
    draw = partial(make, *args)
    return draw(), draw


def _written(write: Callable[[], AnalysisRun],
             older: Callable[[], AnalysisRun] | None = None) -> AnalysisRun:
    """The run that ``write`` makes of a result, and the way to write it again
    (``older``: as the version before docs D55 wrote it)."""
    return replace(write(), write=write, decimals=wanted(), older=older)


def _join_warnings(warnings) -> str:
    return "\n".join(warnings)


def _p_cell(p: float) -> str:
    return p_value(p) if p >= 0.001 else "< .001"


# ---------------------------------------------------------------- describe
def run_descriptive(df: pd.DataFrame, variable: str, scale: str) -> AnalysisRun:
    """Single-variable summary + chart (classic ``analyze_variable``)."""
    if variable not in df.columns:
        raise ValueError(f"Unknown variable: {variable}")
    if looks_like_identifier(variable) or scale == "id":
        raise ValueError("An identifier is not a research measurement.")
    if scale not in ("scale", "nominal", "ordinal"):
        raise ValueError("Confirm the measurement scale before analysis.")
    values = df[variable]
    missing = int(values.isna().sum())
    png, draw = _drawn(make_descriptive_chart, values, scale)
    # Stage 36 (spec §8): the numbers also come as a structured result, so
    # the evidence table shows N, missing, M, SD, median, IQR, min and max
    # instead of "Not captured".
    structured = (describe_quantitative(values, variable) if scale == "scale"
                  else describe_categorical(values, variable, scale))

    def write() -> AnalysisRun:
        if scale == "scale":
            numeric = pd.to_numeric(values, errors="coerce").dropna()
            std = f"{numeric.std():.2f}" if len(numeric) > 1 else "N/A"
            text = (
                f"{variable} | N = {len(numeric)} | Missing = {missing}\n"
                f"Mean = {numeric.mean():.2f} | Median = {numeric.median():.2f}\n"
                f"SD = {std} | Min = {numeric.min():.2f} | "
                f"Max = {numeric.max():.2f}"
            )
            guide = (
                "Interpretation: these numbers describe the loaded sample only. "
                "The histogram shows the observed distribution; it does not "
                "prove normality or population-level conclusions."
            )
        else:
            counts = (
                values.astype("string").fillna("(missing)").value_counts().head(15)
            )
            lines = [f"{variable} | {scale} | Missing = {missing}"]
            lines += [f"{label}: {count}" for label, count in counts.items()]
            if values.nunique(dropna=False) > 15:
                lines.append("Showing only 15 most common categories.")
            text = "\n".join(lines)
            guide = (
                "Interpretation: the bars show response frequencies, not "
                "evidence of differences between groups. For ordinal data, "
                "response order matters; for nominal data, categories have no "
                "natural numeric distance."
            )
        return AnalysisRun(
            "descriptive", f"Descriptive: {variable}", text + "\n\n" + guide, png,
            result=structured, summary=text, guide=guide,
            inputs={"variable": variable, "scale": scale},
            draw=draw,
        )

    return _written(write)


def run_explore(df: pd.DataFrame, variable: str, group: str | None = None) -> AnalysisRun:
    investigation = explore_quantitative(df, variable, group)
    png, draw = _drawn(make_explore_chart, investigation)

    def write() -> AnalysisRun:
        report = format_explore_report(investigation)
        return AnalysisRun(
            "descriptive", f"Explore: {variable}", report, png, investigation,
            summary=report, inputs={"variable": variable, "group": group},
            draw=draw,
        )

    return _written(write)


# ------------------------------------------------------------- reliability
CONSTRUCT_MESSAGE = "Confirm common construct and consistent scoring direction first."


def run_alpha(df: pd.DataFrame, items: list[str], construct_confirmed: bool) -> AnalysisRun:
    if not construct_confirmed:
        raise ValueError(CONSTRUCT_MESSAGE)
    analysis = analyze_cronbach(df, list(items))
    png, draw = _drawn(make_reliability_chart, analysis)

    def write() -> AnalysisRun:
        text = apa_reliability_report(analysis)
        warnings = _join_warnings(analysis.warnings)
        return AnalysisRun(
            "reliability", "Cronbach alpha", text + "\n\n" + warnings, png, analysis,
            summary=text, guide=ALPHA_GUIDE, warnings=tuple(analysis.warnings),
            inputs={"items": list(items)},
            draw=draw,
            earlier=apa_reliability_report(replace(analysis, interval=None))
            + "\n\n" + warnings,
        )

    return _written(write)


def run_omega(df: pd.DataFrame, items: list[str], construct_confirmed: bool,
              ci_repetitions: int = 0) -> AnalysisRun:
    if not construct_confirmed:
        raise ValueError(
            "Confirm common construct and correctly keyed reverse "
            "scoring before computing omega."
        )
    result = analyze_omega(df, list(items))
    ci = None
    extra_warning = ""
    if int(ci_repetitions):
        try:
            ci = bootstrap_omega(df, list(items), int(ci_repetitions))
        except ValueError as bootstrap_error:
            extra_warning = "Bootstrap CI not available: " + str(bootstrap_error)
    png, draw = _drawn(make_omega_chart, result, ci)

    def write() -> AnalysisRun:
        report = format_omega_report(result, ci)
        if extra_warning:
            report += "\n\n" + extra_warning
        warnings = (*result.warnings, *([extra_warning] if extra_warning else []))
        table = ResultTable(
            "Item diagnostics",
            ("Item", "M", "SD", "Missing", "Unique", "Rest Pearson r",
             "Rest Spearman ρ", "Loading", "Uniqueness"),
            tuple(
                (item.name, f"{item.mean:.2f}", f"{item.sd:.2f}", str(item.missing),
                 str(item.unique_answers), f"{item.corrected_item_rest_r:.2f}",
                 f"{item.rank_item_rest_r:.2f}", f"{item.standardized_loading:.2f}",
                 f"{item.uniqueness:.2f}")
                for item in result.diagnostics
            ),
        )
        return AnalysisRun(
            "reliability", "McDonald omega and item diagnostics", report, png, result,
            summary=omega_summary(result, ci), warnings=tuple(warnings), tables=(table,),
            inputs={"items": list(items), "ci_repetitions": int(ci_repetitions)},
            draw=draw,
        )

    return _written(write)


def _item_report(result) -> str:
    """The report text of the item diagnostics, from the result's own values."""
    lines = ["Scale quality: internal consistency and item diagnostics (Stage 36.3)",
             f"Items: k = {len(result.items)} ({', '.join(result.items)}); complete cases "
             f"n = {result.n_complete} of {result.n_total} (listwise).",
             # ci_text() names its level itself ("95% CI [.., ..]").
             f"Cronbach’s α = {result.alpha.text()}"
             + (f", {result.alpha.ci_text()}" if result.alpha.ci_text() else "")
             + (f" — {result.alpha.note}" if result.alpha.note and not result.alpha.ok else ""),
             f"McDonald’s ω (one factor) = {result.omega.text()}"
             + (f", {result.omega.ci_text()}" if result.omega.ci_text() else "")
             + (f" — {result.omega.note}" if result.omega.note and not result.omega.ok else ""),
             "Model assumptions for ω: "
             + "; ".join(a.rstrip(".") for a in result.omega_assumptions) + "."]
    if result.flagged_reverse:
        lines.append("Possibly reverse-keyed and not recoded (check the scoring key; nothing "
                     "was recoded): " + ", ".join(result.flagged_reverse) + ".")
    if result.reverse_keyed:
        lines.append(f"Reverse-keyed items from {result.reverse_source or 'a confirmed definition'}: "
                     + ", ".join(result.reverse_keyed) + ".")
    # The result's notes say which codes floor and ceiling use, and how they
    # were found; the line is not written a second time here.
    lines += [f"Warning: {warning}" for warning in result.warnings]
    lines += list(result.notes)
    return "\n".join(lines)


def run_item_diagnostics(df: pd.DataFrame, items: list[str], construct_confirmed: bool, *,
                         resamples: int = 300, reverse_keyed=(), reverse_source: str = "",
                         items_confirmed: bool = False) -> AnalysisRun:
    """α, ω and every item's statistics in one result (Stage 36.3, spec §7).

    Nothing is recoded or deleted; possible reverse keying is flagged."""
    if not construct_confirmed:
        raise ValueError("Confirm that the items are meant to measure one construct first.")
    import warnings as _warnings

    from item_diagnostics import diagnose_items, make_item_diagnostics_chart

    with _warnings.catch_warnings():
        _warnings.simplefilter("ignore")      # library chatter; ours are in the result
        result = diagnose_items(df, list(items), reverse_keyed=tuple(reverse_keyed),
                                reverse_source=reverse_source, resamples=int(resamples),
                                items_confirmed=bool(items_confirmed))
        png, draw = _drawn(make_item_diagnostics_chart, result)

    def write() -> AnalysisRun:
        table = result.table()
        summary = (f"Cronbach’s α = {result.alpha.text()}; McDonald’s ω = {result.omega.text()}; "
                   f"k = {len(result.items)}, n = {result.n_complete}.")
        return AnalysisRun(
            "reliability", "Scale quality: α, ω and item diagnostics", _item_report(result), png,
            result, summary=summary, warnings=tuple(result.warnings),
            earlier=_item_report(replace(result, alpha=replace(result.alpha, ci_exact=None))),
            tables=(ResultTable(table.title, tuple(table.columns),
                                tuple(tuple(row) for row in table.rows)),),
            inputs={"items": list(items), "resamples": int(resamples),
                    "reverse_keyed": list(reverse_keyed), "items_confirmed": bool(items_confirmed)},
            draw=draw,
        )

    return _written(write)


def run_factor(df: pd.DataFrame, items: list[str], method: str, count: int,
               rotation: str, confirmed: bool) -> AnalysisRun:
    found = analyze_factor_exploration(
        df, list(items), method, int(count), rotation, bool(confirmed),
    )
    png, draw = _drawn(make_factor_chart, found)

    def write() -> AnalysisRun:
        result = as_written(found)
        report = format_factor_report(result)
        columns = (
            "Variable",
            *[f"{'PC' if result.method == 'pca' else 'F'}{j + 1}"
              for j in range(result.n_components)],
            "Uniqueness" if result.uniqueness is not None else "Item KMO",
        )
        extras = result.uniqueness if result.uniqueness is not None else result.item_kmo
        table = ResultTable(
            "Component / factor loading matrix", columns,
            tuple(
                (name, *[cell(x, sign="+") for x in result.loadings[j, :]], cell(extras[j]))
                for j, name in enumerate(result.items)
            ),
        )
        return AnalysisRun(
            "factor", "Exploratory PCA / EFA", report, png, result,
            summary=factor_main(result), warnings=tuple(result.warnings), tables=(table,),
            inputs={"items": list(items), "method": method, "count": int(count),
                    "rotation": rotation},
            draw=draw,
        )

    return _written(write)


# ----------------------------------------------------------- relationships
def run_correlation(df: pd.DataFrame, x: str, y: str, method: str, scale_x: str,
                    scale_y: str, confirmed: bool) -> AnalysisRun:
    analysis = analyze_correlation(df, x, y, method, scale_x, scale_y, bool(confirmed))
    png, draw = _drawn(make_correlation_chart, analysis)

    def write() -> AnalysisRun:
        text = format_correlation_report(analysis)
        warnings = _join_warnings(analysis.warnings)
        return AnalysisRun(
            "correlation", "Bivariate correlation", text + "\n\n" + warnings, png, analysis,
            summary=text, warnings=tuple(analysis.warnings),
            inputs={"x": x, "y": y, "method": method, "scale_x": scale_x, "scale_y": scale_y},
            draw=draw,
        )

    return _written(write)


def run_matrix(df: pd.DataFrame, items: list[str], method: str, confirmed: bool) -> AnalysisRun:
    analysis = analyze_correlation_matrix(df, list(items), method, bool(confirmed))
    png, draw = _drawn(make_correlation_matrix_chart, analysis)

    def write() -> AnalysisRun:
        label = "Pearson’s r" if analysis.method == "pearson" else "Spearman’s ρ"
        text = (
            f"Exploratory {label} matrix with {len(analysis.names)} variables.\n"
            "Each cell shows a coefficient and its pairwise-complete N.\n"
            "No significance tests or p-values are calculated for this matrix."
        )
        warnings = _join_warnings(analysis.warnings)
        rows = ["\t".join(["Variable", *analysis.names])]
        cells = []
        for name, row in zip(analysis.names, analysis.coefficients):
            values = [cell(value) if pd.notna(value) else "N/A" for value in row]
            rows.append("\t".join([name, *values]))
            cells.append((name, *values))
        table = ResultTable("Correlation matrix", ("Variable", *analysis.names), tuple(cells))
        return AnalysisRun(
            "matrix", "Exploratory correlation matrix",
            text + "\n\n" + "\n".join(rows) + "\n\n" + warnings, png, analysis,
            summary=text, warnings=tuple(analysis.warnings), tables=(table,),
            inputs={"items": list(items), "method": method},
            draw=draw,
        )

    return _written(write)


def _table_report(result, lines=()) -> str:
    table, *others = result.tables
    rows = ["\t".join(table.columns)] + ["\t".join(row) for row in table.rows]
    for other in others:
        rows += ["", other.title, "\t".join(other.columns), *("\t".join(row) for row in other.rows)]
    return "\n".join([result.title, *lines, "", *rows, "", *result.warnings])


def run_descriptives_many(df: pd.DataFrame, variables: list[str]) -> AnalysisRun:
    """Stage 37 (Fable review §4 item 5): one table of descriptives for many
    variables (variable_tables.describe_many)."""
    from variable_tables import describe_many

    result = describe_many(df, list(variables))

    def write() -> AnalysisRun:
        table = result.tables[0]
        return AnalysisRun(
            "descriptive", result.title, _table_report(result), None, result,
            summary=result.title, warnings=tuple(result.warnings),
            tables=(ResultTable(table.title, table.columns, table.rows),),
            inputs={"variables": list(variables)})

    return _written(write)


def run_correlation_table(df: pd.DataFrame, items: list[str], method: str, adjust: str,
                          pearson_confirmed: bool, missing: str = "pairwise") -> AnalysisRun:
    """Stage 37 (Fable review §4 item 5): every pair of the variables, with N,
    95% CI and p adjusted as one family, and n, M and SD of each variable
    (variable_tables.correlation_table)."""
    from variable_tables import before_d55, correlation_table

    result = correlation_table(df, list(items), method=method, adjust=adjust,
                               pearson_confirmed=pearson_confirmed, missing=missing)
    return _written(partial(_pairs_written, result, list(items)),
                    partial(_pairs_written, before_d55(result), list(items))
                    if missing == "pairwise" else None)


def _pairs_written(result, items: list[str]) -> AnalysisRun:
    from multiple_comparisons import INDIVIDUAL
    from variable_tables import COLUMNS_BEFORE_D41, before_d55

    table, given = result.tables[0], result.inputs
    before = _table_report(before_d55(result)) if given.get("missing") != "listwise" else ""
    return AnalysisRun(
        "batch_correlation", result.title, _table_report(result), None, result,
        summary=result.title, guide="\n".join(result.warnings),
        warnings=tuple(result.warnings),
        earlier=before.replace("\t".join(table.columns), "\t".join(COLUMNS_BEFORE_D41))
        .replace(f"; {INDIVIDUAL}.", "."),
        tables=tuple(ResultTable(x.title, x.columns, x.rows) for x in result.tables),
        inputs={"items": items, "method": given["method"], "adjust": given["adjust"],
                **({"missing": given["missing"]} if "missing" in given else {}),
                "seed": given["seed"], "resamples": given["resamples"]})


def _structured(section: str, result, sentences, draw=None, png: bytes | None = None,
                **inputs) -> AnalysisRun:
    """A run of a result that has its tables, notes and numbers in itself
    (docs D42, D55); ``sentences`` say it in words."""
    said = sentences(result)
    lines: list[str] = []
    for table in result.tables:
        lines += [table.title, " | ".join(table.columns),
                  *(" | ".join(row) for row in table.rows), ""]
    report = "\n".join([*lines, "Interpretation:", *said, "", "Notes:", *result.warnings])
    return AnalysisRun(
        section, result.title, report, png, result, summary="\n".join(said),
        interpretation="\n".join(said), guide="\n".join(result.warnings),
        warnings=tuple(result.warnings),
        tables=tuple(ResultTable(t.title, t.columns, t.rows) for t in result.tables),
        inputs=inputs, draw=draw)


# ------------------------------------------- the essential methods (docs D55)
def run_one_sample(df: pd.DataFrame, variable: str, *, method: str, reference, scale: str,
                   alternative: str = "two-sided", confirmed: bool = False) -> AnalysisRun:
    """One variable against a value that the researcher names."""
    from essential_charts import make_one_sample_chart
    from one_sample import analyze, sentences

    if reference is None:
        raise ValueError("Enter the reference value as a number.")
    result = analyze(df, variable, method=method, reference=reference, scale=scale,
                     alternative=alternative, assumptions_confirmed=confirmed)
    values = pd.to_numeric(df[variable], errors="coerce").dropna().to_numpy(dtype=float)
    png, draw = _drawn(make_one_sample_chart, result, values)
    return _written(partial(_structured, "one_sample", result, sentences, draw, png,
                            variable=variable, method=method, reference=reference,
                            alternative=alternative))


def run_one_proportion(df: pd.DataFrame, variable: str, category: str, *, reference=None,
                       alternative: str = "two-sided", labels: dict | None = None,
                       confirmed: bool = False) -> AnalysisRun:
    """The share of one category, and against a percentage that is known."""
    from categorical_tests import one_proportion, sentences
    from essential_charts import make_shares_chart

    result = one_proportion(df, variable, category, reference=reference, alternative=alternative,
                            labels=labels, confirmed=confirmed)
    png, draw = _drawn(make_shares_chart, result)
    return _written(partial(_structured, "one_proportion", result, sentences, draw, png,
                            variable=variable, category=category, reference=reference,
                            alternative=alternative))


def run_two_proportions(df: pd.DataFrame, group: str, outcome: str, category: str, *,
                        test: str = "fisher", alternative: str = "two-sided",
                        group_names: dict | None = None, outcome_names: dict | None = None,
                        confirmed: bool = False) -> AnalysisRun:
    """The share of one category in two groups of different people."""
    from categorical_tests import sentences, two_proportions
    from essential_charts import make_shares_chart

    result = two_proportions(df, group, outcome, category, test=test, alternative=alternative,
                             group_names=group_names, outcome_names=outcome_names,
                             confirmed=confirmed)
    png, draw = _drawn(make_shares_chart, result)
    return _written(partial(_structured, "two_proportions", result, sentences, draw, png,
                            group=group, outcome=outcome, category=category, test=test,
                            alternative=alternative))


def run_mcnemar(df: pd.DataFrame, before: str, after: str, category: str, *, test: str = "exact",
                alternative: str = "two-sided", labels: dict | None = None,
                same_people: bool = False) -> AnalysisRun:
    """The share of one category in the same people at two times."""
    from categorical_tests import mcnemar, sentences
    from essential_charts import make_shares_chart

    result = mcnemar(df, before, after, category, test=test, alternative=alternative, labels=labels,
                     same_people=same_people)
    png, draw = _drawn(make_shares_chart, result)
    return _written(partial(_structured, "mcnemar", result, sentences, draw, png, before=before,
                            after=after, category=category, test=test, alternative=alternative))


def run_goodness_of_fit(df: pd.DataFrame, variable: str, expected, *, p_value: str = "asymptotic",
                        labels: dict | None = None, confirmed: bool = False) -> AnalysisRun:
    """A distribution against the one that the researcher expects."""
    from categorical_tests import goodness_of_fit, sentences
    from essential_charts import make_fit_chart

    result = goodness_of_fit(df, variable, expected, p_value=p_value, labels=labels,
                             confirmed=confirmed)
    png, draw = _drawn(make_fit_chart, result)
    return _written(partial(_structured, "goodness_of_fit", result, sentences, draw, png,
                            variable=variable, expected=result.inputs["expected"], p_value=p_value))


def run_partial_correlation(df: pd.DataFrame, x: str, others: list[str], controls: list[str], *,
                            method: str = "pearson", adjust: str = "holm",
                            assumptions_confirmed: bool = False,
                            controls_confirmed: bool = False) -> AnalysisRun:
    """A correlation, or several, with control variables held constant."""
    from essential_charts import make_partial_forest, make_partial_scatter
    from partial_correlation import analyze, left_over, sentences

    result = analyze(df, x, others, controls, method=method, adjust=adjust,
                     assumptions_confirmed=assumptions_confirmed,
                     controls_confirmed=controls_confirmed)
    if len(others) == 1:
        png, draw = _drawn(make_partial_scatter, result,
                           left_over(df, x, others[0], controls, method))
    else:
        png, draw = _drawn(make_partial_forest, result)
    return _written(partial(_structured, "partial_correlation", result, sentences, draw, png, x=x,
                            others=list(others), controls=list(controls), method=method,
                            adjust=adjust))


def run_logistic_model(df: pd.DataFrame, outcome: str, event: str, *, predictors=(), factors=(),
                       references: dict | None = None, product=None, compare: str | None = None,
                       weights: str = "", adjust: str = "holm", labels: dict | None = None,
                       centre: bool = False, confirmed: bool = False) -> AnalysisRun:
    """Logistic regression with categorical predictors against reference
    categories that the researcher names (docs D55C)."""
    from logistic_model import analyze, sentences
    from model_charts import make_logistic_model_chart

    result = analyze(df, outcome, event, predictors=predictors, factors=factors,
                     references=references, product=product, compare=compare, weights=weights,
                     adjust=adjust, labels=labels, centre=centre, confirmed=confirmed)
    png, draw = _drawn(make_logistic_model_chart, result)
    return _written(partial(_structured, "logistic_model", result, sentences, draw, png,
                            outcome=outcome, event=event, predictors=list(predictors),
                            factors=list(factors), references=dict(result.inputs["references"]),
                            product=list(product or ()), compare=compare or "", weights=weights,
                            adjust=adjust, centre=centre))


def run_factorial(df: pd.DataFrame, outcome: str, a: str, b: str, *, squares: str,
                  compare: str = "none", focus: str | None = None, weights: str = "",
                  adjust: str = "holm", labels: dict | None = None, confirmed: bool = False
                  ) -> AnalysisRun:
    """Two-way ANOVA with the sums of squares that the researcher chose (docs D55C)."""
    from factorial_anova import analyze, sentences
    from model_charts import make_factorial_chart

    result = analyze(df, outcome, a, b, squares=squares, compare=compare, focus=focus,
                     weights=weights, adjust=adjust, labels=labels, confirmed=confirmed)
    png, draw = _drawn(make_factorial_chart, result)
    return _written(partial(_structured, "factorial", result, sentences, draw, png, outcome=outcome,
                            a=a, b=b, squares=squares, compare=compare, focus=focus or "",
                            weights=weights, adjust=adjust))


def run_multiple_response(df: pd.DataFrame, definition, *, base: str = "answered",
                          order: str = "listed", group: str | None = None,
                          labels: dict | None = None, confirmed: bool = False,
                          compare: str = "none", adjust: str = "holm") -> AnalysisRun:
    """The answers to a question that allows several (docs D42): ``definition``
    is a ``response_sets.ResponseSet`` that the researcher has confirmed.
    ``group``: a column whose codes (named by ``labels``) divide the people;
    ``compare``: test the groups as well (docs D55)."""
    from response_charts import make_response_chart
    from response_sets import analyze, interpretation

    if not confirmed:
        raise ValueError("Confirm that these columns are the answers to one question first.")
    result = analyze(df, definition, base=base, order=order, group=group, labels=labels,
                     compare=compare, adjust=adjust)
    png, draw = _drawn(make_response_chart, result)
    return _written(partial(
        _structured, "multiple_response", result, interpretation, draw, png,
        question=definition.label, columns=list(definition.columns), base=base, order=order,
        **({"group": group} if group else {}),
        **({"compare": compare, "adjust": adjust} if compare != "none" else {})))


def run_chi_square(df: pd.DataFrame, a: str, b: str, confirmed: bool) -> AnalysisRun:
    analysis = analyze_chi_square(df, a, b, bool(confirmed))
    png, draw = _drawn(make_chi_square_chart, analysis)

    def write(analysis=analysis) -> AnalysisRun:
        report = format_chi_square_report(analysis)
        return AnalysisRun(
            "chi", "Chi-square independence",
            report + "\n\n" + _join_warnings(analysis.warnings), png, analysis,
            summary=summarize_chi_square(analysis),
            interpretation=interpret_chi_square(analysis),
            warnings=tuple(analysis.warnings), inputs={"a": a, "b": b},
            draw=draw,
        )

    return _written(write, partial(write, without_interval(analysis)))


# ------------------------------------------------------- group differences
def run_groups(df: pd.DataFrame, group: str, outcome: str, method: str, scale: str,
               independent: bool, assumptions: bool) -> AnalysisRun:
    comparison = compare_independent_groups(
        df, group, outcome, method, scale, bool(independent), bool(assumptions),
    )
    png, draw = _drawn(make_group_comparison_chart, comparison)

    def write(comparison=comparison) -> AnalysisRun:
        text = format_group_comparison(comparison)
        return AnalysisRun(
            "groups", "Independent-group comparison",
            text + "\n\n" + _join_warnings(comparison.warnings), png, comparison,
            summary=text, warnings=tuple(comparison.warnings),
            inputs={"group": group, "outcome": outcome, "method": method, "scale": scale},
            draw=draw,
        )

    return _written(write, partial(write, without_interval(comparison)))


def run_paired(df: pd.DataFrame, before: str, after: str, method: str, scale: str,
               same_people: bool, assumptions: bool) -> AnalysisRun:
    analysis = analyze_paired(
        df, before, after, method, scale, bool(same_people), bool(assumptions),
    )
    png, draw = _drawn(make_paired_chart, analysis)

    def write(analysis=analysis) -> AnalysisRun:
        report = format_paired_report(analysis)
        return AnalysisRun(
            "paired", "Paired comparison",
            report + "\n\n" + _join_warnings(analysis.warnings), png, analysis,
            summary=paired_main_result(analysis),
            descriptives=paired_descriptives(analysis),
            interpretation=paired_interpretation(analysis),
            warnings=tuple(analysis.warnings),
            inputs={"before": before, "after": after, "method": method, "scale": scale},
            draw=draw,
        )

    return _written(write, partial(write, without_interval(analysis)))


def run_omnibus(df: pd.DataFrame, group: str, outcome: str, method: str, scale: str,
                independent: bool, assumptions: bool) -> AnalysisRun:
    analysis = analyze_omnibus(
        df, group, outcome, method, scale, bool(independent), bool(assumptions),
    )
    png, draw = _drawn(make_omnibus_chart, analysis)

    def write(analysis=analysis) -> AnalysisRun:
        report = format_omnibus_report(analysis)
        return AnalysisRun(
            "omnibus", "ANOVA / Kruskal–Wallis",
            report + "\n\n" + _join_warnings(analysis.warnings), png, analysis,
            summary=format_omnibus_summary(analysis),
            interpretation=interpret_omnibus(analysis),
            warnings=tuple(analysis.warnings),
            inputs={"group": group, "outcome": outcome, "method": method, "scale": scale},
            draw=draw,
        )

    return _written(write, partial(write, without_interval(analysis)))


def run_posthoc(omnibus: AnalysisRun) -> AnalysisRun:
    """Pairwise follow-up of a completed omnibus run (classic composition)."""
    if omnibus.section != "omnibus" or omnibus.result is None:
        raise ValueError("Run the omnibus test first.")
    comparisons, before = analyze_posthoc(omnibus.result), omnibus.as_before()

    def write(omnibus=omnibus) -> AnalysisRun:
        first = omnibus.with_decimals(wanted())
        text_report = format_posthoc_report(comparisons)
        if comparisons.omnibus_method == "kruskal":
            columns = ("Pair", "Rank diff.", "z", "p adj.", "Sig.")
            rows = tuple(
                (f"{p.first} - {p.second}", f"{p.estimate:+.2f}", f"{p.statistic:.2f}",
                 _p_cell(p.p_adjusted), "Yes" if p.p_adjusted < 0.05 else "No")
                for p in comparisons.pairs
            )
        else:
            columns = ("Pair", "Mean diff.", "95% simultaneous CI", "p adj.", "Sig.")
            rows = tuple(
                (f"{p.first} - {p.second}", f"{p.estimate:+.2f}",
                 f"[{p.ci_low:.2f}, {p.ci_high:.2f}]", _p_cell(p.p_adjusted),
                 "Yes" if p.p_adjusted < 0.05 else "No")
                for p in comparisons.pairs
            )
        report = (
            format_omnibus_report(omnibus.result)
            + "\n\n" + text_report
            + "\n\nAssumptions and limitations:\n"
            + "\n".join(comparisons.warnings)
        )
        summary = (
            f"{comparisons.method}: "
            f"{sum(p.p_adjusted < 0.05 for p in comparisons.pairs)} of "
            f"{len(comparisons.pairs)} pairs have adjusted p < .05."
        )
        return AnalysisRun(
            "omnibus", "ANOVA / Kruskal–Wallis with post-hoc", report, first.png,
            first.result, summary=first.summary + "\n" + summary,
            interpretation=first.interpretation,
            warnings=(*first.warnings, *comparisons.warnings),
            tables=(ResultTable("Post-hoc pairwise comparisons", columns, rows),),
            inputs={**first.inputs, "posthoc": comparisons.method},
            draw=first.draw,
        )

    return _written(write, None if before is None else partial(write, before))


def run_repeated(df: pd.DataFrame, items: list[str], method: str, scale: str,
                 same_people: bool, assumptions: bool) -> AnalysisRun:
    result = analyze_repeated(
        df, list(items), method, scale, bool(same_people), bool(assumptions),
    )
    png, draw = _drawn(make_repeated_chart, result)

    def write() -> AnalysisRun:
        report = format_repeated_report(result)
        table = ResultTable(
            "Holm-adjusted pairwise comparisons",
            ("Pair", "Change", "Statistic", "p (Holm)", "Sig."),
            tuple(
                (f"{pair.before} → {pair.after}", f"{pair.estimate:+.2f}",
                 f"{pair.statistic:.2f}" if pair.statistic is not None else "N/A",
                 _p_cell(pair.p_holm),
                 "Yes" if pair.p_holm < .05 else "No")
                for pair in result.pairs
            ),
        )
        return AnalysisRun(
            "repeated", "Repeated measurements", report, png, result,
            earlier=report.replace(" | Unadjusted p | ", " | Raw p | "),
            summary=repeated_main(result), interpretation=repeated_brief(result),
            warnings=tuple(result.warnings), tables=(table,),
            inputs={"items": list(items), "method": method, "scale": scale},
            draw=draw,
        )

    return _written(write)


# ------------------------------------------------------------------ models
def run_regression(df: pd.DataFrame, outcome: str, predictors: list[str],
                   confirmed: bool, hc3: bool = False) -> AnalysisRun:
    chosen = [name for name in predictors if name != outcome]
    result = analyze_regression(df, outcome, chosen, bool(confirmed), bool(hc3))
    png, draw = _drawn(make_regression_chart, result)

    def write() -> AnalysisRun:
        report = format_regression_report(result)
        summary = (
            f"N = {result.n_complete} | R² = {size(result.r_squared)} | "
            f"Adjusted R² = {size(result.adjusted_r_squared)}\n"
            f"F({result.model_df}, {result.residual_df}) = "
            f"{result.f_value:.2f}, {apa_p_value(result.f_p)}"
        )
        return AnalysisRun(
            "regression", "Linear regression", report, png, result,
            summary=summary, interpretation=regression_brief(result),
            warnings=tuple(result.warnings),
            inputs={"outcome": outcome, "predictors": chosen, "hc3": bool(hc3)},
            draw=draw,
        )

    return _written(write)


def run_logistic(df: pd.DataFrame, outcome: str, predictors: list[str],
                 confirmed: bool) -> AnalysisRun:
    chosen = [name for name in predictors if name != outcome]
    result = binary_logistic_regression(df, outcome, chosen, bool(confirmed))
    png, draw = _drawn(make_logistic_chart, result)

    def write() -> AnalysisRun:
        report = format_logistic_report(result)
        table = ResultTable(
            "Odds ratios and 95% confidence intervals",
            ("Variable", "B", "OR", "OR 95% CI", "p"),
            tuple(
                (c.name, number(c.b, sign="+"), number(c.odds_ratio),
                 f"[{number(c.or_low)}, {number(c.or_high)}]", apa_p_value(c.p))
                for c in result.coefficients
            ),
        )
        return AnalysisRun(
            "logistic", "Binary logistic regression", report, png, result,
            summary=logistic_main(result), interpretation=logistic_brief(result),
            warnings=tuple(result.warnings), tables=(table,),
            inputs={"outcome": outcome, "predictors": chosen},
            draw=draw,
        )

    return _written(write)


def run_ancova(df: pd.DataFrame, outcome: str, group: str, covariates: list[str],
               mode: str, confirmed: bool) -> AnalysisRun:
    result = analyze_ancova(df, outcome, group, list(covariates), mode, bool(confirmed))
    png, draw = _drawn(make_ancova_chart, result)

    def write() -> AnalysisRun:
        report = format_ancova_report(result)
        means = ResultTable(
            "Adjusted group means at covariate reference",
            ("Group", "N", "Raw mean", "Adjusted mean", "Individual 95% CI"),
            tuple(
                (g.label, str(g.n), f"{g.raw_mean:.2f}", f"{g.adjusted_mean:.2f}",
                 f"[{g.ci_low:.2f}, {g.ci_high:.2f}]")
                for g in result.groups
            ),
        )
        pairs = ResultTable(
            "Holm-adjusted group comparisons",
            ("Pair", "Adjusted diff.", "t", "Holm p", "Sig."),
            tuple(
                (f"{p.first} → {p.second}", f"{p.difference:+.2f}", f"{p.t:.2f}",
                 apa_p_value(p.p_holm), "Yes" if p.p_holm < .05 else "No")
                for p in result.pairs
            ),
        )
        return AnalysisRun(
            "ancova", "ANCOVA / General Linear Model", report, png, result,
            earlier=report.replace(" | Unadjusted p | ", " | Raw p | "),
            summary=ancova_main(result), interpretation=ancova_brief(result),
            warnings=tuple(result.warnings), tables=(means, pairs),
            inputs={"outcome": outcome, "group": group, "covariates": list(covariates),
                    "mode": mode},
            draw=draw,
        )

    return _written(write)


# ------------------------------------------------------------ Stage 36 batches
def _family_report(table, interpretation, method_lines, warnings, extra=()) -> str:
    lines = [table.title, "", " | ".join(table.columns)]
    lines += [" | ".join(row) for row in table.rows]
    for more in extra:
        lines += ["", more.title, " | ".join(more.columns), *(" | ".join(r) for r in more.rows)]
    lines += ["", "Interpretation:", *interpretation, "", "Methods:", *method_lines, "",
              "Notes:", *warnings]
    return "\n".join(lines)


def run_batch_correlation(df: pd.DataFrame, focal: str, others: list[str], method: str,
                          adjust: str = "holm", spearman_p: str = "permutation",
                          pearson_confirmed: bool = False, language: str = "en") -> AnalysisRun:
    """One variable against several (Stage 36, spec §4–5)."""
    from batch_charts import correlation_forest
    from batch_correlation import correlate_many
    from multiple_comparisons import INDIVIDUAL

    family = correlate_many(df, focal, list(others), method=method, adjust=adjust,
                            spearman_p=spearman_p,
                            pearson_assumptions_confirmed=pearson_confirmed)
    png, draw = _drawn(correlation_forest, family)

    def write() -> AnalysisRun:
        table = family.table()
        first = next((row for row in family.rows if row.status == "ok"), None)
        method_lines = [f"Coefficient: {family.method_label}; complete pairs per pair (N per row)."]
        if first is not None:
            method_lines += [f"p-values: {first.p_method}.",
                             f"Intervals: {first.ci_method}; {INDIVIDUAL}."]
        method_lines.append(f"Adjustment: {family.adjustment_text}; {family.family_size} tests.")
        if family.magnitude_rule != "none" and family.method != "kendall":
            from batch_correlation import MAGNITUDE_RULES

            method_lines.append(f"Magnitude labels: {MAGNITUDE_RULES[family.magnitude_rule][0]}.")
        interpretation = family.interpretation(language)
        report = _family_report(table, interpretation, method_lines, family.warnings)
        earlier = _family_report(family.table(before_d41=True),
                                 family.interpretation(language, before_d41=True), method_lines,
                                 family.warnings).replace(f"; {INDIVIDUAL}.", ".")
        return AnalysisRun(
            "batch_correlation", table.title, report, png, result=family, earlier=earlier,
            summary="\n".join(interpretation), interpretation="\n".join(interpretation),
            guide="\n".join(method_lines), warnings=tuple(family.warnings),
            tables=(ResultTable(table.title, table.columns, table.rows),),
            inputs={"focal": focal, "others": list(others), "method": method, "adjust": adjust,
                    "spearman_p": spearman_p, "seed": family.seed, "resamples": family.resamples},
            draw=draw)

    return _written(write)


def run_batch_groups(df: pd.DataFrame, group: str, outcomes: list[str], *, scale: str,
                     two_group_method: str = "mannwhitney", adjust: str = "holm",
                     assumptions_confirmed: bool = False, language: str = "en") -> AnalysisRun:
    """The same groups compared on several outcomes (Stage 36, spec §6):
    Kruskal–Wallis for 3–8 groups, a two-group test for 2 groups."""
    from batch_charts import group_boxplots
    from batch_groups import compare_many, compare_two_many, group_sizes

    count = len(group_sizes(df, group))
    if count == 2:
        family = compare_two_many(df, group, list(outcomes), method=two_group_method,
                                  scale=scale, adjust=adjust,
                                  assumptions_confirmed=assumptions_confirmed)
        first = next((row for row in family.rows if row.status == "ok"), None)
        method_lines = [f"Test: {first.p_method if first else two_group_method}.",
                        f"Effect size: {first.effect_name if first else ''}."]
    else:
        family = compare_many(df, group, list(outcomes), adjust=adjust)
        first = next((row for row in family.rows if row.status == "ok"), None)
        method_lines = ["Test: Kruskal–Wallis H, tie-corrected.",
                        "Effect sizes: η²_H = (H − k + 1)/(N − k), truncated at 0; "
                        "ε²_R = H/(N − 1).",
                        "Pairwise: Dunn z tests with Holm adjustment within each outcome, "
                        "shown for the outcomes whose Kruskal–Wallis test is significant after "
                        "the adjustment across outcomes."]
        if first is not None:
            method_lines.insert(1, f"p-values: {first.p_method}.")
    method_lines.append(f"Adjustment across outcomes: {family.adjustment_text}; "
                        f"{family.family_size} tests.")
    from batch_groups import interpret_groups

    # Its own copy of the columns drawn, so that the table can change or go.
    png, draw = _drawn(group_boxplots, df[list(dict.fromkeys([group, *outcomes]))].copy(), family)

    def write(family=family) -> AnalysisRun:
        table = family.table()
        # Kruskal–Wallis: groups (n, median, mean rank) and Dunn's pairs follow
        # the omnibus table (review finding K5).
        several = hasattr(family, "tables")
        extra = family.tables()[1:] if several else ()
        interpretation = interpret_groups(family, language)
        report = _family_report(table, interpretation, method_lines, family.warnings, extra)
        d41 = family if several else family.without_intervals()
        before = d41.tables(before_d41=True) if several else (d41.table(before_d41=True),)
        return AnalysisRun(
            "batch_groups", table.title, report, png, result=family,
            earlier=_family_report(before[0], interpretation, method_lines, d41.warnings,
                                   before[1:]),
            summary="\n".join(interpretation), interpretation="\n".join(interpretation),
            guide="\n".join(method_lines), warnings=tuple(family.warnings),
            tables=tuple(ResultTable(t.title, t.columns, t.rows) for t in (table, *extra)),
            inputs={"group": group, "outcomes": list(outcomes), "adjust": adjust,
                    "two_group_method": two_group_method if count == 2 else None}, draw=draw)

    return _written(write, partial(write, family.without_intervals()) if count == 2 else None)


# ------------------------------------------------- Stage 37 (Issue #66): models
PROCESS_SECTIONS = {"4": "mediation", "1": "moderation", "7": "conditional_process",
                    "14": "conditional_process"}
PROCESS_TITLES = {"4": "Mediation (structure of PROCESS Model 4)",
                  "1": "Moderation (structure of PROCESS Model 1)",
                  "7": "Conditional process (structure of PROCESS Model 7)",
                  "14": "Conditional process (structure of PROCESS Model 14)"}


def run_process(df: pd.DataFrame, *, model: str, x: str, y: str, mediators=(), w=None,
                covariates=(), center: bool = False, hc3: bool = False,
                resamples: int = 5000, seed: int | None = None, sensitivity: int = 0,
                language: str = "en") -> AnalysisRun:
    """A path model the researcher specified (Models 1, 4, 7 and 14).

    The model number, the mediators and the moderated path come from the
    caller; nothing is chosen here. Tables, the report, the summary, the
    interpretation and the methods text are in ``language`` (EN/LV/RU)."""
    from process_charts import make_process_chart
    from process_models import DEFAULT_SEED, ProcessSpec, fit_process, sensitivity_simulation
    from process_reporting import (format_process_report, methods_text, notes,
                                   process_interpretation, process_summary, process_tables)

    spec = ProcessSpec(str(model), x, y, tuple(mediators or ()), w or None,
                       tuple(covariates or ()), center=bool(center), hc3=bool(hc3),
                       resamples=int(resamples),
                       seed=DEFAULT_SEED if seed is None else int(seed))
    result = fit_process(df, spec)
    sensitivity_result = (sensitivity_simulation(result, replications=int(sensitivity))
                          if int(sensitivity) else None)
    png, draw = _drawn(make_process_chart, result)

    def write() -> AnalysisRun:
        report = format_process_report(result, sensitivity_result, language)
        tables = tuple(ResultTable(t.title, t.columns, t.rows)
                       for t in process_tables(result, language, sensitivity_result))
        interpretation = process_interpretation(result, language)
        inputs = {"model": spec.model, "x": x, "y": y, "mediators": list(spec.mediators),
                  "w": spec.w, "covariates": list(spec.covariates), "center": spec.center,
                  "hc3": spec.hc3, "missing": "listwise"}
        if result.bootstrap is not None:
            inputs.update(resamples=result.bootstrap.resamples, seed=result.bootstrap.seed,
                          valid_resamples=result.bootstrap.valid,
                          bootstrap_indices_sha256=result.bootstrap.indices_sha256)
        if sensitivity_result is not None:
            inputs.update(sensitivity_replications=sensitivity_result.replications,
                          sensitivity_seed=sensitivity_result.seed)
        return AnalysisRun(
            PROCESS_SECTIONS[spec.model], PROCESS_TITLES[spec.model], report, png, result,
            summary=process_summary(result, language), interpretation="\n".join(interpretation),
            guide=methods_text(result, language), warnings=tuple(notes(result, language)),
            tables=tables, inputs=inputs, draw=draw)

    return _written(write)


LINEAR_MODEL_MESSAGE = ("Review linearity, independence, outliers, the measurement level of "
                        "every predictor and the reference categories first.")


def run_linear_model(df: pd.DataFrame, outcome: str, predictors=(), factors=(), *,
                     product=None, reference: str = "first", center: bool = False,
                     hc3: bool = False, confirmed: bool = False) -> AnalysisRun:
    """OLS with quantitative predictors, dummy-coded categorical covariates
    (stated reference category) and an optional product term."""
    from linear_model import LinearSpec, fit_linear_model, format_linear_report, linear_tables
    from process_charts import make_linear_model_chart

    if not confirmed:
        raise ValueError(LINEAR_MODEL_MESSAGE)
    products = (tuple(product),) if product else ()
    result = fit_linear_model(df, LinearSpec(outcome, tuple(predictors or ()),
                                             tuple(factors or ()), reference=reference,
                                             products=products, center=bool(center),
                                             hc3=bool(hc3)))
    png, draw = _drawn(make_linear_model_chart, result)

    def write() -> AnalysisRun:
        summary = (f"N = {result.n} | R² = {size(result.r_squared)} | "
                   f"Adjusted R² = {size(result.adj_r_squared)}\n"
                   f"F({result.df_model}, {result.df_resid}) = {result.f_value:.2f}, "
                   f"{apa_p_value(result.f_p)}")
        references = "; ".join(f"{factor}: reference {category}"
                               for factor, category in result.references.items())
        interpretation = (
            f"The model is associated with {100 * result.r_squared:.1f}% of the variation of "
            f"{outcome} in this sample. Each coefficient is the difference in {outcome} for one "
            "unit of its predictor (or for a category against its reference category) with the "
            "other terms held constant; it is an association, not a causal effect."
            + (f" Dummy coding: {references}." if references else ""))
        return AnalysisRun(
            "linear_model", "Linear model with categorical covariates", format_linear_report(result),
            png, result, summary=summary, interpretation=interpretation,
            warnings=tuple(result.warnings),
            tables=tuple(ResultTable(t.title, t.columns, t.rows) for t in linear_tables(result)),
            inputs={"outcome": outcome, "predictors": list(predictors or ()),
                    "factors": list(factors or ()), "product": list(product or ()),
                    "reference": reference, "references": dict(result.references),
                    "center": bool(center), "hc3": bool(hc3), "missing": "listwise"}, draw=draw)

    return _written(write)
