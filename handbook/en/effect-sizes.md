---
title: Effect sizes in this program
summary: Which effect size belongs to which method, what it means, and how to judge its size.
keywords: Cohen d, Hedges g, eta squared, partial eta squared, epsilon squared, rank-biserial, Cramer V, r squared, odds ratio, small medium large, practical significance
---
A *p*-value says whether an effect was noticed. An effect size says how big it is. Report both [@effect].

| Method | Effect size | Meaning |
|---|---|---|
| Welch’s *t* test | Hedges’ *g* | Difference of the means in pooled standard deviations |
| Mann–Whitney *U* | Rank-biserial *r* [@kerby2014] | Share of pairs in which the first group is higher, minus the share in which it is lower |
| ANOVA, Welch’s ANOVA | η² | Share of the variance between the groups |
| Kruskal–Wallis | η²H, shown by the program as *Rank ε²* | (*H* − *k* + 1) / (*N* − *k*): share of the variance of the ranks between the groups |
| Paired *t* test | *d*z | Mean change in standard deviations of the changes |
| Wilcoxon | Matched-pairs rank-biserial *r* | Rises against falls, by rank |
| Two-way and repeated-measures ANOVA, ANCOVA | Partial η² | Share after other sources are removed |
| Friedman | Kendall’s *W* | Agreement of the people about the order, 0 to 1 |
| One sample, *t* test | Cohen’s *d* | Distance of the mean from the reference value in standard deviations |
| Correlation, partial correlation | *r*, ρ, τ | The coefficient is the effect size |
| Chi-square | Cramér’s *V* | Strength of association, 0 to 1 |
| Goodness of fit | Cohen’s *w* | Distance of the shares from the expected ones; 0 means none |
| Two shares, McNemar | Difference in percentage points; ratio; odds ratio | See [Percentages: one share, or the difference of two](proportions.md) |
| Regression | *B*, *R*² | Change per unit; explained variance |
| Logistic regression | Odds ratio | Factor by which the odds change |

η² and partial η² are different quantities. Name the one you report.

Take the same care after Kruskal–Wallis. Textbooks also use ε² for another formula, *H* / (*N* − 1), which gives a slightly larger value. Give the formula together with the number.

## How sure is it?

An effect size is an estimate too. A *g* of 0.40 from 40 people can stand for hardly anything or for a large difference, and only the interval shows it. For the exam marks of the *Handbook study*, *g* = {{welch.g}} with a 95% CI from {{welch.g_low}} to {{welch.g_high}}. Each interval here has a method of its own; the table is in [Confidence intervals](confidence-intervals.md).

## Is it large?

The words of Cohen [-@cohen1988] for *d* are .20 small, .50 medium, .80 large; for *r* .10, .30 and .50. He offered them for cases where nothing better is known. Better guides are [@funder2019]:

- effects found in earlier studies of the same question;
- the units: the {{welch.diff}} points between the two course formats of the *Handbook study* (`exam_2`) may decide between two grades;
- the cost: a small effect of a free measure on thousands of people can matter more than a large effect of an expensive one.

> [!NOTE]
> The program shows the size and leaves the word to you. *Small* in one field is *large* in another.
