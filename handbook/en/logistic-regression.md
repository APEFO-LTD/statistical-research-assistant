---
title: Logistic regression
summary: Predicting a yes-or-no outcome: odds ratios, categories against a reference, model fit and the number of events you need.
keywords: logistic, binary outcome, odds ratio, OR, logit, AUC, ROC, McFadden, events per variable, classification, categorical predictor, reference category, dummy coding, separation, adjusted percentages, GVIF
---
Use logistic regression when the outcome has two categories, such as passed and not passed. Predictors can be quantitative, categorical or both. With quantitative predictors alone and an outcome coded 0 (no) and 1 (yes) the program recommends *Binary logistic regression*. As soon as a predictor has categories, it recommends *Logistic regression with categorical predictors*.

## Odds and odds ratios

If 80 of 100 people pass, the odds are 80 to 20, or 4. An *odds ratio* (OR) says by what factor the odds change for one unit more of the predictor. 1 means no change, above 1 higher odds, below 1 lower odds.

> [!WARNING]
> An odds ratio is not a ratio of probabilities. When the outcome is common, an OR of 2 is far less than *twice as likely* [@davies1998]. Write *higher odds*.

## Example

The *Handbook study*: outcome `passed_first_try`, predictors `study_hours` and `sleep_hours`.

> Students who studied more had higher odds of passing at the first attempt, OR = {{logit.hours_or|local}} per hour a week, 95% CI [{{logit.hours_low|local}}, {{logit.hours_high|local}}], *p* {{logit.hours_p|local}}; so had students who slept longer, OR = {{logit.sleep_or|local}} per hour of sleep, 95% CI [{{logit.sleep_low|local}}, {{logit.sleep_high|local}}], *p* {{logit.sleep_p|local}}. The model fitted better than one without predictors, χ²({{logit.df}}) = {{logit.chi2|local}}, *p* {{logit.p|local}}, *N* = {{logit.n}}.

## Categories need a reference

A category has no *one unit more*. Each category is compared with a *reference category*, and you name it: the program does not choose. A frequent category with a clear meaning suits best. You also say which category of the outcome is the *event*, the one whose odds are explained. Both choices change how the numbers read, not the model.

The same study, with `faculty` and `course_format` beside `study_hours`; the reference faculty is business:

> With the same study hours and course format, engineering students did not differ significantly from business students in the odds of passing, OR = {{logcat.engineering_or|local}}, 95% CI [{{logcat.engineering_low|local}}, {{logcat.engineering_high|local}}], *p* {{logcat.engineering_p|local}}. Faculty as a whole added nothing significant to the model, χ²({{logcat.faculty_df}}) = {{logcat.faculty_chi2|local}}, *p* {{logcat.faculty_p|local}}.

Three faculties give two odds ratios but one question: does the faculty matter at all? The table *Each predictor as a whole* answers it.

## Percentages instead of odds

Odds ratios are hard to picture. Under *Adjusted percentages of* choose a categorical predictor. The program then shows how frequent the event would be in each category if the other predictors were alike: here {{logcat.share_business}}% in business, {{logcat.share_engineering}}% in engineering and {{logcat.share_social}}% in the social sciences. The other categorical predictors are averaged, and you say how: every combination alike, or as often as they occur in your data [@searle1980].

## How to read it

- An interval of the OR that includes 1 means that the data also fit no change.
- *McFadden’s R²* ({{logit.mcfadden}} in the first example) is not a share of explained variance. Values that look low are normal.
- *AUC* ({{logit.auc}} there) says how well the model separates yes from no in the data it was fitted to: .50 is chance, 1 is perfect [@hanley1982]. In new data it is usually lower.
- *GVIF* says how much a predictor overlaps with the others; 1 means not at all [@fox1992]. With a strong overlap the odds ratios of both are uncertain, however well the model fits.
- *All methods* also takes a product of two predictors. It tests whether the odds ratio of one depends on the other. Then no single odds ratio describes either of them; look at the adjusted percentages. In such a model the odds ratio of one predictor holds where the other one is 0. If nobody has that value, a year or an age for example, let the program mean-centre it: then it holds at the mean.

## How many cases

Count the rarer of the two outcomes. An old rule asks for ten such cases per predictor; it guarantees little [@peduzzi1996]. Below ten per predictor the program warns. A categorical predictor counts once for every category except the reference. The program refuses a model when there are fewer than 10 such cases or fewer than 5 per predictor. *Binary logistic regression* also needs 50 complete rows (60 with four predictors, 72 with five).

## When an odds ratio does not exist

If everyone in one category passed, the odds there are infinite, and so is the odds ratio. This is called *separation*, and it can also come from several predictors together. The program looks for it before it estimates a model with categories, names the predictors and stops [@heinze2002]. Join categories, leave the predictor out or collect more data. A penalized model (Firth’s method) can still give an estimate; for that use another program, such as R.

A split that is only almost complete does have an estimate, for example when a small category has a single no, or when a product cuts the data into small parts. But the data hardly determine it: its interval can run from almost nothing to millions. The program then names these odds ratios first among the cautions. Do not read them as sizes, whatever their *p* is.
