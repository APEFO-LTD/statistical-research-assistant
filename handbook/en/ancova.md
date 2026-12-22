---
title: ANCOVA
summary: Comparing groups after adjusting for a quantitative covariate, and when that is a fair comparison.
keywords: analysis of covariance, covariate, adjusted means, baseline, general linear model, homogeneity of slopes, partial eta squared
---
ANCOVA compares the means of 2–6 groups as they would be if all groups had the same value of a covariate, such as the mark at the start.

## Why use it

- **Precision.** A covariate that is closely related to the outcome removes noise, so a real difference is easier to see.
- **Fairness.** It adjusts for a difference between the groups that existed at the start.

The covariate must be measured before the groups could affect it. Never adjust for something that is a consequence of the group.

## The condition to check

The covariate must work in the same way in every group: the lines must be parallel (*homogeneity of slopes*). The program tests this first. If the slopes differ, it does not report an ordinary ANCOVA and offers a model with the interaction instead.

## Example

Exam marks by course format, adjusted for the first exam. Assume that this exam was written in the first week, before the teaching could differ. Written in mid-course, it could itself be a consequence of the format, and adjusting for it would hide part of the difference:

> Adjusted for the first exam, on-site students (adjusted *M* = {{ancova.mean_a|local}}) scored higher than online students (adjusted *M* = {{ancova.mean_b|local}}), *F*({{ancova.df1}}, {{ancova.df2}}) = {{ancova.f|local}}, *p* {{ancova.p|local}}, partial η² = {{ancova.eta2|local}}. The slopes did not differ significantly (*p* {{ancova.slopes_p|local}}).

Compare this with the plain comparison of the same groups (*p* {{welch.p}}): the difference is about the same, but the test is more precise because the first exam explains much of the variation between students.

> [!WARNING]
> With groups that were not formed at random, adjustment removes only the differences you measured. It does not make the groups equal.
