---
title: How many participants?
summary: Four honest ways to justify a sample size, and why a rule of thumb is only a start.
keywords: power, sample size, N, G\*Power, precision, minimum sample, participants
---
Decide the sample size before you collect data, and write down the reason. This program does not calculate it in advance; free tools such as G\*Power do [@faul2007].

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

## Rules of your programme

Some programmes state a minimum, for example 30 people in each compared group or 50 for a correlation; see [Requirements of your university](university-requirements.md). Treat such a number as the lowest acceptable, not as proof that the sample is large enough.

> [!WARNING]
> Power calculated from your own result after the study tells you nothing new: it only repeats the p-value in other words [@hoenig2001]. Report the confidence interval instead.
