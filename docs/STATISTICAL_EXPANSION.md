# Statistical expansion (D55): definitions, references, limits

What the program calculates since D55, exactly how, what it was compared with,
and what it still does not do. The decision and its reasons are D55 in
`docs/product/sai/IMPLEMENTATION_DECISIONS.md`; the texts for researchers are in
the Research Handbook.

| Slice | What | State |
|---|---|---|
| D55A | Essential methods and reporting | implemented and compared with R; the owner's manual acceptance is open |
| D55B | Research planning: sample size, power, sensitivity, precision | implemented and compared with R, published tables and simulated studies; the owner's manual acceptance is open |
| D55C | Categorical predictors in logistic regression; two-way ANOVA | implemented and compared with R; the owner's manual acceptance is open. What was left out is [named](#not-done-in-d55c) |

"Compared" means a calculation by other software or from the definition, never
a second call of the same function. **No statistician outside the project has
reviewed any of it**, and nothing here may be read as such a review.

For such a review a package is ready (D55D): `review/`, with the definitions of all 33
methods and the planner, invented data that also break assumptions and lose digits,
reference scripts in R, the expected numbers, example reports, known limits and a
checklist. `python tools/review_archive.py FOLDER` makes one archive of it.

## D55A: what was there and what is new

Before D55 the program had 25 analyses: descriptives, distributions,
reliability, factors, correlations, two and more groups, paired and repeated
measurements, the χ² test of independence, linear, logistic and ANCOVA models,
mediation and moderation. It had no test of one sample, of a proportion or of a
paired yes/no, no partial correlation, and Hedges' *g*, η², Cramér's *V* and the
rank-biserial *r* stood without an interval.

| New analysis | Key | Module |
|---|---|---|
| One sample against a known value: *t*, Wilcoxon signed-rank, sign test | `one_sample` | `one_sample.py` |
| One proportion | `one_proportion` | `categorical_tests.py`, `proportions.py` |
| A distribution against an expected one (goodness of fit) | `goodness_of_fit` | `categorical_tests.py` |
| Two independent proportions | `two_proportions` | `categorical_tests.py`, `proportions.py` |
| Change of a share in the same people (McNemar) | `mcnemar` | `categorical_tests.py`, `proportions.py` |
| Partial correlation, Pearson and Spearman | `partial_correlation` | `partial_correlation.py` |

| Extended | What changed |
|---|---|
| Hedges' *g*, *d*z, η² (classical ANOVA), rank-biserial *r*, Cramér's *V* | an interval each, by a method of its own; elsewhere the result says why there is none |
| Correlation matrix | *n*, *M* and *SD* of every variable; pairwise or listwise; the report names the *n* of each correlation when they differ |
| Questions with several answers | a test of the groups, answer by answer and for the whole question |
| R code of the export bundle | also for all of the new analyses |

There is one engine. The page, the figures, the Word report, the export and the
R code read the same result object; none of them calculates a statistic.

## Rules that hold for every new method

- **Nothing is assumed in silence.** A reference value, the counted category and
  an expected distribution are typed or chosen by the researcher. Until then the
  analysis does not run, and the page says what is missing.
- **The question chooses the method, not the data.** No assumption test and no
  *p* changes one test into another. The alternatives are named with the
  question that each of them answers.
- **Missing values:** only people with every value that the analysis needs. How
  many were left out is said in the result.
- **Levels:** intervals are two-sided 95 % intervals, also beside a one-sided
  test. The side of a test is part of the result and is compared with the plan
  (check `H-DIR-SIDE`).
- **A refusal says why, in the language of the interface.** What the data cannot
  answer is no number and no guess but a sentence (`refusal_phrases.py`): too few
  people, a constant, a split that has no finite estimate. The reasons of the
  methods from before D55 are still in English.
- **Full precision inside.** Rounding happens where a number is written, by the
  number style of the report (D35–D41). Requirements of a university (D54)
  change only how a number is written.
- **Seeds** of simulated *p*-values and bootstrap intervals are fixed and saved.

| What can happen | What the program does |
|---|---|
| Input that cannot be right (text for a number, shares that do not add up, one category missing) | names it beside the field; does not run |
| Data that the method is not for (three categories for McNemar, no variation, controls that determine each other) | refuses with the reason; no number is shown |
| Data on which an approximation is poor | calculates, warns, and shows the exact *p* beside it where there is one |
| A quantity that does not exist (a ratio with a zero, an interval when the groups do not overlap) | writes "not available" and why; the rest of the result stays |

## Definitions

### One sample against a known value

| | *t* test | Wilcoxon signed-rank | Sign test |
|---|---|---|---|
| Null hypothesis | the mean of the population is μ₀ | the distribution is symmetrical around μ₀ | values above and below μ₀ are equally likely |
| Needs | quantitative values, independent people, a mean not ruled by a few values | independent people, distances that can be ordered | independent people, an order |
| Statistic | *t* = (*M* − μ₀) / (*SD* / √*n*), *df* = *n* − 1 | *W*⁺, the rank sum of the distances above μ₀ | the number of values above μ₀ |
| *p* | Student's *t* | exact from all 2ⁿ signs of the *observed* ranks, equal distances included, up to 400 values; beyond that the normal approximation with the correction for ties, without a continuity correction | exact binomial with ½ |
| Values equal to μ₀ | count | left out (Wilcoxon's way) and counted | left out and counted |
| Equal distances | – | share their mean rank | – |
| Estimate | *M* − μ₀ with its *t* interval | pseudomedian (Hodges–Lehmann) with the interval of the test turned round, from six values on | median with the exact interval of the ordered values, from six values on |
| Effect size | Cohen's *d* with the interval of δ | rank-biserial *r* with a jackknife interval | the share above μ₀ with its Clopper–Pearson interval |

The sign test can be significant while the median is μ₀ itself, when many values
equal it. The sentence of the result therefore says *more values are above than
below*, not *the median is higher*.

### Proportions

- **One proportion.** Wilson's score interval; the Clopper–Pearson interval
  beside it. Against a known share: the exact binomial test, the two-sided *p*
  being the sum of all outcomes that are no more likely than the observed one
  (R's `binom.test`). No normal approximation at any size.
- **Two independent proportions.** The difference *p*₁ − *p*₂ in percentage
  points with Newcombe's hybrid score interval (his method 10); the ratio with
  Koopman's asymptotic score interval; the odds ratio with that of Miettinen and
  Nurminen. The test is Fisher's exact test, or, if chosen, the *z* test with the
  pooled share, which is Pearson's χ² without correction. If an expected count is
  below 5, the *z* test warns and shows Fisher's *p*.
- **Zeros and hundreds.** An interval of 0 of *n* begins at 0 and has a real
  upper limit. A ratio with a zero in the denominator is "not available". If
  everybody or nobody in both groups has the category there is nothing to
  compare, and the analysis is refused.

### McNemar

Rows are people, columns the two occasions. *b* people changed to the category, *c*
from it. Null hypothesis: both changes are equally likely.

- *p*: exact binomial on *b* + *c* (default), mid-*p*, χ² = (*b* − *c*)² / (*b* + *c*), or with
  the continuity correction (|*b* − *c*| − 1)² / (*b* + *c*). The result names which.
- Effect: the change of the share in percentage points with Newcombe's interval
  for paired proportions (his method 10), and *b* / *c* with the interval that
  belongs to the exact test.
- Only two categories. A variable with more is refused, not regrouped.
- Nobody changed: *p* is 1 and the odds ratio is not available.

### Goodness of fit

- The expected distribution is one of three: equal shares of the named
  categories, shares in per cent, or counts. Shares must add up to 100 % and
  counts to the size of the sample, within rounding; a ratio is entered as
  shares. **Nothing is expected by itself**: also equal shares have to be chosen
  and shown.
- χ² = Σ (*O* − *E*)² / *E* with *k* − 1 degrees of freedom. A category that is expected
  and not observed counts with 0; one that is observed and not expected stops the
  analysis.
- *p* from the χ² distribution, or from 10,000 simulated samples of the expected
  distribution (seed 55), *p* = (1 + number at least as large) / (1 + draws). The
  result warns when an expected count is below 5.
- Cohen's *w* = √(χ² / *N*) with its interval; adjusted residuals per category.
- Not supported: expected shares that were estimated from the same data. They
  would need fewer degrees of freedom, and the program cannot know it; the
  confirmation asks for it.

### Partial correlation

- **Pearson.** The correlation of the residuals of *x* and of *y* after a linear
  regression on the *k* control variables; *t* with *n* − 2 − *k* degrees of freedom;
  Fisher's *z* interval with the standard error 1 / √(*n* − *k* − 3).
- **Spearman.** The same with the ranks of *every* variable, control variables
  included; *p* from the *t* approximation; percentile bootstrap interval (2,000
  resamples of rows, seed 55, ranked again in each). It is not the rank
  correlation of the residuals, a different number that carries the same name
  elsewhere. The two coefficients are never offered as versions of one another.
- Up to 8 control variables and 20 outcomes; several outcomes are one family with
  an adjusted *p* (Holm by default).
- The correlation without control variables stands beside it, from the same rows.
- Refused: control variables that determine one another or determine *x* or *y*
  (more than 1 − 10⁻⁹ of the variance), fewer than *k* + 5 rows, constants. When
  less than a tenth of a variable is left, the result says so.

### Correlation matrix

Coefficients, intervals and the adjustment are those of Stage 36
(`variable_tables.py`, `docs/STAGE36_STATISTICAL_VALIDATION.md`). New: *n*, *M*, *SD* per variable and
the choice of the rows. *Pairwise*: each coefficient from everyone who has both
variables; the *n* differ and are named. *Listwise*: only people with every
variable; one *n*. The descriptives are of the people who enter: with listwise
rows those people, with pairwise rows everyone with a value.

### Groups on a question with several answers

- One person, one group. The base is the one of the description; *everyone who
  was asked* is no base of a test, because no answer is not a refusal of each
  answer.
- **Each answer:** Pearson's χ² of selected / not selected by group, Cramér's *V*;
  the *p*-values of the answers are one family. With two groups also the
  difference in percentage points with Newcombe's interval.
- **The whole question** (multiple marginal independence, Agresti & Liu, 1999):
  the sum of the χ² of the answers with the second-order Rao–Scott correction as
  in Bilder & Loughin (2004). The uncorrected sum is shown as such and gets no *p*.
- **Permutations:** the groups are dealt out anew among the same people, up to
  10,000 times, seed 55. Its null hypothesis is a little stricter: the same
  *patterns* of answers in all groups.
- An answer that everybody or nobody selected is not tested, and is named.

### Intervals of effect sizes

| Effect size | About | Method | Assumes |
|---|---|---|---|
| Hedges' *g* | δ = (μ₁ − μ₂) / σ | non-central *t*, turned round | normal, equal variances |
| *d* of one sample, *d*z | δ = μ / σ of the values or the changes | the same, *n* − 1 *df* | normal |
| η² of one-way ANOVA | the share of variance between the groups | non-central *F*, λ / (λ + *N*) | normal, equal variances |
| Cramér's *V*, Cohen's *w* | their value in the population | non-central χ² | large expected counts |
| rank-biserial *r*, two groups | P(A > B) − P(B > A) | DeLong's variance on the logit scale | nothing of the distributions |
| rank-biserial *r*, signed ranks | the same for the signed ranks | jackknife variance on the logit scale | nothing of the distributions |

The interval of *g* is the interval of δ. It is not multiplied by the correction
that turns *d* into *g*; some programs do multiply it (`effectsize` in R), and their
limits are smaller by that factor, about 1 % with 40 people per group.

**No interval**, and the result says so: η² of Welch's ANOVA, the rank-based effect
of Kruskal–Wallis (also in a batch), partial η² of ANCOVA and repeated measures,
Kendall's *W*. No method for them was validated here.

How often the intervals hold the true value was measured:
`docs/measurements/d55/README.md`.

## Independent references

`tests/reference/d55_reference.R` calculates 96 cases in R 4.3.3 without the
program, and its output is stored with the versions of the packages
(`tests/reference/d55_reference.json`). The tests compare the engine with it and need
no R. The data are in the file (invented) or are `examples/handbook_study.csv`.

| Method | Other software | Tolerance | Also compared with |
|---|---|---|---|
| *t* test, *d* and its interval | `t.test`, inversion of `pt` | 10⁻⁹ | – |
| Wilcoxon, exact with ties | `coin` 1.4.3 (Streitberg–Röhmel) | 10⁻⁹ | all sign patterns counted; SciPy without ties |
| Pseudomedian, median | `wilcox.test`, ordered values | 10⁻⁸ | coverage by simulation |
| Sign test, one proportion | `binom.test`, `contingencytables` 3.1.2 | 10⁻⁹; intervals 10⁻⁷ | sums of the binomial distribution |
| Two proportions | `fisher.test`, `prop.test`, `contingencytables` (Newcombe, Koopman, Miettinen–Nurminen) | 10⁻⁸; intervals 10⁻⁷ | all tables with the same margins |
| McNemar | `mcnemar.test`, `binom.test`, `exact2x2` 1.7.0 (mid-*p*), `contingencytables` | 10⁻⁹; intervals 10⁻⁷ | all ways to change |
| Goodness of fit | `chisq.test`, all possible samples | 10⁻⁹; simulated *p* 0.015 | Mendel's peas, by hand (χ² 0.470, *p* .925) |
| Partial correlation | `ppcor` 1.1 | 10⁻¹⁰ | the recursive formula; residuals of two regressions |
| Intervals of *g*, *d*, η², *V*, *w* | inversion of `pt`, `pf`, `pchisq`; `effectsize` 0.8.6 | 2·10⁻⁶; `effectsize` 10⁻⁴ | the tail areas; drawn non-central *t* values |
| Interval of rank-biserial *r* | `nparcomp` 3.0 (logit) | 2·10⁻⁶ | placements counted pair by pair |
| Several answers | `MRCV` 0.3.3; Bilder & Loughin's farmers | 10⁻⁸ | the published χ² 30.84, corrected 28.68, *p* .063 |

**Random tables.** `tools/compare_essentials_with_r.py` analyses small random tables with
ties, zeros, gaps and unequal groups by every method of D55A with random options, and
the R code that the program writes calculates them again. In 170 tables, 70 of them of
3 to 15 people, all 9,408 numbers were the same to 10⁻⁸, and every refusal had its
reason in words. Two things are not in that R code, and the tool asks R about them in
another way. With `--answers` the package `MRCV` tests groups on random questions with
several answers: 200 questions (2–7 answers, 2–5 uneven groups) gave the same to 10⁻⁹.
With `--effects` R calculates the intervals of *g*, *d*z, η², *V* and both rank-biserial
*r* from random groups, pairs and tables: 1,731 effect sizes, 45 of them without an
interval, were the same to 10⁻⁸.

The R code that the program writes for a researcher is a third way:
`tests/test_essential_r.py` runs 18 of these scripts with base R and compares with the
engine to 10⁻⁹. The Linux job of the CI installs R for it.

**Known differences to other programs.** SPSS uses the binomial distribution for
McNemar's test only below 25 changes. R's `wilcox.test` gives no exact *p* with ties
and applies a continuity correction by default. `effectsize` multiplies the limits of
*g* (above). `ppcor`'s Spearman is the one used here.

## Results saved before D55

A result keeps its text. The new wording (an interval beside an effect size, the
descriptives of the correlation table) appears only in analyses that are run
since. A project written by the version before D55 with one result of each of its
31 kinds of run was opened by the new version: all 31 texts were unchanged, with
calculated and with two decimals. `tests/test_saved_before_d55.py` keeps this.

**The other way round.** The project format is the same, so a version before D55 opens
a project of this one. That was tried with the version of D54, a saved plan and 47 results,
14 of them of the new methods: every page opens and every result shows its
text, but a report or an export bundle that contains a result of a new method stops with
an error, and the plan for the sample is not shown. Nothing is lost: the new version
writes both.

## Where it is

| | |
|---|---|
| Engine | `one_sample.py`, `categorical_tests.py`, `proportions.py`, `partial_correlation.py`, `response_tests.py`, `effect_intervals.py` |
| Runs | `analysis_runs.py` (`run_one_sample` …) |
| Registry, forms, advice | `workspace_methods.py`, `workspace_options.py`, `workspace_analyze.py` |
| Figures | `essential_charts.py` |
| Latvian and Russian | `essential_text.py` (pages), `essential_phrases.py` (sentences of the results), `refusal_phrases.py` (why nothing was calculated) |
| R code | `essential_r.py`, used by `export_bundle.py` |
| Example with counts that can be checked by hand | `examples/sample_workshop.csv`, made by `tools/make_workshop_example.py` |

## D55B: research planning

*Plan the sample* (`workspace_planner.py`) is a page of its own. It needs no data
and no project, and it is not an analysis: nothing in it takes the result of a
study. The calculation is `sample_planning.py`, which knows no window.

### Four things that are kept apart

| | Question | In the program |
|---|---|---|
| A priori power | How many people find an effect of this size? | *How many people do I need?* |
| Sensitivity | Which effect do these people find? | *What can I find with the people I can reach?* |
| Precision | How many people make the interval this narrow? | *How many people for a precise estimate?* |
| Uncertainty after the study | What do the data still allow? | the confidence interval of the result; **no power** |

There is no field for an observed effect, and the page says why power from a
result adds nothing (Hoenig & Heisey, 2001). A plan that is saved when the project
already has tests is marked as late, on the page and in the report.

### Definitions

α, power (as a chance), one- or two-sided, the ratio of two groups and the share
of people without usable data are the researcher's. α = .05, power = 80 %, equal
groups and a two-sided test stand in the form and can be changed; **an effect, a
spread or a share is never proposed**.

| Design | Effect is stated as | Test planned for | Power |
|---|---|---|---|
| One mean against a known value | difference and *SD*; or *d* | one-sample *t* | non-central *t*, *n* − 1 *df* |
| Two independent means | difference and one or two *SD*; or *d* | Welch's *t* | non-central *t* with the Welch–Satterthwaite *df* at the assumed spreads and sizes: exact for equal *SD* and sizes, else an approximation |
| Paired means | change and *SD* of the changes; or both *SD* and their correlation; or *d*z | paired *t* | non-central *t*, *n* − 1 *df* |
| Three to twelve means | group means and *SD*; *f*; or η² | one-way ANOVA, equal sizes | non-central *F*, λ = *f*² *N* |
| Correlation | *r* | Pearson's *r*, ρ = 0 | exact for a bivariate normal population: the non-central *t* averaged over the χ distribution of the spread of *x* |
| One proportion | known and expected percentage | exact binomial | every possible sample |
| Two proportions | both percentages | Fisher's exact test, or *z* | every possible table (to 1,000 people per group); or the normal approximation |
| Paired proportions | percentages that change each way | McNemar, exact binomial | every possible number of changes |

- The planned test is the one the program recommends for the data, so plan and
  analysis fit. With unequal *SD*, *d* uses the root of the mean variance.
- **People to analyse**: the smallest number that reaches the power. With an exact
  test the power goes up and down as people are added; the number given is the one
  from which on it stays at the goal in the sizes looked at (5 % and at least 12
  beyond the crossing), and the page says so.
- **People to recruit** = ⌈*n* / (1 − loss)⌉ for each group. The two numbers never
  share a name.
- **Smallest effect** (sensitivity): the effect whose power is the goal, by root
  finding. For shares, upwards and downwards from the given one.
- **Precision:** half of the expected interval: *t*; Welch; Fisher's *z* for *r*;
  Wilson; Newcombe. For a mean the page also gives the chance that the interval is
  no wider than asked, because its width depends on the spread of the sample.
- **If the effect is smaller:** power and people for 90 to 50 % of the assumed
  effect, and a figure for 100, 80 and 60 %.

### What it refuses or says

| | |
|---|---|
| A value is missing, is no number or out of range | beside its field; nothing is calculated |
| An effect of 0, equal shares, shares above 100 % together | refused with the reason |
| More than 100,000 people per group (20,000 for exact tests of counts, 1,000 for Fisher) | refused; for Fisher the *z* test is named as the way |
| A calculation that gives no number | refused. SciPy's non-central *t* is not a number in its far tails, and an early version turned that into a power of 1; the average over the χ distribution has no such place, and a test guards it |
| Fewer than 10 people in a group | the number, with a warning |
| Designs that are not here | named on the page: repeated measurements of several groups, clusters, regression and other models, ranks, equivalence |

### A rule of a programme

A minimum from a confirmed requirement profile (D54) stands beside the
calculation, by its name, with the sentence that neither replaces the other. It
changes no number. The decision, the number of people to recruit with its
reason, is the researcher's own field.

### The record

`planning_record.py` keeps the assumptions, the answer, the source of the
assumption, the decision and its reason, the minimum that was shown, the number of
tests the project had seen, and the versions. It is an entry of the project's log
(project format 6 unchanged); it is never changed, only withdrawn. It is shown
as it was saved. It can be linked to a hypothesis: then the check `H-N-PLANNED` says
when fewer people were analysed than planned. The report has a section *Sample
size*; without a project the plan can be saved as a Word file.

### Independent references

`tests/reference/d55b_reference.R` (R 4.3.3; `pwr` 1.3.0, `exact2x2` 1.7.0) calculates 160
cases; `tests/test_sample_planning.py` compares.

| Part | Other software | Agreement | Also compared with |
|---|---|---|---|
| *t* tests | `pwr.t.test`, `power.t.test(strict = TRUE)` | the same *n*; power to 10⁻⁹ (10⁻¹² seen) | Cohen's tables (1992) |
| Welch, unequal *SD* and sizes | R's `pt` with the same definition | 10⁻⁹ | 4,000 simulated studies: within 2 points |
| Correlation | R's `integrate` over the χ² density | the same *n*; 10⁻¹¹ | `pwr.r.test` (an approximation): at most 2 people apart; simulation |
| ANOVA | `pwr.anova.test`, `power.anova.test` | the same *n*; 10⁻⁹ | Cohen (1992); the example of the G\*Power 3.1 manual (10 groups, *f* = .25, power .95: 39 per group) |
| One proportion | `binom.test` on every sample | 10⁻¹² | 500 simulated studies, analysed by the program's own test |
| Two proportions | `fisher.test` on every table; `power2x2` | 2·10⁻⁶ (its own bound is 10⁻⁶) | the same |
| *z* test | `power.prop.test` | the same *n*; 10⁻⁹ | – |
| McNemar | `binom.test` on every table | 10⁻¹² | the same |
| Widths | `qt`, `prop.test`, the formulas in R | 10⁻⁹ | asking for the width gives the same *n* again |

**Random assumptions.** `tools/compare_plans_with_r.py` plans random studies of every
design. In 449 plans the planned people always reached the wanted power, and one person
fewer in a group never did where the power grows with every person. The power of 390 of
them was calculated in R (exact tests by looking at every possible sample, up to 90
people per group for Fisher's test and 400 pairs for McNemar's) and was the same to
10⁻⁹.

**Known differences.** G\*Power's *t* test for two groups assumes equal spreads; with
unequal sizes its *n* is a little smaller than here, because Welch's test has fewer
degrees of freedom. For a correlation `pwr` uses an approximation. For one
proportion G\*Power splits α between the tails, while the program's binomial test adds
the outcomes that are no more likely than the observed one.

### Where it is

| | |
|---|---|
| Calculation | `sample_planning.py` |
| Words, three languages | `planning_text.py` |
| Figure | `planning_chart.py` |
| Record, report, Word file | `planning_record.py`, section `sample_plan` of `research_report.py` |
| Page | `workspace_planner.py` |

## D55C: models

| New analysis | Key | Module |
|---|---|---|
| Logistic regression with quantitative and categorical predictors, an optional product, adjusted percentages | `logistic_model` | `logistic_model.py`, `model_design.py` |
| Two-way ANOVA: two grouping variables and their interaction | `factorial` | `factorial_anova.py`, `model_design.py` |

The methods `logistic` (quantitative predictors, 0/1 outcome), `linear_model` and
`ancova` are unchanged, and so is every result saved with them. For the same data
`logistic` and `logistic_model` give the same model (a test compares them).

### What the researcher decides

None of these has a default, and the analysis does not run before they are
given: the **event**, the **reference category** of each categorical predictor, the
**type of the sums of squares**, whose means are compared, and how the other
categories are **averaged**. An answer about a category belongs to its variable:
when the variable is changed the answer is gone. All of them are saved with the
result, written into the report and into the R code. There is no stepwise
selection and no choice of predictors by *p*.

### Definitions

**Logistic model.** logit P(event) = *b*₀ + Σ *b* *x* + Σ 0/1 columns + one product,
maximum likelihood by Newton's method on the complete rows.

| | |
|---|---|
| Categories | 0/1 columns, one for each category but the reference; at most 12 categories in a variable and 24 columns in a model |
| Product | the products of the columns of two named predictors: number × number, number × category or category × category |
| Coefficients | *b*, its standard error, Wald's *z*; odds ratio with the interval of *b*, exponentiated |
| Each predictor as a whole | likelihood ratio χ²: 2 (log *L* with it − log *L* without it). A predictor of the product is tested together with the product |
| Overlap | GVIF and GVIF^(1/(2·*df*)) (Fox & Monette, 1992), from the covariances of the estimates |
| Fit | likelihood ratio χ² against the model without predictors, McFadden's *R*², AUC in the same sample, AIC, the number of steps to convergence |
| Adjusted percentages | of one categorical predictor: the log odds at the means of the quantitative predictors, other categories averaged *equally* or *as often as their combinations occur*, with Wald's interval, turned back into percentages. If the predictor is in the product: in each category of the other one, or at its mean and one *SD* below and above |
| Comparisons | odds ratios between all pairs of categories; the *p*-values of the table are one family. A single comparison has its own *p* and no adjustment |

**Two-way ANOVA.** A mean for every combination of two variables, least squares.

| | |
|---|---|
| Type II | each variable after the other, without the interaction: *SS*(A \| B), *SS*(B \| A) |
| Type III | each variable after the other and the interaction, with sum-to-zero columns, so that every combination counts the same |
| Interaction | *SS*(AB \| A, B), the same in both |
| *F* | against the mean square within the combinations of the full model, in both types |
| Effect size | partial η² = *SS* / (*SS* + *SS* within), with the interval of λ / (λ + *N*) from the non-central *F* distribution; "—" when *F* is smaller than chance alone allows |
| Estimated means | averaged over the other variable (*equally* or by *frequency*) or within its categories; *t* intervals from the mean square within |
| Spreads | Levene's test with medians |

Type I is not offered: its answer depends on the order in which the variables are
typed.

### Separation

Before a logistic model is fitted, a linear programme looks for a combination *b* ≠ 0
of the columns with *s* · *x*ᵀ*b* ≥ 0 for every person (*s* = 1 for the event, −1
otherwise). If there is one, at least one odds ratio has no finite estimate
(Konis, 2007), and the analysis **stops**, says whether the separation is complete or
quasi-complete, and names the predictors. Software that does not look for it
returns odds ratios like 10⁸ with intervals from 0 to infinity. A penalized model
(Firth) would give an estimate and is not in the program.

**Almost separated** data do have a finite estimate, and the analysis gives it with a
warning that stands first and in the summary. It looks at the standard error of each
log odds ratio where the data are: per standard deviation or against the reference
category, with the quantitative predictors at their means, so neither a unit nor the
place of a zero changes the answer. Above 2 the upper limit of the 95 % interval is
more than 2500 times the lower one. The limit of 2 is a convention, not a test. In 300
random data sets of 90 to 420 people it was passed in 5, each with a product.

### A zero outside the data

Beside a product the odds ratio of a predictor holds where the other one is 0. When a
quantitative predictor never comes near 0 (a year, an age), that odds ratio describes
nobody: comparing two courses over the years 2012 to 2024 gave 6 · 10⁻²⁶⁰, for the
year 0. The result says that nobody has the value 0 and between which values the data
lie. On request the quantitative predictors of the product are mean-centred, as in the
linear model; the default is no, as in other programs. It is the same model: the
product, the tests of the predictors and the adjusted percentages do not change.

An odds ratio whose logarithm is beyond ±700 fits into no number a computer holds. It
is not written as 0 or as infinity: the cell is empty, and the result names the
predictor and asks for a unit and a zero that occur in the data. An upper limit beyond
that is written ∞.

The older logistic regression (key `logistic`) has the same questions since D55D. Its
limits are judged at the means of the predictors and for one standard deviation of what
a predictor has of its own; an odds ratio whose limits go beyond *e*^±22 is "—" with a
sentence. A calendar year is an ordinary predictor there, and only its constant, the
odds in the year 0, has no number.

### Predictors that are copies

Since D55D every regression model (ordinary, hierarchical, linear with categories,
logistic, path models, moderation, ANCOVA) looks at its columns before it calculates.
In the order in which they were chosen, each column is compared with what the ones
before it can say (QR decomposition of the columns scaled to length 1). If less than
10⁻⁷ of its length is left, it holds nothing of its own, the analysis stops, and the
predictors are named. It is the rule and the limit of R's `lm`, which leaves such a
column out and shows `NA` for it; here the researcher decides which one to leave out. Strong correlation that is not a copy is a warning (VIF), not a refusal.

Before, the equations were solved whatever the columns were, and the answer consisted
of rounding errors: *b* = −1,869,514 and *p* = .020 for a predictor beside its copy.
Saved results stay as they are; repeating such an analysis is refused.

### What it refuses or says

| | |
|---|---|
| The outcome has not exactly two categories; a grouping variable has not 2–6 | before the run, with the number found |
| Separation; predictors that determine one another; no convergence in 100 steps | stops with the reason; no number |
| Fewer than 10 people, or fewer than 5 for each column, in the rarer category of the outcome | stops |
| Fewer than 10 for each column; an odds ratio that the data hardly determine | the result with a warning |
| A combination of the two variables with nobody in it, or with one person; no spread within the combinations | stops |
| Nobody with complete data in the reference category | stops and asks for another one |
| GVIF^(1/(2·*df*)) above √5 (a VIF of 5), categories with fewer than 5 people, a smallest combination of fewer than 5, combinations that differ more than twice in size, Levene's *p* < .05 | the result with a warning |

### Independent references

`tests/reference/d55c_reference.R` (R 4.3.3; `car` 3.1.2, `emmeans` 1.10.0) calculates on
`examples/handbook_study.csv`, on R's own `warpbreaks` and on invented uneven data:

| Part | Other software | Agreement |
|---|---|---|
| Coefficients, odds ratios, fit, for four models with each kind of product | `glm` | *b* 10⁻⁸; standard errors 10⁻⁶ (`glm` takes them from the step before its last) |
| Likelihood ratio tests | deviances of nested `glm` | 10⁻⁷ |
| GVIF | `car::vif` | 10⁻⁷ |
| Adjusted percentages, comparisons, both ways to average, Holm | `emmeans` | 10⁻⁷ |
| Separation | 78 small random tables: in 47 the coefficients of `glm` grow with every step | the same 47 |
| Type II and Type III *F*, *p*, partial η² | `car::Anova` | 10⁻⁸ |
| Interval of partial η² | inversion of `pf` | 10⁻⁷ |
| Estimated means and differences | `emmeans` | 10⁻⁸ |
| `warpbreaks` | the published table: *F* = 8.50, 3.77, 4.19 | the same |

The stored cases are few, so `tools/compare_models_with_r.py` compares random uneven
data as well (missing values, 2–5 categories, each kind of product, with and without
centring, both ways to average, each correction). In 720 data sets (seeds 551230 and
7) all 50,044 numbers agree to 10⁻⁹ or better, GVIF to 10⁻⁶. For this the covariance
of `glm`'s last step is calculated in R from its fitted values.

The R code for the researcher (`model_r.py`) is a third way: base R alone, without
`car` and `emmeans`, compared with the engine to 10⁻⁹ in nine analyses
(`tests/test_essential_r.py`). How often the intervals hold the true value is in
`docs/measurements/d55/README.md`.

**Known differences.** SPSS takes Type III and, for a categorical covariate of a
logistic regression, the last category as the reference unless told otherwise.
`effectsize` in R divides λ by λ + *df*₂ instead of λ + *N*, so its limits of partial η²
are a little larger (in the Handbook's example .132 instead of .128).

### Not done in D55C

These were weighed and left out; nothing in the program offers them.

| | Why |
|---|---|
| Three and more factors, covariates beside two grouping variables | the number of tests and of choices grows, and each needs its own safeguards; the linear model with categories covers a covariate without estimated means |
| Repeated measurements with a grouping variable | needs a mixed model, which D55 excludes |
| Estimated means and contrasts for the linear model and for ANCOVA with the new choices of averaging | would change the output of validated methods; a separate step |
| Several products, products of three predictors | one named product can still be read |
| Penalized (Firth) or exact logistic regression | no validated implementation here; the program stops and says so |
| Ordinal and multinomial outcomes, robust standard errors for the logistic model | not validated |
| A test that a predictor is linear in the log odds | none is trustworthy as an automatic rule; the researcher confirms the check |
| Tukey's method for the pairs of a two-way table | Holm, Benjamini–Hochberg and Bonferroni are offered |

### Where it is

| | |
|---|---|
| Columns, reference categories, averaging | `model_design.py` |
| Engine | `logistic_model.py`, `factorial_anova.py` |
| Figures | `model_charts.py` |
| Latvian and Russian | `model_text.py` (pages), `model_phrases.py` (sentences of the results) |
| R code | `model_r.py` |
| Fields for reference categories and variables | `workspace_options.py`, the kinds `references` and `variable` in `workspace_methods.py` |
