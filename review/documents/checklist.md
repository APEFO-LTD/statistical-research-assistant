# Checklist for an independent statistical review of SAYVIQ

Please judge only what you have looked at. "Not judged" is a full answer. For a remark, name the case (GRP-03) or the section of the definitions (6.2). More room for remarks is at the end.

## A. The reviewer and the conditions

| No. | Question | Answer |
|:--|:--|:--|
| A1 | Name, academic degree or qualification in statistics | |
| A2 | Institution or company; how to reach you | |
| A3 | Relation to APEFO LTD, its owner or the program (employment, shares, joint work, family). "None" if there is none | |
| A4 | Is the review paid? By whom? | |
| A5 | Version and commit from MANIFEST.json | |
| A6 | What did you use: the documents only; R (which version); other software; the program itself | |
| A7 | Dates of the review and hours spent | |

## B. The package

| No. | Question | Where to look |
|:--|:--|:--|
| B1 | Do the reference scripts calculate what the definitions say? | definitions, `reference/*.R` |
| B2 | Did the scripts run on your computer, and what did the last line of `run_all.R` say? | `reference/run_all.R` |
| B3 | Are the allowed differences (`within`) right for each kind of number? | `comparison.csv` |
| B4 | Are the cases enough to find a mistake? Which ones are missing? | `cases.csv` |
| B5 | Are the scripts independent enough of the program, though both have the same author? | `reference/*.R`, definitions |
| B6 | Did you calculate something with other software? What, and did it agree? | `datasets/` |

## C. The methods

| No. | Method | Section, cases |
|:--|:--|:--|
| C1 | Descriptive statistics, tables of many variables | 2.1: DES, DMA |
| C2 | Shape of a distribution: Shapiro–Wilk, Brown–Forsythe | 2.2: EXP |
| C3 | Cronbach's alpha with Feldt's interval | 3.1: ALP |
| C4 | McDonald's omega with a bootstrap interval | 3.2: OMG |
| C5 | Item diagnostics | 3.3: ITM |
| C6 | Principal components and exploratory factors | 3.4: FAC |
| C7 | Correlation of two variables: Pearson, Spearman | 4.1: COR |
| C8 | Matrices and tables of correlations | 4.2, 4.3: MAT, CTB |
| C9 | One variable with several: Pearson, Spearman, Kendall | 4.3: BCO |
| C10 | Partial correlation | 4.4: PAR |
| C11 | Chi-square test of independence, Cramér's V, Fisher | 5.1: CHI |
| C12 | One proportion | 5.2: PRP |
| C13 | Two independent proportions | 5.3: TWO |
| C14 | McNemar's test | 5.4: MCN |
| C15 | Goodness of fit | 5.5: GOF |
| C16 | Questions with several answers, and groups on them | 5.6: MRE |
| C17 | One sample: t, signed ranks, signs | 6.1: ONE |
| C18 | Two groups: Welch, Mann–Whitney, effect sizes | 6.2: GRP |
| C19 | Three and more groups, and the pairs after them | 6.3: OMN |
| C20 | Several outcomes by one grouping | 6.4: BGR |
| C21 | Two grouping variables: Type II and III, estimated means | 6.5: FCT |
| C22 | Two measurements of the same people | 6.6: PAI |
| C23 | Three and more measurements of the same people | 6.7: REP |
| C24 | Linear regression, also with categories, products and HC3 | 7.2: REG, LIN |
| C25 | Analysis of covariance | 7.3: ANC |
| C26 | Logistic regression, also with categories and products | 7.4: LGT, LGM |
| C27 | Mediation | 7.5: MED |
| C28 | Moderation, Johnson–Neyman | 7.5: MOD |
| C29 | Conditional process, models 7 and 14 | 7.5: CPR |
| C30 | Planner: people, detectable effect, precision | 8: PLN |

## D. Choices that need a judgement

Each of these is a decision of the developer. Another one would be defensible too, which is why they are asked about.

| No. | What the program does | What could be done instead |
|:--|:--|:--|
| D1 | Refuses the covariance model with equal slopes when the products have p < .05 together (7.3, ANC-90) | calculate it and warn; decide by the size of the difference |
| D2 | Spearman's p for two variables from 1,999 random orders, never below .001 (4.1, COR-02) | the t approximation, an exact p, more orders |
| D3 | Kruskal–Wallis: p by permutation only when a group has fewer than 5 people (6.3, OMN-06) | always; or another limit |
| D4 | Repeated measures: always the Greenhouse–Geisser correction (6.7, REP-01) | Huynh–Feldt; a multivariate test; a mixed model |
| D5 | The interval of Hedges' g is that of δ under equal variances, not multiplied by J, and stands beside Welch's test (6.2, GRP-03) | multiply it; an effect size without a pooled spread; a bootstrap |
| D6 | The interval of the rank-biserial r by DeLong's variance or the jackknife on the logit scale, also in small groups (6.1, 6.2, GRP-04) | Brunner–Munzel; a bootstrap; none in small groups |
| D7 | The 95 per cent interval of η² beside a test at .05, so that it can begin at 0 with p < .05 (6.3, OMN-02) | the 90 per cent interval |
| D8 | Omega from one factor by maximum likelihood on Pearson correlations of answers from 1 to 5; at least max(30, 5k) people (3.2) | polychoric correlations; another minimum |
| D9 | Parallel analysis with the eigenvalues of components and 150 samples, also when factors are extracted (3.4) | eigenvalues of the reduced matrix; more samples |
| D10 | Rotation without Kaiser's normalization (3.4) | with it, as SPSS does |
| D11 | Percentile bootstrap for indirect effects, omega, Spearman and Kendall (3.2, 4.3, 7.5) | bias-corrected limits; Monte Carlo limits |
| D12 | Dunn's pairs in a table of several outcomes only where the adjusted p is below .05, but for one outcome whenever the researcher asks (6.3, 6.4) | always; never |
| D13 | Refuses a predictor that is a copy but for its rounding, by the rule of `lm` (7.1, REG-91), and only remarks on a variance inflation factor above 5 | a stricter limit, such as the tolerance of SPSS |
| D14 | Minimum numbers of people below which it does not calculate (definitions, "Refused") | calculate and warn; other numbers |
| D15 | Conventions shown as remarks: Cook's D above 4/n, leverage above 2p/n, 15 per cent of answers at an end, expected counts below 5, a standard error of a log odds ratio above 2 | other limits; none |
| D16 | Shows Shapiro–Wilk and Levene tests, says that they decide nothing (2.2, 7.2) | do not show them; show only figures |
| D17 | Newcombe's method 10, with the correction of φ, for a change of a share (5.4) | another interval for paired shares |
| D18 | Intervals in a table are individual; p-values are adjusted (1) | simultaneous intervals |
| D19 | Asks the researcher to confirm that people are independent, and cannot see classes or families in the table (GRP-08) | ask for a variable that names them; refuse |
| D20 | For an exact test the planner gives the number from which on the power stays at the goal (8, PLN-06) | the first number that reaches it |

## E. The reports

| No. | Question | Where to look |
|:--|:--|:--|
| E1 | Do the tables and the statistics in the text follow APA 7? | `program/reports/*.docx` |
| E2 | Are the figures right for their data, readable, and honest in their axes? | `program/figures/` |
| E3 | Is every number that a reader needs there (n, estimate, interval, test, degrees of freedom, p)? | reports |
| E4 | Is anything said that the analysis cannot show: a cause, "no difference", "proved", "normal"? | reports |
| E5 | Are the warnings right, and are they the important ones? | reports |

## F. The limits

| No. | Question | Where to look |
|:--|:--|:--|
| F1 | Are the known limits stated rightly? What is missing? | limits, 1 to 4 |
| F2 | Is the list of what is not in the program honest and useful? | limits, 5 |
| F3 | Which missing method would you want before the program is recommended to students? | |

## G. Conclusion

| No. | Question | Answer |
|:--|:--|:--|
| G1 | Faults that must be repaired before the program is used for research | |
| G2 | Changes that you recommend | |
| G3 | Within what you have looked at: no objection / no objection when the faults in G1 are repaired / objections that a repair does not remove | |
| G4 | What your conclusion does not cover | |
| G5 | May APEFO LTD say publicly that you have reviewed this version, and in which words? | |
| G6 | Date and signature | |
