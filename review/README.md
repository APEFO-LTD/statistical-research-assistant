# SAYVIQ: package for an independent statistical review

**Status of the review: pending.** No independent statistician has examined SAYVIQ yet. This package makes such a review possible; it is not one. Everything in it, the program, the R scripts and the comparison of the two, was made by the developer (APEFO LTD). That the numbers agree shows that two calculations agree. Whether the methods are the right ones, are described rightly and are used within their limits is the question for the reviewer.

SAYVIQ is a desktop program for research with questionnaires and data tables. It has 33 analyses and a planner for the number of people. A reviewer needs neither the program nor its source code: the data, the definitions, the reference scripts in R and all results are here.

## Where to begin

| | |
|:--|:--|
| `documents/definitions.pdf` | what is calculated: formulas, assumptions, references, the file of each method |
| `documents/limits.pdf` | what is known to be limited, and what the program does not have |
| `documents/checklist.docx` | the questions, with room for the answers |
| `comparison.csv` | every number: the program's, the reference value, the difference, how many digits agree, how the reference was calculated |
| `summary.csv` | one line for each of the cases: what it tests and what came out |
| `inventory.csv` | the 33 analyses and the planner: definition, cases, files, other evidence |

The rest:

| | |
|:--|:--|
| `datasets/` | the data as CSV files, `codebook.csv`, and `make_datasets.R`, which makes the new ones. Nobody was asked anything: every value is invented |
| `cases.json`, `cases.csv` | the cases: data, variables, options, and what each is there for |
| `reference/` | the reference scripts in R and their results; `11_refusals.R` shows what R does where the program refuses; `10_nist.R` compares with the certified values of NIST |
| `program/` | what the program calculated (`results.csv`), its refusals (`refusals.csv`), example reports in Word and figures. Kept apart from the reference values |
| `compare.R` | puts the two next to each other again, in `comparison_again.csv` |
| `stored_cases/` | 343 more cases that the tests of the program use, with their R scripts and results |
| `MANIFEST.json` | version, the commit of the program, versions of all software, SHA-256 of every file |

**Version 1.1** (2026-12-30) differs from 1.0 in no number. The refusal of case LGT-91 says now that the predictors separate the outcome together, where it said that one of them does; and the example of students has a number for each response in place of an identifier.

## Kinds of cases

*ordinary*: data as a study has them. *edge*: very small samples, ties, empty cells, everybody with the same answer. *missing*: gaps, gaps that depend on another variable, no common cases. *assumption*: unequal spreads, a typing error, an item that was not recoded, slopes that differ, whole classes instead of pupils. *numerical*: values that differ in the tenth digit, awkward units, predictors that are nearly copies, outcomes that are separated, data whose answer is known by construction.

## How to reproduce the results without SAYVIQ

**With R** (4.1 or later; Windows, macOS or Linux):

```
install.packages(c("car", "emmeans", "GPArotation"))
```

Unpack the archive, open a terminal in the folder `reference` and run

```
Rscript run_all.R
```

It calculates every reference value again (a minute or two), writes the results over the ones that are there and compares them with the numbers of the program. The last line says how many agree. Single scripts can be run and changed on their own; they are plain base R, with `car` for tests of Type II and III and HC3, `emmeans` for adjusted means and `GPArotation` for one rotation. Then `Rscript 11_refusals.R` and, with an internet connection, `Rscript 10_nist.R`.

**With other software.** Open a file of `datasets/`, take the variables and options of a case from `cases.csv`, and compare with `comparison.csv`. Known differences between programs are listed in `limits.pdf`.

**Chance.** Bootstrap intervals and permutation *p*-values of the program come from its own random numbers and cannot be the same in R. The scripts draw other, larger samples and state how far two such results may lie apart; the column `within` holds four standard errors of the difference. For all other numbers `within` is about 10⁻⁸ of the value, or larger where the script says why.

## What came out

<!-- outcome: written by tools/review_package.py -->
| Cases | Number | Numbers compared | Agree | Mean nothing in their case | Differ | Refused by the program |
|:--|--:|--:|--:|--:|--:|--:|
| ordinary | 72 | 2,596 | 2,596 | 0 | 0 | 0 |
| edge | 18 | 207 | 207 | 0 | 0 | 1 |
| missing values | 8 | 103 | 103 | 0 | 0 | 2 |
| assumption not met | 18 | 399 | 399 | 0 | 0 | 1 |
| numerical | 24 | 477 | 458 | 19 | 0 | 6 |
| **all** | 140 | 3,782 | 3,763 | 19 | 0 | 10 |

131 of the numbers have chance in them and were compared within four standard errors. The numbers that mean nothing are statistics of rounding errors in data that a model fits exactly; `how` says why for each.
<!-- /outcome -->

Two faults of the program were found with these data and repaired before the numbers were written: a predictor that was a copy of another but for its rounding got a coefficient of millions and a "significant" *p*, where R's `lm` gives none (REG-91), and the older logistic regression refused a calendar year as if its outcomes were separated (LGT-02).

## Giving an answer

Please fill in `documents/checklist.docx`, as far as you have looked and no further: parts can stay "not judged". A finding is most useful with the number of the case or the section of the definitions. The review holds for the version and the commit in `MANIFEST.json` only. Nothing of it will be published, and SAYVIQ will not be called reviewed, without the written consent of the reviewer.

## Licence

The scripts, data and documents have the licence of the program (`LICENSE`). The data sets of NIST are not included; `10_nist.R` gets them from nist.gov.
