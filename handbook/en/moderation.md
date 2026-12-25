---
title: Moderation and conditional process models
summary: When a relation depends on a third variable: interaction, simple slopes, and Models 7 and 14.
keywords: moderator, interaction, simple slopes, Johnson-Neyman, PROCESS Model 1, Model 7, Model 14, moderated mediation, centring
---
Moderation asks whether the relation between X and Y *depends on* W: is sleep tied to stress more closely for students without a job than for students with one?

## Moderator or mediator?

- A **mediator** explains *how* X and Y are related. It lies on the path.
- A **moderator** says *for whom* or *when* they are related. It changes the strength of the path.

## Example

The *Handbook study*: X `sleep_hours`, W `works` (0 no job, 1 a job), Y the score `stress` from [Tutorial 2](tutorial-scales.md).

> The relation between sleep and stress did not depend significantly on having a job, interaction *b* = {{mod.b|local}}, 95% CI [{{mod.low|local}}, {{mod.high|local}}], *p* {{mod.p|local}}, *N* = {{mod.n}}.

## How to read it

- The interaction term is the test of moderation. With the interaction in the model, the coefficients of X and W alone describe the case where the other one is 0.
- *Simple slopes* show the relation at chosen values of W. When W has two values, as in the example, they are the slopes in the two groups. For a quantitative W they are taken at the mean ± 1 SD and at the 16th, 50th and 84th percentiles.
- *Johnson–Neyman* values appear only for a quantitative W [@hayes2022]. They show where along W the relation becomes significant.
- Mean-centring makes the coefficients easier to read. It does not change the test of the interaction.
- Interactions need large samples. A result that is not significant is weak evidence that the relation is the same for everyone.

## Moderated mediation

If W moderates one path of a mediation, choose the path from theory:

- **Model 7:** W changes the first path, X → M.
- **Model 14:** W changes the second path, M → Y.

The program does not choose between them and asks you to confirm your choice. The *index of moderated mediation* with its bootstrap interval says whether the indirect effect depends on W. The numbers of the models are those of PROCESS. They name the same structure, not the same software; see [Mediation](mediation.md).
