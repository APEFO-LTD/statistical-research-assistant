---
title: Two measurements of the same people
summary: The paired t test and the Wilcoxon signed-rank test for a change between two occasions.
keywords: paired t test, dependent samples, before and after, pre-post, Wilcoxon signed-rank, dz, repeated, change score
---
Use these tests when every row holds two values of the same person, or of a matched pair: before and after, left and right, husband and wife.

## Which test

- **Paired *t* test:** the outcome is quantitative. It tests whether the mean of the *differences* is zero.
- **Wilcoxon signed-rank:** ranks the sizes of the differences and weighs the rises against the falls [@wilcoxon1945]. Its null hypothesis is that the differences spread *symmetrically around zero* [@scipy]. Pairs without a change are left out.

What matters is the distribution of the differences, not of the two columns.

## What the Wilcoxon test assumes

- The pairs are independent of one another.
- The differences can be put in order by size. On an ordinal answer scale this takes for granted that a step from 1 to 2 counts as much as a step from 4 to 5.
- For a conclusion about the *median* change, the differences must be symmetrical. When they are lopsided, a small *p* can come from that shape alone, although the median change is zero. Look at the differences before you write about the median.

The test is no remedy for a small sample: with few pairs neither test can show much. When only the direction of each change can be trusted, the right tool is the sign test. Put the differences into a column of their own and compare it with 0; see [One group against a known value](one-sample.md).

## Example

Did the marks change between the first and the second exam? The *Handbook study*: `exam_1` and `exam_2`, paired *t* test.

> The mean mark was {{paired.before|local}} in the first exam and {{paired.after|local}} in the second. The mean change of {{paired.change|local}} points was not statistically significant, 95% CI [{{paired.low|local}}, {{paired.high|local}}], *t*({{paired.df}}) = {{paired.t|local}}, *p* {{paired.p|local}}, *d*z = {{paired.dz|local}}, 95% CI [{{paired.dz_low|local}}, {{paired.dz_high|local}}] (*N* = {{paired.n}}).

## How to read it

- The program computes *after minus before*. A positive change is an increase.
- The interval includes 0, so the data fit no change at all. They also fit a rise of {{paired.high}} points. *Not significant* does not mean *no change*; see [When the result is not significant](no-effect.md).
- *d*z divides the mean change by the standard deviation of the changes [@effect]. It cannot be compared with the *g* of two independent groups.

For the Wilcoxon test report *W*, *p*, both medians and the rank-biserial *r* [@kerby2014]: *W* = {{wilcoxon.w}}, *p* {{wilcoxon.p}}, *r* = {{wilcoxon.r}}, 95% CI [{{wilcoxon.r_low}}, {{wilcoxon.r_high}}] for the same marks.

When the outcome is a yes or a no, neither test fits: see [A yes or no before and after](change-of-share.md).

> [!WARNING]
> A change from before to after has many possible reasons: practice, time, an easier exam. Without a comparison group you cannot say that your intervention caused it.
