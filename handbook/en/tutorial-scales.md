---
title: Tutorial 2: Score two scales and check their reliability
summary: Reverse an item, build two scores, and see what a forgotten reversal does to α. About 15 minutes.
keywords: tutorial, scale, score, reverse item, Cronbach alpha, omega, reliability, practice, handbook study
---
The stress items of the *Handbook study* are answered from 1 to 5. Five of them describe stress. `stress_4` is worded the other way: a high answer means *little* stress. This scale is invented, and so are its rules. For a real instrument take them from its manual; see [Scoring a scale](scale-scoring.md).

## 1. Define the stress scale

1. Open the sample and confirm the levels as in [Tutorial 1](tutorial-first-look.md).
2. Go to *Data → Scales* and press *Add a scale*.
3. Name the score `stress`, and select the six items with `All stress_*`.
4. Under *Reverse-keyed items* tick `stress_4`. Type 1 as the lowest and 5 as the highest answer code.
5. Choose *Mean of the answered items* and type 5 as the minimum of answered items.
6. Tick the statement that the items are meant to measure one construct.

## 2. Define the engagement scale

Add a second scale named `engagement` with the five engagement items, no reversed item, the mean, and a minimum of 4. Tick the statement again.

## 3. Score and check

1. Press *Score all*. Two scores and the reversed item `stress_4_reverse` appear as new columns.
2. Confirm the scores as quantitative.
3. Press *Check reliability of all* and open *Results*.

You should see α = {{alpha.value}} and ω = {{omega.value}} for stress, and α = {{alpha_eng.value}} for engagement. The mean of the stress score is {{stress.mean}} (*SD* = {{stress.sd}}).

## 4. Make the mistake on purpose

Run *Scale quality* under *All methods* with the six original items, `stress_4` included instead of `stress_4_reverse`. α falls to {{alpha_raw.value}}, and the corrected item–total correlation of `stress_4` is {{item.raw4}}. The program marks it as possibly reversed.

> [!NOTE]
> That is how a forgotten reversal looks in real data: one strongly negative item among positive ones.
