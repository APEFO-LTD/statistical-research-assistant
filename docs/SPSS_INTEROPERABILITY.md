# SPSS interoperability: what works, what does not, what could come next

Checked on 2026-12-22, and for multiple response sets on 2026-12-23, against the code of this branch (`data_loader.py`, `data_export.py`), pyreadstat 1.3.7 (ReadStat) and GNU PSPP 2.0.0. The details of the export are in `docs/STAGE37_EXPORT.md` §2.3; the reader's version is the Handbook part *Moving from SPSS*.

**The program is not a replacement for SPSS and does not claim full compatibility.** It reads and writes SPSS *data* files. It does not read portable files, does not run syntax and does not open output.

**Not verified:** no file saved by IBM SPSS Statistics itself, and no export opened in it. The files behind this document were written by PSPP, by ReadStat and by a minimal writer made from the published description of the format. The owner's SPSS files are the missing test.

## 1. Data, syntax and output are three different things

| File | What it is | In the program |
|---|---|---|
| `.sav`, `.zsav` | Data with a dictionary | Opened. `.sav` is also written |
| `.por` | Data in the old portable format | Refused, with the way out |
| `.sps` | Syntax: a program | Refused. **Never run**, not even in part |
| `.spv` | Output: tables and charts | Refused, with the way out |

Each refusal says why and what to do (`data_loader.OTHER_SPSS_FILES`; `tests/test_spss_interoperability.py`).

## 2. `.sav` and `.zsav`: what comes in

| In the file | In the program |
|---|---|
| Values, numbers and texts | Kept exactly |
| Long names, any script | Kept; windows-1251 and windows-1257 files too, with a reader of our own for the byte ReadStat refuses |
| Variable and value labels | Kept, shown in the dictionary, written back |
| Measurement level | A suggestion. The researcher confirms it |
| User-missing codes and ranges | Missing, as in SPSS, and kept with the variable; an import option keeps them as values |
| Dates and times | Kept as dates and times |
| **Weight Cases** | **Named, and not used.** See below |
| Multiple response sets | Kept as questions with several answers: name, label, columns, counted value (D42). The researcher confirms each; SPSS does not store what an empty row means or who was asked |
| Custom attributes, roles, display widths | Not carried |
| Documents (notes) | Read only to restore the names of the program's own exports |
| Filter, Split File | Not applied. A filter variable comes as an ordinary column |
| Encrypted (password) files | Not supported; not tested |

**Weight, corrected in this milestone (D30).** SPSS keeps *Weight Cases* inside the file, and pyreadstat does not report it. The program read such a file without a word, so its unweighted results differed from SPSS output for no visible reason. The Data page now says that the file is weighted, by which variable, and that every result here is unweighted. The program still has no weighted analysis.

## 3. `.sav`: what goes out

Values, names, labels, value labels, levels, up to three missing codes (or a range and one code), dates and notes. Names that SPSS refuses are changed by a reversible rule. Everything the format cannot hold is listed before saving, and the file is read back and compared before the program says *saved*.

Multiple response sets that the researcher has confirmed are written too (D42). ReadStat has no function for them, so the program adds the record to the finished file, reads the file again and keeps the sets only if everything else is unchanged. A set that the format cannot hold, or that is not confirmed, is named before saving; its columns are in the file. Details: `docs/MULTIPLE_RESPONSE.md` §5.

Not written: `.zsav`, attributes, a weight.

## 4. `.por`: why it is refused

pyreadstat can read the format, so it could be switched on in one line. It should not be:

| In a test file written by PSPP | After `pyreadstat.read_por` |
|---|---|
| −9 and 9 declared as user-missing | Empty cells. The codes are gone, no declaration is returned, and the function has no option to keep them |
| Measurement levels | Not returned |
| Names longer than 8 characters | Cut by the format itself |

A study that distinguishes *refused* from *not asked* would lose that silently. The safe way needs no code: SPSS opens the file and saves it as `.sav`, and so does the free PSPP (`pspp-convert old.por new.sav`), which kept the codes and their declarations in the same test.

**If it is ever wanted:** a reader of our own from the published format, for values, labels and missing codes, with PSPP as the reference in the tests. Worth it only when users with old archives ask for it.

## 5. `.sps`: why it is never run

Syntax can do more than statistics: `HOST` starts other programs, `GET`, `SAVE`, `ERASE`, `INSERT` and `INCLUDE` reach files, `BEGIN PROGRAM` runs Python or R. A syntax file from a colleague, a course page or an archive is untrusted text. The program has no interpreter for it and gets none.

**What could be useful without running anything**, as a later and separate piece of work: read the *dictionary* commands of a syntax file as suggestions.

| Command | Suggestion, each confirmed by the researcher |
|---|---|
| `VARIABLE LABELS`, `VALUE LABELS` | Labels for a CSV that came without them |
| `MISSING VALUES` | Missing codes |
| `VARIABLE LEVEL` | Measurement levels |
| `RECODE` of a reversed item, `COMPUTE x = MEAN.n(…)` | A scale in *Data → Scales* |

Rules for it: a small grammar, no fallback; every line that is not understood is listed; nothing is applied without confirmation; no file, network or program is ever touched. Exporting syntax is a different thing and safer: the reproducibility bundle already writes R code for four methods.

## 6. `.spv`: output

An `.spv` file is a ZIP archive with XML and SPSS's own binary tables. It holds results, not data, so opening it as data would be wrong. PSPP's `pspp-output` can turn it into text, and SPSS exports it to PDF, Word or Excel, which is what the program advises. Reading it is not planned: the numbers in it cannot be recalculated from it, and a report built on them would have no provenance.

## 7. Numbers that differ

Correct programs can print different numbers. The twelve places where this program and SPSS differ by definition or default (Welch, Levene from the median, Holm against Bonferroni, quartiles, ω, signs of loadings) are in the Handbook article *Why a number can differ from SPSS*, with the row of SPSS output to compare with.

## 8. Gaps in order of value

| Gap | Who feels it | Size | Proposal |
|---|---|---|---|
| Real files from IBM SPSS (LV and RU labels, dates, weights) never tried | Everyone | Small, needs the owner's files | First |
| No weighted analysis | Survey and market researchers | Large: every method | Say it, as now; decide with user evidence |
| Multiple response sets never exchanged with IBM SPSS itself (PSPP reads and writes the same ones) | Survey and market researchers | Small, needs the owner's files | With the first gap |
| Dictionary commands of `.sps` as suggestions | People with a CSV and a syntax file | Medium | After demand |
| `.por` | People with archives from before 2000 | Medium | After demand |
| `.zsav` export | Very large files | Small | Low value; `.sav` is enough |
| `.spv` | — | Large | Not planned |

SPSS and IBM SPSS Statistics are trademarks of International Business Machines Corporation. This program is not affiliated with IBM.

Sources: [IBM SPSS Statistics documentation](https://www.ibm.com/docs/en/spss-statistics), [GNU PSPP developers guide: file formats](https://www.gnu.org/software/pspp/pspp-dev/html_node/), [pyreadstat](https://github.com/Roche/pyreadstat).
