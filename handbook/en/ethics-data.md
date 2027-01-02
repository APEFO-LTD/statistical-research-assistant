---
title: Consent, privacy and data protection
summary: Consent to take part, the lawful basis for the data, what anonymous means, and what this program does and does not do.
keywords: GDPR, consent, lawful basis, anonymous, pseudonymous, ethics committee, personal data, privacy, data protection officer, AI
---
Data about people are *personal data* as long as a person can be identified from them, alone or together with other information [@gdpr, Art. 4(1)]. In the European Union the General Data Protection Regulation (GDPR) applies to them. This article names the questions to settle. It is not legal advice: the rules of your institution and its data protection officer decide.

## Two kinds of permission

They are often taken for one:

- **Consent to take part in the study** is a rule of research ethics. People know who you are, what you ask and why; they agree freely and may stop at any time.
- **A lawful basis for using their personal data** is a rule of law [@gdpr, Art. 6]. Consent can be that basis, but it is one of several; a university may rely on a task in the public interest instead. Data on health, ethnic origin, religion, political opinions or sexual orientation need a further condition [@gdpr, Art. 9].

A signed consent form therefore does not settle the second question, and a lawful basis does not replace the first. Ask which basis your institution uses, and name it in the information you give to participants. Where the basis is consent, people can withdraw it at any time, as easily as they gave it [@gdpr, Art. 7(3)].

## Before you collect data

- **Approval.** Find out whether your study needs the approval of an ethics committee. Studies with patients, children, health data or identifiable people usually do.
- **Information.** Tell people who is responsible, the purpose, the lawful basis, who will see the data, how long you keep them and what rights they have [@gdpr, Art. 13].
- **Only what you need.** Do not ask for a name, an e-mail address or a date of birth if the analysis will not use it. An age group often serves as well as a date.

## Anonymous or pseudonymous?

- **Anonymous:** nobody, including you, can identify the person by any means reasonably likely to be used. Only then does the GDPR no longer apply [@gdpr, Recital 26]. This is a high bar. Leaving out names is not enough, and an online form may store e-mail or computer addresses with the answers.
- **Pseudonymous:** names are replaced by codes and someone keeps the key. These are still personal data [@gdpr, Art. 4(5)]. Keep the key apart from the data.

Several harmless columns together can reveal a person: *female, 58, the only one in the department of physics*. Look at small groups before you share a table.

## What this program does

- Files, projects and results stay on your computer. The program does not send them anywhere by itself. At most once a day it asks GitHub whether a newer version exists. That request holds nothing about you or your research, and you can turn it off.
- A questionnaire that you [give out as a file](questionnaire-file.md) sends nothing either, and this way is experimental. Participants give an encrypted file back, and only your key opens it. A name or a hint in an answer still points to a person.
- Answers that came back as files can be taken back one by one, from every table on this computer, and deleted when their time is over; see [Keeping, taking back and deleting answers](care-of-answers.md). This is experimental too, and it does not reach files that you exported or sent.
- The AI assistant is optional and works through an outside service that you choose. It sends only the text that you have seen in full and approved, one request at a time.
- On export the program warns about columns that look like names, addresses or personal codes. It knows common patterns, not every case.

## What remains your decision

- No program makes a study comply with the GDPR. That depends on what you collect, why, on which basis, who can open it and how long you keep it.
- Before you send anything to an AI service, check that your university's rules and the information given to participants allow it. The service may be outside the European Union and keep the text under terms of its own. The University of Latvia and Daugavpils University, for example, forbid giving personal data to outside AI systems; see [Requirements of your university](university-requirements.md).

> [!IMPORTANT]
> Do not keep participants' data in e-mails, shared folders or code repositories. The rules of your institution on storage and deletion apply to you as well.
