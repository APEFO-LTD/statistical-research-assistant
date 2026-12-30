# The research validation lab

The lab asks one question again and again: *does the program do what it says, for research that is really different?* It holds invented questionnaires, invented people, invented data sets, and what has to come out of them. Everything runs on one computer, without a network and without a paid service.

It answers three questions that are easy to mix up. Each has its own part.

| | Question | The other side of the comparison |
|---|---|---|
| A. Transport | Do typed answers, encrypted files and an exported CSV give the same table? | each cell from the oracle, not one road with another |
| B. Preparation | Do codes, reasons for no answer, columns of 1 and 0, and scores of scales come out as the questionnaire says? | `tools/validation_lab/forms.py`: the documented rules, written once more without the program |
| C. Statistics | Is the number right? | R 4.3.3 (`reference/references.R`), exact enumeration, or a relation that has to hold |

**What the lab does not say.** Agreement with R means that the program calculates what the definitions say. It does not mean that a method suits a study, that a model is true, or that a statistician has reviewed the program: nobody outside the project has. That a check notices a violated assumption does not make the method right for such data.

## Running it

| Command | What it does | Time here (4 cores) |
|---|---|---|
| `python tools/lab.py smoke` | part of every method and every family of questionnaires; the test suite runs it too | about 15 s |
| `python tools/lab.py regression` | everything, against the stored reference values; writes the manifest and the report | about 1 min |
| `python tools/lab.py full` | R calculates every reference value again, then everything | about 3 min |
| `python tools/lab.py statistics chi groups/` | only the scenarios whose names begin so | seconds |

`full` needs R with `jsonlite`, `car`, `emmeans` and `GPArotation` (`R_REFERENCE_LIB` can name a folder with them), and `questionnaires` needs `node` for the participant's page. Without R the stored values stay as they are.

## What is where

| File | What it is |
|---|---|
| `COVERAGE.md` | the report for people: what is covered by method and option, how it ended, what nothing reaches |
| `manifest.json` | every scenario: design, generator and seed, questionnaire, method, options, expected outcome, reference, compared metrics, tolerance, result, time, classification, known limits |
| `inventory.json` | every option, check, refusal and reason, with the scenarios that reach it |
| `reference/values.csv` | the reference values, each with its tolerance and the way it was calculated |
| `reference/data.csv` | the SHA-256 of every invented data set: a reference counts only for the data it was made from |
| `../tools/validation_lab/designs.py` | the generators; the same seed gives the same data on every computer |
| `../tools/validation_lab/analyses.py` | the statistical scenarios |
| `../tools/validation_lab/invariants.py` | relations: other order of rows, other units, turned round, other names, two methods for one number |
| `../tools/validation_lab/forms.py`, `questionnaires.py` | the questionnaires, the people, the oracle, and the three roads |

## What counts as a scenario

A scenario is counted once for what is *different* about it: the design, the method, the options, the shape of the data, or the structure of the questionnaire. Another seed, more people or more compared numbers make no new scenario; they are counted on their own. The report keeps all of these apart.

Every scenario says beforehand how it has to end:

- **a result**, and then every number is compared with its reference value, each within a tolerance that belongs to it (rounding for closed formulas, the error of the iteration for fitted models, the standard error of the draws for bootstrap intervals and simulated p values);
- **a result with a warning**, whose words are named;
- **a refusal**, whose reason is named. That two roads refuse in the same way is no proof of anything: a refusal counts only where it was expected, and an unexpected one is a failure.

## Tolerances

Each reference value carries its own (`within` in `values.csv`): usually 10⁻⁹ of the value for closed formulas, 10⁻⁶ to 10⁻⁷ for fitted models, 5·10⁻⁴ for loadings of a factor analysis (the iteration stops there), and three and a half standard errors of both sides for anything drawn at random. For random results the lab tells two things apart: the same seed gives the same number (`tests/`), and the number agrees with one that was drawn independently.

## Adding a scenario

1. Add a line in `analyses.py`: the generator and its arguments, the options, and what has to happen.
2. `python tools/lab.py references NAME` lets R calculate it. A new kind of number needs a function in `references.R`.
3. `python tools/lab.py statistics NAME`. If the two differ, find out which side is wrong before changing either; a third calculation helps.
4. `python tools/lab.py regression` writes the manifest and the report.

A difference is never made to fit by a wider tolerance.

## What it has found

Faults of the program that the lab has brought to light are listed in `docs/product/sai/IMPLEMENTATION_DECISIONS.md` under D59, each with the test that keeps it away.
