---
title: Confidence intervals
summary: How to read an interval, when it agrees with the test, and why most intervals speak about one estimate only.
keywords: CI, 95% confidence interval, precision, margin of error, bootstrap, uncertainty, interval estimate, individual interval, simultaneous interval
---
An estimate from a sample is never exact. A 95% confidence interval shows the range of true values that fit your data and the model reasonably well.

## Reading one

In the *Handbook study* the on-site and online students (`course_format`) differed in the second exam (`exam_2`) by {{welch.diff}} points, 95% CI [{{welch.low}}, {{welch.high}}].

- **The estimate** is the number {{welch.diff}}, not the middle of the interval. Here the two agree, because an interval from the *t* distribution is symmetrical. Many intervals are not; see below.
- **The width** is the precision. A narrow interval comes from many people or little variation.
- **The ends** deserve a sentence each: would a difference of {{welch.low}} points matter? Would {{welch.high}}?

## Lopsided intervals

Intervals of correlations, of α, of odds ratios and those made by bootstrap may reach further to one side of the estimate. An example from [Logistic regression](logistic-regression.md): the odds ratio for sleep is {{logit.sleep_or}}, 95% CI [{{logit.sleep_low}}, {{logit.sleep_high}}]. The middle of this interval would be {{logit.sleep_middle}}, and that is no estimate of anything. Always report the estimate itself with both ends.

## What 95% refers to

To the method, not to this one interval. If you repeated the study many times and every assumption held, about 95% of the intervals calculated this way would contain the true value [@greenland2016]. Yours contains it or not; you cannot know.

## When an interval and a test agree

*Zero lies outside the 95% interval* and *p < .05* say the same only when both come from one calculation: the same estimate and standard error, the same distribution, a two-sided test at .05, and no correction for several tests.

- **They always agree** for Welch’s *t* test, the paired *t* test and the coefficients of a linear regression.
- **They can disagree near the border** for a correlation, where the interval and *p* are calculated in different ways, and wherever the interval comes from a bootstrap and *p* from a formula.
- **For a ratio** such as an odds ratio, *no effect* is 1, not 0.

## One interval or a family

In the tables of this program almost every interval is *individual*: 95% holds for that one estimate alone. Correcting the *p*-values for [many tests](multiple-tests.md) does not widen the intervals. So an interval without zero can stand beside a corrected *p* above .05. In the Handbook study the correlation of stress with the second exam is such a case: *r* = {{corr_exam.r}}, 95% CI [{{corr_exam.low}}, {{corr_exam.high}}], *p* {{corr_exam.p}} by itself, and *p* {{holm.exam}} after Holm’s correction in a family of four. Both are right. The interval speaks about one coefficient, the corrected *p* about the family. Write under such a table that the intervals are individual.

The pairwise comparisons after ANOVA are the exception: the intervals of Tukey and of Games–Howell are *simultaneous*, made for all pairs together. And if you report only the intervals that looked interesting, they contain the true value less often than 95% [@benjamini2005].

## Which intervals you get

| Estimate | Method |
|---|---|
| Difference of means, mean change | From the *t* distribution |
| Pairwise differences after ANOVA | Tukey, Games–Howell: simultaneous |
| Pearson’s *r*, partial correlation | Fisher’s *z* |
| One percentage | Wilson’s score interval [@wilson1927] |
| Difference of two percentages | Newcombe [@newcombe1998] |
| Median of one sample | Exact, from the ordered values |
| Spearman, Kendall (in *one variable with several*) | Bootstrap |
| Cronbach’s α | Feldt [@feldt1987] |
| McDonald’s ω | Bootstrap |
| Regression coefficients | From the *t* distribution |
| Odds ratios | Wald |
| Adjusted percentages of a logistic model | Wald on the log odds, turned back into percentages |
| Indirect effects | Bootstrap, 5,000 samples |
| Hedges’ *g*, Cohen’s *d*, *d*z | The non-central *t* distribution, turned round |
| η² of the classical ANOVA, partial η² of the two-way ANOVA | The non-central *F* distribution [@steiger2004] |
| Cramér’s *V*, Cohen’s *w* | The non-central χ² distribution; large samples |
| Rank-biserial *r*, two groups | The variance of DeLong [@delong1988] on a logit scale |
| Rank-biserial *r*, pairs or one sample | Jackknife: one pair left out at a time |

No interval stands beside η² of Welch’s ANOVA, η²H of Kruskal–Wallis, partial η² and Kendall’s *W*, because no method for them was tested here. The result says so. If your programme requires one, calculate it with another tool and say which.

The interval of *g* assumes that both groups vary equally. When the smaller group varies much more, it is too narrow. Then write about the difference of the means: its interval comes from Welch’s method and needs no equal spread.

The interval of η² and that of *V* cannot go below 0, and η² is .00 or more even when the groups do not differ. An interval from .00 therefore says that the data fit *no effect*, not that there is one.

> [!TIP]
> Overlapping intervals of two groups do not prove that the groups are equal. Look at the interval of the *difference* [@uncertainty].
