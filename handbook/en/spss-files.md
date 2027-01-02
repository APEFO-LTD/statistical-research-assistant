---
title: SPSS files: .sav, .zsav, .por, .sps and .spv
summary: Which SPSS files open here, what is kept, and what to do with the others.
keywords: SPSS, sav, zsav, por, sps, spv, import SPSS, syntax, output, viewer, convert, PSPP
---
| File | What it is | Here |
|---|---|---|
| `.sav`, `.zsav` | Data with labels, codes and levels | Opens |
| `.sav` | The same, to give back to SPSS | Can be exported |
| `.por` | Old portable data format | Does not open: save it as `.sav` first |
| `.sps` | Syntax: commands as text | Does not run; read it as a recipe |
| `.spv` | Output: tables and charts | Does not open; export it from SPSS |

## What is kept from a .sav file

The program reads and writes these files with the open library pyreadstat [@pyreadstat].

- Every value; variable labels and value labels.
- Codes declared as *user-missing*. They count as missing, as in SPSS [@spssdocs], and stay listed with the variable. An import option keeps them as values.
- The measurement level. The program proposes it, and you confirm it.
- Multiple response sets: the question, its columns and its codes. You confirm them on *Data → Several answers*. See [Questions with several answers](several-answers.md).

Not kept: filters, split-file settings, weights and the output. If a weight was switched on in SPSS, the program names it on the *Data* page. Its own results are unweighted, so they will differ from weighted SPSS output.

## A .por file

Open it in SPSS and choose *Save as*, type `.sav`. Without SPSS, the free program PSPP does the same: `pspp-convert old.por new.sav` [@pspp]. Variable names in this old format have at most eight characters.

## A syntax file

This program never runs commands from a file. A syntax file is still valuable: it says which variables were recoded and which tests were run. Go through it line by line with the table in [SPSS menus and where to find the same here](spss-menus.md).

## An output file

Keep the `.spv` and export it from SPSS as PDF or Word. Then you can compare the numbers later without a licence.

## Giving data back to SPSS

*Data → Export → .sav* writes names, labels, value labels, levels and missing codes. Before saving, it lists everything that the format cannot hold, such as names that must be shortened. A question with several answers that you confirmed goes with it as a multiple response set. What an empty row means and who was asked have no place there; they are in the codebook.
