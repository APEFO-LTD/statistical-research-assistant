# The Research Handbook: scientific corrections of version 1.1

*Version 1.2, of the same day, adds the article* Questions with several answers *(D42) and changes none of these corrections.*

One bounded pass on 2026-12-23 over the 55 articles in English, Latvian and Russian. It started from 16 findings that the owner received about the English PDF manual of 71 pages. Each was compared with the text and with what the program does, corrected in all three languages, and is held by a test.

**This is not a review by a methodologist or a native speaker.** Both are pending. The Handbook says so on its contents page, in *About this Handbook* and on the second page of each manual.

## The 16 findings

All were confirmed. *Test* names the class in `tests/test_research_handbook.py`; `Scientific` is `ScientificWordingTests`, which holds the new statement and forbids the old one.

| # | What the text said, or left open | What it says now | Articles | Sources | Test |
|---|---|---|---|---|---|
| 1 | Exploring looked like the opposite of testing | What matters is when the analysis was decided. Exploratory work can contain tests, intervals and models; their *p* describes and does not confirm | `confirmatory-exploratory`, `hypotheses`, `study-path` | Tukey (1980); Wagenmakers et al. (2012); Kerr (1998) | Scientific |
| 2 | A plan saved in the project "serves the same purpose" as a preregistration | The plan is a dated record in the researcher's own hands. A preregistration is deposited with an independent service that sets the time stamp | `confirmatory-exploratory`, `tutorial-report`, `reproducibility` | Nosek et al. (2018) | Scientific |
| 3 | A few per cent of missing values "without a pattern" did little harm, a larger share did more | Three things decide together: why values are missing, where, and which analysis is used. Limits such as 5% are no safe rule. No test can tell MAR from MNAR | `missing-data` | Rubin (1976); Little (1988); Schafer & Graham (2002); Hughes et al. (2019); Madley-Dowd et al. (2019) | Scientific |
| 4 | "Fewer than five values" and "a small sample with skew" led to a rank test | The number of people is not in the table for choosing a method. A small sample alone never turns a question about means into one about ranks. Kruskal–Wallis with a permutation *p* for a group below 5 is called a limit of the program, not advice | `choose-method`, `assumptions`, `normality`, `several-groups`, `two-groups` | Wilkinson & TFSI (1999); Rasch et al. (2011) | Scientific |
| 5 | Wilcoxon's test was offered against outliers, without its own assumptions | Its null hypothesis is a distribution of the differences symmetrical around zero. Independent pairs, differences that can be ordered by size, symmetry for a conclusion about the median. Pairs without a change are left out | `paired-measurements` | Wilcoxon (1945); SciPy documentation; Kerby (2014) | Scientific |
| 6 | ANCOVA "makes groups fair" | With random assignment the adjusted difference estimates an effect; for groups that already existed it is a description. A nonsignificant interaction does not prove equal slopes | `ancova` | Miller & Chapman (2001); Rohrer (2018) | Scientific |
| 7 | "Computes the same model as PROCESS" | The structure of the model is the same. Coefficients should agree under the same data, coding and standard errors; bootstrap intervals only roughly. The program was never compared with the macro itself | `mediation`, `moderation`, `spss-differences`, `spss-menus` | Hayes (2022) | Scientific |
| 8 | "The middle is the best estimate" | The estimate is not the middle of the interval. A lopsided interval as an example: the odds ratio for sleep, with its middle beside it | `confidence-intervals` | Greenland et al. (2016) | Scientific |
| 9 | "The interval leaves out zero" meant *p* < .05 | They say the same only if both come from one calculation, two-sided at .05 and without a correction. Individual and simultaneous intervals, with the case of the study whose interval leaves out zero while Holm's *p* is .082 | `confidence-intervals`, `multiple-tests` | Greenland et al. (2016); Benjamini & Yekutieli (2005); Cumming (2014) | Scientific |
| 10 | "Ten such tests together have a risk of about 40%" | The tests are independent and none of the effects exists (the global null hypothesis). For related tests the risk lies between 5% and 50% | `multiple-tests`, `confirmatory-exploratory` | arithmetic | `ExampleTests.test_the_numbers_typed_as_explanations_are_right` |
| 11 | What the three procedures control was named, not when they hold | A table: what each controls, when it holds, its limits; and what no correction can do | `multiple-tests` | Holm (1979); Dunn (1961); Benjamini & Hochberg (1995); Benjamini & Yekutieli (2001); Shaffer (1995) | Scientific |
| 12 | .70, .80 and .90 as steps of quality; "consistency was good" | Four separate questions: internal consistency, test–retest reliability, dimensionality, validity. No number holds for every scale and use; the interval of an α of .72 with 6 items and 40 people is .56–.84 | `reliability`, `choose-questionnaire`, `item-analysis` | Lance et al. (2006); McNeish (2018); Sijtsma (2009); Koo & Li (2016); Messick (1995); Feldt et al. (1987) | Scientific, `ExampleTests` |
| 13 | "At least 5 of 6 answers" read like a rule | Reversed items, sum or mean and the smallest number of answers come from the instrument's manual. The rules of the study are its own invention, and the text says not to copy them | `scale-scoring`, `tutorial-scales` | Schafer & Graham (2002) | Scientific |
| 14 | PCA "is not a factor analysis"; the parallel analysis was not described | What each method models and is for. The parallel analysis as the program does it: eigenvalues of the correlation matrix, 150 simulated normal datasets, 95th percentile, a fixed seed, also when EFA was chosen | `factor-analysis` | Fabrigar et al. (1999); Horn (1965); Glorfeld (1995); Hayton et al. (2004); Kaiser (1974) | Scientific |
| 15 | Consent, anonymity and the law in one list; "Nothing is uploaded" | Consent to take part and a lawful basis are two things. What anonymous and pseudonymous mean. What the program sends: a daily question for a newer version, and what the researcher approves for an AI service. No program makes a study comply with the GDPR | `ethics-data` | GDPR, Art. 4, 6, 7(3), 9, 13, Recital 26 | Scientific |
| 16 | Some examples did not name their data | Every article with computed numbers names its sample and its variables, and *Open the sample data* loads it | 28 articles | `examples/handbook_study.csv`, `examples/sample_repeated.csv` | `ExampleTests` |

New: **Reporting checklist** (`reporting-checklist`), a short retelling of JARS–Quant (Appelbaum et al., 2018) for a study with new data. It keeps four things apart: the APA format, the reporting standard, the rules of an institution, and whether the method is valid.

## Found on the way

- **Terms with a source about something else.** χ², *V*, VIF, the odds ratio, ROC, Levene's test and others cited works that do not deal with them, in the glossary and under results. Each now cites one about the term.
- **References.** 88 works in APA 7 style, with authors, year, volume, pages and an address, cited in the text by author and year. The authors, year, title and DOI of the journal articles and books were compared with OpenAlex and DataCite. The pages of the APA, of EUR-Lex and of Crossref refuse automated reading, so the JARS tables were read in the published article and the GDPR in a copy of its text. Nobody has compared the list with the printed works.
- **Several words for one thing.** 49 terms have one name per language now (`handbook/terminology.json`), in the program, the reports and the Handbook. A test looks for the words that were used before.
- **The program gave the same wrong reason as the Handbook** for a rank test in a small group (`why.small_groups_rank`) and named its path models *PROCESS-equivalent*. Both are changed; saved results are still recognised.
- In the printed manuals some asterisks were visible in links with an italic symbol, and a summary could be cut by the end of a page.

## The product consistency check: which *p* is it?

**Confirmed on this branch.** In the study of the Handbook, stress and the second exam correlate by *r* = −.16, 95% CI [−.31, −.01], *p* = .041, and *p* = .082 after Holm's correction for four tests. *Verified estimates* on *Results*, the Word file of one result, the table *Effects and confidence intervals* of the report, the results workbook and the text given to an AI service all showed `p = .041` and nothing else. For the matrix with intervals the same places showed the *adjusted* p, just as nameless.

What was changed (decision D41):

- Each *p* of a family has a name wherever it stands: *p (unadjusted)*, *p (Holm)*, *p (BH)*, *p (Bonferroni)*. Tables have a column for each. A *p* called just *p* belongs to a test on its own.
- The interval beside them is called *individual 95% CI*, in the tables, the sentences and the figure; the note says why it can leave out zero although the adjusted *p* is not below .05. Pairwise comparisons after ANOVA say *95% simultaneous CI*.
- **Rounding at the level.** Every comparison with .05 already used the exact value: this was checked for each `Sig.`, sentence, star and warning. The number shown beside it did not tell: .0497 and .0503 were both `.050`. A *p* that three decimals would put on .05 or .01 has more now (`decimals.p_value`).
- The tests of assumptions wrote `p = 0.000` for a very small *p*. It is `p < 0.001`.

No statistic changed. A project of the version before opens with the same results: its nine kinds of text are recognised, by their SHA-256 (`tests/test_family_p_values.py`).

## Not done

- A review of the articles by a methodologist, and of the Latvian and Russian text by native speakers.
- A comparison with the PROCESS macro or with files saved by IBM SPSS Statistics: neither program was available.
