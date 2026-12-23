---
title: Two categorical variables
summary: The chi-square test of independence, expected counts, Fisher’s exact test and Cramér’s V.
keywords: chi square, chi-squared, crosstab, contingency table, Fisher exact, Cramer V, expected frequency, categories, percentages
---
Use this test when both variables are categories: does the share of students who passed depend on the course format?

## What it compares

The program counts the people in each cell of the table and compares these *observed* counts with the counts *expected* if the two variables had nothing to do with each other. χ² grows with the distance between them.

## Check first

- Each person is counted once.
- The expected counts are not too small. When any is below 5 the program warns you, a cautious form of an old rule [@cochran1954]. For a table of two rows and two columns it then adds Fisher’s exact test.

## Example

The *Handbook study*: `course_format` and `passed_first_try`.

> {{chi.onsite_pct|local}}% of the on-site students and {{chi.online_pct|local}}% of the online students passed at the first attempt. The difference was not statistically significant, χ²({{chi.df}}, *N* = {{chi.n}}) = {{chi.chi2|local}}, *p* {{chi.p|local}}, Cramér’s *V* = {{chi.v|local}}.

## How to read it

- Give the percentages. χ² alone tells a reader nothing about the size or the direction.
- Cramér’s *V* runs from 0 to 1. Its meaning depends on the size of the table, so do not apply one set of labels to all tables [@cohen1988].
- In a larger table, look for the cells whose observed and expected counts differ most.

> [!WARNING]
> Joining categories to reach larger expected counts is acceptable when the joined groups make sense together and you decided so before seeing *p*. Joining them to obtain a significant result is not.
