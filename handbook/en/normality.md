---
title: Distributions and normality
summary: What has to be normal, how to read a Q–Q plot, and what the Shapiro–Wilk test adds.
keywords: normal distribution, Shapiro-Wilk, Kolmogorov-Smirnov, Q-Q plot, skewness, kurtosis, histogram, bell curve
---
## What has to be normal?

Not the raw variable, but what the test works with: the values within each group for a *t* test or ANOVA, the differences for a paired test, the residuals for a regression. Predictors need no particular distribution.

For a test of means it matters less, the larger the sample: with about 30 or more values in each group and no extreme outliers such tests are usually robust. This is a rule of thumb, and strong skew needs more people. In small groups look more carefully. Do not switch to ranks only because a group is small; they answer another question.

## Read the Q–Q plot

The program draws it in *Explore distributions* and with each regression.

- Points along the line: close to normal.
- A bend like a bow: a skewed distribution.
- Ends that leave the line: more extreme values than in a normal distribution.
- Steps: the variable has few different values, as short scales do.

Some wandering at the ends is ordinary.

## The Shapiro–Wilk test

A small *p* says that the data hardly fit a normal distribution [@shapiro]. The test is a companion to the plot, not a judge. For the second exam mark of the *Handbook study* (`exam_2`, {{exam2.n}} values, *M* = {{exam2.mean}}, *Mdn* = {{exam2.median}}) mean and median nearly agree, and the plot shows a nearly straight line.

## Skewness and kurtosis

Skewness is 0 for a symmetrical distribution, positive with a long tail to the right, negative with a tail to the left. The program also reports excess kurtosis, which is 0 for a normal distribution. Some programmes give limits, often ±1 or ±2. They are conventions, not tests. If your programme has one, name it as the source.
