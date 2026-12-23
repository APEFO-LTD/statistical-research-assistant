---
title: Linear regression
summary: One quantitative outcome and several predictors: coefficients, explained variance and what adjustment means.
keywords: regression, multiple regression, OLS, B, beta, R squared, predictors, dummy coding, covariate, control variable, HC3
---
Linear regression describes how the mean of a quantitative outcome changes with one or more predictors, each adjusted for the others.

## Which form in the program

- *Linear regression:* 1–5 quantitative predictors.
- *Linear model with categorical covariates:* up to 10 quantitative predictors and 4 categorical ones, and one product term. A category enters as 0/1 columns against a reference category that you see in the result.

## Example

Do study hours, sleep and stress predict the second exam mark? The *Handbook study*: outcome `exam_2`, predictors `study_hours`, `sleep_hours` and the score `stress` from [Tutorial 2](tutorial-scales.md).

> The model explained {{reg.r2|local}} of the variance, *F*({{reg.df1}}, {{reg.df2}}) = {{reg.f|local}}, *p* {{reg.p|local}}, *N* = {{reg.n}}. Each additional study hour a week went with {{reg.hours_b|local}} points more, 95% CI [{{reg.hours_low|local}}, {{reg.hours_high|local}}], *p* {{reg.hours_p|local}}, with sleep and stress held constant.

## How to read it

- ***B*** is the change in the outcome for one unit more of the predictor, with the other predictors unchanged. It has units: points per hour.
- ***R*²** is the share of variance the model explains in this sample. *Adjusted R²* takes the number of predictors into account [@cohen2003].
- **An adjusted coefficient can differ from a plain correlation.** Here stress correlates with the mark, *r* = {{corr_exam.r}}, but its adjusted coefficient is uncertain: *B* = {{reg.stress_b}}, 95% CI [{{reg.stress_low}}, {{reg.stress_high}}], *p* {{reg.stress_p}}. Stress and sleep share much of the same information, and these data cannot separate them.

## Check first

Look at the residual plots and read [Regression diagnostics](regression-diagnostics.md). If the spread of the residuals changes with the prediction, choose HC3 standard errors before you interpret the *p*-values [@long2000].

> [!WARNING]
> *Held constant* is arithmetic, not an experiment. The model adjusts only for what is in it [@rohrer2018]. Do not write that studying one hour more *raises* the mark.
