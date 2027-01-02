---
title: Three or more groups
summary: Welch’s ANOVA, classical ANOVA and Kruskal–Wallis, with the pairwise comparisons that follow them.
keywords: ANOVA, one-way, F test, Welch ANOVA, Kruskal-Wallis, post hoc, Tukey, Games-Howell, Dunn, eta squared, compare groups
---
An overall test asks one question: do the groups differ at all? The pairwise comparisons then ask which ones.

## Which test

- **Welch’s ANOVA** compares 3–8 means without assuming equal variances [@delacre2019]. It is the program’s recommendation for a quantitative outcome.
- **One-way ANOVA** assumes equal variances. Use it when your field expects it and the spreads are similar.
- **Kruskal–Wallis** compares ranks and is meant for ordinal outcomes [@kruskal1952]. It answers another question than ANOVA: do the values of some groups tend to be higher, not do the means differ?

Why not several *t* tests? Each has its own risk of a false finding, and the chance of at least one grows with their number; see [Many tests at once](multiple-tests.md).

When two variables form the groups, such as faculty and course format, compare them in one analysis: [Two grouping variables at once](two-way-anova.md).

> [!NOTE]
> This program does not run ANOVA when a group has fewer than five values. It offers Kruskal–Wallis with a permutation *p* instead. That is a limit of the program, not advice: a small group is no reason to prefer ranks, and with so few values no test can show much. Consider describing such a group without a test.

## Which pairs differ

On the result of the overall test open *Tables* and press *Run post-hoc comparisons*. The program uses the ones that belong to the test, all corrected for the number of pairs:

| Overall test | Pairwise comparisons |
|---|---|
| One-way ANOVA | Tukey (Tukey–Kramer for unequal groups) |
| Welch’s ANOVA | Games–Howell [@games1976] |
| Kruskal–Wallis | Dunn with Holm’s correction [@dunn1964] |

## Example

Do students of three faculties study a different number of hours a week? The *Handbook study*: outcome `study_hours`, groups `faculty`.

> Weekly study hours differed between faculties, Welch’s *F*({{anova.df1}}, {{anova.df2|local}}) = {{anova.f|local}}, *p* {{anova.p|local}}, η² = {{anova.eta2|local}}. Engineering students (*M* = {{anova.mean_engineering|local}}) studied more than business students (*M* = {{anova.mean_business|local}}; Games–Howell *p* {{gh.be_p|local}}) and social science students (*M* = {{anova.mean_social|local}}; *p* {{gh.es_p|local}}). The last two did not differ significantly (*p* {{gh.bs_p|local}}).

## How to read it

- *F* and *p* speak about all groups together. They do not say which groups differ.
- η² is the share of the variance that lies between the groups, here {{anova.eta2}}. The usual interval of η² assumes equal variances, so the program gives it with the classical ANOVA only; there it runs from {{eta.value_low}} to {{eta.value_high}} [@steiger2004].
- The pairwise *p*-values are already corrected. Do not correct them again.
- An overall test can be significant although no single pair is, and the other way round. Report what you found.
