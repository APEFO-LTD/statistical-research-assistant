# What happens to answers: from the first question to the last day (D56C)

2026-12-30. **Experimental, for invented answers only**, as the whole way of a questionnaire as a file ([`QUESTIONNAIRE_AS_A_FILE.md`](./QUESTIONNAIRE_AS_A_FILE.md)). This is the description of what the program does with answers after somebody gave them, for researchers, for the person who answers for data protection at an institution, and for whoever reviews the program. It was planned in [`REMOTE_COLLECTION_D56C.md`](./REMOTE_COLLECTION_D56C.md).

**It is no legal advice, and no lawyer has read it.** The program helps to keep a promise that a researcher made. It does not decide what has to be promised, it does not make data anonymous, and it does not make a study lawful.

## 1. The way of an answer

| When | What the program does | What it does not do |
|---|---|---|
| Before publishing | names questions that ask for a name, an address, a personal code, the day of birth, an exact age or place, and open answers; says what is often enough; has room for the reason (section 7) | forbid anything |
| Before the first file | asks for the information for participants, field by field, and makes no file while a needed field is empty (section 2) | write a sentence of it |
| On the page | shows the information and the choices before the first question, and offers a receipt with a code after the last one | store anything on the participant's device by itself |
| When a file is taken in | stores the answers with the form and the information that this person saw | store the name of the file |
| In tables and exports | writes a number for each response in place of the code | carry the code anywhere outside the program |
| When somebody takes an answer back | deletes it from everything that the program holds, marks the results (section 3) | reach files that left the program |
| When the time is nearly over | reminds, on the first page and at the questionnaire (section 5) | delete by itself |
| At the end of the study | deletes answers, their rows and the key in one step (section 5) | delete the questionnaire, its forms or the results |
| At any time | shows a list of what was done (section 6) | prove it |

## 2. What participants are told

`sayviq-information` 1 ([format](./QUESTIONNAIRE_AS_A_FILE.md)). Needed before a file can be made: who is responsible, how to reach them, what the study is for, what is asked and how long it takes, how the answers are kept, how they can be taken back, and the last day of keeping. Asked for, and named as long as they are empty: the data protection officer or ethics committee, the legal basis, who receives the answers, the rights, where to complain.

- The text has a number and a fingerprint. A changed text is the next number; a response names the one that this person saw, and the earlier ones stay.
- **Choices** are things that a person may refuse and still take part, for example to be quoted. Nothing is chosen in advance, *no* is as easy as *yes*, and each is a column of the table (`choice_…`) that can be used as a group or a filter.
- The last day for taking answers back can be named. Where answers cannot be taken back, the page says so before the first question.
- No look and no way of showing hides, shortens or folds this text (`tests/test_page_ways.py`).

## 3. Taking an answer back

The participant sends the code from the receipt: 16 signs, the beginning of a random identifier. The researcher opens the page of the questionnaire, *Care of the answers*, *Take a response back…*, and puts the code in, or the whole mail. The program finds the response and says, **without showing any answer**, what will be deleted, what will stay, and what it cannot reach. Then it is done in one step.

| What | Happens |
|---|---|
| The response in the questionnaire, and how it came | deleted; the file of the database is written anew |
| Its row in every version of every table of every project on this computer that was made from these answers, also in tables that were made from such a table, and in files that were exported and imported again | deleted. The versions note how many rows left and when |
| Projects in the program's bin, and the copies of databases that the program made before a migration or an update | the same |
| Results that were calculated with it | **stay, and are marked:** *1 of its 212 responses were taken back later*. They enter a new report only after a yes. *Recalculate with current data* makes a new one beside the old one |
| The picture of such a result, and the values its charts are drawn from | deleted, because a point in a picture can be a person. Recalculating draws them anew |
| A result that quotes words that only this person wrote (a table of streets, for example) | deleted, and named before |
| Results that were calculated before this response came, or from other answers | untouched and not marked |
| Groups whose limits were taken from all answers (quarters, thirds) | stay as they are and are named: they should be made anew |
| The file, if somebody imports it again | refused, with the day |
| Number of the response | never given to another one |

**What is kept of it** is a mark: a hash of the code with a random salt, the number of the row, the day, and whether it was taken back or its time was over. Nobody can find the answers from it.

**Which row it is, is never guessed.** The program goes by the identifier (projects of the trial build), or by the number together with the answers in that row. When the two do not agree, because the same questionnaire was answered on two computers that number differently, the row is left alone and the researcher is told where to look.

**Done or not begun.** Many files cannot change at one moment. Everything that could stop the work is tried first: a project that another window has open, a file that cannot be written, too little room on the disk. Then the answers leave the questionnaire, and in the same step a list of what is still to do comes in. If the program is stopped there, it goes on at its next start, before it shows anything. A test kills it at 24 places between the first change and the last.

**A backup of a project** (`.sra`) holds what the project held on its day. When it is restored, rows that were taken back since are found by their numbers and deleted again, if the other rows show that the numbers are those of the questionnaire here. In a table that was once exported and imported again this cannot be known; look there yourself.

## 4. What the program cannot reach

It is named in the dialog before anything is deleted, with the days that the program knows:

- files that were exported: tables, workbooks, reports, bundles. An exported table has the number of the row (`response_number`), so the row can be found and deleted there;
- backups of projects that were written somewhere else;
- the encrypted file that came, and the mail or message that brought it;
- copies that the system, a cloud or an institution makes of the disk;
- what a disk keeps of a file after it was deleted. The program writes its databases anew; it cannot make a disk forget;
- what was sent or published;
- notes in which the researcher quoted a person. The program counts them and does not change them;
- a data folder of an earlier version of the program at another place.

A saved result can still name one value of one person: the smallest and the largest number, a case that stood out. It is part of the result and stays with it until the result is deleted or calculated anew.

## 5. How long

- The day that counts is the **earliest** one that somebody whose answer is here was told, not the one that a later text names.
- The program reminds 30 days before and after it. **It deletes nothing by itself.**
- *Keep longer…* needs a later day and a reason. Both stand in the history. Whether it is allowed is not a question for a program.
- *Delete all answers…* ends the study: the answers, their rows in all projects, pictures and chart values, and last the key, so that files that come later cannot be opened any more. It names the days on which copies of the key were saved; those have to be deleted by hand. The results stay with their mark, the questionnaire and its history too.

## 6. The history

One list for each questionnaire, in its own database, that the program only adds to: a key was made, its copy saved or opened, a file for participants made (number of the form and of the information, SHA-256), files taken in (numbers and reasons), a response taken back (its number), the time changed (the reason), a table or report exported (kind, rows, SHA-256), all answers deleted. No answers, no names of people or files, and not who did it: the program has no accounts.

**It helps to remember and proves nothing.** Whoever can change files on the computer can change it.

## 7. As little as needed

- **Questions that ask for much** are found by known words in English, Latvian and Russian (`survey_least.py`). A question that asks for a name in other words is not found.
- **Small groups:** the researcher chooses the questions that others can know about people here, and the program counts how many share each combination, how many are in groups of fewer than five, and how many it would be without each question. Five is a setting and no limit of a law. Open answers, and what else is known about people, are not looked at.
- Neither makes data anonymous, and no text of the program says so.

## 8. The report

The Word report names the versions and forms in which the questions were shown, how many responses came as files, how many were taken back or deleted, and which rules of an instrument were left (`survey_provenance.py`). A result that is marked says so at its place.

## 9. Where it is in the code, and how it is tested

| Part | File | Tests |
|---|---|---|
| Information and choices | `survey_information.py`, `workspace_information.py` | `test_appearance.py`, `test_respondent_page.py` |
| The code, the effects, one step | `survey_withdrawal.py` | `test_withdrawal.py` |
| Rows, versions, results, charts of a project | `project_rows.py` | `test_withdrawal.py`, `test_care.py` |
| Time | `survey_keeping.py` | `test_keeping_and_least.py` |
| History | `survey_history.py` | `test_withdrawal.py`, `test_care.py` |
| Questions that ask for much, small groups | `survey_least.py` | `test_keeping_and_least.py` |
| The screen | `workspace_care.py`, `care_text.py` | `test_care.py` |
| The report | `survey_provenance.py` | `test_care.py` |

After taking a response back, `test_withdrawal.py` looks for its words, its identifier and its code in every file of the data folder, byte by byte, and `test_care.py` does the same in every kind of export. All answers in the tests are invented.

**Not done:** a review by a lawyer or a data protection officer, a review of the security by an independent person, a trial by researchers with their own way of working, and Windows. Until they are done the gate in [`REMOTE_COLLECTION_SECURITY.md`](./REMOTE_COLLECTION_SECURITY.md), section 7, stays closed.
