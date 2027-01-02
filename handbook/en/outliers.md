---
title: Outliers and influential cases
summary: How to find extreme values, decide what to do with them and report the decision.
keywords: outlier, extreme value, boxplot, Cook's distance, leverage, influence, exclusion, z score
---
An outlier is a value far from the others. It may be an error, a different kind of case or simply the longest tail of an ordinary distribution.

## Find

- A **boxplot** marks points further than 1.5 box lengths from the box. In a sample of 200, one or two such points are normal.
- A **scatterplot** shows a point that is unusual only as a combination.
- **Cook’s distance** in a regression shows how much the results would change without a case [@cook1977]. The program counts the cases above the usual limit of 4/*N*.

## Decide

1. **An error?** Compare with the questionnaire or the log. Correct it if you can, otherwise treat it as missing.
2. **A case that does not belong?** Someone outside your target group may be excluded, by a rule that holds for everyone.
3. **A genuine extreme value?** Keep it, and report the result with and without it.

## Report

The *Handbook study*, `study_hours`. [Tutorial 3](tutorial-compare-groups.md) makes this comparison.

> One participant reported {{hours.max|local}} study hours a week. The value is possible, and the conclusions were the same without it.

> [!WARNING]
> Never remove values because the result looks better without them [@simmons2011]. Write the rule for exclusion before the analysis, and say how many cases it removed.
