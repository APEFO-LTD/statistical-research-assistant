---
title: A questionnaire as a file for participants
summary: Give a questionnaire out as one file, take the encrypted answers back, and know what this way cannot do. Experimental.
keywords: participants, respondent, give out a questionnaire, distribute, HTML file, offline form, browser, phone, iPhone, Android, encrypted answers, response file, key, password, import responses, duplicate, online survey
---
Participants do not need this program. You give them one file; they answer in a browser and give an encrypted file back; you read the answers into the program. Nothing is online, and only your key opens the answers.

> [!WARNING]
> This way is experimental. No independent security specialist has approved it, and no lawyer has looked at it. Until that has happened, try it with invented answers only. The page that participants see says that it is a trial.

## What each step means

| Step | What happens |
|---|---|
| *Build* | You write the questionnaire. Everything can still change |
| *Appearance* | You choose how the questions are shown and how the page looks; see [How a questionnaire looks to participants](questionnaire-look.md) |
| *Preview* | You try it. Nothing is saved |
| *Publish locally* | The version is fixed on this computer. Nobody else gets it |
| *Give out as a file…* | You save a file for participants and pass it on yourself |
| *Files that came back* | The answers are checked and added to the responses of this version |
| *Analyze responses* | The answers are a table, as if they had been typed in here |
| *Care of the answers* | You keep them for the time you promised, take one back, or end the study; see [Keeping, taking back and deleting answers](care-of-answers.md) |

## In six steps

1. **Your key.** Press *Create the key…* and choose a password. The key stays on this computer. A copy of it goes into a file, and the program opens this copy once before you can go on.
2. **What participants are told.** Write who asks, why, for how long, and how an answer can be taken back. Say what people may refuse. While a field that is needed is empty, no file is made.
3. **The file for participants.** Look at it with *See it in the browser*. Write how the file with the answers is to come back, and save. The scoring, the names of your scales and your data are not in the file.
4. **The files that came back.** Choose them all at once. Before anything is stored you see how many are new, how many you have already, and why a file was refused. A participant who saved the file and did not give it back is not seen here: nothing is sent by itself.
5. **The analysis.** Answers from files and answers typed in here make one table, with the same codes, codebook and scores. Each row has a number. The code that a participant keeps is in no table.
6. **The care of the answers.** The last day of keeping, answers that are taken back, and what was done.

> [!IMPORTANT]
> Without the key and without its copy nobody can open the answers, not even the makers of the program. Keep the copy away from this computer, and the password away from the copy.

## When the key has to come back

After a loss, or on another computer: open the project there, or open and publish the file of the questionnaire. Then press *Open the copy of a key…* and type the password. Before anything is changed the program compares the copy with what it knows. When it refuses, everything stays as it was.

| What it says | What to do |
|---|---|
| The copy opens, and its key fits | Nothing more. The answers can be read |
| The file was changed after it was saved | Use an unchanged copy |
| The copy holds another key | Look for the copy that belongs to the file you gave out. The key that is here stays |
| The copy belongs to another version, or to another study with the same words | Say whether that version is to be put back beside this one. Answers to two versions, or to two studies, are never put into one table |
| The copy comes from an early trial version | Its password protects the key only: somebody could have changed the version that the file names. Go on if the file is your own, and save another copy |

## Where the file opens

- **On a computer** it is made for an up-to-date Chrome, Edge, Firefox or Safari. Save the file first, then open it. Automatic tests have filled it in with Edge on Windows and with the engines of Chrome, Firefox and Safari; Safari itself on a Mac has not been tried yet.
- **On an iPhone or iPad** usually not: a preview appears in which nothing can be answered.
- **On Android** it depends on the app. Others report that Chrome opens the file and that a simple viewer does not. No real phone was tried.
- **From an e-mail** not always: some services hold back a web page that comes as an attachment. A shared folder, a course page or a USB stick is safer.

If many of your participants have only a phone, use the survey system of your institution and import its table; see [Preparing a data file](prepare-file.md).

## What this way cannot do

- It does not know who answered. Whoever has the file can answer, more than once if they like.
- It does not make answers anonymous. An answer can point to a person without any name [@gdpr, Recital 26]; see [Consent, privacy and data protection](ethics-data.md).
- Encryption protects the answers on their way to you. It does not protect a device with spying software, and it does not show whether somebody changed the questionnaire's file before a participant opened it. Give the file out yourself, not through others. The size of a file with answers can show that somebody wrote a long text.
- It does not repair an answer. A file that does not fit the published version is refused, with the reason.

> [!TIP]
> Write down how you gave the questionnaire out, how many files came back, and how many were refused and why. The report needs these numbers.
