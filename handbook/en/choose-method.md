---
title: Which method answers my question?
summary: A table from the question and the measurement level to the method, and how the program recommends one.
keywords: choose a test, which test, decision, method selection, advisor, statistical test, by question
---
Three facts lead to the method: your question, the measurement level of the outcome, and whether the values come from different people or from the same ones.

| Question | Outcome | Design | Method |
|---|---|---|---|
| Do two groups differ? | Quantitative | Different people | Welch’s *t* test |
| Do two groups differ? | Ordinal | Different people | Mann–Whitney *U* |
| Do 3–8 groups differ? | Quantitative | Different people | Welch’s ANOVA |
| Do 3–8 groups differ? | Ordinal | Different people | Kruskal–Wallis |
| Did people change? | Quantitative | Same people, twice | Paired *t* test |
| Did people change? | Ordinal | Same people, twice | Wilcoxon signed-rank |
| Did people change? | Quantitative | Same people, 3–8 times | Repeated-measures ANOVA |
| Did people change? | Ordinal | Same people, 3–8 times | Friedman |
| Do two things go together? | Both quantitative | One value of each per person | Pearson’s *r* |
| Do two things go together? | At least one ordinal | One value of each per person | Spearman’s ρ |
| Are two categories associated? | Nominal | Different people | Chi-square |
| What predicts an amount? | Quantitative | Different people | Linear regression |
| What predicts yes or no? | Coded 0/1 | Different people | Logistic regression |

**The number of people is not in this table.** A small sample alone never turns a question about means into a question about ranks. It only makes every answer less certain. When two methods answer your question equally well, take the simpler one [@wilkinson1999].

## How the program recommends

On the *Analyze* page, *By question* asks for your question and your variables. It then names a method, gives its reasons and lists the alternatives. The rules use the design and the levels you confirmed. They never look at a *p*-value, and they never let a test of normality choose the method for you [@rasch2011].

*All methods* opens any method directly.

## When the answer is not in the table

Some designs need a method that this program does not have: two factors with repeated measurements, clustered data, structural equation models, confirmatory factor analysis, time series, survival times. Do not force such data into a simpler test. Ask a statistician or use a dedicated tool.
