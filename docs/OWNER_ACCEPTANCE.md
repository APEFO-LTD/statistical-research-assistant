# Manual acceptance on Windows: the questionnaire workflow (D53)

For the owner, on a Windows 10 or 11 computer, in about an hour. The automated journeys of CI press the same buttons in the packaged program, but they see no colours, no small letters and no delay, and nobody has read the text as a person does. **They do not replace this list.** Issue #80 stays open until the owner says that the checks below are done; its own list (the first start, scale check boxes, the migration window) belongs to them.

You need

- an unsigned installer: the one of the first preview as soon as it is there, and until then the one that the newest run of the check "Windows installer" on `main` has built (on GitHub under "Actions", artifact `StatisticalResearchAssistant-Setup-unsigned-preview`; it is kept for 14 days and needs a sign-in). Windows SmartScreen will warn; that is expected for an unsigned installer;
- the invented documents. They are in the artifact `synthetic-acceptance-files` of the check "Windows installer", or are made with

```bash
python tools/acceptance_files.py acceptance-files
```

- Microsoft Word for scenario 11.

Use no real questionnaire and no data of real people for this check. Set the program to the language you work in (the globe at the top right); the names below are the English ones.

For every scenario write **works** or **problem**. For a problem write three things: what you did, what you expected, what happened. A picture of the screen helps (Win + Shift + S).

| # | Do this | You should see |
|---|---|---|
| **1. A questionnaire of your own** | *Questionnaires → Empty questionnaire*. Give it a title. Add four questions: *Single choice* with two answers, *Number*, and two of the type *Rating 1–5*. For a rating choose a ready scale and press *Use for this question* | *Saved on this computer* appears by itself. The list and the editor stand side by side; the edge between them can be dragged, and a double click brings it back |
| **2. Import from PDF and Word** | *Import PDF / Word…*: `1_table_without_numbers_ru.pdf`, later the same as a Word file, `1_table_without_numbers_ru.docx` | The source stands beside what was read. The four steps are in one row: *Source*, *Scale*, *Items*, *Confirmation*. At the foot you see what is next |
| **3. A table without item numbers** | In step 1 press *Take all (3)*. In step 3 open the last row (it is a line of thanks) and press *Not an item*. Go to step 4 | 9 items read, 1 left out, 3 added, **11 go into the questionnaire**. The first and the last item are named. "Compared by you" is 0 as long as you have compared none |
| **4. Missing and excluded items** | Import `2_two_items_without_a_number_en.pdf`. Add both missing items in step 3. Then leave any item out and put it back | Items 9 and 21 are named as missing, with the text that stands there. After adding there are 28 in the right order. What was left out stays in the list in grey, and *Put back* returns it as it was |
| **5. Several sections** | Import `3_three_parts_en.pdf` and press *Take all parts as one questionnaire* | One questionnaire of 17 questions, a page for each part under its own heading |
| **6. A shared scale and reverse-keyed items** | Import `4_reverse_keyed_items_lv.docx`, step 2 | Above the scale stands what the document says about scoring. The field for reverse-keyed items has *2, 4*. Nothing is marked until you tick the confirmation. After *Create editable draft* items 2 and 4 have a mark in the list |
| **6a. Several questions at once** | In that draft: *Choose several questions* (the icon above the list), tick three, press *Reverse-keyed*, then *Undo* | Three questions change together and go back together |
| **6b. Numbers of two levels** | Import `5_numbers_of_two_levels_ru.docx` | The items are 1.1, 1.2, 2.1 … 2.6, as in the document |
| **7. A question for some people only** | In your questionnaire of scenario 1: for question 2 choose *Show only when…* question 1 has the first answer. Try it in *Preview* | The question appears only after that answer, and its place stays empty otherwise |
| **8. Responses on this computer** | *Publish locally…*, then *Responses → Collect a response*, five times. Give the first rating question the answers 1, 2, 3, 4, 5 | Five responses are counted. The published questions cannot be changed any more; *Make a new version* opens a draft |
| **9. A questionnaire file** | Save the questionnaire as a file, open the file again | The program says what the file holds and that it has no responses. Before publishing it asks for your confirmations again |
| **10. Analysis of the responses** | *Analyze responses*, then the descriptive statistics of the first rating question | *n* = 5, *M* = 3.00, *SD* = 1.58 |
| **11. The report in Microsoft Word** | Add the result to the report, *Export Word report…*, open the file in Word | Word opens it without a message about repair. The table is a real table, the figure is sharp, the numbers are those of the screen, the text can be edited |
| **12. Everything is there again** | Close the program and start it again. Open the project | The questionnaire, the responses, the result with your notes and the report are there. An unfinished import is offered for going on |
| **13. Reading comfort** | Look at the import, the builder and *Settings → AI assistance* with the display scale you normally use, in light and dark | No text is cut off. Every sentence that you confirm can be read to its end |

What this list does not cover: real published instruments and their rights, scans of poor quality, Narrator, and the Latvian and Russian wording, which native speakers have to read.

## Requirements from one's own documents (D54)

About half an hour more, with the same installer and the invented documents 6 to 9 of the same folder. A project with one result in its report is needed: the one of scenarios 10 and 11 above will do.

| # | Do this | You should see |
|---|---|---|
| **14. A guide becomes proposals** | *Reports → Requirements from my documents → Add a document*: `6_guide_of_a_faculty_ru.pdf` | 26 rules to check, none of them confirmed. Beside the list stands page 2 of the document, and the sentence of the open rule is marked on it |
| **15. One rule at a time** | Open the left margin (30 mm) and press *Confirm*. For the right margin press *Correct…*, write 20 and press *Save and confirm*. *Reject* the rule about the colours of figures and *Put off* the one about the number of sources | The counts at the foot follow. The corrected rule keeps the sentence and says that the program had read 15 mm |
| **16. What the document says of itself** | Open the documents of the profile | Title, date and university are shown with the words of the document. A field is filled in only when you press *Take it* or write it yourself |
| **17. Two documents that disagree** | *Add a document*: `7_instructions_of_a_journal_en.pdf`, then open the contradictions | Five pairs side by side, with document, date and sentence. For the left margin choose 30 mm: *Keep the decision* without a reason is not accepted, and after one with a reason the choice and the reason stay in sight. Leave the others open |
| **18. What the report would change** | Open *Report* on the same page | The left margin: now 25.4 mm, by the profile 30 mm, with its place in the document. The corrected right margin is held back while its contradiction is open. The rules that nobody has looked at are only counted. Nothing in the report has changed yet |
| **19. Apply and export** | *Apply to the report*, *Open the report*, *Export Word report…*, open the file in Word | The left margin in Word is 3 cm, the right one is still 2.54 cm. The numbers, the tables and the *p* values are those of the earlier report |
| **20. A profile that changes later** | Correct the left margin of the profile to 35 mm. Look at *Report* again, then at *Exported reports* there | The page says that the profile is newer and the report has stayed as it was. *As it was then* brings back the settings of the exported file |
| **21. A newer guide** | In the documents: *Replace with a newer one*, `9_newer_guide_of_the_faculty_ru.pdf` | 24 rules the same, 1 changed, 1 new, 1 no longer there, and none confirmed. The changed one says what the former document had |
| **22. A scan** | In a new profile: *Add a document*, `8_scanned_guide_lv.pdf`, then *Read them with OCR* in Latvian | About ten rules, each with the note that its words were read from a picture |
| **23. A profile for a colleague** | *Save as a file*, then *Open a profile file* | Before saving you read what is in the file and what is not. Opened again, every rule waits to be checked |
| **24. After closing the program** | Close it, start it again, open the project | The profile, your decisions with their reasons and the settings of the report are there |
| **25. A real guide** | Add a public guide that you know, for example that of your own programme, and compare it with the list | Count what the program missed and what it proposed wrongly. In our measure it found about three rules of four. Write the missing ones by hand |

What to look at with a critical eye: whether you always know which document a rule comes from, whether anything looks confirmed that you did not confirm, and whether any sentence promises that a work meets the requirements. None should.

## Statistics, the plan for the sample, and models with categories (D55)

About an hour more, with the same installer. The data are invented: the two samples of the program (*Load sample data*) and the files `10_nobody_failed_in_one_course.csv` and `11_a_copy_and_a_year.csv` of the same folder. Confirm the levels of the variables as they are proposed. The numbers below were calculated outside the program too; *p* and the limits have to be the same to the last figure.

Before you give a value or a category, look at the page once: it names what is missing, and the analysis cannot be run. That is part of every scenario from 26 to 36.

| # | Do this | You should see |
|---|---|---|
| **26. One group against a number** | Load the sample *Before and after a workshop*. *Analyze → Compare with a known value*, `sleep_hours`, *Reference value* 7.5 | One-sample *t* test: *n* = 117, *M* = 7.26, *SD* = 0.88, t(116) = −2.93, *p* = .004; difference −0.24, 95% CI [−0.40, −0.08]; Cohen's *d* = −0.27 [−0.45, −0.09]. Wilcoxon's test and the sign test are named under *Alternatives* with the question that each answers |
| **27. A percentage against a number** | The same question with `would_recommend`, category yes, 70 % | 93 of 114 people, 81.6% [73.5, 87.6], *p* = .006 |
| **28. A distribution against an expected one** | The same question with `programme`: *My own shares, %* 40, 35 and 25 | χ²(2, N = 120) = 1.61, *p* = .448, Cohen's *w* = 0.12 [0.00, 0.27]. The text does not say that the distributions are the same |
| **29. Yes or no, before and after** | *Compare repeated measurements*: `ready_before` and `ready_after`, category yes | 40.7% before, 65.3% after for the same 118 people; 37 changed to yes and 8 from it; +24.6 points [13.9, 34.3]; *p* < .001 |
| **30. A percentage in two groups** | *Compare groups*: `would_recommend` by `format`. Under *Alternatives* take the two proportions, category yes | 72.6% in evening, 92.3% in weekend; −19.7 points [−32.8, −5.6]; Fisher's exact test *p* = .008 |
| **31. A relationship with a third variable held constant** | *Relationship between two variables*: `practice_hours` with `test_score`, `prior_score` held constant | r(113) = 0.24 [0.06, 0.41], *p* = .009; without the control variable *r* = 0.34 |
| **32. A plan without any data** | Start the program again, open no project. *Plan the sample*, *How many people do I need?*, *The means of two separate groups*: difference 5, *SD* 10, 15 % of the people without usable data. *Calculate* | *People to analyse*: 64 in each of 2 groups, 128 in all. *People to recruit*: 76 in each of 2 groups, 152 in all. The table below it says what happens when the true difference is smaller: with 4 points the power is 61.2% |
| **33. What the people you have can find** | *What can I find with the people I can reach?*, the same design with *d*, 50 in each group | *d* = 0.57. Nowhere is there a field for the effect of a finished study, and the page says why |
| **34. The decision is yours** | In a project: calculate the plan of scenario 32 again. *Save to the project* without a reason, then with 160 people and a reason | Without a reason nothing is saved. Then the plan stands on the page of the project, in the report under *Sample size* and, after the program was closed, still there. A programme's minimum, if you use one, stands beside the number and does not change it |
| **35. A model with categories** | Load the sample *Handbook study*. *Predict an outcome*: `passed_first_try` by `study_hours`, `faculty` and `course_format`. Event 1, reference categories Business and on site | 101 of 160 people passed. Odds ratios: an hour of study 1.16 [1.06, 1.26], *p* < .001; Engineering 0.82 [0.33, 2.04]; Social sciences 1.16 [0.51, 2.64]; online 1.08 [0.54, 2.16]. `faculty` as a whole: χ²(2) = 0.61, *p* = .736. *Tables* shows every column, *p* too; *Provenance* names the event and both reference categories |
| **36. Two grouping variables** | *Compare groups*: `exam_2` by `faculty`, the second group variable `course_format`, *Sums of squares* Type III. Then *Repeat with changes* with Type II | Type III: F(2, 150) = 3.39, F(1, 150) = 7.83 and for the interaction F(2, 150) = 1.93, *p* = .149. Type II: 4.10, 8.24 and 1.93. The result says which type it has, and both results stay |
| **37. A model that has no answer** | Open `10_nobody_failed_in_one_course.csv`. *Predict an outcome*: `passed` by `hours` and `course`, event yes, reference category A | No odds ratio at all. The program names course C, where everybody passed, and says what can be done |
| **38. The report** | Add the results of 26, 29, 35 and 36 to the report, *Export Word report…*, open it in Word | Tables that can be edited; the figure of 35 has a dashed line at 1; the reference categories and the type of the sums of squares are in the method details. The numbers are those of the screen |
| **39. A project from before** | Open a project that you made with an earlier preview | Every result has the numbers and the text it had, and none is marked as changed |
| **40. Your language** | Switch to Latvian or Russian and look at 32, 35, 37 and the report again | No English sentence is left except what the data themselves contain |
| **41. Two predictors that say the same** | Open `11_a_copy_and_a_year.csv`; `minutes` are the `hours` times 60. *Predict an outcome*: `score` by `hours` and `minutes`. Then `hours` alone | With both: no number at all, and the program names `minutes`. With `hours` alone: one hour more goes with 2.89 points more [2.63, 3.16]. Before D55D the first model gave numbers that meant nothing |
| **42. A calendar year** | In the same file: `passed` by `year`, event yes | Odds ratio for one year more 1.32 [1.11, 1.58], *p* = .002. The constant has no odds ratio ("—"), because nobody lived in the year 0 of the data |

What to look at with a critical eye: whether any sentence claims a cause, whether "not significant" is anywhere told as "no difference", and whether you always know which decision was yours.

## A questionnaire as a file for participants (D56B, experimental)

About an hour more, of which a quarter with an iPhone or iPad and an Android phone. **Invented answers only**, also your own. The files 12 to 16 of the same folder are a demonstration: a questionnaire, a key, the page for participants in three languages, 47 files that came back from invented people, and the mail of one of them who takes the answers back. The program for this part has to be preview 193 or newer.

| # | Do this | You should see |
|---|---|---|
| **43. The page before anybody gets it** | *Questionnaires → Open a questionnaire file…*: `12_demo_questionnaire.questionnaire.json`. *Preview*, then *See it in the browser*. Answer to the end | The questionnaire in your browser, a page at a time. The line at the top says that this is a preview for the researcher, and the end that a file would be saved here. No file is saved |
| **44. The files of 40 invented people** | *Publish locally…* with its confirmations. *Responses → Give out as a file… → Open the copy of a key…*: `13_demo_key.key.json`, password `invented answers only`. Then *Choose the files…* and take everything in the folder `15_answers` | *Files: 47*, *New: 40*, *Twice among these: 2*, *Refused: 5*, each of the five with another reason. It says that nothing is stored yet |
| **45. Stored once** | *Add 40 to the responses*, then choose the same files again | 40 responses. The second time *New: 0* and *Stored before: 42*, and there is nothing to add |
| **46. The analysis goes on as always** | *Analyze responses*. Describe `hours` and the question `sources` | `hours`: *n* = 27, *M* = 18.09, *SD* = 9.09; the other 13 have no job and were not asked. `sources`: 23 of 40 took *Open-access journals*. The numbers were calculated from the invented answers outside the program too |
| **47. A key of your own** | *Make a new version*, change a word, publish it, *Give out as a file…*. *Create the key…*, a password of your own, *Save the copy…*. Type a wrong password first, then the right one, and press *Check the copy* | Before the copy was opened, the file for participants cannot be saved. The wrong password is told as such |
| **48. Your file for participants** | Write how the answers are to come back, tick the line about your right, *Save the file for participants…*. Open the file from its folder in Edge or Chrome, with the internet switched off. Answer once with the keyboard alone. Leave a question that needs an answer empty | The page works without the internet. What is missing is said beside the question. Going back, in the page and in the browser, loses nothing. The last page names the file and says how to return it, in your words |
| **49. Your own answers come back** | Look at the saved file with Notepad. Import it. Change one letter in a copy of it and import the copy | Nobody can read the file. *New: 1* for the first; the copy is refused as changed on the way |
| **50. An answer to another version** | On the page of the new version choose one file from `15_answers` | Refused: it belongs to another version of the questionnaire |
| **51. The key is lost** | Close the program. In the Windows Credential Manager, under Windows Credentials, remove the entry that begins with `StatisticalResearchAssistant/collection/`. Start the program and open the page again | The page says that the key is not on this computer. With its copy and password everything can be read again |
| **52. On an iPhone or iPad** | Send yourself `14_page_for_participants_lv.html` by e-mail and by a messenger, and tap it. Try the app Files as well | We expect a preview that says "Anketa nav sākusies" (the questionnaire has not started), and no way to answer. If it does begin, write down how you opened it and whether the file could be saved |
| **53. On an Android phone** | The same file. In the app Files open it with Chrome, answer, save, send the file back to yourself and import it | We expect that it works in Chrome and not in a simple viewer. Write down phone, version of Android, app, and where the saved file was. **Nobody has tried this on a real phone** |
| **54. By ear and in your language** | Open the page in Latvian and in Russian. If somebody near you uses a screen reader, let them answer it | Every sentence can be understood by somebody who has never heard of the program |
| **55. A copy that somebody changed** (D56B.1) | Make a copy of `13_demo_key.key.json`. Open it with Notepad, change one letter of the title, save. On the page of version 1: *Open the copy of a key…*, this file, the same password | Refused: the file was changed after it was saved. The key that is here stays, and the answers can still be read |
| **56. The same words are not the same version** (D56B.1) | Open version 1 and press *Make a new version*. Publish it without a change. On its page (*Give out as a file…*) open `13_demo_key.key.json` | Nothing is attached: the copy belongs to version 1, which is named. Responses to version 1 do not get into the table of the new one |
| **57. Another copy, and the limits before the export** (D56B.1) | On the page of your own key (scenario 47) *Save another copy…*, with another password, and check it. Then read the yellow part above *Save the file for participants…* | The first copy is still there under its own name. The page says for whom the file is, that it is no online survey, and has the language of the questions apart from that of the buttons |

What to look at with a critical eye: whether anything sounds like an online survey, whether a participant would know what to do with the file, whether any sentence promises anonymity or complete security, and whether you would notice a refused file.

## How a questionnaire looks to participants, and the care of the answers (D57, D56C, experimental)

About an hour. **Invented answers only.** It needs preview 193 or newer, as the part before. The trial with people and phones has a list of its own: [`USABILITY_TRIAL_D57.md`](./USABILITY_TRIAL_D57.md).

| # | Do this | You should see |
|---|---|---|
| **58. Appearance, and the page beside it** | Open the questionnaire of scenario 43 as a draft. *Appearance*, then *Open the live preview*. Put the window of the browser beside the program. Choose *Compact scale*, then *One question*, then another theme | The window follows without being loaded by hand, and what you typed in it is still there. It has buttons for a phone, a small phone, a tablet and a computer, and turns a phone on its side |
| **59. Colours that nobody can read** | Under *Colours* open *Every colour on its own* and type a very light grey for *Other text*. Press *Take the nearest colours that can be read* | The pair is named with its number and what is needed. After mending it is gone. No colour is changed before you press |
| **60. A theme of your own** | Change the corners and the size of the letters, *Keep as my theme…*, give it a name. *Save as a file…*. In another questionnaire choose it | The other questionnaire has the look. The file can be opened with *Open a theme file…* |
| **61. The rules of an instrument** | Tick that the instrument has rules, forbid *One question*, write a source, then choose *One question* for the whole | It is said that the look goes beyond the rules, and no file for participants is made until you allow it |
| **62. Before publishing** | Add the questions "Your full name" and "Date of birth". *Publish locally…* | Both are named, with what is often enough and room for the reason. You can publish all the same |
| **63. What participants are told** | On the page of the published version make a key and check its copy. Look at step 2 before you write anything, then fill it in. Add *Quote their words* and write the sentence | The file cannot be saved while a field that is needed is empty, and the empty ones are named. The program writes no sentence for you |
| **64. The page for participants** | Save the file and open it. Read the first screen as somebody who knows nothing. Answer, change an answer at the end, save the file and the receipt | First who asks and why, then the choices, then the questions. The receipt has a code and none of your answers |
| **65. Taking an answer back** | Take your file in. *Analyze responses*, calculate one result, put it into the report. Then *Care of the answers → Take a response back…* with the code of the receipt. Or, with the 40 invented people of scenario 44, copy the whole of `16_mail_of_somebody_who_withdraws.txt` into the field | Before anything happens: what will be deleted, what stays, and what the program cannot reach. No answer is shown. Afterwards the result says that one of its responses was taken back later, and the report asks before it takes it in |
| **66. The same file again** | Import the file of scenario 64 once more | Refused, with the day on which the response was taken back |
| **67. A project in another window** | Start the program a second time and open the project there. In the first window take another response back | It is refused, the project is named, and nothing was changed |
| **68. How long, and the end** | Use a last day of keeping within the next 30 days for a new file, answer it once and take it in. Go to the first page of the program. Then *Delete all answers…* | The first page reminds. The end asks for a tick, says what goes, and names the days on which copies of the key were saved |
| **69. Small groups** | With the 40 invented people of scenario 44: *Small groups*, choose the programme and the hours of work | How many people are in groups of fewer than five, and how many it would be without each question |
| **70. The report** | Export the Word report of scenario 65 | It names the form in which the questions were shown and how many responses were taken back |
| **71. A project of before** | Open a project that you made with an earlier version and an answered questionnaire | It opens as before, its results are not marked, and an exported table has `response_number` in place of `response_id` |

What to look at with a critical eye: whether you would dare to press *Delete this response*, whether the three lists before it are clear at the first reading, whether any sentence sounds like legal advice, and whether a participant would read the first screen.
