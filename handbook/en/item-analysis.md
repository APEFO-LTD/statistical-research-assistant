---
title: Item analysis
summary: Item–total correlations, α if an item is deleted, floor and ceiling, and when to drop an item.
keywords: item-total correlation, item rest, alpha if item deleted, floor effect, ceiling effect, discrimination, item difficulty, weak item
---
Item analysis looks at each question of a scale separately. It is most useful when you adapt or write a questionnaire yourself.

| Value | What it says | Look closer when |
|---|---|---|
| Corrected item–total correlation [@howard1962] | How well the item goes with the rest of the scale | It is far below that of the other items; .30 is a common convention, not a limit |
| A negative correlation | The item runs against the others | Always: check whether it should be reversed |
| α if deleted | α of the scale without this item | It is clearly higher than the α of the scale |
| Floor and ceiling | Share of people with the lowest or the highest answer | Most answers pile up at one end |
| Mean and *SD* | Where the answers lie, and how much they differ | Nearly everyone gave the same answer |

The program marks 15% or more at one end. That convention was made for total scores [@terwee2007]. For a single item with five options such a share is ordinary, so take the mark as a prompt to look at the distribution.

## Example

In the stress scale of the *Handbook study* the correlations run from {{item.low}} to {{item.high}}. With `stress_4` left as answered, its value is {{item.raw4}}. The program marks such an item as possibly reversed. It changes nothing by itself.

## Should you remove a weak item?

Usually not in a published scale. You would lose the comparison with other studies, and the scale would no longer measure what its authors meant. Report the weak item instead.

In a scale of your own, an item may go if

1. its wording explains the problem, and
2. what is left still covers the whole construct.

> [!WARNING]
> Removing items one after another until α stops rising fits the scale to the chance features of your sample. Test the shorter version on new people [@kopalle1997].
