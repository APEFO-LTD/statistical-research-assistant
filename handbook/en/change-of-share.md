---
title: A yes or no before and after
summary: McNemar’s test for the same people asked twice: only those whose answer changed can show a change.
keywords: McNemar, paired proportions, before and after, dichotomous, yes no, matched pairs, discordant pairs, mid-p, change of a share, repeated measures categorical
---
Use this test when the same people, or matched pairs, gave a yes or a no twice: ready for the exam before and after a course, smoker at the start and a year later.

## Why not the chi-square test

The chi-square test of independence needs two different groups. Here each person stands in both columns. Put the answers into a table of pairs instead:

| Answer | After: yes | After: no |
|---|---|---|
| **Before: yes** | stayed *yes* | changed to *no* |
| **Before: no** | changed to *yes* | stayed *no* |

People who gave the same answer twice say nothing about a change. The test looks only at those who changed: without any trend, changes in both directions are equally likely [@mcnemar1947].

## Which p-value

| Choice | When |
|---|---|
| Exact binomial | The usual one here; it never promises too much |
| Mid-*p* | Less cautious, closer to 5% in small samples [@fagerland2013] |
| χ² without or with a continuity correction | To compare with another program or an older paper |

Choose before you see the result, and name your choice. With few changes they can lie on both sides of .05.

## Example

The sample dataset *Before and after a workshop* (`sample_workshop.csv`), `ready_before` and `ready_after`.

> Before the workshop {{mcnemar.before|local}}% of the students felt ready for the exam, after it {{mcnemar.after|local}}% (*n* = {{mcnemar.n}} with both answers). {{mcnemar.gained}} students changed from *no* to *yes* and {{mcnemar.lost}} from *yes* to *no*. The share rose by {{mcnemar.change|local}} percentage points, 95% CI [{{mcnemar.change_low|local}}, {{mcnemar.change_high|local}}], exact McNemar test, *p* {{mcnemar.p|local}}.

The interval is Newcombe's for paired shares [@newcombe1998b]. It counts all {{mcnemar.n}} people, the test only the {{mcnemar.gained}} and {{mcnemar.lost}} who changed.

## How to read it

- Report the two shares, the numbers of both changes and the difference. *p* alone hides that {{mcnemar.unchanged}} people did not change.
- The *odds ratio* of paired answers divides one kind of change by the other. It is not the odds ratio of the two shares.
- People with one missing answer are left out. If those who dropped out are the ones who did not feel ready, the rise is too large.

> [!WARNING]
> Only two categories can be compared this way. If the question had three answers, joining two of them is your decision; make it before the analysis and report it. The program does not split them for you.

A rise after a course is not yet the effect of the course: see [Words that claim too much](causal-wording.md).
