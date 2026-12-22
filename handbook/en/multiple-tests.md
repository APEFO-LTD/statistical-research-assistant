---
title: Many tests at once
summary: Why the risk of a false finding grows with the number of tests, and how Holm’s correction controls it.
keywords: multiple comparisons, multiple testing, Bonferroni, Holm, Benjamini-Hochberg, FDR, familywise error, correction, adjusted p
---
Each test at α = .05 has a 5% risk of a false alarm if there is no effect. Ten such tests together have a risk of about 40%.

## A family of tests

Tests that answer *one question* form a family: stress correlated with four other variables, for instance. Correct within the family. For separate questions planned in advance many methodologists ask for no common correction, but practice differs between fields. Ask your supervisor, and say in the report what you corrected and what you did not.

## Which correction

- **Holm** controls the risk of even one false alarm. It is the program’s default and is never less powerful than Bonferroni.
- **Benjamini–Hochberg** controls the expected share of false findings among the significant ones. It suits exploratory work with many tests.
- **Bonferroni** multiplies each *p* by the number of tests. It is simple and strict.

## Example

Stress was correlated with four variables of the Handbook study:

| Variable | *r* | *p* | *p* after Holm |
|---|---|---|---|
| Sleep | {{corr_sleep.r}} | {{corr_sleep.p}} | {{holm.sleep}} |
| Engagement | {{corr_eng.r}} | {{corr_eng.p}} | {{holm.eng}} |
| Second exam | {{corr_exam.r}} | {{corr_exam.p}} | {{holm.exam}} |
| Study hours | {{corr_hours.r}} | {{corr_hours.p}} | {{holm.hours}} |

The correlation with the exam is below .05 alone, but not after the correction. Report it as not statistically significant in this family. The coefficient itself does not change.

## Report

> The *p*-values of the four correlations were corrected by Holm’s method.

> [!WARNING]
> Decide what the family is before you see the results. Dividing one family into small ones to escape the correction defeats its purpose.
