---
title: Questions with several answers
summary: Columns and codes, “not selected” or no answer, which percentage to report, and how to compare groups.
keywords: multiple response, several answers, check all that apply, tick all that apply, multi-select, multiple dichotomy, multiple category, percent of cases, percent of responses, denominator, base, MRSETS
---
*Where did you look for literature? Tick all that apply.* One person can choose none, one or five answers. Such a question fills several columns of the table, and it has two kinds of percentages.

## How the table holds the answers

| Kind | In the table | In SPSS |
|---|---|---|
| A column for each answer | `sources_1`, `sources_2` and so on: 1 selected, 0 not selected | *Multiple dichotomy set* |
| A column for each mention | The code of the first, the second and the third reason | *Multiple category set* |
| All answers in one cell | *Shop; Delivery* | None: split the cell first |

On *Data → Several answers* say which columns belong to the question and what their codes mean. Compare each answer with the questionnaire, then confirm. A question from a questionnaire made in this program is defined already.

## Not selected, or no answer?

A zero says that the person saw the answer and did not choose it. An empty cell can say the same, or that the person skipped the question, or that nobody asked. The table cannot tell you which; how the answers were collected can. The program counts such rows and asks what they mean.

- Offer *None of these* in the questionnaire. Then a question without a tick is a missing answer.
- If only some people were asked, name the column that shows who. The others were *not asked*, and that is not a missing answer.
- The form of the question matters. People choose more answers when each one needs a yes or a no than when they tick a list [@smyth2006]. Do not compare percentages from the two forms.

## Two percentages

| Percentage | Divided by | The question it answers |
|---|---|---|
| % of respondents | The people in the base | How many people chose this answer? |
| % of responses | All chosen answers | What part of all choices is this answer? |

Percentages of respondents can add up to more than 100%; those of responses add up to 100%. Say in words who is in the base. Here it is everyone who answered, also those who chose nothing. SPSS counts a person who chose nothing in a *multiple dichotomy set* as missing [@spssdocs], so its *percent of cases* can be higher. The option *as SPSS* gives that base.

## Example

The sample dataset *Students* (`sample_students.csv`), the columns `sources_1` to `sources_6`; the sixth is *None of these*.

> Of {{mr.asked}} students, {{mr.answered}} answered the question. They named {{mr.mean|local}} sources on average. Course materials were chosen most often ({{mr.course_pct|local}}% of respondents, 95% CI [{{mr.course_low|local}}, {{mr.course_high|local}}]). None of the listed sources had been used by {{mr.none}} students ({{mr.none_pct|local}}%).

*Why do you work?* (`work_reasons_1` to `work_reasons_4`) was asked only of the {{mr.work_asked}} students with a job; {{mr.work_answered}} of them answered, and they are the base.

## Groups side by side

*Also for each group of* adds a column for every group, here for every `programme`. Each group has its own base: the first row says how many of its people answered, and the percentages are of them. Every percentage has its interval. A group of fewer than ten people is named, because there one person changes a percentage by more than ten points.

> The university library was used by {{mr.psychology_pct|local}}% of the psychology students (*n* = {{mr.psychology_n}}) and by {{mr.business_pct|local}}% of the business students (*n* = {{mr.business_n}}) who answered.

The table describes the groups; it does not compare them. Two intervals side by side are not a test.

## Testing the groups

Choose a test under *Comparison of the groups*. It answers two questions:

- **Each answer:** is it chosen equally often in all groups? Every answer has its own χ² and Cramér’s *V*, and the *p*-values are corrected for the number of answers; see [Many tests at once](multiple-tests.md).
- **The whole question:** do the groups differ in any of the answers? The program adds up the χ² of all answers. One person gives several of them, so it corrects the sum for the way the answers go together (Rao–Scott) [@bilder2004].

The two can disagree. Choose the one that your hypothesis is about, and say so in the plan.

> The four programmes differed in the sources they used, χ²({{mr.whole_df|local}}) = {{mr.whole|local}} with the Rao–Scott correction, *p* {{mr.whole_p|local}}. The university library was one of the answers in which they differed, Cramér’s *V* = {{mr.library_v|local}}, *p* {{mr.library_p|local}} after Holm’s correction for five answers.

With small groups take the *permutations*. The program deals the same people out to the groups again, up to 10,000 times, and counts how often the groups then differ at least as much. The seed is saved, so the number can be repeated.

- A person may belong to one group only.
- An answer that everybody or nobody chose cannot differ and is left out.
- Those who were asked and did not answer are not compared: no answer is not a refusal of every answer.

## What the numbers do not say

- Each interval is for one percentage. It is Wilson’s score interval [@wilson1927], which does better than the textbook formula, above all in small samples [@brown2001].
- One person gives several answers, so the answers are not independent. An ordinary chi-square test on the counts of the answers is not valid [@bilder2004], and the program does not offer it. The test above counts people, not answers.

> [!WARNING]
> An answer that only one or two people chose can reveal who they are. Join rare answers before you share the table.
