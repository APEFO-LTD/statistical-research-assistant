# The study around the questionnaire (D56C)

2026-12-30. **C1 to C5 are in the program, as an experiment for invented answers.** The owner approved the plan on this day and asked for its implementation together with D57. What the program does now is described in [`DATA_LIFECYCLE.md`](./DATA_LIFECYCLE.md); sections 1 to 11 are the plan as it was approved, with the reasons, and section 0 says what became of it. C6, codes for invited people, waits for a link (D56D). The plan continues [`REMOTE_COLLECTION.md`](./REMOTE_COLLECTION.md) (sections 5.3, 5.5 and 6) and [`REMOTE_COLLECTION_SECURITY.md`](./REMOTE_COLLECTION_SECURITY.md) (threats 4, 6, 13, 14 and 16; sections 4 and 5), and stands on what D56B and D56B.1 have built. No lawyer has read it. Invented answers only, before and after it.

**What it is for.** D56B carries answers. D56C makes them the answers of a study: people know what they take part in, can say no to a part, can take their answers back, and the researcher can show what was done. No server, no account, no cost.

## 0. What was built

| | State | Differs from the plan |
|---|---|---|
| **C1** Information with versions, choices, formats 2 | built (`survey_information.py`, `workspace_information.py`) | the program names empty fields of the second group and does not stop at them, because it cannot know whether answers can be traced to a person |
| **C2** Receipt, exports without the code | built | tables of the trial build get numbers when their project opens; a table whose questionnaire is not on this computer leaves with numbers of its rows. **A backup of a project (`.sra`) holds the codes,** because it is the project: without them nobody could take an answer back after a move to another computer |
| **C3** Withdrawal | built (`survey_withdrawal.py`, `project_rows.py`) | the mark holds the number of the row too, so that the row can be found in exported files; pictures and chart values of marked results are deleted; a result that quotes words that only this person wrote is deleted; a table in which the row cannot be told is left and named |
| **C4** Time, reminder, end of a study, history | built (`survey_keeping.py`, `survey_history.py`, `workspace_care.py`) | the day that counts is the earliest one that somebody was told; the questionnaire, its forms and the results stay after the end |
| **C5** Small groups, questions that ask for much | built (`survey_least.py`) | the reasons are asked for when the questionnaire is published, for the questions that were found and not for every question about the person |
| **C6** Codes for invited people | not built | waits, as recommended |

**What was wrong at first and found by the tests:** a project of which there were two copies lost the row and got no table in its place in the second one; a table that stood in a project under two origins was judged by the first one only.

## 1. Information for participants

- A text in fields, not one box: who is responsible and how to reach them; who may be asked beside them (data protection officer, ethics committee); what the study is for; what is asked and how long it takes; on which legal basis; who receives the answers; how long they are kept; which rights there are, and until when an answer can be taken back; where to complain (GDPR, Art. 13).
- The program brings the headings and one line of explanation for each. It never brings a sentence that looks ready to use, and an empty field stays an empty field. A collection cannot open while a required one is empty.
- The text gets a number and a fingerprint of its own when the first file for participants is made. A changed text is the next number; files made before keep the old one. **Every response names the fingerprint of the text that was shown.**

## 2. Consent and choices

Three things that a page easily mixes, and that stay apart:

| | What it is | On the page |
|---|---|---|
| Taking part | the consent question that exists (`kind: consent`). Without a yes nothing begins and nothing is saved | the first question |
| The legal basis for using personal data | stated by the researcher or the institution, never chosen by the program. It need not be consent | a sentence of the information, no box to tick |
| Choices | things that a person may refuse and still take part: words of theirs may be quoted; the answers may be kept for later research | own questions, nothing chosen in advance, *no* as easy as *yes* |

- A choice comes back with the response, under a name of its own, and is a column of the table that can be used as a filter. The export asks what it means for this file.
- An address for contact is never part of a response. Who wants to be told the results writes to the researcher.
- Children stay outside until a lawyer has said how (security document, section 4).

## 3. How a response is named

- Today: 128 random bits, made by the page; the participant sees the first 16 signs as a code. That is enough to find one response among all.
- New: the last page offers a **receipt** as a file or as text: the study, how to reach the researcher, until when the answers can be taken back, the code. No answers in it.
- **An exported table no longer carries the participant's code.** Whoever saw a receipt could find the row in a published file. Exports get a number of the row in the study; which number belongs to which code stays in the project.
- Codes for invited people (one answer each, or the same code for a second measurement) are a slice of their own (section 9). The program makes the codes and never holds the list of names. While that list exists, the answers belong to persons, and the texts say so.

## 4. Taking an answer back

1. The participant sends the code. 2. The researcher types it in; the program says whether there is such a response, and shows none of its answers. 3. *Withdraw this response*, with what will happen in a list. 4. The answers are deleted, in one step or not at all.

- **What is deleted:** the response and how it came, in the database of the questionnaire (with `secure_delete`, and the file is written anew); its row in every dataset of every project on this computer that came from these responses, in earlier versions too; what the program itself keeps as a spare copy, and projects in its bin.
- **What stays:** a mark without answers: a salted hash of the code, the day, and the kind of reason (taken back, or its time was over). It keeps the same file from being imported again, and the numbers of the study right.
- **What the program cannot reach** is said, not hidden: files that were exported, sent or published, copies made by the system or a cloud, and the encrypted files on the disk, which it asks the researcher to delete.
- After the code was removed from the data for good nobody can find a person's answer any more. The information has to say this before the first question.

## 5. How long

- A day, or a rule with a day ("ten years after the last answer"), is a required field of the information. The program does not propose one.
- It reminds when the day is near, on the page of the collection and at the start. **It never deletes by itself.** Deleting is one step, with a report in numbers. A longer time needs a reason and is noted.
- The key goes last: when it and its copies are gone, encrypted files that are still somewhere cannot be opened by anybody. The program deletes its own and names the copies that it saw being saved, by day.

## 6. What was done: a history for the researcher

- One list for each collection, in the database of the questionnaire, that is only added to: key made, copy saved, opened or brought back; information number *n*; file for participants made (SHA-256, languages); files imported (numbers); response withdrawn (the mark); time changed, with the reason; exported (kind, number of rows, SHA-256); deleted. What D56B keeps in three places becomes this list.
- No answers, no names of people or files, no name of the researcher: the program has no accounts.
- **It is a memory aid and no proof.** It is a file on the researcher's own computer, and whoever can change the file can change the list. No text may call it tamper-proof.
- A short form of it can go into the Word report: files received, taken, refused and why, withdrawn.

## 7. As little as needed

- Before publishing, the program marks questions that ask for a name, an address, a telephone number, a personal code or a date of birth, and free text, and asks for each background question what it is needed for. It proposes the coarser one (year instead of date, group instead of age). It forbids nothing.
- After the import it counts combinations of background answers that fewer than five people share, for the questions that the researcher chooses, and says what that means. The number five is a setting and no threshold of any law.
- A response gains three things only: the fingerprint of the information, the choices, and a code if there is one. Still no device, no address, no hour. The word *anonymous* stays out.

## 8. Tables that were exported and results that were calculated

| Where the answer went | What happens when it is taken back |
|---|---|
| The table of the questionnaire | the row is gone |
| Datasets in projects, the current version and earlier ones | the row is gone from each. The version notes how many rows were withdrawn and when; its fingerprint is a new one, and the old one stays beside it as a name only |
| Results that were calculated with it | **kept and marked:** "calculated with a response that was withdrawn later (1 of 212)". Nothing is recalculated by itself; one press recalculates. Taking consent back does not make earlier use unlawful (GDPR, Art. 7(3)), and a number that changes silently is the worse fault |
| Checking a saved result again | says that the data no longer exist, instead of that the result differs |
| Reports, tables and figures that were written | listed from the history, with the day, so that the researcher can replace them |
| Published data | cannot be called back. The information has to say so before anybody answers |

A report says how many responses were withdrawn, and whether the main results change without them. Leaving responses out after looking at results is no withdrawal, and the program does not offer it under this name.

## 9. Slices, each of use alone

| | What | Done when |
|---|---|---|
| C1 | Information with versions, choices; `sayviq-collection` 2 and `sayviq-response` 2. Format 1 is read as before | a collection cannot open without the required fields; every response names what was shown; pages and responses of D56B still work; the 1,000 invented people arrive unchanged |
| C2 | Receipt; exports without the participant's code | nothing of the answers is in a receipt; no exported file of any kind holds a code, searched byte by byte |
| C3 | Withdrawal that reaches datasets and marks results | after it the answers are in no file that the program wrote, searched byte by byte on the whole data folder; stopped at any moment, it is done or not begun; the same file is not taken again; each result that used it is marked, and no other |
| C4 | Time, reminder, deletion of a study, the history | everything of a study is gone in one step, and the history says so; no text promises more |
| C5 | Counting small groups; questions that ask for too much | known cases are found, and the texts say what is not looked for |
| C6, only if wanted | Codes for invited people | one answer for each code; the program never sees a name |

Order: C1 and C2 before anything else, because they change what a response is. C3 is the largest. The page of the participant is the one that D57 extends: the information, the choices, the receipt and the thanks are screens of the same renderer, and **no theme or layout may hide, shorten or fold what a participant has to be told** ([`QUESTIONNAIRE_EXPERIENCE_D57.md`](./QUESTIONNAIRE_EXPERIENCE_D57.md), section 8).

## 10. What only the owner could decide

*Decided on 2026-12-30: 1 to 3 as recommended. 4 is open: no lawyer and no data protection officer has read the texts.*

1. Whether D56C begins, and whether before or after the first slices of D57. *Recommended:* C1 together with the first slice of D57, because both change the page and its format, then C2 and C3.
2. Whether results that used a withdrawn response are kept with a mark (*recommended*) or deleted.
3. Whether codes for invited people belong to it (C6) or wait for a link (D56D). *Recommended:* they wait.
4. Who reads the texts for participants before any real person does: a data protection officer or a lawyer. Without that the gate of the security document stays closed, whatever is built.

## 11. What it does not do

It does not decide whether a study needs an ethics approval or an assessment under Art. 35; it does not check who sends a code; it does not store names; it does not make data anonymous; it opens nothing to the internet.
