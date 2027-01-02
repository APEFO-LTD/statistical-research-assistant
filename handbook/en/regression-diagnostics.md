---
title: Regression diagnostics
summary: Residual plots, HC3 standard errors, VIF and influential cases: four looks at every regression.
keywords: residuals, homoscedasticity, heteroscedasticity, Breusch-Pagan, multicollinearity, VIF, tolerance, linearity, HC3, robust
---
A regression always gives numbers, also when the model is wrong. Four checks show whether you can use them.

## 1. Is the relation a straight line?

In the plot of residuals against predicted values, the points should lie around zero without a pattern. A curve means that a straight line does not describe the relation.

## 2. Is the spread constant?

A funnel shape means that the spread changes (*heteroscedasticity*). The coefficients stay unbiased, but the ordinary standard errors are not reliable. The program also reports the Breusch–Pagan test. The remedy is simple: choose *HC3 standard errors*. They work with constant and with changing spread [@long2000].

## 3. Do the predictors repeat each other?

When predictors are closely related (*multicollinearity*), the model cannot tell their contributions apart: the intervals become wide and the signs may surprise you. VIF measures this. 1 means no overlap. The program warns above 5; some textbooks accept up to 10. Both are rules of thumb [@obrien2007].

In the example of [Linear regression](linear-regression.md), from the *Handbook study*, the largest VIF is {{reg.vif}}. That is harmless, although sleep and stress correlate at {{corr_sleep.r}}.

## 4. Does a single case decide the result?

Look at Cook’s distance; see [Outliers and influential cases](outliers.md).

## Normal residuals?

They matter for the *p*-values in small samples, not for the coefficients. See [Distributions and normality](normality.md).

> [!TIP]
> One sentence in the report is enough when nothing is wrong: *Residual plots showed no marked departure from linearity or constant variance, and all VIF values were below 2.*
