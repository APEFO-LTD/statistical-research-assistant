---
title: Measurement levels
summary: Nominal, ordinal and quantitative variables, and why you confirm them yourself.
keywords: nominal, ordinal, scale, interval, ratio, quantitative, categorical, Likert, level of measurement, variable type
---
The measurement level says what the numbers in a column mean. It decides which calculations make sense.

| Level | What the numbers say | Examples | Typical summary |
|---|---|---|---|
| Nominal | Only which category | Faculty, course format, yes or no | Frequencies |
| Ordinal | The order, not the distance | School grade, one answer from *never* to *always* | Median, quartiles |
| Quantitative | Order and distance | Age, hours of sleep, exam points | Mean and standard deviation |

SPSS calls the quantitative level *Scale*. It joins two levels that Stevens [-@stevens1946] kept apart, interval and ratio; the tests treat them alike.

## Why the program asks you

A column with the values 1, 2 and 3 may hold a number of children, a level of agreement or the code of a town. The file does not say which. The program proposes a level, you confirm it, and the analysis uses only confirmed levels.

## Questionnaire answers

One answer on a five-point scale is ordinal. The sum or mean of several items that measure the same thing is usually treated as quantitative. That is a convention, not a law, and it can mislead when answers pile up at one end [@liddell2018]. Say in your report that you follow it, and look at the distribution of the scores.

## If you choose the wrong level

- Too high (a nominal code treated as a quantity) produces nonsense: the mean of town codes.
- Too low (a quantity treated as ordinal) is safe, but the test uses less of the information.
