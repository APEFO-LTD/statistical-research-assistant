---
title: Reliability: α and ω
summary: What Cronbach’s α and McDonald’s ω say about a scale, and how consistency, stability, dimensionality and validity differ.
keywords: Cronbach alpha, McDonald omega, internal consistency, test-retest, stability, dimensionality, validity, reliability coefficient, Feldt, 0.70, alpha if item deleted
---
*Is this a good scale?* is four questions, and each needs its own evidence:

| Question | Name | Evidence |
|---|---|---|
| Do the answers to the items go together on one occasion? | Internal consistency | α, ω |
| Do the same people get similar scores on another occasion? | Test–retest reliability | A second measurement and, usually, an intraclass correlation [@koo2016] |
| How many things do the items measure? | Dimensionality | [Factor analysis](factor-analysis.md) |
| Do the scores mean what you say they mean? | Validity | Theory, relations with other measures, known groups [@messick1995] |

None of the four follows from another. This program calculates α and ω and offers an exploratory factor analysis. It does not calculate a test–retest coefficient of agreement or fit indices.

## Two coefficients

- **Cronbach’s α** is the reliability of the score only if every item reflects the construct equally strongly and the errors of the items are unrelated [@cronbach; @mcneish2018]. It is the coefficient most readers expect.
- **McDonald’s ω** lets some items be better than others. It comes from a model with one factor, so it means little when one factor does not describe the items [@omega].

In the program, *Scale quality: α, ω and item diagnostics* gives both. ω needs 3–12 items.

## Example

The six stress items of the *Handbook study*, `stress_1` to `stress_6`, with `stress_4` reversed as in [Tutorial 2](tutorial-scales.md):

> For the six-item stress scale, Cronbach’s α was {{alpha.value|local}}, 95% CI [{{alpha.low|local}}, {{alpha.high|local}}], and McDonald’s ω was {{omega.value|local}}, 95% CI [{{omega.low|local}}, {{omega.high|local}}], *N* = {{alpha.n}}.

## How high is high enough?

No number holds for every scale and every use. The limit of .70 is quoted everywhere, but the works it is credited to did not offer it as a general rule [@lance2006]. Ask instead:

- **What is the score for?** Comparing groups tolerates less precise scores than a decision about one person.
- **What kind of scale is it?** A long scale with similar items reaches a high α easily. A short one that covers a broad construct does not, and may still be the better measure.
- **What did others find** with the same instrument, language and kind of people?
- **How wide is the interval?** With six items and 40 people, the 95% interval of an α of .72 runs from about .56 to .84.

If your programme names a limit, follow it and cite it as its rule.

## What a high value does not prove

- That the scale measures *one* thing. α can be high for a scale made of two topics [@sijtsma2009].
- That it measures the *right* thing.
- That the scores are stable over time.

A very high value can also mean that the items repeat one another.

## Report your own value

Reliability belongs to the scores of a sample, not to the questionnaire. Report the value in your data even if the manual gives another one, and say which coefficient it is.
