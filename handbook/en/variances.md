---
title: Equal variances and sphericity
summary: Levene’s test, why Welch’s tests make it less important, and the correction used for repeated measurements.
keywords: homogeneity of variance, Levene, Brown-Forsythe, heteroscedasticity, equal variances assumed, sphericity, Mauchly, Greenhouse-Geisser
---
## Equal variances between groups

The classical *t* test and ANOVA assume that the groups have the same variance. When they do not, and the groups differ in size as well, the *p*-value can be wrong in either direction.

Welch’s versions do not need the assumption and lose almost nothing when it holds [@delacre2017; @delacre2019]. That is why the program recommends them, whatever Levene’s test says.

## Levene’s test

*Explore distributions* reports it when you choose a group variable. The program measures the distances from the *median*, a version known as Brown–Forsythe, because it copes better with skewed data [@brown1974]. SPSS shows this version as *Based on Median*, next to the one based on the mean.

- A small *p*: the spreads differ. Report Welch’s test and the standard deviations.
- A large *p*: no difference was found. In small groups that says little.

## Sphericity in repeated measurements

With three or more occasions, the differences between occasions should vary equally. SPSS tests this with Mauchly’s test. This program does not. It always applies the Greenhouse–Geisser correction, which is safe whether or not the assumption holds [@gg]. You can write, here for the sample *Three occasions*:

> The degrees of freedom were corrected by the Greenhouse–Geisser method (ε = {{rm.epsilon|local}}).
