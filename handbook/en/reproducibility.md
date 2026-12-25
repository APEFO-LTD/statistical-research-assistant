---
title: Making the analysis reproducible
summary: What to keep and what to hand over so that another person gets the same numbers.
keywords: reproducibility, provenance, SHA-256, seed, bundle, version, open science, replication, supervisor, R code
---
An analysis is reproducible when someone else takes your data and your description and gets your numbers [@sandve2013]. The first person to need this is usually you, three months later.

## What the program records with each result

- The dataset with its fingerprint (SHA-256), which changes when a single cell changes.
- The method, the variables, their confirmed levels and every option.
- The *seed* of each random procedure, so that a bootstrap gives the same interval again.
- The statements you confirmed, and when.
- The versions of the program and its libraries. Most tests are calculated with the open library SciPy [@scipy].

You see this under *Provenance*. When the data change later, the result is marked as needing attention.

## What to hand over

- **To your supervisor:** the project package (`.sra`). It can be opened read-only and commented on without changing it.
- **As an appendix or archive:** the reproducibility bundle from *Export*: data, codebook, results, report and figures in open formats. For Pearson’s correlation, linear regression, Welch’s *t* test and one-way ANOVA it adds R code that repeats the calculation.

> [!WARNING]
> A bundle contains the data. Check for columns that could identify a person before it leaves your computer; see [Consent, privacy and data protection](ethics-data.md).

## A fingerprint is not a seal

SHA-256 shows that a file is the same as before. It does not show who made it or whether the data are true.

## Good habits

1. Never edit the original file. Keep it as you received it.
2. Write down every exclusion and every recoding.
3. Name files with a date: `survey_2026-03-14.csv`.
4. Keep a copy in a second place.
