---
title: Why a number can differ from SPSS
summary: Sixteen places where correct programs give different numbers, and which SPSS row to compare with.
keywords: SPSS difference, different result, not the same, mismatch, quartiles, percentiles, equal variances not assumed, Bonferroni, exact, asymptotic
---
Two correct programs can print different numbers because they use different definitions or defaults. The right column follows the documentation of SPSS [@spssdocs]. Compare like with like:

| Analysis | In this program | In SPSS, compare with |
|---|---|---|
| Two groups, means | Welch’s *t* test | The row *Equal variances not assumed* |
| Levene’s test | Distances from the median | *Based on Median* in Explore |
| Hedges’ *g* | A common approximation of the correction | *Hedges’ correction*; the third decimal may differ |
| Mann–Whitney *U* | *U* of the first group | SPSS shows the smaller of the two values; *p* is the same |
| Kruskal–Wallis pairs | Dunn’s test with Holm | SPSS corrects by Bonferroni, so its adjusted *p* is equal or larger |
| Two grouping variables | You choose Type II or Type III | *Univariate* takes Type III unless you change it under *Model* |
| Repeated measures | Greenhouse–Geisser | The row *Greenhouse-Geisser* |
| Spearman’s ρ | *p* by permutation, up to 500 cases | SPSS uses an approximation; *Correlations: one variable with several* offers it too |
| 2 × 2 table | Pearson’s χ² without correction | *Pearson Chi-Square*, not *Continuity Correction* |
| Logistic regression with categories | You name the reference category | *Categorical* takes the last one unless you change it; with another reference the odds ratios differ, the model does not |
| McNemar’s test | *p* from the binomial distribution, for any number of changes | *2 Related Samples* uses it only when fewer than 25 people changed; you can choose χ² here |
| One or two percentages | Wilson’s and Newcombe’s intervals | *Proportions* offers several: choose *Wilson Score* and *Newcombe* |
| Quartiles | Linear interpolation (type 7) [@hyndman1996] | SPSS uses another definition; small samples differ visibly |
| McDonald’s ω | Maximum likelihood on correlations | Another estimator; the second decimal may differ |
| EFA | You choose the number of factors | Set the same extraction, number and rotation; signs may be reversed |
| Bootstrap intervals | A fixed seed | Another random draw; the last decimals differ |

## When the difference is large

Then something else is different. Check in this order:

1. **The number of cases.** Different *N* means that missing values were treated differently.
2. **Missing codes.** Is 99 a missing code in one program and a value in the other?
3. **Reversed items.** Were they reversed before the score was formed?
4. **A filter or a weight** still switched on in SPSS.
5. **The variables.** An older version of the file?

## A p-value of .000

SPSS prints .000 when *p* is smaller than .0005. Write *p* < .001.

> [!TIP]
> Say in the report which program and version you used, and name the method precisely: *Welch’s t test*, not only *t test*. Then a reader can explain a small difference.
