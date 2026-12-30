---
title: Two independent groups
summary: Welch’s t test and the Mann–Whitney U test: which one fits, how to read the result and how to report it.
keywords: t test, t-test, independent samples, Welch, Student, Mann-Whitney, Hedges g, Cohen d, rank-biserial, compare two groups
---
Use these tests when each person belongs to one of two groups and gives one value.

## Which test

- **Welch’s *t* test** compares two means. The outcome is quantitative. It does not assume equal variances, so the program offers it instead of Student’s *t* test, as methodologists now advise [@delacre2017].
- **Mann–Whitney *U*** compares ranks. Use it when the outcome is ordinal, or when your question is about higher and lower values rather than about averages. A small sample is no reason by itself.

They answer different questions. Welch asks whether the means differ. Mann–Whitney asks whether values in one group tend to be higher than in the other [@mann1947]. It is not a test of medians unless the two distributions have the same shape [@divine2018].

## Check first

- The two groups contain different people, and nobody appears twice.
- The distributions, most carefully in small groups (under about 30): strong skew or a few extreme values can move a mean and its *p*. Then report the result with and without them; see [Distributions and normality](normality.md).

## Example

Did students of the on-site course reach a different second exam mark from students of the online course? The *Handbook study*: outcome `exam_2`, groups `course_format`.

> On-site students (*n* = {{welch.n_a}}, *M* = {{welch.mean_a|local}}, *SD* = {{welch.sd_a|local}}) scored higher than online students (*n* = {{welch.n_b}}, *M* = {{welch.mean_b|local}}, *SD* = {{welch.sd_b|local}}), *t*({{welch.df|local}}) = {{welch.t|local}}, *p* {{welch.p|local}}, mean difference {{welch.diff|local}} points, 95% CI [{{welch.low|local}}, {{welch.high|local}}], Hedges’ *g* = {{welch.g|local}}, 95% CI [{{welch.g_low|local}}, {{welch.g_high|local}}].

## How to read it

- **Mean difference:** {{welch.diff}} points, in the units of the exam. This is what a reader understands best.
- **Interval:** the data fit a true difference from {{welch.low}} to {{welch.high}} points. The lower end is hardly noticeable, the upper end matters. Say both.
- **Hedges’ *g*:** the difference in standard deviations, here {{welch.g}} [@effect].
- **Degrees of freedom:** the number in brackets after *t*. In Welch’s test it is not a whole number, and that is correct.
- **Direction:** the program names the group it subtracts. A positive value means that the first group is higher.

For Mann–Whitney report *U*, *p*, the medians and the rank-biserial *r* [@kerby2014]: *U* = {{mwu.u}}, *p* {{mwu.p}}, *r* = {{mwu.r}}, 95% CI [{{mwu.r_low}}, {{mwu.r_high}}] for the same data. For an outcome of two categories see [Percentages: one share, or the difference of two](proportions.md).

> [!NOTE]
> The students chose their course format themselves. The result shows a difference, not an effect of the format; see [Study designs](study-designs.md).
