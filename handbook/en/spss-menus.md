---
title: SPSS menus and where to find the same here
summary: The common SPSS menu commands and their places in this program, including what is missing.
keywords: SPSS menu, Analyze, Transform, Data, Graphs, equivalent, where is, crosstabs, frequencies, recode, compute, select cases
---
The left column has the English menu commands of SPSS [@spssdocs].

| In SPSS | Here |
|---|---|
| Variable View: Measure | *Data → Variables*, measurement level |
| Transform → Recode into Different Variables | *Data → Prepare*, recode |
| Transform → Compute, `MEAN.5(…)` | *Data → Scales*, mean with a minimum of answered items |
| Frequencies, Descriptives | *Descriptive statistics*, one variable or many |
| Explore | *Explore distributions* |
| Multiple Response → Define Variable Sets, Frequencies | *Data → Several answers* and *Questions with several answers* |
| Multiple Response → Crosstabs | The same, *Also for each group of*; a test of the groups if you choose one |
| Crosstabs with chi-square | *Chi-square test of independence* |
| One-Sample T Test | *One sample against a known value*, *t* |
| One-Sample Proportions | *One proportion* |
| Independent-Samples Proportions | *Two independent proportions* |
| Independent-Samples T Test | *Two independent groups*, Welch’s *t* |
| Paired-Samples T Test | *Two paired measurements* |
| One-Way ANOVA with post hoc tests | *Three or more groups* and its pairwise comparisons |
| Univariate with a covariate | *ANCOVA* |
| Univariate with two fixed factors | *Two grouping variables (two-way ANOVA)* |
| Repeated Measures, one factor | *Three or more repeated measurements* |
| Nonparametric: 2 Independent Samples | *Two independent groups*, Mann–Whitney *U* |
| Nonparametric: K Independent Samples | *Three or more groups*, Kruskal–Wallis |
| Nonparametric: 2 Related Samples | *Two paired measurements*, Wilcoxon |
| Nonparametric: K Related Samples | *Three or more repeated measurements*, Friedman |
| Nonparametric: Chi-Square | *Distribution against an expected one* |
| Nonparametric: 2 Related Samples, McNemar | *Change of a share in the same people* |
| Correlate → Bivariate | *Correlation*, or a table of many correlations |
| Correlate → Partial | *Partial correlation* |
| Regression → Linear | *Linear regression*; with categories *Linear model with categorical covariates* |
| Regression → Binary Logistic | *Binary logistic regression*; with categories *Logistic regression with categorical predictors* |
| Dimension Reduction → Factor | *Exploratory factor / component analysis* |
| Scale → Reliability Analysis | *Scale quality: α, ω and item diagnostics* |
| PROCESS Models 1, 4, 7 and 14 | *Moderation*, *Mediation*, *Conditional process* |
| Chart Builder | *Edit chart* on a result |

## Not available here

- Select Cases, Split File and Weight Cases: prepare the subset before you open the file.
- ANOVA with three or more factors, MANOVA, mixed designs and mixed models.
- Tests of more than two categories in the same people, such as McNemar–Bowker and Cochran’s *Q*.
- Ordinal and multinomial regression, survival analysis, cluster analysis.
- Syntax and macros.

If you need one of these, stay with SPSS, or use R, jamovi or JASP for that step, and say so in the report.

> [!NOTE]
> SPSS and PROCESS are products of other companies. This program is not affiliated with them, and it is not a full replacement for either.
