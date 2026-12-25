---
title: When the result is not significant
summary: What you may conclude from p > .05, and how the interval helps you say it well.
keywords: non-significant, null result, no difference, absence of evidence, equivalence, TOST, failed, H0 accepted
---
*p* > .05 means that the data do not contradict the null hypothesis clearly enough. It does not mean that the null hypothesis is true [@altman1995].

## Look at the interval

Two results can have the same *p* and say very different things.

- **A narrow interval around zero:** any effect is probably small. This is informative.
- **A wide interval around zero:** the study cannot tell. A larger one is needed.

In the *Handbook study* students with and without a job (`works`) differed in the score `engagement` from [Tutorial 2](tutorial-scales.md) by {{null.diff}} points on a scale from 1 to 5, 95% CI [{{null.low}}, {{null.high}}], *p* {{null.p}}. The data fit no difference. They also fit a difference of about a third of a point, but not one of a whole point.

## How to write it

> No statistically significant difference in engagement was found between students without a job and those with one, *t*({{null.df|local}}) = {{null.t|local}}, *p* {{null.p|local}}, Hedges’ *g* = {{null.g|local}}, 95% CI of the difference [{{null.low|local}}, {{null.high|local}}].

Avoid:

- *There is no difference.* You did not show that.
- *The result nearly reached significance.*
- *The hypothesis was wrong.* It was not supported in this study.

## If you want to show that there is no relevant effect

You need an *equivalence test*: you state in advance the smallest difference that would matter, and test whether the effect is smaller than that [@lakens2018]. This program does not have one; the R package *TOSTER* and jamovi do.

A result that is not significant belongs in the thesis like any other. A well-reported one tells the next student what to expect.
