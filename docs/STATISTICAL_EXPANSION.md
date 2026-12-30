# Statistical expansion (D55): definitions, references, limits

What the program calculates since D55, exactly how, what it was compared with,
and what it still does not do. The decision and its reasons are D55 in
`docs/product/sai/IMPLEMENTATION_DECISIONS.md`; the texts for researchers are in
the Research Handbook.

| Slice | What | State |
|---|---|---|
| D55A | Essential methods and reporting | implemented and compared with R; the owner's manual acceptance is open |
| D55B | Research planning: sample size, power, precision | see [below](#d55b-research-planning) |
| D55C | Categorical predictors and selected models | see [below](#d55c-models) |

"Compared" means a calculation by other software or from the definition, never
a second call of the same function. **No statistician outside the project has
reviewed any of it**, and nothing here may be read as such a review.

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

## Where it is

| | |
|---|---|
| Engine | `one_sample.py`, `categorical_tests.py`, `proportions.py`, `partial_correlation.py`, `response_tests.py`, `effect_intervals.py` |
| Runs | `analysis_runs.py` (`run_one_sample` …) |
| Registry, forms, advice | `workspace_methods.py`, `workspace_options.py`, `workspace_analyze.py` |
| Figures | `essential_charts.py` |
| Latvian and Russian | `essential_text.py` (pages), `essential_phrases.py` (sentences of the results) |
| R code | `essential_r.py`, used by `export_bundle.py` |
| Example with counts that can be checked by hand | `examples/sample_workshop.csv`, made by `tools/make_workshop_example.py` |
