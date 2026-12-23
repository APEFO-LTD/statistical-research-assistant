---
title: What a p-value says
summary: The meaning of p, four common misreadings, and how to report it.
keywords: p value, significance, significant, alpha, .05, null hypothesis, type I error, type II error, asterisks
---
*p* is the probability of a result at least as extreme as yours if the null hypothesis and all assumptions of the test were true [@pvalue]. A small *p* says: such data would be rare if there were no effect.

## What it does not say

Four common misreadings; a longer list is worth an hour [@greenland2016]:

- **Not** the probability that the null hypothesis is true.
- **Not** the probability that your result is due to chance.
- **Not** the size of the effect: with 10,000 people a trifle can have *p* < .001.
- **Not** that the study can be repeated with the same outcome.

## The level α

α is the risk of a false alarm that you accept before the study for the case that the null hypothesis is true, usually .05. It is not a border between truth and error: *p* = .049 and *p* = .051 carry nearly the same evidence. The program compares the exact *p* with α, not the rounded one. Where three decimals would give .050, it writes more of them, .0497 or .0503, so that you see the side.

Two errors are possible:

- **Type I:** you report an effect that does not exist. Its risk is α.
- **Type II:** you miss an effect that exists. A larger sample makes this less likely.

## How to report it

- Give the exact value to three decimals: *p* {{welch.p|local}} in the *Handbook study*, for the example of [Two independent groups](two-groups.md). Below .001 write *p* < .001, never *p* = .000.
- Give an effect size and an interval with it.
- Say *statistically significant*, not just *significant*, which readers take for *important*.
- Do not write *highly significant* or *nearly significant*.
