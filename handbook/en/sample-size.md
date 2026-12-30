---
title: How many participants?
summary: Four honest ways to justify a sample size, how to plan one in the program, and why a rule of thumb is only a start.
keywords: power, power analysis, sample size, N, G\*Power, precision, sensitivity, minimum sample, participants, dropout, plan the sample
---
Decide the sample size before you collect data, and write down the reason. *Plan the sample* calculates it: open it from *Home* or from your project. It needs no data, and it proposes no effect.

## Four ways to justify it

An overview of current practice names these and others [@lakens2022]:

- **Power.** Choose the smallest effect that would matter to you, α = .05 and a power of .80 or more, and calculate the size needed.
- **Precision.** Choose how wide a confidence interval you can accept.
- **Everyone.** You measure the whole group that interests you, such as all employees of one company.
- **Resources.** You can reach 90 people in the time you have. This is legitimate. Say which effects such a sample can detect.

## What power means

Power is the chance that a test finds an effect of a given size, if that effect is real [@cohen1988]. For two groups and a two-sided test at α = .05 with a power of .80, you need roughly:

| Effect (Cohen's *d*) | People per group |
|---|---|
| 0.80 | 26 |
| 0.50 | 64 |
| 0.20 | 394 |

Half the effect needs about four times as many people. Small effects are the usual ones, so small samples often miss them.

For a correlation, with the same α and power, you need about 30 people to detect a coefficient of .50, about 85 for .30 and about 780 for .10. A sample of 50 detects only correlations of about .39 or more with that power.

## Where the effect comes from

This decision matters most, and no program can make it:

- **The smallest effect that would matter.** From which difference on would somebody act otherwise? It is the best starting point.
- **Earlier studies.** Published effects tend to be too large, because small ones are published less often. Plan with a smaller one than you read, for example the lower end of its interval.
- **A pilot study** tells you about the procedure and the spread, but hardly about the effect: its interval is far too wide.
- **A convention** such as a *d* of 0.50 knows nothing of your question.

## An example

You compare the marks of two course formats. A difference of 5 points would change what the department does, and in earlier courses the marks had a standard deviation of 10. Of the people you invite, 15% will give no usable data.

> To find a difference of 5 points (*SD* = 10) with a power of 80% in a two-sided Welch's *t* test at α = .05, 64 people per group are needed, 128 in all. Because 15% are expected to give no usable data, 152 people are invited.

These are two numbers with two meanings: 128 people to *analyse*, 152 to *recruit*.

The answer hangs on the assumption. If the true difference is 4 points, the same 128 people find it in 61% of such studies, and 200 people would be needed. The table and the figure under the answer show this for smaller effects. Look at them before you decide.

## When you can reach only so many people

Turn the question round: *What can I find with the people I can reach?* With 50 people in each of two groups the smallest difference found with a power of 80% is a *d* of 0.57. Compare it with the effect that matters. If yours is smaller, the study may still be worth doing; say beforehand that it can miss the effect.

## Precision instead of a test

When you describe and test nothing, plan how narrow the interval has to be. A percentage near 50% that is certain to 5 points on each side needs 381 people; 10 points on each side need 93.

## Rules of your programme

Some programmes state a minimum, for example 30 people in each compared group or 50 for a correlation; see [Requirements of your university](university-requirements.md). Treat such a number as the lowest acceptable, not as proof that the sample is large enough. *Plan the sample* shows a confirmed rule beside the calculation. A rule knows nothing of the effect you look for, and the calculation knows nothing of the rule: you decide, and you say why.

## Keep the plan

Save it in the project with the source of the assumption and your reason. The report then has a section *Sample size*. If you link the plan to a hypothesis, the program says when fewer people were analysed than planned. A plan that is saved after the first test is marked as such: it is no plan from before the study.

## What the program does not calculate

Designs with repeated measurements of several groups, clustered samples, regression and other models, tests of ranks, and tests of equivalence. Other tools plan some of them, for example G\*Power [@faul2007]. Name the one you used.

> [!WARNING]
> Power calculated from your own result after the study tells you nothing new: it only repeats the p-value in other words [@hoenig2001]. Report the confidence interval instead.
