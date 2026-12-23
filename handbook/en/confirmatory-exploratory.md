---
title: Confirmatory and exploratory work
summary: What separates a planned test from a finding made on the way, and why a saved plan is not a preregistration.
keywords: preregistration, registered plan, time stamp, HARKing, p-hacking, post hoc, deviation, plan, transparency
---
A *confirmatory* analysis tests a hypothesis by a method that was fixed before anyone saw the results. An *exploratory* analysis was chosen or changed after a look at the data, or had no prediction to test. Both are useful [@tukey1980]. Trouble begins when the second is reported as the first.

## Exploring may include tests

What matters is *when* the analysis was decided, not its formulas. Exploratory work is more than charts: it can contain tests, intervals and models. What changes is how far their *p*-values can be trusted. The stated risk of error holds for a test that was chosen independently of the data [@wagenmakers2012]. After a choice made from the data, *p* only describes: it shows which finding stands out and deserves a new study. It does not confirm a hypothesis.

## Why it matters

Compare enough things and something will be significant by chance. Take 20 *independent* tests at α = .05 where *no* effect exists at all: the chance of at least one *p* below .05 is about 64%. Tests on the same people are seldom independent, so the exact figure will differ, but the problem stays. A hypothesis invented for that one result looks confirmed, and it is not. This is called *HARKing*, hypothesising after the results are known [@kerr1998]. Choosing between several analyses after seeing all of them does the same harm [@simmons2011].

## What the program records

- When each hypothesis was added, and whether results already existed then.
- Every version of your plan.
- A *deviation*, with your reason, when you change a hypothesis or an analysis after seeing a result.
- A removed hypothesis: it stays in the history.

This is no accusation. Plans change for good reasons, and a written reason is the best defence.

## A saved plan is not a preregistration

- **The plan in your project** is a record for you and your supervisor. Its date comes from the clock of your computer, and the file is in your hands, so it proves nothing to a stranger.
- **A preregistration** is deposited with an independent service before the data are seen. The service adds a time stamp that you cannot change and an address that any reader can open [@nosek2018]. Examples are the Open Science Framework (`osf.io`) and AsPredicted (`aspredicted.org`).

For a thesis, a dated plan approved by your supervisor is a good record, and often all that is asked for. Call it that, not *preregistered*. If you did register, write the address in the plan on the *Project* page, and say which data already existed on that day.

## How to write it

> The comparison by faculty was not planned; it was added after the main results had been seen and is exploratory.
