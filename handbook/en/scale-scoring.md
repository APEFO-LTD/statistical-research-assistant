---
title: Scoring a scale
summary: From answers to one score. Reversed items, sum or mean and the rule for missing answers come from the instrument itself.
keywords: score, total, sum, mean, reverse, reversed item, recode, scoring key, scale, items, Likert, missing items, manual
---
A scale turns several answers into one score. Every step needs a rule, and the rule belongs to the instrument: its manual, its scoring key or the article in which it was published. It never comes from the data, and a rule that suits one instrument may be wrong for another. Before you score, look up:

1. which items are reversed;
2. whether the score is a sum, a mean or something else, such as a weighted sum or a conversion table;
3. how many answers may be missing, and what to do then;
4. the possible range and the meaning of a high value.

## Reversed items

If five items describe stress and one describes calm, a high answer to the last one means low stress. Reverse it before you add anything up:

> reversed answer = lowest code + highest code − answer

The codes are those of the answer scale, not the smallest and largest answers that happen to occur in your data. On a scale from 1 to 5, an answer of 2 becomes 1 + 5 − 2 = 4. The program writes the result to a new column and leaves the original as it was. You name the reversed items; the program never assumes one.

## Sum or mean?

Do what the manual says: norms and cut-offs hold only for the score they were made for. If there is no rule, both order the people in the same way as long as nobody skipped an item. A mean keeps the units of the answers. A sum depends on the number of items, so here it needs every item answered.

## Missing answers

Some manuals allow one or two missing answers, some give a formula, some forbid a score with any gap. Follow yours. If it is silent, set a minimum before you see the results, call it your own decision in the report, and check whether the conclusion changes when only complete answers are used. A mean of the answered items quietly assumes that the skipped ones would have been answered like the others [@schafer2002].

## In the program

*Data → Scales → Add a scale* keeps all of this in one place: the items, the reversed ones, the rule and the minimum. It suggests no minimum, because it does not know your instrument. *Score all* calculates every scale you defined. The definition is saved in the project and goes into the exported codebook.

## Example

The scales of the *Handbook study* are invented, and so are their rules: at least 5 of 6 answers for `stress` and 4 of 5 for `engagement`. Do not copy these numbers to a real instrument.

> [!WARNING]
> A forgotten reversal is easy to miss. In the Handbook study α is {{alpha_raw.value}} when `stress_4` is left as answered, and {{alpha.value}} once it is reversed. When α surprises you, check this first.
