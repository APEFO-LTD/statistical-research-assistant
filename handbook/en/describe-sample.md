---
title: Describing a sample
summary: Which numbers describe a variable, which chart suits it, and how to write the first paragraph of the results.
keywords: descriptive statistics, mean, median, standard deviation, quartiles, frequency, percentage, histogram, boxplot, Table 1
---
Every results chapter begins with a description: who took part, and how the main variables look.

## Which numbers

| Variable | Report | Chart |
|---|---|---|
| Nominal | Count and per cent of each category | Bar chart |
| Ordinal | Median and quartiles, or the count of each answer | Bar chart |
| Quantitative | Mean, standard deviation, minimum, maximum | Histogram or boxplot |
| Quantitative, very skewed | Median and quartiles as well | Boxplot |

The *mean* balances all values and follows extreme ones. The *median* is the middle value and does not. If they differ a lot, the distribution is skewed; report both. Look at a chart of each variable before you calculate anything else [@wilkinson1999].

The *standard deviation* (SD) says how far values typically lie from the mean. It is not the *standard error*, which says how precisely the mean is estimated [@uncertainty].

## In the program

- *Descriptive statistics* describes one variable with a chart.
- *Descriptive statistics of many variables* makes one table for up to 60 variables: Table 1 of a thesis.
- *Explore distributions* adds a boxplot, a Q–Q plot and tests of normality and equal variances.

## Example

The *Handbook study*: `age` and `sleep_hours`, method *Descriptive statistics of many variables*.

> The sample consisted of {{study.rows}} students aged {{age.min}} to {{age.max}} (*M* = {{age.mean|local}}, *SD* = {{age.sd|local}}). On average they slept {{sleep.mean|local}} hours a night (*SD* = {{sleep.sd|local}}, *n* = {{sleep.n}}).

> [!TIP]
> Always give the number of people behind each mean [@appelbaum2018]. Two variables of the same study often have different sample sizes.
