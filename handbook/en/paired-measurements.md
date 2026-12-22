---
title: Two measurements of the same people
summary: The paired t test and the Wilcoxon signed-rank test for a change between two occasions.
keywords: paired t test, dependent samples, before and after, pre-post, Wilcoxon signed-rank, dz, repeated, change score
---
Use these tests when every row holds two values of the same person, or of a matched pair: before and after, left and right, husband and wife.

## Which test

- **Paired *t* test:** the outcome is quantitative. It tests whether the mean of the *differences* is zero.
- **Wilcoxon signed-rank:** the outcome is ordinal, or the differences contain extreme values. It ranks the differences and leaves out pairs without a change.

What matters is the distribution of the differences, not of the two columns.

## Example

Did the marks change between the first and the second exam?

> The mean mark was {{paired.before|local}} in the first exam and {{paired.after|local}} in the second. The mean change of {{paired.change|local}} points was not statistically significant, 95% CI [{{paired.low|local}}, {{paired.high|local}}], *t*({{paired.df}}) = {{paired.t|local}}, *p* {{paired.p|local}}, *d*z = {{paired.dz|local}} (*N* = {{paired.n}}).

## How to read it

- The program computes *after minus before*. A positive change is an increase.
- The interval includes 0, so the data fit no change at all. They also fit a rise of {{paired.high}} points. *Not significant* does not mean *no change*; see [When the result is not significant](no-effect.md).
- *d*z divides the mean change by the standard deviation of the changes. It cannot be compared with the *g* of two independent groups.

> [!WARNING]
> A change from before to after has many possible reasons: practice, time, an easier exam. Without a comparison group you cannot say that your intervention caused it.
