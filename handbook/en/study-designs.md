---
title: Study designs and what they allow you to claim
summary: Cross-sectional, longitudinal, experimental and quasi-experimental designs, and the claims each one can carry.
keywords: experiment, cross-sectional, longitudinal, quasi-experiment, randomisation, survey, causality, confounder
---
The design decides what you may claim. No statistical method can add what the design did not collect.

| Design | What happens | What you may claim |
|---|---|---|
| Cross-sectional survey | Everyone is measured once | Variables are associated |
| Longitudinal study | The same people are measured several times | Change over time; which came first |
| Experiment | People are assigned to conditions at random | An effect of the condition |
| Quasi-experiment | Conditions are compared without random assignment | A difference that other differences between the groups may explain |

## Why an association is not a cause

Sleep and stress may go together because lack of sleep raises stress, because stress disturbs sleep, or because an exam period does both. A third variable that affects both is a *confounder*. In a survey you can measure likely confounders and [adjust for them](linear-regression.md), but only for those you thought of [@rohrer2018].

## Independent or repeated?

This is the most common mistake in choosing a test.

- **Independent groups:** each person is in one group and gives one value.
- **Repeated measurements:** the same people give two or more values, or people are matched in pairs.

The program asks you to confirm which one you have, because the numbers alone cannot show it.

> [!WARNING]
> Students in the same class, patients of the same doctor or employees of the same shop are not fully independent of each other. The methods of this program assume that they are. If most of your data come in such clusters, say so and ask a statistician about multilevel models.
