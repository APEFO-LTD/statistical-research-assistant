---
title: Missing data
summary: Why answers are missing, what that does to a result, what the program does with incomplete rows, and what to report.
keywords: missing values, listwise, pairwise, complete case, MCAR, MAR, MNAR, imputation, dropout, non-response
---
## Three kinds of missing

The distinction goes back to Rubin [-@rubin1976]:

- **Completely at random (MCAR):** a page was not printed. The remaining data are a smaller but fair sample.
- **At random, given what you know (MAR):** older people skip the item on social media more often, and you know their age. An analysis that takes age into account can allow for this.
- **Not at random (MNAR):** people with large debts skip the question on debts. The remaining answers are shifted, and the data alone do not show by how much.

A test can speak against the first kind [@little1988]; this program does not have one. No test can tell the second kind from the third, because the answer lies in the values you do not have. Think about why people did not answer, and write it down.

## What the program does

- Each analysis uses the rows that are complete for *its* variables and says how many were left out.
- In a table of correlations each pair has its own sample size.
- A scale score follows your rule: at least so many items answered, otherwise no score.
- Nothing is filled in. Multiple imputation is not available here; it needs specialised tools such as the R package *mice*.

## How much is too much?

The percentage alone does not answer this. What missing values do to a result depends on three things together:

1. **Why they are missing.** A few per cent lost for a reason tied to the outcome can shift a result more than a fifth lost completely at random.
2. **Where they are missing:** in the outcome or in a predictor, in one group more than in another, on one occasion or on all.
3. **Which analysis you use.** Leaving out incomplete rows always costs precision. It gives no bias when values are missing completely at random, nor in a regression when the reason depends only on the predictors in the model. Otherwise it can [@hughes2019; @schafer2002].

So limits such as 5% or 10% are no safe rule, and the share of missing values should not choose the method by itself [@madleydowd2019]. Compare those who answered with those who did not on everything you know about both, and discuss the difference.

> Of the {{study.rows}} students, {{exam2.missing}} had no mark in the second exam and were left out of the analyses that use it ({{exam2.n}} complete cases).

This sentence describes `exam_2` of the *Handbook study*.

> [!WARNING]
> Do not replace missing answers with the column mean. The spread then looks smaller than it is, relations are distorted, and *p*-values come out too small.
