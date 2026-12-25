---
title: Exploratory factor analysis and PCA
summary: Two methods that are often confused, the number of factors, rotation and loadings, and how the parallel analysis works here.
keywords: EFA, PCA, principal components, KMO, Bartlett, scree plot, parallel analysis, varimax, oblimin, loadings, rotation, dimensionality, Horn
---
Which items of a questionnaire go together, and how many constructs do they hold? Two methods look alike in the output and answer different questions [@factor].

## EFA or PCA?

| Aspect | Exploratory factor analysis (EFA) | Principal component analysis (PCA) |
|---|---|---|
| Aim | Find constructs that explain *why* items are related | Condense many variables into a few new ones |
| What it models | The variance that items share; the rest of each item counts as its own part and error | All the variance, error included |
| Result | *Factors*, which are not observed | *Components*, weighted sums of the variables |
| Use it for | Questions about a questionnaire’s structure | Data reduction |

The numbers differ too: component loadings are usually somewhat larger than factor loadings. Write which method you used, and do not call components factors. SPSS starts with PCA in its menu *Factor*. The program offers EFA by principal axes, and PCA without rotation.

## Step by step

1. **Suitability.** KMO says how much of the correlation items share; values below .50 are commonly called unacceptable and from about .60 usable [@kaiser1974]. These words are conventions. Bartlett’s test is significant in almost every large sample, so it proves little. The program refuses fewer than 60 complete cases or fewer than 8 per item. These are floors, not a recommendation: with fewer than about 200 cases the loadings are often unstable, so treat the result as a first look.
2. **How many factors?** Use theory, the scree plot and the parallel analysis together. You enter the number; the program does not choose it. The old rule *eigenvalue above 1* often finds too many.
3. **Rotation.** *Oblimin* allows factors to be related, as most constructs in the social sciences are. *Varimax* keeps them unrelated.
4. **Loadings.** A loading says how strongly an item belongs to a factor. .40 is a common mark for a clear one, not a law. An item that loads on two factors needs a second look.

## What the parallel analysis does here

Parallel analysis asks how large eigenvalues would be if the items had nothing in common [@horn1965]. The program

- takes the eigenvalues of the correlation matrix of your items, the ones PCA uses, also when you chose EFA;
- makes 150 datasets of random, unrelated, normally distributed variables with as many rows and columns as yours, always from the same starting number;
- takes for each position the 95th percentile of the random eigenvalues, stricter than Horn’s original average [@glorfeld1995];
- counts how many of your eigenvalues are larger.

Strictly, the count is about components. For EFA it is a good guide [@hayton2004], but a guide only. Say in the report that the analysis was based on components and used the 95th percentile.

## Example

The 11 items of the *Handbook study*: `stress_1` to `stress_6` with `stress_4` reversed, and `engagement_1` to `engagement_5`.

> An exploratory factor analysis (principal axis, oblimin) of the 11 items (*N* = {{efa.n}}, KMO = {{efa.kmo|local}}) with two factors, as the parallel analysis suggested, separated stress from engagement: loadings on the own factor were {{efa.own_low|local}} to {{efa.own_high|local}}, on the other at most {{efa.cross_high|local}}. The factors correlated at {{efa.phi|local}} in size.

## Limits

- The program takes 3–12 items at a time.
- It treats answers as numbers. With very few answer options an analysis for ordinal data would be better; this program does not have one.
- An EFA suggests a structure. To *confirm* one you need new data and a confirmatory factor analysis, for example with the R package *lavaan* or JASP.
