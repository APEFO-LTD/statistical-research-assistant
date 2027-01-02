---
title: Moving a project from SPSS
summary: Eight steps from an SPSS file to the same numbers here, with a check at the end.
keywords: migrate, migration, switch from SPSS, transfer, checklist, convert project, validate results
---
1. **Save the originals.** Keep the `.sav`, the syntax `.sps` and the output `.spv`, and export the output as PDF.
2. **Switch off** filters, split file and weights in SPSS, and save the data file.
3. **Open the .sav** here. Compare the number of rows and variables.
4. **Check the labels and missing codes** of three or four variables you know well.
5. **Confirm the measurement levels.** SPSS files often mark everything as *Scale* or leave the level unknown.
6. **Rebuild the scales** in *Data → Scales*, or keep the scores that came with the file. Do not mix the two.
7. **Repeat one analysis** whose result you know. Compare *N* first, then the statistic, then *p*.
8. **Write down** what differs and why, with the help of [Why a number can differ from SPSS](spss-differences.md).

## A test with the Handbook study

Export the sample dataset as `.sav`, open it in SPSS, and compare the second exam mark of the two course formats. In the row *Equal variances not assumed* you should find *t* = {{welch.t}}, *df* = {{welch.df}} and *p* {{welch.p}}, with a mean difference of {{welch.diff}}.

## When to stay with SPSS

- Your supervisor or a journal requires SPSS output.
- You depend on syntax files that run every month.
- You need a method that is listed as not available in [SPSS menus and where to find the same here](spss-menus.md).

You can use both: export `.sav` from here at any time.
