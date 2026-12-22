---
title: Three or more groups
summary: Welch’s ANOVA, classical ANOVA and Kruskal–Wallis, with the pairwise comparisons that follow them.
keywords: ANOVA, one-way, F test, Welch ANOVA, Kruskal-Wallis, post hoc, Tukey, Games-Howell, Dunn, eta squared, compare groups
---
An overall test asks one question: do the groups differ at all? The pairwise comparisons then ask which ones.

## Which test

- **Welch’s ANOVA** compares 3–8 means without assuming equal variances. It is the program’s recommendation for a quantitative outcome.
- **One-way ANOVA** assumes equal variances. Use it when your field expects it and the spreads are similar.
- **Kruskal–Wallis** compares ranks, for ordinal outcomes. The program also turns to it when a group has fewer than five values. With so few, no test can show much, and a small sample alone is not a reason to prefer ranks.

Why not several *t* tests? Each has its own risk of a false finding, and the risks add up.

## Which pairs differ

On the result of the overall test open *Tables* and press *Run post-hoc comparisons*. The program uses the ones that belong to the test, all corrected for the number of pairs:

| Overall test | Pairwise comparisons |
|---|---|
| One-way ANOVA | Tukey (Tukey–Kramer for unequal groups) |
| Welch’s ANOVA | Games–Howell |
| Kruskal–Wallis | Dunn with Holm’s correction |

## Example

Do students of three faculties study a different number of hours a week?

> Weekly study hours differed between faculties, Welch’s *F*({{anova.df1}}, {{anova.df2|local}}) = {{anova.f|local}}, *p* {{anova.p|local}}, η² = {{anova.eta2|local}}. Engineering students (*M* = {{anova.mean_engineering|local}}) studied more than business students (*M* = {{anova.mean_business|local}}; Games–Howell *p* {{gh.be_p|local}}) and social science students (*M* = {{anova.mean_social|local}}; *p* {{gh.es_p|local}}). The last two did not differ significantly (*p* {{gh.bs_p|local}}).

## How to read it

- *F* and *p* speak about all groups together. They do not say which groups differ.
- η² is the share of the variance that lies between the groups, here {{anova.eta2}}.
- The pairwise *p*-values are already corrected. Do not correct them again.
- An overall test can be significant although no single pair is, and the other way round. Report what you found.
