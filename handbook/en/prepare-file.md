---
title: Preparing a data file
summary: How to arrange a table so that it opens cleanly and every column means one thing.
keywords: CSV, Excel, xlsx, import, open file, table, columns, rows, codes, codebook, wide format
---
## The shape of the table

- One row for each person or case.
- One column for each variable, with its name in the first row.
- Repeated measurements side by side: `exam_1`, `exam_2`. This is the *wide* format.
- No totals, notes or merged cells inside the table.

The program opens CSV, TSV, Excel (`.xlsx`, `.xlsm`) and SPSS (`.sav`, `.zsav`) files. Your file is only read, never changed: every new column goes into a working copy.

## Names and codes

- Short names without spaces work everywhere: `sleep_hours`, `stress_1`.
- Keep a codebook: what each column means, its possible values and what each code stands for.
- Write a missing answer as an empty cell. If a file uses codes such as 99 or −9, declare them missing before you calculate anything (*Data → Prepare*).
- Use one decimal mark in the whole file, a point or a comma. The program recognises both.

## After opening

Check three things on the Data page:

1. The number of rows equals the number of people.
2. The number of variables is right, and no column was read as text by mistake.
3. The smallest and largest values are possible. An age of 210 is a typing error.

> [!TIP]
> An identifier such as a student number is not a measurement. The program marks it as an identifier and keeps it out of the analyses.
