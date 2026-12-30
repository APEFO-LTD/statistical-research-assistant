"""Evidence-first interpretation wizard: never infer statistics from prose.

The current analysis result object is the *only* source of numeric facts.
Method choice and assumption review are visible human decisions. If an
estimate/CI was not calculated, show that explicitly instead of inventing one.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from numbers import Integral, Real
import math
from typing import TYPE_CHECKING, Any

import decimals
from decimals import number, size
from multiple_comparisons import ADJUSTED, UNADJUSTED, p_heads
from statistical_guide import SCREEN_TERMS, SOURCES, TERMS

if TYPE_CHECKING:
    from result_language import Wording


@dataclass(frozen=True)
class MethodProfile:
    rationale: str
    assumptions: tuple[str, ...]
    limitation: str


METHOD_PROFILES: dict[str, MethodProfile] = {
    "descriptive": MethodProfile(
        "Describe the variable using its confirmed measurement level; descriptive "
        "plots and summaries do not test causal or group hypotheses.",
        ("Confirm categorical, ordinal, or quantitative scale",
         "Inspect missing values and outliers", "Check that any grouping is meaningful"),
        "A distribution alone cannot establish causation or representativeness."),
    "multiple_response": MethodProfile(
        "Count the answers to a question that allows several, with each answer's percentage of "
        "respondents and of responses.",
        ("Compare each column and its answer with the wording of the questionnaire",
         "Check what an empty row and a row of “not selected” mean in these data",
         "Check who was asked and who did not answer"),
        "The percentages describe the people in the base. The answers of one person are not "
        "independent, so ordinary tests of frequencies do not apply to them."),
    # docs D55: one sample against what is known, shares, and correlations with
    # control variables.
    "one_sample": MethodProfile(
        "Compare one variable with a value that is known from elsewhere. The t test is about the "
        "mean, the signed-rank test about symmetry around the value, the sign test about the median.",
        ("Confirm where the reference value comes from, and that it was chosen before the data "
         "were seen",
         "Inspect missing values and outliers",
         "Check that the chosen test answers the question: mean, symmetry around the value, or "
         "median"),
        "A difference from a reference value does not explain itself, and the comparison is only as "
        "good as the reference."),
    "one_proportion": MethodProfile(
        "Estimate the share of one category, and compare it with a percentage that is known from "
        "elsewhere, if there is one.",
        ("Confirm the category that is counted and what a missing answer means",
         "Confirm independent observations: one row for each person",
         "Confirm where a reference percentage comes from"),
        "The interval holds for a random sample; it does not correct for people who did not take "
        "part."),
    "goodness_of_fit": MethodProfile(
        "Compare the observed counts of the categories with the counts expected from shares that "
        "the researcher names.",
        ("Confirm where the expected shares come from: not from these data",
         "Confirm independent observations: one row for each person",
         "Check expected cell counts and sparse tables"),
        "The test is about the whole distribution; it does not say why a category differs."),
    "two_proportions": MethodProfile(
        "Compare the share of one category in two groups of different people.",
        ("Confirm independent participants and grouping",
         "Confirm the category that is counted and what a missing answer means",
         "Check expected cell counts and sparse tables"),
        "Differences do not automatically imply causal effects."),
    "mcnemar": MethodProfile(
        "Compare the share of a category in the same people at two times; only those who changed "
        "say anything about a change.",
        ("Verify subject-level matching and order of measurements",
         "Confirm the category that is counted and what a missing answer means",
         "Check missing pairs and unusual changes"),
        "Within-person changes alone do not prove an intervention effect."),
    "partial_correlation": MethodProfile(
        "Estimate the association of two variables that remains when control variables are held "
        "constant by linear regression.",
        ("Name the control variables from theory before seeing results, never by p-values",
         "Inspect linearity and outliers, also between the control variables and the others",
         "Check that no control variable is a consequence of both variables",
         "Check how incomplete pairs were handled"),
        "Holding variables constant statistically is not an experiment: other causes can remain."),
    "reliability": MethodProfile(
        "Estimate internal consistency for items intended to measure the same construct.",
        ("Confirm theoretical coherence and dimensionality of items",
         "Reverse-score keyed items before estimation",
         "Check missingness, sample size and factor-model assumptions"),
        "Alpha or omega cannot establish validity or test–retest reliability."),
    "factor": MethodProfile(
        "Explore covariance structure (EFA) or total-variance components (PCA); "
        "they answer different methodological questions.",
        ("Verify sample adequacy and factorability",
         "Review dimensionality, retention and rotation decisions",
         "Check measurement level, outliers and interpretation of factors"),
        "Exploratory loadings are not confirmation of a measurement model."),
    "correlation": MethodProfile(
        "Evaluate an association between two variables. Pearson addresses "
        "linearity; Spearman addresses rank-monotonic association.",
        ("Confirm measurement levels and independence",
         "Inspect scatterplot, outliers and linearity/monotonicity",
         "Check how incomplete pairs were handled"),
        "A correlation is not causal evidence."),
    "batch_correlation": MethodProfile(
        "Relate one variable to several others in one run; the pairs form one "
        "family of hypotheses with a stated multiple-comparison adjustment.",
        ("Confirm measurement levels and independence of observations",
         "Inspect each pair's scatterplot for outliers and non-monotonic patterns",
         "Report raw and adjusted p-values together with the family size"),
        "Correlations are not causal evidence, and a non-significant pair is not "
        "evidence of no association."),
    "batch_groups": MethodProfile(
        "Compare the same groups on several outcomes in one run; the outcomes form "
        "one family with a stated multiple-comparison adjustment.",
        ("Confirm independent groups and the outcome measurement levels",
         "Review group sizes: small or unequal groups limit the comparison",
         "Report raw and adjusted p-values and the effect-size definitions"),
        "Group differences do not establish causation; a non-significant outcome does "
        "not show that the groups are equal."),
    "matrix": MethodProfile(
        "Inspect several pairwise correlations with appropriate attention "
        "to multiple comparisons and changing pairwise sample sizes.",
        ("Review variable measurement levels",
         "Inspect missing data and pairwise sample sizes",
         "Account for multiple testing before confirmatory claims"),
        "A heatmap does not test causal structure."),
    "groups": MethodProfile(
        "Compare two independent groups with a test compatible with the outcome scale.",
        ("Confirm independent participants and grouping",
         "Review outcome scale, distributions and outliers",
         "Check missingness and variance assumptions where relevant"),
        "Differences do not automatically imply causal effects."),
    "paired": MethodProfile(
        "Compare two measurements from the same participants; independent "
        "samples require another analysis.",
        ("Verify subject-level matching and order of measurements",
         "Inspect paired differences and their distribution",
         "Check missing pairs and unusual changes"),
        "Within-person changes alone do not prove an intervention effect."),
    "chi": MethodProfile(
        "Test association between categorical variables using observed and "
        "expected cell counts.",
        ("Confirm nominal/ordinal categories and independent observations",
         "Check expected cell counts and sparse tables",
         "Consider exact tests when asymptotic assumptions fail"),
        "Statistical association is not causal evidence."),
    "omnibus": MethodProfile(
        "Compare three or more independent groups using ANOVA or a rank-based alternative.",
        ("Confirm independence and outcome scale",
         "Inspect group distributions and variance heterogeneity",
         "Define post-hoc comparison family and adjustment"),
        "An omnibus result does not identify which groups differ."),
    "regression": MethodProfile(
        "Estimate conditional associations between a continuous outcome "
        "and predictors with a linear model.",
        ("Inspect linearity, residual patterns and influential observations",
         "Check independence, multicollinearity and model specification",
         "Review heteroskedasticity and missing-data exclusions"),
        "In-sample explained variance does not imply external prediction or causality."),
    "logistic": MethodProfile(
        "Model conditional odds of an explicitly coded binary outcome.",
        ("Verify 0/1 outcome and events per predictor",
         "Inspect separation, influential cases and linearity in the logit",
         "Check calibration and external validation separately"),
        "Odds ratios are not risk ratios; in-sample ROC is not external validation."),
    # docs D55C.
    "logistic_model": MethodProfile(
        "Model the odds of an event that the researcher named with quantitative and categorical "
        "predictors, each category against a stated reference category.",
        ("Check that the event is the intended category and that every reference category suits the "
         "question",
         "Inspect whether quantitative predictors change the log odds along straight lines, and "
         "influential cases",
         "Check the number of people in the smaller category of the outcome for each column, and the "
         "overlap of the predictors (GVIF)"),
        "Odds ratios are associations given the other predictors and no ratios of percentages; they do "
        "not show a cause."),
    "factorial": MethodProfile(
        "Compare the means of a quantitative outcome across two grouping variables and their "
        "interaction, with the sums of squares that the researcher chose.",
        ("Check that every person is in one combination and that the observations are independent",
         "Inspect the distributions, the spreads and the outliers in the combinations",
         "Look at the interaction before writing about one variable alone"),
        "Differences between groups that were not formed by chance can have other reasons than the "
        "grouping variables."),
    "ancova": MethodProfile(
        "Estimate adjusted group contrasts at specified covariate values.",
        ("Review covariate measurement and group independence",
         "Check homogeneous slopes or use a justified interaction model",
         "Inspect residual assumptions and extrapolation"),
        "Adjusted means are conditional model estimates, not raw means."),
    "repeated": MethodProfile(
        "Compare three or more occasions within the same participants.",
        ("Verify a stable participant across each occasion",
         "Review missing complete cases and time ordering",
         "Check sphericity or justified correction for RM ANOVA"),
        "Repeated observations and temporal trends do not alone show causality."),
    # Stage 37 (Issue #66).
    "linear_model": MethodProfile(
        "Estimate conditional associations of a quantitative outcome with quantitative "
        "predictors and dummy-coded categorical covariates against stated reference categories.",
        ("Inspect linearity, residual patterns and influential observations",
         "Check independence, multicollinearity and model specification",
         "Check every reference category and the number of cases in each category"),
        "Coefficients are associations given the other terms; they do not establish causality."),
    "mediation": MethodProfile(
        "Estimate the indirect path X → M → Y that the researcher specified (structure of "
        "PROCESS Model 4), with a percentile bootstrap interval for each indirect effect.",
        ("Name the mediators from theory before seeing results, never by p-values",
         "Inspect linearity, residuals and influential cases in every equation",
         "Remember that cross-sectional data cannot establish temporal order or causal "
         "mediation"),
        "An indirect effect is a product of conditional associations; it does not show that one "
        "variable changes another."),
    "moderation": MethodProfile(
        "Estimate whether the association of X with Y differs across values of W (structure of "
        "PROCESS Model 1), with simple slopes and Johnson–Neyman values.",
        ("Name the moderator from theory before seeing results",
         "Inspect linearity, residuals and influential cases in every equation",
         "Check that simple slopes are read where W has data"),
        "An interaction describes how an association differs across W; it does not establish "
        "causal moderation."),
    "conditional_process": MethodProfile(
        "Estimate conditional indirect effects when the researcher states which path W "
        "moderates (structure of PROCESS Model 7 or 14), with the index of moderated mediation.",
        ("Choose the moderated path (Model 7 or 14) from theory, before seeing results",
         "Inspect linearity, residuals and influential cases in every equation",
         "Remember that cross-sectional data cannot establish temporal order or causal "
         "mediation"),
        "Conditional indirect effects are products of conditional associations; they do not "
        "establish causal mediation."),
}


_METHOD_LABELS = {
    "welch": "Welch independent-samples t test",
    "mannwhitney": "Mann–Whitney U test",
    "paired_t": "Paired-samples t test",
    "wilcoxon": "Wilcoxon signed-rank test",
    "pearson": "Pearson product–moment correlation",
    "spearman": "Spearman rank correlation",
    "anova": "One-way analysis of variance",
    "kruskal": "Kruskal–Wallis test",
    "friedman": "Friedman repeated-ranks test",
    "rm_anova": "Repeated-measures analysis of variance",
    "pca": "Principal component analysis",
    "efa": "Exploratory factor analysis",
}
# A method key that another analysis uses too: its section says which one ran.
_SECTION_METHOD_LABELS = {("omnibus", "welch"): "Welch analysis of variance"}


@dataclass(frozen=True)
class EvidenceRow:
    parameter: str
    estimate: str
    ci: str = "Not calculated"
    p: str = "Not calculated"
    # The estimate itself: whatever has to be decided about it is not decided
    # by a text with two decimals (docs D40).
    value: float | None = field(default=None, repr=False, compare=False)
    # A test of a family (docs D41): ``p`` is its p before any adjustment,
    # ``p_adjusted`` the one after it, and ``adjustment`` the procedure ("none"
    # when the researcher chose none). Its interval is an individual one.
    p_adjusted: str = "Not calculated"
    adjustment: str = ""

    @property
    def p_values(self) -> tuple[tuple[str, str], ...]:
        """(name, value) of each p of the row. A test on its own has a "p"; one
        of a family has names that say which p it is, the adjusted one first."""
        if self.p == self.p_adjusted == "Not calculated":
            return ()
        if not self.adjustment:
            return (("p", self.p),)
        adjusted = ADJUSTED.get(self.adjustment)
        return (*(((adjusted, self.p_adjusted),) if adjusted else ()), (UNADJUSTED, self.p))


def evidence_table(rows, first: str = "Parameter") -> tuple[tuple[str, ...], tuple]:
    """The heads and the cells of the verified estimates. One result tests one
    family at most: then the table has a column for each p, and its head says
    which it is, so that a raw p of .041 is not read as the adjusted .082 (D41)."""
    procedure = next((row.adjustment for row in rows if row.adjustment), "")
    heads = p_heads(procedure) if procedure else ("p",)
    interval = "Individual 95% CI" if procedure else "95% CI"
    return ((first, "Estimate", interval, *heads),
            tuple((row.parameter, row.estimate, row.ci, *(row.p, row.p_adjusted)[:len(heads)])
                  for row in rows))


@dataclass(frozen=True)
class AnalysisEvidence:
    section: str
    title: str
    method: str
    rationale: str
    assumptions: tuple[str, ...]
    limitation: str
    rows: tuple[EvidenceRow, ...]
    warnings: tuple[str, ...]
    source_report: str
    figure_png: bytes | None
    has_structured_values: bool
    n_complete: int | None = None
    n_total: int | None = None


def _number(value: Any, write=size) -> str | None:
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    if not math.isfinite(float(value)):
        return None
    if isinstance(value, Integral):
        return str(int(value))
    clean = float(value)
    if round(clean, 3) == 0 and decimals.wanted() is None:
        clean = 0.
    text = write(clean)
    if text.startswith("0."):
        return text[1:]
    if text.startswith("-0."):
        return "-" + text[2:]
    return text


def _p(value: Any) -> str:
    text = _number(value, decimals.p_value)         # three decimals in every report
    if text is None or float(value) < 0 or float(value) > 1:
        return "Not calculated"
    if float(value) < .001:
        return "< .001"
    return "= " + (text if text != ".000" else ".001")


def _ci(low: Any, high: Any, write=size) -> str:
    left, right = _number(low, write), _number(high, write)
    if left is None or right is None or float(low) > float(high):
        return "Not calculated"
    return f"[{left}, {right}]"


def _row(label: str, value: Any, *, low=None, high=None, p=None,
         write=size) -> EvidenceRow | None:
    text = _number(value, write)
    if text is None:
        return None
    return EvidenceRow(label, text, _ci(low, high, write),
                       _p(p) if p is not None else "Not calculated", float(value))


def _method_name(section: str, title: str, result: object | None) -> str:
    if result is None:
        return title
    explicit = getattr(result, "method", None)
    if explicit:
        key = str(explicit).lower()
        return _SECTION_METHOD_LABELS.get((section, key)) or _METHOD_LABELS.get(key, str(explicit))
    if section == "reliability":
        return "McDonald’s omega" if hasattr(result, "omega") else "Cronbach’s alpha"
    return title


def build_analysis_evidence(
    section: str, title: str, report: str, png: bytes | None,
    result: object | None = None,
) -> AnalysisEvidence:
    """Pull *verified* numerical fields directly from a calculated result."""
    profile = METHOD_PROFILES.get(section)
    if profile is None:
        raise ValueError(f"No interpretation profile for {section!r}.")
    if not isinstance(report, str) or not report.strip():
        raise ValueError("Run a successful analysis before opening the wizard.")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("A completed analysis title is required.")
    from stat_results import StructuredResult

    if hasattr(result, "structured") and callable(result.structured):
        result = result.structured()        # a Stage 36 family of results
    if isinstance(result, StructuredResult):
        return _structured_evidence(section, title, report, png, result, profile)
    rows: list[EvidenceRow] = []
    n_complete = getattr(result, "n_complete", None)
    n_total = getattr(result, "n_total", None)
    if section == "groups" and n_complete is None and result is not None:
        n_a, n_b = getattr(result, "n_a", None), getattr(result, "n_b", None)
        if all(isinstance(n, Integral) and n >= 0 for n in (n_a, n_b)):
            n_complete = n_a + n_b  # Verified retained group counts.
    for label, value in [("Complete observations (N)", n_complete),
                         ("Original records", n_total)]:
        row = _row(label, value)
        if row:
            rows.append(row)

    if result is not None:
        if section == "correlation":
            rows.extend(filter(None, [
                _row("Pearson r" if result.method == "pearson" else "Spearman ρ",
                     result.coefficient, low=result.ci_low, high=result.ci_high,
                     p=result.p_value)
            ]))
        elif section == "reliability":
            low, high = getattr(result, "interval", None) or (
                getattr(result, "ci_low", None), getattr(result, "ci_high", None))
            rows.extend(filter(None, [
                _row("Cronbach’s α", getattr(result, "alpha", None), low=low, high=high),
                _row("McDonald’s ω", getattr(result, "omega", None)),
            ]))
        elif section == "chi":
            rows.extend(filter(None, [
                _row("χ²", getattr(result, "chi2", None), p=getattr(result, "p_value", None)),
                _row("Cramér’s V", getattr(result, "cramers_v", None),
                     low=getattr(result, "effect_low", None),
                     high=getattr(result, "effect_high", None)),
            ]))
        elif section in {"groups", "paired"}:
            # ci_low and ci_high belong to a mean difference, NOT to Cohen's d
            # or an unrelated rank effect; an effect size has its own (D55).
            rows.extend(filter(None, [
                _row("Test statistic", getattr(result, "statistic", None),
                     p=getattr(result, "p_value", None)),
                _row(str(getattr(result, "effect_name", "Effect size")),
                     getattr(result, "effect_size", None),
                     low=getattr(result, "effect_low", None),
                     high=getattr(result, "effect_high", None)),
                _row("Mean difference" if section == "groups" else "Mean change",
                     getattr(result, "mean_difference", None) if section == "groups"
                     else getattr(result, "mean_change", None),
                     low=getattr(result, "ci_low", None),
                     high=getattr(result, "ci_high", None)),
            ]))
        elif section in {"omnibus", "repeated"}:
            rows.extend(filter(None, [
                _row("Overall statistic", getattr(result, "statistic", None),
                     p=getattr(result, "p_primary", None) if section == "repeated"
                     else getattr(result, "p_value", None)),
                _row(str(getattr(result, "effect_name", "Effect size")),
                     getattr(result, "effect_size", None),
                     low=getattr(result, "effect_low", None),
                     high=getattr(result, "effect_high", None)),
            ]))
        elif section == "regression":
            rows.extend(filter(None, [
                _row("Model R²", getattr(result, "r_squared", None)),
                _row("Adjusted R²", getattr(result, "adjusted_r_squared", None)),
                _row("Model F", getattr(result, "f_value", None),
                     p=getattr(result, "f_p", None)),
            ]))
            for term in getattr(result, "coefficients", ()):
                rows.extend(filter(None, [
                    _row(f"B: {term.name}", term.b,
                         low=term.ci_low, high=term.ci_high, p=term.p, write=number)
                ]))
        elif section == "logistic":
            rows.extend(filter(None, [
                _row("McFadden R²", getattr(result, "mcfadden_r2", None)),
                _row("In-sample ROC AUC", getattr(result, "roc_auc", None)),
                _row("Likelihood-ratio χ²", getattr(result, "llr", None),
                     p=getattr(result, "llr_p", None)),
            ]))
            for term in getattr(result, "coefficients", ()):
                rows.extend(filter(None, [
                    _row(f"OR: {term.name}", term.odds_ratio,
                         low=term.or_low, high=term.or_high, p=term.p, write=number)
                ]))
        elif section == "ancova":
            rows.extend(filter(None, [
                _row("Adjusted group F", getattr(result, "f_group", None),
                     p=getattr(result, "p_group", None)),
                _row("Partial η²", getattr(result, "eta_squared_partial", None)),
                _row("Model R²", getattr(result, "r_squared", None)),
            ]))
            for group in getattr(result, "groups", ()):
                rows.extend(filter(None, [
                    _row(f"Adjusted mean: {group.label}", group.adjusted_mean,
                         low=group.ci_low, high=group.ci_high)
                ]))
        elif section == "factor":
            rows.extend(filter(None, [
                _row("Overall KMO", getattr(result, "kmo", None)),
                _row("Bartlett χ²", getattr(result, "bartlett_chi2", None),
                     p=getattr(result, "bartlett_p", None)),
                _row("Extracted factors/components",
                     getattr(result, "n_components", None)),
            ]))
        elif section == "descriptive":
            rows.extend(filter(None, [
                _row("Shapiro–Wilk W", getattr(result, "shapiro_w", None),
                     p=getattr(result, "shapiro_p", None)),
                _row("Levene W", getattr(result, "levene_w", None),
                     p=getattr(result, "levene_p", None)),
            ]))
        # matrix lacks a single defensible coefficient or common N: show the
        # full source report without inventing a representative estimate.

    warnings = tuple(
        str(value) for value in getattr(result, "warnings", ())
        if str(value).strip()
    ) if result is not None else ()
    if not rows:
        rows.append(EvidenceRow(
            "Structured numeric results", "Not captured",
            "Not calculated", "Not calculated",
        ))
    if not any(row.ci != "Not calculated" for row in rows):
        warnings += (
            "No confidence interval is available in this analysis summary. "
            "Do not infer one from the point estimate.",
        )
    if not any(
        any(token in row.parameter.lower() for token in (
            "effect", "cohen", "hedges", "eta", "cramér", "pearson",
            "spearman", "omega", "α", "r²", "or:", "mann", "rank"
        ))
        for row in rows
    ):
        warnings += (
            "A separate effect-size estimate is not available in the "
            "structured summary; consult the calculation output.",
        )
    return AnalysisEvidence(
        section=section, title=title, method=_method_name(section, title, result),
        rationale=profile.rationale, assumptions=profile.assumptions,
        limitation=profile.limitation, rows=tuple(rows), warnings=warnings,
        source_report=report, figure_png=png,
        has_structured_values=result is not None,
        n_complete=int(n_complete) if isinstance(n_complete, Integral) else None,
        n_total=int(n_total) if isinstance(n_total, Integral) else None,
    )



# The sections whose tables have coefficients or sizes of effects with three
# decimals, and the quantities that are sizes.
_COEFFICIENTS = frozenset({"batch_groups", "linear_model", "mediation", "moderation",
                           "conditional_process"})
_SIZES = frozenset({"r2", "adj_r2", "delta_r2", "f2", "eta2_h", "epsilon2_r"})


def _p_values(quantity, result) -> tuple[str, str, str]:
    """(p, adjusted p, procedure) of a quantity as a row shows them."""
    raw, adjusted = quantity.p_values
    if quantity.p is not None and not quantity.adjustment and \
            result.method_id == "correlation_table":
        # Saved before docs D41: its p is the adjusted one, and the other is in
        # the table only (two names, N, the coefficient, its interval, p, p).
        shown = {f"{row[0]}~{row[1]}": row[5] for table in result.tables for row in table.rows
                 if len(row) == 7}.get(quantity.key, "")
        return (shown if shown.startswith("<") else f"= {shown}" if shown else "Not calculated",
                _p(quantity.p), str(result.inputs.get("adjust") or "holm"))
    return (_p(raw) if raw is not None else "Not calculated",
            _p(adjusted) if adjusted is not None else "Not calculated", quantity.adjustment)


def _structured_evidence(section, title, report, png, result, profile) -> AnalysisEvidence:
    """Evidence rows straight from a Stage 36 structured result: every value
    is a computed quantity; an absent value says why (never 'Not captured')."""
    rows = []
    # In a report (docs D40) a coefficient has here what it has in its table,
    # where 0.003 is not written 0.00.
    fewer = decimals.wanted() is not None and section in _COEFFICIENTS
    for quantity in (*result.quantities, *result.diagnostics):
        ci, value = "Not calculated", quantity.text()
        write = size if section == "batch_groups" or quantity.key.split(":")[0] in _SIZES \
            else number
        if quantity.has_ci:
            low, high = quantity.interval
            digits = 2 if quantity.digits is None else quantity.digits
            ci = f"[{write(low)}, {write(high)}]" if fewer else \
                f"[{low:.{digits}f}, {high:.{digits}f}]"
        if fewer and quantity.ok and not quantity.integer:
            value = write(float(quantity.value))
        p, adjusted, procedure = _p_values(quantity, result)
        rows.append(EvidenceRow(quantity.label, value, ci, p,
                                float(quantity.value) if quantity.ok else None,
                                adjusted, procedure))
    warnings = tuple(result.warnings)
    if section != "descriptive" and not any(row.ci != "Not calculated" for row in rows):
        warnings += ("No confidence interval is available in this analysis summary. "
                     "Do not infer one from the point estimate.",)
    sample = result.sample or {}
    n_used, n_total = sample.get("n_used"), sample.get("n_total")
    return AnalysisEvidence(
        section=section, title=title, method=title, rationale=profile.rationale,
        assumptions=profile.assumptions, limitation=profile.limitation, rows=tuple(rows),
        warnings=warnings, source_report=report, figure_png=png, has_structured_values=True,
        n_complete=int(n_used) if isinstance(n_used, Integral) else None,
        n_total=int(n_total) if isinstance(n_total, Integral) else None,
    )

def source_references(section: str) -> tuple[str, ...]:
    """Only cite works relevant to the current method plus APA 7 itself."""
    source_ids = {"apa"}
    for key in SCREEN_TERMS.get(section, ()):
        source_ids.add(TERMS[key].source)
    return tuple(
        SOURCES[key].label + " " + SOURCES[key].url
        for key in sorted(source_ids)
    )


def interpretation_summary(
    evidence: AnalysisEvidence, reviewed: set[str] | tuple[str, ...],
    researcher_notes: str = "", words: "Wording | None" = None,
) -> str:
    """Conservative, editable narrative. Never equate p with truth/causality.
    ``words`` gives it another language and notation (docs D36); the
    researcher's own notes stay as they are."""
    checks = set(reviewed) & set(evidence.assumptions)
    unreviewed = [item for item in evidence.assumptions if item not in checks]
    lines = [
        f"Method: {evidence.method}. {evidence.rationale}",
        "Verified calculation output:",
    ]
    for row in evidence.rows:
        detail = row.parameter + ": " + row.estimate
        if row.ci != "Not calculated":
            detail += f", {'individual ' if row.adjustment else ''}95% CI {row.ci}"
        for name, value in row.p_values:
            detail += f", {name} {value}"
        lines.append(detail + ".")
    lines.append(
        "Assumptions: " + (
            "All listed checks have been reviewed by the researcher; this "
            "is not an automated confirmation that they hold."
            if not unreviewed else
            str(len(unreviewed)) + " check(s) remain unreviewed: "
            + "; ".join(unreviewed) + "."
        )
    )
    lines.append("Interpretive limitation: " + evidence.limitation)
    lines.extend("Caution: " + warning for warning in evidence.warnings)
    notes = "Researcher interpretation (editable, unverified):"
    if words is not None:
        lines, notes = [words(line) for line in lines], words(notes)
    if researcher_notes.strip():
        lines.append(f"{notes} {researcher_notes.strip()}")
    return "\n".join(lines)
