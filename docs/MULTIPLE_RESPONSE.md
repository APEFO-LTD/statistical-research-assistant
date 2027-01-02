# Questions with several answers

*Which of these do you use? Tick all that apply.* This document records what the program had for such questions, what it does now, how the numbers are defined, and what an SPSS file can and cannot carry. The decisions are D42 in `docs/product/sai/IMPLEMENTATION_DECISIONS.md`; the reader's version is the Handbook article *Questions with several answers*.

## 1. What was there (2026-12-23, before this work)

| Part | State |
|---|---|
| Questionnaire builder (`workspace_questionnaires.py`, `survey_ui.py`) | A question kind *multiple choice* with 2–12 options. No answer that excludes the others |
| Response storage (`survey_storage.py`) | The chosen labels as a JSON list. A question left empty was `null`, whether nothing applied or the person skipped it |
| Responses as a dataset | One text cell, `["Price", "Service"]`. No method could count it. No labels either: the questionnaire's wording stayed behind |
| Scanned and Word questionnaires (`scientific_survey_import.py`, `survey_document_import.py`) | Recognise *choose all that apply* and propose the question kind |
| Scale register (`scale_register.py`, `workspace_scales.py`) | A definition that the researcher confirms, kept in the project's activity log. The model for this work |
| SPSS files (`data_loader.py`, `data_export.py`) | Labels, codes and levels in and out; multiple response sets were dropped without a word |
| Statistics engine | Frequencies of one variable. Nothing for several columns that are one question |

Nothing of this was replaced. The question kind, its storage, the register's pattern, the result object (`StructuredResult`), the method catalogue, the report and the exports are the ones that were there.

## 2. The definition

`response_sets.ResponseSet` says which columns are one question and what everything in them means. It has no interface code.

| Field | Meaning |
|---|---|
| `name`, `label` | A stable identifier (SPSS writes it as `$name`) and the question |
| `kind` | `dichotomy`: a column for each answer. `category`: a column for each mention, with the code of the answer in it |
| `columns`, `answers` | Which column or code is which answer. The number of an answer does not change when another column is added or removed |
| `selected`, `unselected` | The codes of a dichotomy. *Not selected* may be an empty cell; *selected* may be any entry |
| `missing` | Codes for *no answer*, such as 9 or `DK` |
| `none_answer` | The answer *None of these* |
| `nothing`, `empty`, `partial` | What a row of *not selected*, a row without any code and a row with some empty cells mean |
| `asked` | Who was asked: a column and a rule |
| `confirmed` | What exactly the researcher confirmed. Any change of a column, a code, an answer or a rule ends the confirmation |

A code that the definition does not know stops the count and is named with its column and its number of people. It may be an answer, a *don't know* or a mistake, and only the researcher can say.

The definitions belong to a dataset. Another table with the same column names gets them to be confirmed again, because `media_2` may be another answer there.

## 3. Who is counted

Everyone in the table is in exactly one group:

| Group | When |
|---|---|
| Not asked | `asked` says so, or its column is empty |
| No answer | No code in any column; or codes for *no answer* only; or, by the researcher's rule, a row of *not selected* |
| Incomplete | Some answers have a code and others have none. Left out, or the empty cells count as *not selected* |
| Nothing selected | Answered, and chose nothing or *None of these* |
| At least one answer | |

**An answer that was not selected is not a missing answer.** The table cannot tell what an empty row means, so the program shows the number of such rows and asks.

| Number | Definition |
|---|---|
| *n* | People who selected the answer. The same answer named twice by a person counts once |
| % of responses | *n* / all selected answers. Adds up to 100% |
| % of respondents | *n* / the base. Can add up to more than 100% |
| Base | Everyone who answered (default), everyone who selected at least one answer, or everyone who was asked. The result names it and gives its size |
| Interval | Wilson's score interval (1927) for each percentage of respondents, individual, 95% |

No answers are compared with each other: the answers of one person are not independent, so the usual χ² test on these counts would be wrong (Bilder & Loughin, 2004). Groups of people can be compared, by tests that count people and not answers (below, D55).

**SPSS counts otherwise by default.** `MULT RESPONSE` treats a person without any counted value in a dichotomy group as missing, and a person with some empty cells as answered. To get the same numbers choose *Everyone who selected at least one answer (as SPSS)* and let the empty cells mean *not selected*.

### For each group, side by side

With a variable that divides the people (its level confirmed as nominal or ordinal, at most 12 groups) the same is described for each group:

- **Its own respondents are the base** of a group's percentages. The first row of the table has their number, and the last column has everyone, as in the first table.
- **Percentages side by side** for up to 6 groups; a second table has every number with its interval, for any number of groups. The figure has a point with its interval for each group, told apart by its mark and not by colour alone.
- **What has to be known is said:** how many people have no group (they are counted among all), groups with fewer than 10 respondents, where one person is more than 10 percentage points, and groups without anyone in the base.
- **Nothing is tested unless it is asked for.** *Comparison of the groups* is *Describe only* at first. Since D55 there are two tests, both of people: each answer by its own χ² with adjusted *p*-values, and the whole question by the sum of these χ² with the Rao–Scott correction or by permutations. Definitions, references and limits: `docs/STATISTICAL_EXPANSION.md`.

A result without groups is what it was before, number for number. Each group is checked against a count of its rows alone, on 60 random tables and for every base (`tests/test_response_sets.py`), and on Windows against the driver's own count.

## 4. From where a question comes

| Source | What the researcher does |
|---|---|
| A questionnaire made here | Nothing: the questionnaire is the definition. Its responses get a column for each answer (`media_1`, `media_2`, …: 1, 0, or empty when not answered or not asked), the labels, *None of these* and the condition under which the question was shown. The column with the list stays, for what was made with it |
| The CSV of such a questionnaire, or a dataset exported here | Confirms the definition that the codebook next to the file has |
| An SPSS file with multiple response sets | Confirms the set; says what empty rows mean and who was asked |
| Columns that look alike | *Data → Several answers* offers them as one question; the researcher completes and confirms it |
| Several answers in one cell (`Shop; Delivery`) | *Make a column for each answer*, a step of data preparation that is kept in the data's history, then confirms |
| Anything else | *Define a question* and choose the columns |

**Projects made before.** They open as they were, and nothing is converted by itself. A dataset of responses from an older version has only the column with the list: *Make a column for each answer* splits it, or *Analyze responses* on the *Questionnaires* page loads the responses again with a column for each answer. That is a new version of the data, so results made with the old one say that the data changed. A published questionnaire never changes, so *None of these* needs a new one.

## 5. SPSS files

SPSS keeps multiple response sets in an extension record of the system file (type 7, subtypes 7 and 19).

| | Read | Written |
|---|---|---|
| Name, question, columns | Yes | Yes |
| Dichotomies: the counted value | Yes. pyreadstat returns no value when it is a text, so the program reads the record itself | Yes |
| Categories | Yes | Yes |
| *Not selected*, codes for *no answer* | Taken from the values and the missing codes, and confirmed | In the value labels and missing codes of the columns |
| *Any entry is selected* | — | No place in the format. Listed before saving; the columns are in the file |
| What an empty row means; who was asked | — | No place in the format. In the codebook |

pyreadstat has no function to write the record, so `data_export.with_response_sets` adds it to the finished file. The file is then read again: if the sets, the values or any label differ from what was meant, the file is saved without the sets, and the program says so.

**Verified with** pyreadstat 1.3.7 and GNU PSPP 2.0.0: PSPP writes the example that the tests read, and lists the sets that the program writes. **Not verified:** a file saved by IBM SPSS Statistics, and an export opened in it.

## 6. The three examples

All people and answers are invented (`tools/make_answer_examples.py`, fixed seeds).

| File | Field | Shows |
|---|---|---|
| `examples/sample_students.csv` and its codebook | Academic: a student survey | A questionnaire of this program (template *Students*): *None of these*, and a question that only those who work were asked |
| `examples/sample_volunteering.sav` | Social research | An SPSS file written by PSPP: up to three reasons, a dichotomy coded 1/2 with 9 for *no answer*, and a filter that SPSS cannot store |
| `examples/sample_customers.csv` | Customer satisfaction | The export of an online form: several answers in one cell, and columns that are empty when an answer was not ticked |

## 7. The whole way, step by step

From a questionnaire: *Questionnaires* → template *Students / several answers* → publish → collect → *Analyze responses* → *Data → Several answers* → *Count the answers* → *Results* → *Add to report* → *Reports* → Word.

The form behind *collect* lost typed and quick answers until D43; responses typed in it with an earlier build have to be checked (`IMPLEMENTATION_DECISIONS.md`, D43).

From a file: *Data* → sample *Customers* → *Several answers* → take the suggested question → say what the empty rows mean → confirm → *Make a column for each answer* for the other question → confirm → *Count the answers*.

`tests/test_answers_journey.py` does both in the program, in Latvian and English, and `test_the_workbook_has_what_is_needed_to_count_the_same_again` counts everything again from an exported workbook alone.

The Windows journey *several-answers* (`tools/windows_gui_e2e.py`) takes both questions of the students, with their codebook, and both of the customers through the packaged program: confirm, count, *Results*, Word report, restart. It counts the four questions itself from the CSV and compares the page, the project's database and the Word file (the students' questions) with that.

## 8. Limits

- Description only: no test between answers or between groups.
- No weights, as everywhere in the program.
- A question can have at most 60 columns and answers; one made in the builder at most 12 options.
- *Who was asked* takes one column. A rule on several columns needs a prepared column first.
- The order of mentions (first, second, third) is not analysed.
- The Latvian and Russian texts wait for a native review.
