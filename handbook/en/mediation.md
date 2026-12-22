---
title: Mediation
summary: Testing an indirect path X → M → Y, reading the bootstrap interval, and why cross-sectional data cannot prove it.
keywords: mediator, indirect effect, PROCESS, Model 4, bootstrap, path analysis, direct effect, total effect, Baron Kenny
---
A mediation model asks whether X goes with Y *through* a third variable M: does sleep go with engagement through stress?

## The four numbers

| Path | Meaning | Example |
|---|---|---|
| *a* | X → M | More sleep, less stress: {{med.a}} |
| *b* | M → Y, adjusted for X | More stress, less engagement: {{med.b}} |
| *a* × *b* | The indirect effect | {{med.indirect}} |
| *c*′ | The direct effect, X → Y adjusted for M | {{med.direct}} |

The program computes the same model as PROCESS Model 4, with one to four mediators side by side. It calculates the interval of the indirect effect by bootstrap: 5,000 samples drawn with a fixed seed, so you get the same interval each time.

## Example

> The indirect association of sleep with engagement through stress was {{med.indirect|local}}, 95% bootstrap CI [{{med.low|local}}, {{med.high|local}}], *N* = {{med.n}}. The direct association was not statistically significant, *c*′ = {{med.direct|local}}, *p* {{med.direct_p|local}}.

## How to read it

- The interval of *a* × *b* decides, not the *p*-values of the single paths. If it excludes 0, the data support an indirect association.
- Do not call the mediation *full* or *partial*. That the direct effect is not significant does not show that it is zero.

## Name the mediator first

The program asks you to confirm that theory, not a table of *p*-values, named the mediator. Trying every variable and keeping the one that *works* produces mediators by chance.

> [!WARNING]
> In a survey where everything was measured at once, stress could just as well come before sleep. The model fits both stories. Write *indirect association*, and say that the order of the variables is an assumption.
