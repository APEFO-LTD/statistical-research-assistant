---
title: Goodness of fit: counts against an expected distribution
summary: The chi-square test of goodness of fit: do your categories follow the shares that you expected?
keywords: goodness of fit, chi-square, expected distribution, expected frequencies, population shares, representativeness, equal shares, Monte Carlo, Cohen w, one categorical variable
---
Use this test for one categorical variable and a distribution that you can name: the shares in the population, the ratio that a theory predicts, or equal shares.

## You state what you expect

The program does not guess the expected distribution. You choose one of three ways and see the numbers before the test runs:

- **Equal shares.** This is a claim too: *nobody prefers any of the four answers*.
- **Your own shares** in per cent. They must add up to 100; the program tells you when they do not. For a ratio such as 9 : 3 : 3 : 1 enter 56.25, 18.75, 18.75 and 6.25.
- **Your own counts.** They must add up to the number of people in the sample.

Give the source of the expected shares in the text. Expected shares that were calculated from the same sample need another number of degrees of freedom, and this test does not know it.

A category that you expect and nobody chose belongs in the test with a count of 0. A category that you left out stops the test, because then the shares are not those of the whole.

## What it calculates

χ² adds up the distances between observed and expected counts, each measured against the expected one [@pearson1900]. With small expected counts the χ² distribution is only roughly right [@cochran1954]. The program warns when an expected count is below 5 and offers a *p*-value from simulated samples [@hope1968]; its seed is saved, so the number can be repeated.

Cohen's *w* [@cohen1988] says how far the shares are from the expected ones; 0 means no distance. The table shows where: each category has its share with an interval, the expected share and an adjusted residual. A residual beyond −2 or 2 points to a category that stands out; it is not a test of its own.

## Example

The sample dataset *Before and after a workshop* (`sample_workshop.csv`), `programme`. Suppose that at the university 40% study business, 35% engineering and 25% social sciences.

> The participants came from the three programmes about as expected from the shares at the university (40%, 35% and 25%), χ²({{fit.df}}, *N* = {{fit.n}}) = {{fit.chi2|local}}, *p* {{fit.p|local}}, *w* = {{fit.w|local}}, 95% CI [{{fit.w_low|local}}, {{fit.w_high|local}}].

## How to read it

- *Not significant* does not prove that the sample is a small copy of the population. The interval of *w* shows which distances remain possible.
- *Significant* says that at least one share is different, not which one. Look at the residuals.
- A sample can match the population in the study programme and still differ in everything else. The test speaks about this one variable.

> [!NOTE]
> For two categorical variables you need the test of independence: [Two categorical variables](chi-square.md). For one category against a known share see [Percentages: one share, or the difference of two](proportions.md).
