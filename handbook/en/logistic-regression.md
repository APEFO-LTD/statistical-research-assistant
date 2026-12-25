---
title: Logistic regression
summary: Predicting a yes-or-no outcome: odds ratios, model fit and the number of events you need.
keywords: logistic, binary outcome, odds ratio, OR, logit, AUC, ROC, McFadden, events per variable, classification
---
Use logistic regression when the outcome has two values, coded 0 (no) and 1 (yes), and the predictors are quantitative. This version does not accept a predictor with only two values, such as gender or course format; for such a model use R, jamovi or JASP.

## Odds and odds ratios

If 80 of 100 people pass, the odds are 80 to 20, or 4. An *odds ratio* (OR) says by what factor the odds change for one unit more of the predictor. 1 means no change, above 1 higher odds, below 1 lower odds.

> [!WARNING]
> An odds ratio is not a ratio of probabilities. When the outcome is common, an OR of 2 is far less than *twice as likely* [@davies1998]. Write *higher odds*.

## Example

The *Handbook study*: outcome `passed_first_try`, predictors `study_hours` and `sleep_hours`.

> Students who studied more had higher odds of passing at the first attempt, OR = {{logit.hours_or|local}} per hour a week, 95% CI [{{logit.hours_low|local}}, {{logit.hours_high|local}}], *p* {{logit.hours_p|local}}; so had students who slept longer, OR = {{logit.sleep_or|local}} per hour of sleep, 95% CI [{{logit.sleep_low|local}}, {{logit.sleep_high|local}}], *p* {{logit.sleep_p|local}}. The model fitted better than one without predictors, χ²({{logit.df}}) = {{logit.chi2|local}}, *p* {{logit.p|local}}, *N* = {{logit.n}}.

## How to read it

- An interval of the OR that includes 1 means that the data also fit no change.
- *McFadden’s R²* ({{logit.mcfadden}} here) is not a share of explained variance. Values that look low are normal.
- *AUC* ({{logit.auc}} here) says how well the model separates yes from no in the data it was fitted to: .50 is chance, 1 is perfect [@hanley1982]. In new data it is usually lower.

## How many cases

Count the rarer of the two outcomes. An old rule asks for ten such cases per predictor; it guarantees little [@peduzzi1996]. Below ten per predictor the program warns. It refuses a model only when there are fewer than 10 such cases, fewer than 5 per predictor, or fewer than 50 complete rows (60 with four predictors, 72 with five).

If a predictor separates yes from no completely, the model cannot be estimated. The program stops and says so. More data or fewer predictors are the way out.
