---
title: One group against a known value
summary: The one-sample t test, the Wilcoxon signed-rank test and the sign test: three different questions about one variable.
keywords: one-sample t test, one sample, reference value, norm, test value, known mean, sign test, Wilcoxon signed-rank, median, midpoint of a scale, pseudomedian
---
Use these tests when you have one group and a number to compare it with: the norm of an instrument, the figure of an earlier survey, the middle of a scale. The number must come from outside your data, and you name it before you look at them. A number read from your own table makes the test repeat what you already saw.

## Three tests, three questions

| Test | It asks | It needs |
|---|---|---|
| One-sample *t* test | Is the *mean* the reference value? | Quantitative values, and a mean that a few extreme ones do not rule |
| Wilcoxon signed-rank | Do the values lie *symmetrically around* the reference value? [@wilcoxon1945] | Distances from it that can be put in order by size |
| Sign test | Are values *above and below* it equally likely? [@dixon1946] | An order only |

They are not three grades of one test. Choose by the question and the measurement level, and write the choice into your plan. The program proposes the *t* test for a quantitative variable and the sign test for an ordinal one, names the others and says what they ask. It never changes one into another because of the data.

## Check first

- The people are independent of one another: one row, one person.
- The reference value belongs to the same instrument, the same scoring and a comparable group. A norm from another country or from thirty years ago answers another question.
- The published value is itself an estimate. The test treats it as exact.

## Example

The sample dataset *Before and after a workshop* (`sample_workshop.csv`) holds the invented answers of 120 students. Suppose an earlier survey of the same faculty found a mean of 7.5 hours of sleep. The variable is `sleep_hours`.

> The students slept {{one.mean|local}} hours on average (*SD* = {{one.sd|local}}, *n* = {{one.n}}), less than the 7.5 hours of the earlier survey, *t*({{one.df}}) = {{one.t|local}}, *p* {{one.p|local}}, mean difference {{one.difference|local}}, 95% CI [{{one.difference_low|local}}, {{one.difference_high|local}}], *d* = {{one.d|local}}, 95% CI [{{one.d_low|local}}, {{one.d_high|local}}].

The interval says more than *p*: the difference lies between five and 24 minutes. Whether that matters is a question about sleep, not about statistics.

`confidence_after` is an answer from 1 to 7, and 4 is its middle:

> After the workshop {{sign.above}} students chose an answer above the middle and {{sign.below}} one below it; {{sign.equal}} chose the middle itself. Answers above were more frequent, sign test, *p* {{sign.p|local}}, *Mdn* = {{sign.median|local}}.

## Values equal to the reference

The sign test and the Wilcoxon test leave them out, because they speak for neither side. The program counts them and says so. With many of them the sign test can be significant although the median *is* the reference value: more answers lie above than below, and that is all the test says.

The Wilcoxon test for the same answers gives *W*⁺ = {{one.w|local}}, *p* {{one.w_p|local}} and a rank-biserial *r* = {{one.r|local}}, 95% CI [{{one.r_low|local}}, {{one.r_high|local}}]. Its estimate is the *pseudomedian* [@hodges1963], the median of the averages of all pairs of values. It is the median only when the distribution is symmetrical.

## Common mistakes

- **Choosing the reference after the data.** If 7 looks better than 7.5, the test means nothing.
- **Testing against the middle of a scale to show that people “agree”.** It shows that the average is above the middle, not that most people agree. Give the shares of the answers as well.
- **A one-sided test decided late.** The side belongs in the hypothesis. The program compares the side of the test with your saved plan.
- **Reading “not significant” as “equal”.** See [When the result is not significant](no-effect.md).

> [!NOTE]
> With two measurements of the same people, compare them with each other and not each with a norm; see [Two measurements of the same people](paired-measurements.md).
