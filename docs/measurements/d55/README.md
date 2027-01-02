# Do the intervals of the effect sizes hold what they promise? (D55)

A 95 % interval should hold the true value in 95 of 100 samples. This was
counted: `tools/measure_effect_intervals.py` draws 1,200 samples from each of 147
invented populations whose effect is known, asks the program for the interval
and looks whether the true value is in it. The seeds are fixed;
`effect_intervals.json` has every scenario.

| Effect size | Scenarios | Least | Mean | Most |
|---|---|---|---|---|
| rank-biserial *r*, two groups | 36 | .927 | .958 | .980 |
| rank-biserial *r*, signed ranks | 27 | .904 | .955 | .982 |
| Hedges' *g* | 18 | .849 | .931 | .959 |
| Cohen's *d* of one sample, *d*z | 18 | .915 | .959 | .998 |
| η² of one-way ANOVA | 12 | .942 | .958 | .978 |
| Cramér's *V* | 18 | .935 | .959 | .978 |
| Cohen's *w* | 18 | .946 | .971 | .986 |

With 1,200 samples a count of .95 is certain to about ± .012.

## Why the rank-biserial correlation has an interval of its own

The usual interval (Fisher's *z* with the variance that holds when there is *no*
difference; `effectsize` in R gives it) was tried first. It is good near zero and
becomes far too narrow when the groups differ:

| | Least | Mean |
|---|---|---|
| two groups, usual interval | .758 | .888 |
| two groups, the program's (DeLong's variance, logit scale) | .927 | .958 |
| signed ranks, usual interval | .618 | .878 |
| signed ranks, the program's (jackknife variance, logit scale) | .904 | .955 |

The scenarios have equal and unequal groups of 8 to 60 people, normal and
lognormal values, an item with five answers, rounded and skewed differences.

## Where the intervals are weaker than they say

- **Hedges' *g* with unequal spreads.** Its interval assumes that both groups
  vary equally. When the smaller of two unequal groups (15 and 40 people) varies
  twice as much, it holds the true value in 85 to 87 of 100 samples; with groups
  of equal size in 93 to 95. The result and the Handbook name the
  assumption. The interval of the *difference of the means* (Welch) does not have
  this weakness, and it is the one to write about.
- **Signed ranks that are very skewed**, with an effect near 1: 90 to 91 of 100.
- **A standardized mean of very skewed values** (exponential) from 10 to 30
  people: 91 to 92 of 100.
- **No interval at all.** When every value of one group is above every value of
  the other, or every change goes the same way, the data give no variance for
  *r*, and the result says so. With 10 pairs and a large effect that happened in
  up to a third of the samples. The share of samples that held the true value is
  of those that had an interval.

These are invented populations. They show how the methods behave, not how good
an interval is for a particular study.

## The models with categories (D55C)

`tools/measure_model_intervals.py` counts the same for two-way ANOVA (3 × 2
combinations of 20 people each, or of 8 to 35) and for logistic regression (120,
240 and 600 people, a base rate of 50 or 20 %, categories without a difference
or with odds ratios of 2 and 4); 1,200 samples each, `model_intervals.json`:

| Interval | Scenarios | Least | Mean | Most |
|---|---|---|---|---|
| partial η², Type II | 18 | .940 | .963 | .980 |
| partial η², Type III | 18 | .940 | .961 | .980 |
| difference of two estimated means | 6 | .936 | .949 | .963 |
| odds ratio of a category (Wald) | 24 | .937 | .951 | .960 |
| adjusted percentage | 36 | .935 | .953 | .974 |

**Where they are weaker.** A two-way ANOVA assumes the same spread everywhere. When
the smallest combination (8 people) varies twice as much as the others, the
intervals of partial η² hold the true value in 85 to 96 of 100 samples and those
of the difference in 84 to 86. The result says when the combinations are that
unequal in size and when Levene's test finds different spreads.

With 120 people and a base rate of 20 %, 4 of 1,200 samples were separated and 8
had too few events: the program gives no estimate there.

## Again

```bash
python tools/measure_model_intervals.py             # under a minute
python tools/measure_effect_intervals.py            # about two minutes
python tools/measure_effect_intervals.py --quick    # a tenth, writes nothing
```

`tests/test_effect_intervals.py` repeats a small part of it in every run of the tests.
