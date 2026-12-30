"""The numbers of the Research Handbook, computed by the engine.

The Handbook's articles never hold a typed statistic: they name a value
(``{{welch.t}}``) and ``research_handbook`` fills it in from
``handbook/values.json``. This tool computes that file from the synthetic
study (``examples/handbook_study.csv``) and three sample datasets with the
program's own analysis modules, so a tutorial shows what the program shows:

    python tools/handbook_values.py            # writes handbook/values.json
    python tools/handbook_values.py --check    # compares, writes nothing

``tests/test_research_handbook.py`` computes the values again and fails when
one of them differs, so no engine change can leave an outdated number in the
Handbook or in its PDF manuals.

Each value is ``[number, kind]``; the kind says how it is written
(``research_handbook.format_value``).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
import warnings

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
TARGET = ROOT / "handbook" / "values.json"
STUDY = ROOT / "examples" / "handbook_study.csv"
REPEATED = ROOT / "examples" / "sample_repeated.csv"
STUDENTS = ROOT / "examples" / "sample_students.csv"
WORKSHOP = ROOT / "examples" / "sample_workshop.csv"
STRESS_RAW = [f"stress_{i}" for i in range(1, 7)]
# The program's own name for a reversed item (scale_register.REVERSE_SUFFIX).
STRESS = [name + "_reverse" if name == "stress_4" else name for name in STRESS_RAW]
ENGAGEMENT = [f"engagement_{i}" for i in range(1, 6)]


def study():
    """The study with the two scale scores of tutorial 2: stress_4 reversed
    (6 − answer), each score the mean of the answered items, with at least 5
    of 6 (stress) and 4 of 5 (engagement) items answered."""
    import pandas as pd

    df = pd.read_csv(STUDY)
    df["stress_4_reverse"] = 6 - df["stress_4"]
    for name, items, least in (("stress", STRESS, 5), ("engagement", ENGAGEMENT, 4)):
        df[name] = df[items].mean(axis=1).where(df[items].notna().sum(axis=1) >= least)
    return df


def compute() -> dict[str, list]:
    warnings.filterwarnings("ignore")
    import numpy as np
    import pandas as pd

    from ancova_analysis import analyze_ancova
    from chi_square import analyze_chi_square
    from correlation import analyze_correlation
    from factor_exploration import analyze_factor_exploration
    from group_comparison import compare_independent_groups
    from item_diagnostics import diagnose_items
    from logistic_analysis import binary_logistic_regression
    from multiple_comparisons import adjust
    from omnibus_analysis import analyze_omnibus
    from paired_analysis import analyze_paired
    from posthoc_analysis import analyze_posthoc
    from process_models import ProcessSpec, fit_process
    from regression_analysis import analyze_regression
    from repeated_analysis import analyze_repeated

    out: dict[str, list] = {}

    def put(key: str, value, kind: str) -> None:
        if key in out:
            raise ValueError(f"{key} is computed twice")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError(f"{key} is not a finite number")
        out[key] = [int(number) if kind == "n" else round(number, 6), kind]

    df = study()
    raw = pd.read_csv(STUDY)
    put("study.rows", len(raw), "n")
    put("study.columns", raw.shape[1], "n")
    for name, label in (("Business", "business"), ("Engineering", "engineering"),
                        ("Social sciences", "social")):
        put(f"study.{label}", (raw["faculty"] == name).sum(), "n")
    put("study.online", (raw["course_format"] == "online").sum(), "n")
    put("study.onsite", (raw["course_format"] == "on site").sum(), "n")
    put("study.works", raw["works"].sum(), "n")
    put("study.works_pct", 100 * raw["works"].mean(), "f1")

    def describe(key: str, column: str, ends: str = "f2") -> None:
        # ``ends``: how the smallest and the largest value were recorded
        # (an age in whole years, hours with one decimal).
        values = df[column].dropna()
        put(f"{key}.n", len(values), "n")
        put(f"{key}.missing", df[column].isna().sum(), "n")
        put(f"{key}.mean", values.mean(), "f2")
        put(f"{key}.sd", values.std(ddof=1), "f2")
        put(f"{key}.median", values.median(), "f2")
        put(f"{key}.q1", values.quantile(0.25), "f2")
        put(f"{key}.q3", values.quantile(0.75), "f2")
        put(f"{key}.min", values.min(), ends)
        put(f"{key}.max", values.max(), ends)

    describe("age", "age", "n")
    describe("sleep", "sleep_hours", "f1")
    describe("hours", "study_hours", "f1")
    describe("exam1", "exam_1", "n")
    describe("exam2", "exam_2", "n")
    describe("stress", "stress")
    describe("engagement", "engagement")

    # ---------------------------------------------------------- the two scales
    # α with Feldt's interval, ω with its bootstrap interval and the corrected
    # item–total correlations: the program's "Scale quality" analysis.
    scales = {"stress": diagnose_items(df, STRESS, items_confirmed=True, resamples=300),
              "raw": diagnose_items(df, STRESS_RAW, items_confirmed=True, resamples=0),
              "eng": diagnose_items(df, ENGAGEMENT, items_confirmed=True, resamples=0)}
    for key, name in (("alpha", "stress"), ("alpha_raw", "raw"), ("alpha_eng", "eng")):
        alpha = scales[name].alpha
        put(f"{key}.value", alpha.value, "r2")
        put(f"{key}.low", alpha.ci_low, "r2")
        put(f"{key}.high", alpha.ci_high, "r2")
        put(f"{key}.n", scales[name].n_complete, "n")
    omega = scales["stress"].omega
    put("omega.value", omega.value, "r2")
    put("omega.low", omega.ci_low, "r2")
    put("omega.high", omega.ci_high, "r2")
    put("omega_eng.value", scales["eng"].omega.value, "r2")
    recoded = [row.item_total_r.value for row in scales["stress"].rows]
    put("item.low", min(recoded), "r2")
    put("item.high", max(recoded), "r2")
    put("item.raw4", scales["raw"].row("stress_4").item_total_r.value, "r2")
    put("item.rec4", scales["stress"].row("stress_4_reverse").item_total_r.value, "r2")
    if scales["raw"].flagged_reverse != ("stress_4",):
        raise ValueError("The tutorial says that only stress_4 is flagged as reverse-keyed.")

    items11 = STRESS + ENGAGEMENT
    factor = analyze_factor_exploration(df, items11, "efa", 2, "oblimin", True)
    loadings = np.abs(np.asarray(factor.loadings))
    own = np.concatenate([loadings[:6, int(loadings[:6].mean(axis=0).argmax())],
                          loadings[6:, int(loadings[6:].mean(axis=0).argmax())]])
    cross = np.concatenate([loadings[:6, int(loadings[:6].mean(axis=0).argmin())],
                            loadings[6:, int(loadings[6:].mean(axis=0).argmin())]])
    put("efa.n", factor.n_complete, "n")
    put("efa.kmo", factor.kmo, "r2")
    put("efa.chi2", factor.bartlett_chi2, "f2")
    put("efa.df", factor.bartlett_df, "n")
    put("efa.p", factor.bartlett_p, "p")
    put("efa.parallel", factor.parallel_count, "n")
    put("efa.own_low", own.min(), "r2")
    put("efa.own_high", own.max(), "r2")
    put("efa.cross_high", cross.max(), "r2")
    put("efa.phi", abs(np.asarray(factor.factor_correlations)[0, 1]), "r2")

    def interval(key: str, result, kind: str) -> None:
        """The interval of an effect size (docs D55)."""
        if result.effect_low is None:
            raise ValueError(f"The Handbook gives the interval of {key}, and there is none.")
        put(f"{key}_low", result.effect_low, kind)
        put(f"{key}_high", result.effect_high, kind)

    # ------------------------------------------------------------ association
    def correlate(key: str, x: str, y: str, method: str = "pearson"):
        result = analyze_correlation(df, x, y, method, "scale", "scale", True)
        put(f"{key}.r", result.coefficient, "r2")
        put(f"{key}.p", result.p_value, "p")
        put(f"{key}.n", result.n_complete, "n")
        if result.ci_low is not None:
            put(f"{key}.low", result.ci_low, "r2")
            put(f"{key}.high", result.ci_high, "r2")
        return result.p_value

    family = [correlate("corr_sleep", "sleep_hours", "stress"),
              correlate("corr_hours", "study_hours", "stress"),
              correlate("corr_eng", "engagement", "stress"),
              correlate("corr_exam", "exam_2", "stress")]
    for name, value in zip(("sleep", "hours", "eng", "exam"), adjust(family, "holm").adjusted):
        put(f"holm.{name}", value, "p")
    correlate("rho", "stress", "engagement", "spearman")

    table = analyze_chi_square(df, "course_format", "passed_first_try", True)
    put("chi.chi2", table.chi2, "f2")
    put("chi.df", table.df, "n")
    put("chi.n", table.n_complete, "n")
    put("chi.p", table.p_value, "p")
    put("chi.v", table.cramers_v, "r2")
    interval("chi.v", table, "r2")
    share = 100 * raw.groupby("course_format")["passed_first_try"].mean()
    put("chi.onsite_pct", share["on site"], "f1")
    put("chi.online_pct", share["online"], "f1")
    put("chi.expected_min", table.expected.min(), "f1")

    # ----------------------------------------------------------- comparisons
    def two_groups(key: str, group: str, outcome: str) -> None:
        result = compare_independent_groups(df, group, outcome, "welch", "scale", True, True)
        for side in "ab":
            put(f"{key}.n_{side}", getattr(result, f"n_{side}"), "n")
            put(f"{key}.mean_{side}", getattr(result, f"mean_{side}"), "f2")
            put(f"{key}.sd_{side}", getattr(result, f"sd_{side}"), "f2")
        put(f"{key}.t", result.statistic, "f2")
        put(f"{key}.df", result.degrees_of_freedom, "f2")
        put(f"{key}.p", result.p_value, "p")
        put(f"{key}.g", result.effect_size, "f2")
        interval(f"{key}.g", result, "f2")
        put(f"{key}.diff", result.mean_difference, "f2")
        put(f"{key}.low", result.ci_low, "f2")
        put(f"{key}.high", result.ci_high, "f2")

    two_groups("welch", "course_format", "exam_2")          # a: on site, b: online
    two_groups("null", "works", "engagement")               # a: 0 (no job), b: 1 (has a job)
    ranks = compare_independent_groups(df, "course_format", "exam_2", "mannwhitney", "scale",
                                       True, True)
    put("mwu.u", ranks.statistic, "f2")
    put("mwu.p", ranks.p_value, "p")
    put("mwu.r", ranks.effect_size, "r2")
    interval("mwu.r", ranks, "r2")
    put("mwu.median_a", ranks.median_a, "f2")
    put("mwu.median_b", ranks.median_b, "f2")

    names = ("business", "engineering", "social")
    omnibus = analyze_omnibus(df, "faculty", "study_hours", "welch", "scale", True, True)
    for name, values in zip(names, omnibus.samples):
        put(f"anova.mean_{name}", np.mean(values), "f2")
        put(f"anova.sd_{name}", np.std(values, ddof=1), "f2")
    put("anova.f", omnibus.statistic, "f2")
    put("anova.df1", omnibus.df1, "n")
    put("anova.df2", omnibus.df2, "f2")
    put("anova.p", omnibus.p_value, "p")
    put("anova.eta2", omnibus.effect_size, "r2")
    pairs = ("be", "bs", "es")                              # Business–Engineering, …
    for name, pair in zip(pairs, analyze_posthoc(omnibus).pairs):
        put(f"gh.{name}_diff", pair.estimate, "f2")
        put(f"gh.{name}_low", pair.ci_low, "f2")
        put(f"gh.{name}_high", pair.ci_high, "f2")
        put(f"gh.{name}_p", pair.p_adjusted, "p")
    # Tutorial 3: the same analysis without the student with the most study hours.
    rest = df[df["study_hours"] != df["study_hours"].max()]
    without = analyze_omnibus(rest, "faculty", "study_hours", "welch", "scale", True, True)
    put("without.n", len(rest), "n")
    put("without.f", without.statistic, "f2")
    # η² has an interval in the classical ANOVA, whose model it needs.
    classical = analyze_omnibus(df, "faculty", "study_hours", "anova", "scale", True, True)
    put("eta.value", classical.effect_size, "r2")
    interval("eta.value", classical, "r2")
    kruskal = analyze_omnibus(df, "faculty", "study_hours", "kruskal", "scale", True, True)
    put("kw.h", kruskal.statistic, "f2")
    put("kw.df", kruskal.df1, "n")
    put("kw.n", kruskal.n_complete, "n")
    put("kw.p", kruskal.p_value, "p")
    put("kw.eps2", kruskal.effect_size, "r2")
    for name, pair in zip(pairs, analyze_posthoc(kruskal).pairs):
        put(f"dunn.{name}_p", pair.p_adjusted, "p")

    paired = analyze_paired(df, "exam_1", "exam_2", "paired_t", "scale", True, True)
    put("paired.n", paired.n_complete, "n")
    put("paired.before", paired.before_mean, "f2")
    put("paired.after", paired.after_mean, "f2")
    put("paired.change", paired.mean_change, "f2")
    put("paired.low", paired.ci_low, "f2")
    put("paired.high", paired.ci_high, "f2")
    put("paired.t", paired.statistic, "f2")
    put("paired.df", paired.df, "n")
    put("paired.p", paired.p_value, "p")
    put("paired.dz", paired.effect_size, "f2")
    interval("paired.dz", paired, "f2")
    signed = analyze_paired(df, "exam_1", "exam_2", "wilcoxon", "scale", True, True)
    put("wilcoxon.w", signed.statistic, "f2")
    put("wilcoxon.p", signed.p_value, "p")
    put("wilcoxon.r", signed.effect_size, "r2")
    interval("wilcoxon.r", signed, "r2")

    repeated = pd.read_csv(REPEATED)
    occasions = ["stress_before", "stress_mid", "stress_after"]
    anova = analyze_repeated(repeated, occasions, "rm_anova", "scale", True, True)
    put("rm.n", anova.n_complete, "n")
    put("rm.f", anova.statistic, "f2")
    put("rm.df1", anova.df1 * anova.epsilon_gg, "f2")
    put("rm.df2", anova.df2 * anova.epsilon_gg, "f2")
    put("rm.p", anova.p_primary, "p")
    put("rm.epsilon", anova.epsilon_gg, "r2")
    put("rm.eta2", anova.effect_size, "r2")
    friedman = analyze_repeated(repeated, occasions, "friedman", "ordinal", True, True)
    put("friedman.chi2", friedman.statistic, "f2")
    put("friedman.df", friedman.df1, "n")
    put("friedman.n", friedman.n_complete, "n")
    put("friedman.p", friedman.p_primary, "p")
    put("friedman.w", friedman.effect_size, "r2")

    # ---------------------------------------------------------------- models
    model = analyze_regression(df, "exam_2", ["study_hours", "sleep_hours", "stress"], True)
    put("reg.n", model.n_complete, "n")
    put("reg.r2", model.r_squared, "r2")
    put("reg.adj", model.adjusted_r_squared, "r2")
    put("reg.f", model.f_value, "f2")
    put("reg.df1", model.model_df, "n")
    put("reg.df2", model.residual_df, "n")
    put("reg.p", model.f_p, "p")
    for key, row in zip(("const", "hours", "sleep", "stress"), model.coefficients):
        put(f"reg.{key}_b", row.b, "f2")
        put(f"reg.{key}_low", row.ci_low, "f2")
        put(f"reg.{key}_high", row.ci_high, "f2")
        put(f"reg.{key}_p", row.p, "p")
    put("reg.vif", max(row.vif for row in model.coefficients if row.vif), "f2")

    logit = binary_logistic_regression(df, "passed_first_try", ["study_hours", "sleep_hours"], True)
    put("logit.n", logit.n_complete, "n")
    put("logit.events", logit.events, "n")
    put("logit.chi2", logit.llr, "f2")
    put("logit.df", 2, "n")
    put("logit.p", logit.llr_p, "p")
    put("logit.mcfadden", logit.mcfadden_r2, "r2")
    put("logit.auc", logit.roc_auc, "r2")
    for key, row in zip(("const", "hours", "sleep"), logit.coefficients):
        if key == "const":
            continue
        put(f"logit.{key}_or", row.odds_ratio, "f2")
        put(f"logit.{key}_low", row.or_low, "f2")
        put(f"logit.{key}_high", row.or_high, "f2")
        put(f"logit.{key}_p", row.p, "p")
        if key == "sleep":                                  # no estimate: the interval is lopsided
            put("logit.sleep_middle", (row.or_low + row.or_high) / 2, "f2")

    adjusted = analyze_ancova(df, "exam_2", "course_format", ["exam_1"], "ancova", True)
    put("ancova.f", adjusted.f_group, "f2")
    put("ancova.df1", adjusted.df_group, "n")
    put("ancova.df2", adjusted.df_error, "n")
    put("ancova.p", adjusted.p_group, "p")
    put("ancova.eta2", adjusted.eta_squared_partial, "r2")
    put("ancova.slopes_p", adjusted.p_interaction, "p")
    groups = {g.label: g for g in adjusted.groups}
    put("ancova.mean_a", groups["on site"].adjusted_mean, "f2")
    put("ancova.mean_b", groups["online"].adjusted_mean, "f2")

    mediation = fit_process(df, ProcessSpec("4", "sleep_hours", "engagement", ("stress",)))
    put("med.n", mediation.n, "n")
    for key, name in (("a", "a:m0"), ("b", "b:m0"), ("direct", "direct"), ("total", "total")):
        estimate = mediation.estimate(name)
        put(f"med.{key}", estimate.value, "f2")
        put(f"med.{key}_p", estimate.p, "p")
    indirect = mediation.estimate("indirect:m0")
    put("med.indirect", indirect.value, "f2")
    put("med.low", indirect.ci_low, "f2")
    put("med.high", indirect.ci_high, "f2")
    moderation = fit_process(df, ProcessSpec("1", "sleep_hours", "stress", (), "works"))
    crossed = moderation.estimate("interaction")
    put("mod.n", moderation.n, "n")
    put("mod.b", crossed.value, "f2")
    put("mod.low", crossed.ci_low, "f2")
    put("mod.high", crossed.ci_high, "f2")
    put("mod.p", crossed.p, "p")
    # ------------------------------------- a question with several answers (D42)
    from data_loader import load_dataset_with_report
    from response_sets import analyze, group_counts

    students, report = load_dataset_with_report(STUDENTS)
    sources, reasons = (analyze(students, one) for one in report.response_sets)
    number = lambda result, key: {q.key: q for q in (  # noqa: E731
        *result.quantities, *result.diagnostics)}[key]
    course = next(q for q in sources.quantities if q.label.startswith("Course materials"))
    if course.value < max(q.value for q in sources.quantities if q.key.startswith("respondents:")):
        raise ValueError("The article says that course materials were chosen most often.")
    put("mr.asked", sources.sample["n_total"], "n")
    put("mr.answered", sources.sample["n_used"], "n")
    put("mr.mean", sources.quantity("mean").value, "f1")
    put("mr.course_pct", course.value, "f1")
    put("mr.course_low", course.ci_low, "f1")
    put("mr.course_high", course.ci_high, "f1")
    put("mr.none", number(sources, "nothing_selected").value, "n")
    put("mr.none_pct", number(sources, "nothing").value, "f1")
    put("mr.work_asked", reasons.sample["n_total"], "n")
    put("mr.work_answered", reasons.sample["n_used"], "n")
    where = report.response_sets[0]
    library = [a.label for a in where.answers].index("University library")
    groups = {g.label: g for g in group_counts(students, where, "programme", "answered")[0]}
    for key, name in (("psychology", "Psychology"), ("business", "Business")):
        put(f"mr.{key}_n", groups[name].people, "n")
        put(f"mr.{key}_pct", 100 * groups[name].counts[library] / groups[name].people, "f1")
    tested = analyze(students, where, group="programme", compare="asymptotic", adjust="holm")
    put("mr.whole", number(tested, "whole_corrected").value, "f2")
    put("mr.whole_df", number(tested, "whole_df").value, "f2")
    put("mr.whole_p", number(tested, "whole_corrected").p, "p")
    put("mr.library_v", number(tested, f"compare:{library + 1}").value, "r2")
    put("mr.library_p", number(tested, f"compare:{library + 1}").p, "p")
    _essential(put, pd.read_csv(WORKSHOP))
    # -------------------------------- a table of correlations and its people (D55)
    four = df[["sleep_hours", "study_hours", "stress", "exam_2"]]
    pairs_n = [len(four[[a, b]].dropna()) for a in four for b in four if a < b]
    put("table.fewest", min(pairs_n), "n")
    put("table.most", max(pairs_n), "n")
    put("table.complete", len(four.dropna()), "n")
    _models(put, df)
    return dict(sorted(out.items()))


def _models(put, df) -> None:
    """The models with categories of docs D55C on the Handbook study."""
    import factorial_anova
    import logistic_model

    model = logistic_model.analyze(
        df, "passed_first_try", "1", predictors=["study_hours"], factors=["faculty", "course_format"],
        references={"faculty": "Business", "course_format": "on site"}, compare="faculty",
        weights="equal", confirmed=True).quantity
    put("logcat.n", model("n").value, "n")
    ratio = model("or:faculty = Engineering (vs Business)")
    for name, value, kind in (("or", ratio.value, "f2"), ("low", ratio.ci_low, "f2"),
                              ("high", ratio.ci_high, "f2"), ("p", ratio.p, "p")):
        put(f"logcat.engineering_{name}", value, kind)
    put("logcat.faculty_chi2", model("lr:faculty").value, "f2")
    put("logcat.faculty_df", model("df:faculty").value, "n")
    put("logcat.faculty_p", model("lr:faculty").p, "p")
    put("logcat.hours_gvif", model("gvif:study_hours").value, "f2")
    for name, label in (("Business", "business"), ("Engineering", "engineering"),
                        ("Social sciences", "social")):
        put(f"logcat.share_{label}", model(f"share:0:{name}").value, "f1")

    def two_way(**changes):
        return factorial_anova.analyze(df, "exam_2", "faculty", "course_format", squares="III",
                                       focus="course_format", confirmed=True, **changes)

    average, inside = two_way(compare="marginal", weights="equal"), two_way(compare="simple")
    put("two.n", average.quantity("n").value, "n")
    put("two.error", average.inputs["df_error"], "n")
    for key, name in (("faculty", "faculty"), ("format", "course_format"),
                      ("both", "faculty × course_format")):
        f, eta = average.quantity(f"f:{name}"), average.quantity(f"eta:{name}")
        put(f"two.{key}_f", f.value, "f2")
        put(f"two.{key}_p", f.p, "p")
        for part, value in (("eta", eta.value), ("low", eta.ci_low), ("high", eta.ci_high)):
            put(f"two.{key}_{part}", value, "r2")
    gap = average.quantity("pair:0:on site:online")
    for part, value in (("gap", gap.value), ("gap_low", gap.ci_low), ("gap_high", gap.ci_high)):
        put(f"two.{part}", value, "f2")
    for place, label in enumerate(("business", "engineering", "social")):
        one = inside.quantity(f"pair:{place}:on site:online")
        put(f"two.{label}_gap", one.value, "f2")
        put(f"two.{label}_p", one.p, "p")


def _essential(put, workshop) -> None:
    """The essential methods of docs D55 on ``examples/sample_workshop.csv``."""
    import categorical_tests as ct
    import one_sample
    import partial_correlation

    def ends(key: str, quantity, kind: str) -> None:
        put(f"{key}_low", quantity.ci_low, kind)
        put(f"{key}_high", quantity.ci_high, kind)

    def against(variable: str, method: str, reference: float, scale: str):
        return one_sample.analyze(workshop, variable, method=method, reference=reference,
                                  scale=scale, assumptions_confirmed=True).quantity

    t = against("sleep_hours", "t", 7.5, "scale")
    for name, kind in (("n", "n"), ("mean", "f2"), ("sd", "f2"), ("difference", "f2"),
                       ("t", "f2"), ("df", "n"), ("d", "f2")):
        put(f"one.{name}", t(name).value, kind)
    put("one.p", t("t").p, "p")
    ends("one.difference", t("difference"), "f2")
    ends("one.d", t("d"), "f2")
    signed = against("confidence_after", "wilcoxon", 4, "ordinal")
    put("one.w", signed("w").value, "f1")
    put("one.w_p", signed("w").p, "p")
    put("one.pseudomedian", signed("pseudomedian").value, "f2")
    ends("one.pseudomedian", signed("pseudomedian"), "f2")
    put("one.r", signed("r").value, "r2")
    ends("one.r", signed("r"), "r2")
    sign = against("confidence_after", "sign", 4, "ordinal")
    for name in ("n", "above", "below", "equal"):
        put(f"sign.{name}", sign(name).value, "n")
    put("sign.median", sign("median").value, "f2")
    put("sign.p", sign("share").p, "p")

    share = ct.one_proportion(workshop, "would_recommend", "yes", reference=70,
                              confirmed=True).quantity
    put("share.n", share("n").value, "n")
    put("share.count", share("count").value, "n")
    put("share.value", share("share").value, "f1")
    ends("share.value", share("share"), "f1")
    put("share.p", share("difference").p, "p")
    shares = ct.two_proportions(workshop, "format", "would_recommend", "yes", confirmed=True)
    (a, n_a), (b, n_b) = shares.inputs["counts"]
    for name, value in (("a", a), ("n_a", n_a), ("b", b), ("n_b", n_b)):
        put(f"shares.{name}", value, "n")
    shares = shares.quantity
    put("shares.pct_a", shares("share:0").value, "f1")
    put("shares.pct_b", shares("share:1").value, "f1")
    # The second format minus the first: how much more often after a weekend.
    put("shares.more", -shares("difference").value, "f1")
    put("shares.more_low", -shares("difference").ci_high, "f1")
    put("shares.more_high", -shares("difference").ci_low, "f1")
    put("shares.p", shares("difference").p, "p")
    put("shares.odds", shares("odds_ratio").value, "f2")
    put("shares.ratio", shares("ratio").value, "f2")

    fit = ct.goodness_of_fit(workshop, "programme", {"kind": "share", "values": {
        "Business": 40, "Engineering": 35, "Social sciences": 25}}, confirmed=True).quantity
    put("fit.chi2", fit("chi2").value, "f2")
    put("fit.df", fit("df").value, "n")
    put("fit.n", fit("n").value, "n")
    put("fit.p", fit("chi2").p, "p")
    put("fit.w", fit("w").value, "f2")
    ends("fit.w", fit("w"), "f2")
    put("fit.business", fit("share:Business").value, "f1")

    changed = ct.mcnemar(workshop, "ready_before", "ready_after", "yes", same_people=True).quantity
    for name in ("n", "gained", "lost", "unchanged"):
        put(f"mcnemar.{name}", changed(name).value, "n")
    for name in ("before", "after", "change"):
        put(f"mcnemar.{name}", changed(name).value, "f1")
    ends("mcnemar.change", changed("change"), "f1")
    put("mcnemar.p", changed("change").p, "p")
    put("mcnemar.odds", changed("odds_ratio").value, "f1")

    pair = "practice_hours~test_score"
    partial = partial_correlation.analyze(
        workshop, "practice_hours", ["test_score"], ["prior_score"],
        assumptions_confirmed=True, controls_confirmed=True).quantity
    put("partial.r", partial(pair).value, "r2")
    ends("partial.r", partial(pair), "r2")
    put("partial.p", partial(pair).p, "p")
    put("partial.n", partial(f"n:{pair}").value, "n")
    put("partial.df", partial(f"df:{pair}").value, "n")
    put("partial.plain", partial(f"zero:{pair}").value, "r2")


def text() -> str:
    return json.dumps({"format": 1, "source": ["examples/handbook_study.csv",
                                               "examples/sample_repeated.csv",
                                               "examples/sample_students.csv",
                                               "examples/sample_workshop.csv"],
                       "values": compute()}, ensure_ascii=False, indent=1) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare with the file, write nothing")
    options = parser.parse_args(argv)
    made = text()
    if options.check:
        same = TARGET.is_file() and TARGET.read_text(encoding="utf-8") == made
        print("same" if same else "different", TARGET)
        return 0 if same else 1
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(made, encoding="utf-8", newline="\n")
    print("written", TARGET)
    return 0


if __name__ == "__main__":
    sys.exit(main())
