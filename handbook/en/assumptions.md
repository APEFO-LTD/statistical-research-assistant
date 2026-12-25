---
title: What an assumption check can and cannot tell you
summary: Why the program asks you to confirm things, and why a test should not choose your test.
keywords: assumptions, conditions, confirmation, checklist, preliminary test, robustness, independence
---
Every method assumes something about the design and the data. Some assumptions a program can examine. The most important ones only you can know.

## Two kinds

- **Design:** the groups are independent; the same people were measured twice; the items were written for one construct. The numbers cannot show this. You confirm it.
- **Data:** the distributions, extreme values, equal spreads, straight-line relations. The program shows plots and tests; you look and judge [@wilkinson1999].

A confirmation belongs to the variables you gave it for. When you change the variables, the program asks again.

## Why not let a test decide?

It seems tidy to test normality first and then choose between two methods. It has two faults:

- **Sample size decides.** In a small sample the test misses serious departures. In a large sample it reports harmless ones.
- **Two tests in a row change the error rate** of the second one [@rasch2011].

Choose the method from the question, the design and the measurement level. Use the checks to find out whether you should trust the result, and mention what you saw.

## What to do when something is off

| You see | Consider |
|---|---|
| A few extreme values | Check for typing errors; report the result with and without them |
| Strong skew | Whether your question is about means or about higher and lower values; ranks answer only the second |
| Unequal spreads between groups | Welch’s test, which the program recommends anyway [@delacre2017] |
| A curve in the residuals | A different model; ask your supervisor |
| Clusters of people | A multilevel model, outside this program |

**A small sample is no reason to change the method.** It makes every kind of test weak, and rank-based tests have assumptions of their own. Say how uncertain the answer is instead: that is what the interval is for.

> [!TIP]
> *p* > .05 in a check does not prove that the assumption holds. Write *no marked departure was seen*, not *the data are normal*.
