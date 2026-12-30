---
title: Percentages: one share, or the difference of two
summary: The interval of one percentage, a test against a known share, and the difference between two groups in percentage points.
keywords: proportion, percentage, share, one-proportion test, two proportions, binomial test, Wilson interval, Newcombe, risk difference, risk ratio, odds ratio, percentage points, rule of three
---
*Would you recommend the workshop?* The answer is a category, and what you report is a share: how many of those who answered said *yes*.

## One share

Every percentage from a sample deserves an interval. The program gives Wilson's [@wilson1927]. It stays between 0 and 100%, it is not symmetrical, and it holds its promise in small samples much better than the textbook formula [@brown2001]. The exact interval of Clopper and Pearson stands beside it: it never covers too little and is therefore wider.

You can test the share against a value that you know from elsewhere. The *p*-value is then the exact binomial one, whatever the sample size.

## Two groups

For two independent groups the program shows both shares, their difference in *percentage points* with Newcombe's interval [@newcombe1998], and a test. The test is Fisher's exact test, which holds for small counts too. You can choose the *z* test instead; it is Pearson's χ² without correction and needs expected counts of about 5 or more. The interval and the test are calculated in different ways, so near the border they can disagree.

Two more numbers compare the shares, and they are not the same:

- **The ratio** divides one share by the other.
- **The odds ratio** divides the odds, *yes* against *no*. When the category is common it lies much further from 1 than the ratio does.

Give the two percentages first. A ratio of 2 can mean 40% against 20% or 2% against 1%.

## Example

The sample dataset *Before and after a workshop* (`sample_workshop.csv`), `would_recommend` and `format`. Suppose that 70% of the participants recommended the workshop in earlier years.

> The workshop would be recommended by {{share.count}} of {{share.n}} students who answered ({{share.value|local}}%, 95% CI [{{share.value_low|local}}, {{share.value_high|local}}]), more than the 70% of earlier years, exact binomial test, *p* {{share.p|local}}. After the weekend format {{shares.pct_b|local}}% recommended it, after the evening format {{shares.pct_a|local}}%, a difference of {{shares.more|local}} percentage points, 95% CI [{{shares.more_low|local}}, {{shares.more_high|local}}], Fisher's exact test, *p* {{shares.p|local}}.

The ratio of the two shares, evening to weekend, is {{shares.ratio|local}}; the odds ratio is {{shares.odds|local}}. Do not read the odds ratio as “four times less likely”: 73 and 92 in a hundred are not four times apart.

The students chose the format themselves. The difference can come from who prefers a weekend.

## When the count is 0 or everybody

Nobody of 30 people reports a side effect. The share is 0%, and the interval still reaches from 0 to 11%. *It never happens* does not follow. The program shows such intervals, and it says when a ratio cannot be calculated.

## Check first

- One person, one answer. For the same people at two times see [A yes or no before and after](change-of-share.md); for a question with several answers see [Questions with several answers](several-answers.md).
- Say who is in the base. The program divides by those who answered and names how many did not.
- Name the category you count. *31% no* and *69% yes* are the same result, but their ratios are not.

> [!WARNING]
> A survey of whoever clicked the link has an interval too. It describes the uncertainty of a random sample, not the difference between those who answered and those who did not.
