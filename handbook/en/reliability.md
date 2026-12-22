---
title: Reliability: α and ω
summary: What Cronbach’s α and McDonald’s ω say about a scale, and what they do not.
keywords: Cronbach alpha, McDonald omega, internal consistency, reliability coefficient, Feldt, 0.70, alpha if item deleted
---
Internal consistency asks whether the items of a scale vary together, as they should if they measure one thing.

## Two coefficients

- **Cronbach’s α** assumes that all items reflect the construct equally well. It is the coefficient most readers expect.
- **McDonald’s ω** allows some items to be better than others. It comes from a one-factor model and is now often recommended next to α or instead of it.

In the program, *Scale quality: α, ω and item diagnostics* gives both. ω needs 3–12 items.

## Example

> The internal consistency of the six-item stress scale was good, Cronbach’s α = {{alpha.value|local}}, 95% CI [{{alpha.low|local}}, {{alpha.high|local}}], McDonald’s ω = {{omega.value|local}}, 95% CI [{{omega.low|local}}, {{omega.high|local}}], *N* = {{alpha.n}}.

## How high is high enough?

.70 is quoted most often for research with groups. Decisions about single people need more, .90 or higher. Treat these numbers as conventions. Look at the interval too: with six items and 40 people, the 95% interval of an α of .72 runs from about .56 to .84.

## What a high value does not prove

- That the scale measures *one* thing. A long scale made of two topics can have a high α. Look at the [factor structure](factor-analysis.md).
- That it measures the *right* thing. That is validity.
- That the scores are stable over time. That needs a second measurement.

A very high value, above .95, can mean that the items repeat each other.

## Report your own value

Reliability belongs to the scores of a sample, not to the questionnaire. Report the value in your data even if the manual gives another one.
