---
title: Many tests at once
summary: Why the risk of a false finding grows with the number of tests, and what each correction can and cannot do.
keywords: multiple comparisons, multiple testing, Bonferroni, Holm, Benjamini-Hochberg, FDR, familywise error, correction, adjusted p value, raw p
---
A test at α = .05 has a 5% risk of a false alarm *if its null hypothesis is true*. Now take ten *independent* tests where *none* of the ten effects exists. Statisticians call this the *global null hypothesis*. The chance of at least one false alarm is then 1 − .95¹⁰, about 40%.

Both conditions matter. Tests on the same people are usually related; the chance then lies somewhere between 5% and 50%. And where some of the effects are real, fewer false alarms are possible. The example shows the direction, not your exact risk.

## A family of tests

Tests that answer *one question* form a family: stress correlated with four other variables, for instance. Correct within the family. For separate questions planned in advance many methodologists ask for no common correction, but practice differs between fields [@shaffer1995]. Ask your supervisor, and say in the report what you corrected and what you did not.

## Which correction

| Correction | What it controls | When it holds | Its limits |
|---|---|---|---|
| **Holm** | The risk of even one false alarm in the family | Always, however the tests are related [@holm] | Misses more real effects than no correction does |
| **Bonferroni** | The same | Always [@dunn1961] | Never better than Holm, often stricter. Its advantage is simplicity: *p* times the number of tests |
| **Benjamini–Hochberg** | The expected *share* of false findings among the significant ones | Tests that are independent, or related in a positive way [@benjamini1995; @benjamini2001] | Says nothing about a single finding: of 20 significant results at .05, one may be false on average |

The program uses Holm unless you choose another. Benjamini–Hochberg suits exploratory work with many tests, where the next study will sort out the findings. It does not suit a claim that must hold for every single hypothesis.

## What no correction can do

- It covers only the tests you name. Analyses that were tried and left out of the report stay uncorrected.
- It changes neither the coefficient nor its confidence interval. The intervals stay *individual*; see [Confidence intervals](confidence-intervals.md).
- It does not repair a biased sample, a poor measure or a wrong model.
- Do not apply it twice: the pairwise comparisons after ANOVA and Kruskal–Wallis are corrected already.

## Example

In the *Handbook study*, `stress` was correlated with `sleep_hours`, `engagement`, `exam_2` and `study_hours` by Pearson’s *r*, in one run of *Correlations: one variable with several*. The scores `stress` and `engagement` are made in [Tutorial 2](tutorial-scales.md).

| Variable | *r* | *p* without correction | *p* after Holm |
|---|---|---|---|
| Sleep | {{corr_sleep.r}} | {{corr_sleep.p}} | {{holm.sleep}} |
| Engagement | {{corr_eng.r}} | {{corr_eng.p}} | {{holm.eng}} |
| Second exam | {{corr_exam.r}} | {{corr_exam.p}} | {{holm.exam}} |
| Study hours | {{corr_hours.r}} | {{corr_hours.p}} | {{holm.hours}} |

The correlation with the exam is below .05 alone, but not after the correction. Report it as not statistically significant in this family. The coefficient itself does not change.

## Report

> The *p*-values of the four correlations were corrected by Holm’s method; the 95% confidence intervals are individual.

Never write a corrected *p* without saying so, nor an uncorrected one that a reader could take for corrected. The program names both: *p (unadjusted)* and *p (Holm)*.

> [!WARNING]
> Decide what the family is before you see the results. Dividing one family into small ones to escape the correction defeats its purpose.
