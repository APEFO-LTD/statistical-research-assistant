---
title: A correlation with other variables held constant
summary: Partial correlation: what remains between two variables once straight lines on control variables are taken out.
keywords: partial correlation, control variables, covariates, holding constant, third variable, confounder, zero-order correlation, suppressor, collider, partial Spearman
---
Students who practise more have better results. They may also be the ones who were better before. A partial correlation asks: do practice and result still go together *among people with the same earlier result*?

## What the program does

It draws a straight line, or a plane, from the control variables to each of the two variables and correlates what is left over. If neither of the two is related to the controls, nothing changes. The number of degrees of freedom falls by one for each control variable.

- **Partial Pearson's *r*:** quantitative variables and straight relations.
- **Partial Spearman's ρ:** the same with ranks. It holds the *ranks* of the controls constant, which is another question. The two coefficients are not versions of one number.

The interval uses Fisher's *z* with the sample size reduced by the number of controls [@cohen2003].

## Example

The sample dataset *Before and after a workshop* (`sample_workshop.csv`): `practice_hours` and `test_score`, holding `prior_score` constant.

> Practice and the test result correlated at *r* = {{partial.plain|local}}. With the prior score held constant, the correlation was *r*({{partial.df}}) = {{partial.r|local}}, 95% CI [{{partial.r_low|local}}, {{partial.r_high|local}}], *p* {{partial.p|local}} (*n* = {{partial.n}}).

Always give both numbers. A reader wants to see what the control variable changed.

## Choosing the control variables

This decision needs your knowledge of the subject; no table of numbers can make it [@rohrer2018].

- **Hold constant** what can influence both variables and came before them, such as earlier knowledge.
- **Do not hold constant** what lies on the way from one to the other. If practice improves the notes and the notes improve the result, then holding the notes constant takes away a part of what you are looking for.
- **Do not hold constant** a common *consequence* of the two. That can create a correlation which does not exist.

Write the controls into your plan. Trying several sets and keeping the one with a small *p* is a hidden family of tests; see [Many tests at once](multiple-tests.md).

## What to check

- Look at the plot of what is left over. A curve or one extreme point misleads here as it does in any correlation.
- When the controls explain nearly everything of a variable, little is left to correlate. The program says how much is left, and it stops when nothing is.
- Only people with all values enter, so the two correlations of the example are from the same people.
- A control variable measured with error is only partly held constant [@westfall2016]. A single question about earlier knowledge leaves a good part of it in the result.

> [!WARNING]
> *Held constant* is arithmetic, not an experiment. What you did not measure is not held constant, and the partial correlation shows no cause.

For more than two variables of interest, or for a prediction, use a [linear regression](linear-regression.md). It holds the predictors constant in the same way and gives a coefficient in the units of the outcome.
