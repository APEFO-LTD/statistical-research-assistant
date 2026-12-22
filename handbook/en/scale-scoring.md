---
title: Scoring a scale
summary: From answers to one score: reversed items, sum or mean, and a rule for missing answers.
keywords: score, total, sum, mean, reverse, reversed item, recode, scoring key, scale, items, Likert
---
A scale turns several answers into one score. Every step needs a rule, and the rule comes from the instrument's manual, not from the data.

## 1. Reverse what is worded the other way

If five items describe stress and one describes calm, a high answer to the last one means low stress. Reverse it before you add anything up:

> reversed answer = lowest code + highest code − answer

On a scale from 1 to 5, an answer of 2 becomes 1 + 5 − 2 = 4. The program writes the result to a new column and leaves the original as it was. You name the reversed items; the program never assumes one.

## 2. Sum or mean?

- **Sum:** when the manual gives norms or cut-offs for sums. Every item must be answered.
- **Mean of the answered items:** when you want the score in the units of the answers, or when a few answers are missing.

Both order the people in the same way when nobody skipped an item.

## 3. Missing answers

Set the smallest number of answered items for which a score still makes sense, for example 5 of 6. A person with fewer answers gets no score. If the manual has a rule, use that.

## In the program

*Data → Scales → Add a scale* keeps all of this in one place: the items, the reversed ones, the rule and the minimum. *Score all* calculates every scale you defined. The definition is saved in the project and goes into the exported codebook.

> [!WARNING]
> A forgotten reversal is the most common scoring error, and it is easy to miss. In the Handbook study α is {{alpha_raw.value}} when `stress_4` is left as answered, and {{alpha.value}} once it is reversed. Check a surprising α for this first.
