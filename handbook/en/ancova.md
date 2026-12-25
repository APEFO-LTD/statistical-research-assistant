---
title: ANCOVA
summary: Comparing groups after adjusting for a quantitative covariate, and what the adjusted difference means in your design.
keywords: analysis of covariance, covariate, adjusted means, baseline, general linear model, homogeneity of slopes, partial eta squared, Lord's paradox
---
ANCOVA compares the means of 2–6 groups as they would look if all groups had the same value on a covariate, such as a mark at the start.

## What the adjusted difference means

That depends on how the groups were formed.

- **People were assigned at random.** The groups differ at the start only by chance. The adjusted difference estimates the effect of the condition, and more precisely than the plain one, because a covariate that is closely related to the outcome removes noise.
- **The groups already existed:** faculties, a format that people chose. The adjusted difference is a description: how far do people of these groups differ when their first marks are equal? It is not the effect of the group. Whatever you did not measure stays uncontrolled, and sometimes no adjustment can make groups comparable that really differ in the covariate [@miller2001]. A causal reading needs assumptions about what influences what. They come from theory, not from the model [@rohrer2018].

The covariate must be measured before the group could influence it. Never adjust for something that is itself a consequence of the group.

## The slopes

ANCOVA uses one slope of the covariate for all groups (*homogeneity of slopes*). The program tests first whether the slopes differ, that is, the interaction of group and covariate.

- **The interaction is significant:** no ordinary ANCOVA is shown. The model with the interaction is offered instead, because the difference between the groups then depends on the covariate.
- **It is not significant:** the analysis goes on, but this does not prove that the slopes are equal. In a small sample the test misses real differences. To see how far the slopes are apart, run the model with the interaction as well: only its figure draws a line of its own for each group. Write *no clear evidence that the slopes differ*.

## Example

The *Handbook study*: outcome `exam_2`, groups `course_format`, covariate `exam_1`. Assume that the first exam took place in the first week, before teaching could make a difference. If it had been written half-way through the course, it could itself be a result of the format, and adjusting for it would hide part of the difference:

> After adjustment for the first exam, on-site students had higher marks (adjusted *M* = {{ancova.mean_a|local}}) than online students (adjusted *M* = {{ancova.mean_b|local}}), *F*({{ancova.df1}}, {{ancova.df2}}) = {{ancova.f|local}}, *p* {{ancova.p|local}}, partial η² = {{ancova.eta2|local}}. There was no clear evidence that the slopes differed, *p* {{ancova.slopes_p|local}}.

Compare it with the plain comparison of the same two groups (*p* {{welch.p}}): the difference is almost the same, but the test is more precise, because the first exam explains much of the variation between students.

> [!WARNING]
> These students chose the format themselves. The sentence above describes a difference between two groups with equal first marks. It does not say what the format did.
