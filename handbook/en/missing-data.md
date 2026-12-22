---
title: Missing data
summary: Why answers are missing, what the program does with incomplete rows, and what to report.
keywords: missing values, listwise, pairwise, complete case, MCAR, MAR, MNAR, imputation, dropout, non-response
---
## Three kinds of missing

- **Completely at random:** a page was not printed. The remaining data are a smaller, fair sample.
- **At random, given what you know:** older people skip the item on social media more often, and you know their age.
- **Not at random:** people with a high debt do not answer the question about debt. The remaining answers are biased, and the data alone cannot show by how much.

No test can prove which kind you have. Think about why people did not answer.

## What the program does

- Each analysis uses the rows that are complete for *its* variables and says how many it left out.
- In a correlation table each pair has its own sample size.
- A scale score follows the rule you set: at least so many items answered, otherwise no score.
- Nothing is filled in. Multiple imputation is not available here; dedicated tools such as the R package *mice* do it.

## How much is too much?

There is no sound universal limit. A few per cent without a pattern rarely change a conclusion. When more is missing, compare the people who answered with those who did not, and discuss the difference.

> Of {{study.rows}} students, {{exam2.missing}} had no second exam mark and were left out of the analyses that use it ({{exam2.n}} complete cases).

> [!WARNING]
> Do not replace missing answers with the mean of the column. It makes the spread of the data look smaller than it is, and the p-values too small.
