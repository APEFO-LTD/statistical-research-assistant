---
title: Tutorial 4: From correlation to regression
summary: A family of correlations, a correction, and a model that tells overlapping predictors apart. About 20 minutes.
keywords: tutorial, correlation, regression, Holm, multicollinearity, practice, handbook study
---
You need the *Handbook study* with the scores `stress` and `engagement` from [Tutorial 2](tutorial-scales.md).

## 1. One variable with several

1. Under *All methods* open *Correlations: one variable with several*.
2. Choose `stress` as the first variable, and `sleep_hours`, `study_hours`, `engagement` and `exam_2` as the others.
3. Choose Pearson’s *r* and leave the correction at Holm. Confirm that you looked at linearity and outliers, and run it.

Stress goes with sleep (*r* = {{corr_sleep.r}}) and with engagement (*r* = {{corr_eng.r}}). The correlation with the second exam (*r* = {{corr_exam.r}}) has *p* {{corr_exam.p}} alone, but {{holm.exam}} after the correction. [Many tests at once](multiple-tests.md) explains why that matters.

## 2. Several predictors together

1. Choose *By question*, then *Predict an outcome*.
2. Choose `exam_2` as the outcome, and `study_hours`, `sleep_hours` and `stress` as predictors.
3. Confirm the checks and run it.

The model explains *R*² = {{reg.r2}} of the variance. Study hours have *B* = {{reg.hours_b}} (*p* {{reg.hours_p}}). For stress *B* is {{reg.stress_b}} (*p* {{reg.stress_p}}). The program shows these with three decimals; here they are rounded, as in a report.

## 3. Why did stress disappear?

Stress and sleep correlate at {{corr_sleep.r}}. In the model, each gets credit only for what the other does not already say, and little is left for stress. This does not show that stress is unimportant. It shows that these data cannot tell the two apart well.

## 4. Look at the residuals

Open the figure. Do the points lie around zero without a curve or a funnel? Then read [Regression diagnostics](regression-diagnostics.md) and write one sentence about it.

> [!WARNING]
> More than nine tenths of the variance is *not* explained. That is an ordinary result for exam marks. Do not hide it, and do not apologise for it.
