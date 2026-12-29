# Manual acceptance on Windows: the questionnaire workflow (D53)

For the owner, on a Windows 10 or 11 computer, in about an hour. The automated journeys of CI press the same buttons in the packaged program, but they see no colours, no small letters and no delay, and nobody has read the text as a person does. **They do not replace this list.** Issue #80 stays open until the owner says that the checks below are done; its own list (the first start, scale check boxes, the migration window) belongs to them.

You need

- the unsigned preview installer named in pull request #82 (Windows SmartScreen will warn; that is expected for an unsigned preview);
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
