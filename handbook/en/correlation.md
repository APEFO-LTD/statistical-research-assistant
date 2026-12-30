---
title: Correlation
summary: Pearson, Spearman and Kendall coefficients: when to use each, how to read them and what they do not say.
keywords: Pearson r, Spearman rho, Kendall tau, association, relationship, scatterplot, correlation matrix, r value
---
A correlation says how closely two variables go together, from −1 to 1 [@rodgers1988]. The sign gives the direction, the distance from 0 the strength.

## Which coefficient

- **Pearson’s *r*:** both variables are quantitative and the relation is roughly a straight line.
- **Spearman’s ρ:** at least one variable is ordinal, or the relation rises steadily but not in a straight line. It uses ranks, so extreme values pull it less [@spearman].
- **Kendall’s τ-b:** asks the same question as Spearman’s ρ in another way and copes well with many equal values. It is offered in *Correlations: one variable with several*.

## Look at the scatterplot first

One number can hide a curve, two separate groups or a single extreme point. The program draws the plot with every correlation. Look at it before you read the coefficient.

## How to read it

The *Handbook study*: `sleep_hours` with the score `stress`, which is made in [Tutorial 2](tutorial-scales.md).

> Students who slept more reported less stress, *r* = {{corr_sleep.r|local}}, 95% CI [{{corr_sleep.low|local}}, {{corr_sleep.high|local}}], *p* {{corr_sleep.p|local}}, *N* = {{corr_sleep.n}}.

- The sign is negative: more sleep goes with less stress.
- The interval lies far from 0, so the direction is well established in these data.
- *r*² is the shared variance: a correlation of .60 means that the two variables share 36% of their variance.

Cohen [-@cohen1988] called .10 small, .30 medium and .50 large. He offered these words for want of anything better. Compare with earlier studies of the same variables where you can.

## Several correlations at once

*Correlations: one variable with several* and *Correlation matrix with CIs and adjusted p* run many correlations as one family and correct the *p*-values for their number; see [Many tests at once](multiple-tests.md).

The matrix is the table that theses usually open with. The report writes it as a triangle with *n*, *M* and *SD* of every variable, because a correlation is hard to judge without them. Decide how missing answers are treated:

- **Pairwise:** each correlation uses everyone who has both variables. No answer is wasted, but the correlations are about slightly different people, and their *n* differ.
- **Listwise:** only people with every variable. All correlations have the same *n*, and it can be much smaller.

In the *Handbook study* the correlations of `sleep_hours`, `study_hours`, `stress` and `exam_2` are from {{table.fewest}} to {{table.most}} people pairwise and from {{table.complete}} listwise. The table says which way was used and names the *n*. If the two ways give clearly different pictures, the answers may not be missing by chance: see [Missing data](missing-data.md).

A program that takes the matrix as its input, for example for a factor analysis, needs the listwise one: a pairwise matrix can be impossible for any real group of people.

## What it does not say

- Not which variable causes the other: see [Words that claim too much](causal-wording.md).
- Not whether a third variable stands behind both. To hold one constant see [A correlation with other variables held constant](partial-correlation.md).
- Not that a relation is absent when *r* is near 0: it may be curved.
- Nothing about people outside the range you measured.
