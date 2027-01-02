# Known limits, and what the program does not have

This list is part of the package because a reviewer should not have to find it out. It is not complete: what is missing is worth a remark in the checklist.

## 1. What the comparison can show, and what not

- The reference scripts were written by the developer of the program. They use R's own functions wherever R has them, but a wrong idea of a method would be in both. The definitions are there to be read for this reason.
- The cases are invented. They cover every analysis, but not every combination of options.
- Agreement was also tried on random data: 170 tables with 9,408 numbers for the one-sample, proportion, McNemar, goodness-of-fit and partial methods, 720 data sets with 50,044 numbers for the models with categories, 1,731 effect sizes with intervals, 200 questions with several answers and 390 planned samples, all without a difference. The tools for it need the program.
- How often the intervals hold the true value was measured by simulation for the effect sizes, and is reported in the repository (`docs/measurements/d55`).
- Nobody has worked through every screen on a real Windows computer yet, and no native speaker has reviewed the Latvian and Russian texts.

## 2. Limits of every method

- **Independence cannot be seen in a table.** The program asks the researcher to confirm it. If whole classes were given a method, it treats the pupils as independent and its *p* is too small (case GRP-08).
- **Missing values** are left out, complete cases by analysis. This is right only when they are missing completely at random, or for a regression when they depend on its predictors only (case COR-03). There is no imputation and no test of the reason.
- **Small samples.** Below a minimum the program refuses. The minima are conventions of the program, stated in the definitions, and not results of theory.
- **Many analyses.** A table is adjusted for the number of its tests, a project of many tables is not. The program lists every analysis that was run.
- **A test of an assumption** is shown and decides nothing, except for the equal slopes of an analysis of covariance.
- **Decimals.** Reports show two decimals, or what the researcher chose; results have all digits.

## 3. Numerical limits

- **Large values that differ little.** Adding 1,000,000,000 to values with a spread of 8 leaves about 7 digits of the standard deviation (cases DES-05, GRP-06, ONE-05). This is what double precision has left, in R as well. The program does not warn about it.
- **Data sets of NIST.** Means and standard deviations have 13 to 15 right digits, and 8 where the data leave no more. Analysis of variance: 10 to 15 digits, 2 to 4 on the three sets whose values agree in 13 digits. Regression: 6 to 12 digits; the worst is Pontius (6), where R's `lm` has 12. The set Filip, a polynomial of the tenth degree, is refused as collinear, as `lm` does with its usual tolerance.
- **Units.** A predictor whose values are about 10¹³ times those of the constant is refused, with the advice to use a larger unit.
- **Tukey's *p*** is right to about 10⁻¹³ in absolute terms; smaller ones are shown as < .001 (cases OMN-07 to OMN-09).
- **Permutation *p*** has a smallest value: .001 with 1,999 orders. The result says when it is reached.
- **Factors.** Principal axes stop after 50 steps; a solution that has not settled is refused.

## 4. Limits of single methods

| Method | Limit |
|:--|:--|
| alpha, omega | answers are treated as numbers; no polychoric correlations, no hierarchical omega; omega is for one factor |
| factors | no scores, no fit indices, no confirmatory model; components are not rotated |
| Spearman, two variables | no interval; the table of correlations has one |
| shares of a question with several answers | intervals are individual; the comparison of groups is by χ² or permutation, with no model |
| Welch's *t* | the interval of *g* assumes equal variances, the test does not |
| analysis of variance | no contrasts planned in advance; no interval for the effect sizes of Welch's analysis and of ranks |
| repeated measures | no grouping variable; no interval for partial η² and Kendall's *W* |
| linear model | one product of two predictors; adjusted means only in the covariance and two-way analyses |
| covariance | up to 6 groups and 3 covariates; reliability of a covariate is not corrected |
| logistic regression | no penalized or exact estimate, no calibration, the area under the curve is of the same sample |
| mediation and moderation | models 1, 4, 7 and 14; no mediators in a row, no latent variables, no outcome of 0 and 1 |
| planner | no clusters, no repeated measures with groups, no regression, no ranks, no equivalence |

## 5. Not in the program

Offered nowhere, and not shown as coming in the program: Student's test with a pooled variance; Type I sums of squares; stepwise selection of predictors; tests of equivalence; Bayesian methods; mixed and multilevel models, generalized estimating equations and standard errors for clusters; repeated measures with groups; multivariate analysis of variance; three and more factors; ordinal, multinomial and count regression; robust and quantile regression; survival analysis; time series; structural equation models, confirmatory factor analysis and item response theory; agreement (kappa, intraclass correlation); stratified tables (Cochran–Mantel–Haenszel) and log-linear models; multiple imputation; weights and complex samples; cluster analysis; meta-analysis.

## 6. Where other software gives another number

| | SAYVIQ | Elsewhere |
|:--|:--|:--|
| Quartiles | type 7 (as R, Excel) | SPSS: type 6 |
| Varimax and oblimin | without Kaiser's normalization | SPSS and R's `varimax` normalize unless told otherwise |
| Mann–Whitney | exact only without ties and with up to 8 people in the smaller group | R: up to 49 in each group; SPSS shows both |
| Wilcoxon signed ranks | no continuity correction | R's `wilcox.test` corrects by default |
| Spearman's *p* for two variables | permutations | R: exact, a series expansion or *t*; SPSS: *t* |
| Hedges' *g* | the interval is not multiplied by *J* | `effectsize` in R multiplies it |
| η² and partial η² | λ / (λ + *n*) | `effectsize` in R divides by λ + *df*₂ |
| Rank effect of Kruskal–Wallis | (*H* − *k* + 1) / (*n* − *k*), called ε² in one method and η²~H~ in another | names and formulas differ between books |
| Repeated measures | Greenhouse–Geisser always | SPSS shows four versions and Mauchly's test |
| Logistic regression with categories | the reference category is chosen each time | SPSS: the last one |
| McNemar | exact by default for any number of changes | SPSS: below 25 changes |
