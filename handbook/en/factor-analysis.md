---
title: Exploratory factor analysis and PCA
summary: Finding out how many things a set of items measures: suitability, number of factors, rotation and loadings.
keywords: EFA, PCA, principal components, KMO, Bartlett, scree plot, parallel analysis, varimax, oblimin, loadings, rotation, dimensionality
---
Exploratory factor analysis (EFA) asks which groups of items vary together, and so how many constructs a questionnaire holds.

## EFA or PCA?

- **EFA** looks for hidden constructs that explain why items are related. Use it for questionnaires.
- **PCA** condenses many variables into a few. Use it to reduce data. SPSS offers it first, but it is not a factor analysis.

## Step by step

1. **Suitability.** KMO should be above .60; Bartlett’s test should be significant, which it nearly always is in a large sample. The program refuses fewer than 60 complete cases or fewer than 8 per item. These are floors, not a recommendation: with fewer than about 200 cases the loadings are often unstable, so treat the result as a first look.
2. **How many factors?** Compare the scree plot with the parallel analysis, which shows what random data would give. Theory has a say as well. You enter the number; the program does not choose it. The old rule *eigenvalue above 1* often finds too many.
3. **Rotation.** *Oblimin* allows factors to be related, as most constructs in the social sciences are. *Varimax* keeps them unrelated.
4. **Loadings.** A loading says how strongly an item belongs to a factor. Above .40 is commonly read as clear. An item that loads on two factors needs a second look.

## Example

> An exploratory factor analysis (principal axis, oblimin) of the 11 items (*N* = {{efa.n}}, KMO = {{efa.kmo|local}}) with two factors, as the parallel analysis suggested, separated stress from engagement: loadings on the own factor were {{efa.own_low|local}} to {{efa.own_high|local}}, on the other at most {{efa.cross_high|local}}. The factors correlated at {{efa.phi|local}} in size.

## Limits

- The program takes 3–12 items at a time.
- It treats answers as numbers. With very few answer options an analysis for ordinal data would be better; this program does not have one.
- An EFA suggests a structure. To *confirm* one you need new data and a confirmatory factor analysis, for example with the R package *lavaan* or JASP.
