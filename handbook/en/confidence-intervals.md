---
title: Confidence intervals
summary: How to read an interval, what 95% refers to, and which intervals the program calculates.
keywords: CI, 95% CI, interval, precision, margin of error, bootstrap, uncertainty
---
An estimate from a sample is never exact. A 95% confidence interval shows the range of true values that fit your data reasonably well.

## Reading one

The on-site and online students differed by {{welch.diff}} points, 95% CI [{{welch.low}}, {{welch.high}}].

- **The middle** is the best single estimate.
- **The width** is the precision. A narrow interval comes from many people or little variation.
- **Zero** outside the interval means *p* < .05 for the same test.
- **The ends** deserve a sentence each: would a difference of {{welch.low}} points matter? Would {{welch.high}}?

## What 95% refers to

To the method, not to this one interval. If you repeated the study many times, about 95% of the intervals calculated this way would contain the true value. Yours contains it or not; you cannot know.

## Which intervals you get

| Estimate | Method |
|---|---|
| Difference of means, mean change | From the *t* distribution |
| Pearson’s *r* | Fisher’s *z* |
| Spearman, Kendall (in *one variable with several*) | Bootstrap |
| Cronbach’s α | Feldt |
| McDonald’s ω | Bootstrap |
| Regression coefficients | From the *t* distribution |
| Odds ratios | Wald |
| Indirect effects | Bootstrap, 5,000 samples |

Hedges’ *g*, rank-biserial *r*, η² and Cramér’s *V* are shown without an interval in this version. If your programme requires one, calculate it with another tool and say which.

> [!TIP]
> Overlapping intervals of two groups do not prove that the groups are equal. Look at the interval of the *difference*.
