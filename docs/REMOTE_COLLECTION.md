# Answers from people who do not have SAYVIQ (D56A)

An assessment of architecture and feasibility, 2026-12-30. **No service exists, and no real participant is asked before the gate in `docs/REMOTE_COLLECTION_SECURITY.md`, section 7.** Threats, data protection, deletion and tests are in that document too. What was tried: `docs/measurements/d56/README.md`.

*Since D56B, the same day:* the first step is in the program as an **experiment for invented answers**: the page as a file, the response file and the import, described in [`QUESTIONNAIRE_AS_A_FILE.md`](./QUESTIONNAIRE_AS_A_FILE.md). Everything here about a box, codes, information for participants, withdrawal and hosting is still on paper.

## 1. The answer in short

- **It is feasible, with the questionnaire engine that exists.** One page for respondents reads a questionnaire exactly as the program publishes it and writes one kind of response file. The program checks every response again by its own rules and puts it into the table of that published version. The page is a reader of the questionnaire, not a second engine.
- **It begins without a server.** The page can be a file. Later the same page can stand on a web server beside a small *box* that stores sealed responses and cannot read them. Page, response and import do not change.
- **The first box should be run by an institution for its own researchers**, not by the owner of SAYVIQ. Then it is clear who answers for the data, and no paid infrastructure of ours is needed.
- **The first step, D56B, is done as an experiment**: the page, the response file and the import, on the researcher's own computer. No service, no costs, no data of real people. The next would be D56C, the study around it: [`REMOTE_COLLECTION_D56C.md`](./REMOTE_COLLECTION_D56C.md) plans it.

## 2. What is there and is reused

*As it was before D56B.*

| Needed | What exists | Missing |
|---|---|---|
| A questionnaire that does not change | published versions with identity, version and fingerprint (D45) | – |
| The questionnaire as a file | `sayviq-questionnaire`, format 1, without any response (D46, `docs/QUESTIONNAIRE_EXCHANGE.md`) | – |
| 11 kinds of questions, pages, sections, "do not know", "none of these" | `survey_storage.py`, `questionnaire_logic.py` | – |
| Which question is asked, what is a valid answer | `question_is_visible`, `questions_asked`, `_clean_answer` in `survey_storage.py` | the same in the language of browsers; a module without pandas and SQLite, so that others can read it |
| Storing a response, table, codebook, scales, reversed items, several answers | `submit_response`, `response_table`, `survey_codebook`, `response_sets.py` | a response that brings its own identifier and says where it came from |
| Import that is checked and reported | the import of questionnaire files and tables | an import of response files |
| Encryption | `cryptography` 50, already in the package (it checks the signature of updates), with HPKE (RFC 9180) | keys of a study, and a copy of them |
| Deleting one person's answers | nothing: one stored response cannot be deleted by itself | a deletion that reaches the project and marks what was calculated from it |

No library has to be added to the program for D56B and D56C.

## 3. Ways that were compared

| | A. A form as a file | **B. A page and a box** | C. A survey engine on a server | D. An existing survey system | E. The researcher's computer in one room |
|---|---|---|---|---|---|
| How it works | one HTML file; the respondent answers without a network and sends back a sealed file | the same page on a web server; it puts sealed responses into a box; the program fetches them | every respondent has a session on a server that runs the questionnaire | the questionnaire is set up in LimeSurvey, EUSurvey or a form service; its export is imported | the program serves the page to phones in the same Wi-Fi |
| Phones | poor: opening and saving files depends on the app that got the attachment | good | the web client of Flet loads 5 MB first and needs a lasting connection | good | good, if the network lets phones reach a computer |
| Who can read the answers | the researcher | the researcher; the operator could only by changing the page | the operator | the operator | the researcher; without a certificate everybody in the Wi-Fi |
| One answer per person | no | with codes | with codes or sign-in | with codes or sign-in | the researcher sees the room |
| Codes, scoring, versions kept | yes | yes | yes | by hand: names and codes have to be set up twice | yes |
| Somebody has to run | nothing | a small service that knows nothing | a service with sessions, accounts, backups and all answers | their system; many institutions have one | nothing |
| What it costs us | little | a small service, and its security review | the largest part of a web product | a converter for each system, and their changes | certificates, firewalls, support in classrooms |

**C** gives nothing that B does not, and puts every answer on somebody's server in readable form. **E** fails on something simple: a browser offers encryption only over HTTPS, and a computer in a Wi-Fi has no certificate that phones trust. It could later be a box on `localhost` with one shared device, which the program has already (answering on the researcher's computer). **D works today** for a researcher whose institution has a survey system: the program imports its tables, several answers included (D42). It is the honest advice until B exists.

## 4. The decision

**B, reached through A.** One page, one response file, one import; the way they travel is added step by step.

```mermaid
flowchart LR
  subgraph R[Researcher's computer]
    Q[Published version<br/>identity, version, fingerprint] --> P[Page maker]
    K[Key of the study] --> P
    I[Import: opened, checked by<br/>the rules of the program] --> T[Table of that version<br/>codes, scales, codebook]
    K --> I
  end
  subgraph S[Institution's web server]
    W[Page: static files]
    B[(Box: sealed responses<br/>no key, no log of people)]
  end
  subgraph D[Respondent's device]
    F[Page in the browser<br/>information, consent, questions]
  end
  P -->|public key only| W --> F
  P -.->|as a file| F
  F -->|sealed response| B --> I
  F -.->|sealed file| I
```

**Rules of the design**

1. **One definition, two readers.** The questionnaire file is the only definition. Python has the last word: what the page let through is checked again, and the page may be stricter but never more generous. The JavaScript is written by hand (62 lines in the prototype), without a framework, and is held equal by random questionnaires in both languages at every change. Running Python itself in the browser (Pyodide) would avoid the second version, and costs a download of 6.5 MB before the first question.
2. **Sealed on the device.** A response is encrypted for the researcher before it leaves the page (HPKE: P-256, HKDF-SHA256, AES-256-GCM). The key that opens it never leaves the researcher's side.
3. **Nothing from elsewhere.** The page is one HTML document with its script and style, no fonts, libraries, statistics or cookies, and a policy that forbids any connection but the box.
4. **The three files stay apart.** A questionnaire never carries responses, and a response never carries the questionnaire.

| File | Holds | State |
|---|---|---|
| `sayviq-questionnaire` 1 | the questions | exists, unchanged |
| `sayviq-collection` 1 | *in D56B:* identifier of the collection, the questionnaire it asks, the day, the public key. *Planned:* identifier of the collection; the questionnaire it asks (identity, version, fingerprint); the information for participants with a fingerprint of its own; how people are told apart (section 5.3); opening and closing; the public key; the address of the box or none; how long the box keeps | version 1 is implemented (D56B); the rest needs a later version |
| `sayviq-response` 1 | *in D56B* without the information and the code: the questionnaire (identity, version, fingerprint); the information that was shown (fingerprint); a random identifier; the day, not the hour; the code of the participant, if there is one; the answers as they were given. Filled up to a multiple of 2 KB before it is sealed, so that its length tells less; a long text still shows | version 1 is implemented (D56B) |

## 5. What had to be assessed

### 5.1 Sharing with people who do not have the program

A link and a QR code with the address written under it, or a file. A link is not a secret and not a protection, and no text may say so. Codes for participants are part of the link's fragment (`#…`), which browsers do not send to the server that delivers the page.

### 5.2 Browser and phone

Plain HTML controls, one screen for each page of the questionnaire, large targets, the keyboard of numbers for numbers, errors beside the question in words. Measured in Chromium only in D56A; since D56B in the engines of Chromium, Firefox and Safari, on Linux, and since 2026-12-30 in Edge, Chromium and Firefox on Windows and in WebKit and Chromium on a Mac. A **file** is no way for iPhones and iPads, which show a preview that runs nothing ([`QUESTIONNAIRE_AS_A_FILE.md`](./QUESTIONNAIRE_AS_A_FILE.md), section 6); for them the page has to stand on a web server. Before anybody relies on it: Safari on an iPhone, Chrome and Samsung Internet on Android, Firefox, a slow network, a screen reader. The page is in the language of the questionnaire; its own texts in English, Latvian and Russian.

### 5.3 Anonymous and pseudonymous participation

| Way | For | What may be promised | What may not |
|---|---|---|---|
| **Open link** | anybody who has it | "Your name is not asked for. The researcher gets the day of your answer, not the hour, and no address of your device." | "anonymous", when answers, small groups or free text can point to a person; one answer per person |
| **Codes** | invited people; one answer each | the same, and that the list of codes and names, if there is one, is kept apart by the researcher | that it is anonymous: while somebody can join code and person, these are personal data |
| **The same code again** | repeated measurements (before and after) | the same | the same |

The program does not take part in the list of names: it makes the codes, and the researcher gives them out. The word *anonymous* is never offered as a setting. Whether data are anonymous depends on what is asked, of how many, and on what others know; the page for the researcher explains it and counts, after the import, combinations of background answers that fewer than five people share.

### 5.4 Versions

A collection asks one published version. A response names it by its fingerprint, and one that names another content is refused, not adapted. A corrected questionnaire is a new version with a collection of its own; tables of versions are joined by the researcher, in the program, where it can be seen. The same words are not enough: since D56B.1 a collection stands only under the version that it names, and the copy of its key is held to the same rule.

### 5.5 Information and consent

The first screen tells who is responsible, how to reach them, what the study is for, on which legal basis, who sees the answers, how long they are kept, which rights there are and how to withdraw (GDPR, Art. 13). The fields are required before a collection can open; their content is the researcher's. The question of the type *consent* exists and comes next: without it nothing goes on, and nothing is sent. The response names the fingerprint of the information, so that it can be shown later which text a person saw (Art. 7(1)). Consent to take part and the legal basis for using personal data are two things, as the Handbook says; the page does not mix them.

### 5.6 Conditional questions and validation

Tried with 72,000 sets of answers: the same decisions in both languages. An answer to a question that is not asked is not sent, and a response that contains one is refused.

### 5.7 Secure collection and import

The box takes sealed responses, up to a size and a number, while the collection is open. It gives them to the researcher's program against a secret, and deletes each one after the program has confirmed that it is stored. The import opens, checks and reports: received, taken, refused and why, sent twice. Nothing is repaired silently. Refused responses are kept sealed for the researcher to look at and are never counted as data.

### 5.8 Definitions, codes, scoring, provenance

They are not transported at all: they are in the published version on the researcher's computer, and a response only fills its table. Names, codes, labels, "do not know", the columns of a question with several answers, scales and reversed items are made by the code that exists, as for answers given on that computer. What had to be shown is that the answers arrive as they were given: they did, for 500 responses in D56A and 1,000 in D56B, down to the results of seven analyses. Kept since D56B: for every response the way it came (typed here, file, box), the collection, the day of the import and the version of the page; since D56B.1 also the identity, version and fingerprint of the questionnaire that it answered.

### 5.9 Local only, or hosted

Local only stays complete: answering on the researcher's computer, and the form as a file. Hosting is an addition that a study may use, and the program says each time where answers are kept: *on this computer*, or *sealed at …, until they are fetched*.

### 5.10 A web version of SAYVIQ later

The three files are its interface: it would publish the same questionnaire, use the same page and box, and check with the same Python rules. One thing would change, and would have to be said: if a server calculates, a server has to open the responses, and *only the researcher can read them* is no longer true.

## 6. Phases

| | What | Done when |
|---|---|---|
| **D56B** The page, the response file, the import. *Done on 2026-12-30 as an experiment, but for the last test: nobody has answered on a real phone* | rules in a module of their own; page maker; *try it as a respondent* in a browser; form as a file; key of a study with a copy that has to be saved and read back before the first answer; import with a report | random questionnaires give the same in both languages at every run of the tests; 1,000 invented responses are equal to the same answers typed in the program, down to the results of an analysis; each kind of manipulated response is refused; the page passes in three browser engines and by keyboard; the owner has answered on an iPhone and an Android phone with invented answers (*pending;* on an iPhone the file is not expected to work at all); no connection leaves the page |
| **D56C** The study around it | information for participants with versions; codes; withdrawal of one person that reaches the project and marks results calculated with them; how long data are kept, with a reminder; counting small groups | a withdrawn response is in no table, file or backup that the program writes afterwards; a collection cannot open without the information; every promise on the page is one that a test checks |
| **D56D** The box, on this computer and in the tests only | one small service in Python; limits; closing and deletion by itself; a link with its QR code (the first thing that needs a small library or own code); a guide for an institution | the tests of `docs/REMOTE_COLLECTION_SECURITY.md`, section 6, pass; nothing readable in its files, logs and backups; it survives being killed at any moment without losing or doubling a response |
| **Gate** | independent security review, legal review, owner's approval | section 7 of the security document |
| **D56E** A pilot | one institution runs a box for one study, first with invented answers | the institution and the owner say so in writing |
| *later, if wanted* **D56F** | a box run by the owner | an operator, a place in the EU, a contract for processors, support and money: a decision of its own |
| *later, if wanted* **D56G** | the questionnaire as a file for LimeSurvey, and back | names, codes and conditions survive the way there and back in a test |

Each phase is of use alone, and work can stop after each.

## 7. Not planned

An own survey platform with accounts and dashboards; answers in readable form on a server of ours; tracking, cookies, statistics of visitors; incentives and payments; panels of respondents; sending e-mails to participants; a promise of anonymity; real participants in any phase before the gate.

## 8. What only the owner can decide

1. **Whether D56B begins.** *Decided on 2026-12-30: yes.* **Now: whether D56C begins** ([the plan](./REMOTE_COLLECTION_D56C.md)). It needs no service and no money either. *Recommended,* after the owner has tried D56B on Windows and on a phone.
2. **Whether the form as a file becomes a way of its own for researchers,** or stays a step on the way. *Recommended:* yes, for desktop browsers and marked as experimental, after D56C and the part of the gate that concerns it (security and legal review, the owner's approval). Until then it is for trying out with invented answers.
3. **Who runs a box first**: an institution (*recommended*), or the owner. Nothing in D56B to D56D depends on it.
4. **Who advises on the law** before the first real participant: a data protection officer of a university, or a lawyer.

## 9. Sources

Law and guidance: `docs/REMOTE_COLLECTION_SECURITY.md`, section 8. For the comparison in section 3, read on 2026-12-30:

- LimeSurvey takes a questionnaire as a table with question codes: <https://www.limesurvey.org/manual/Tab_Separated_Value_survey_structure/en>. How its conditions would be written there was not looked into; that belongs to D56G
- EUSurvey, the survey system of the European Commission, is published under the EUPL and can be installed by others: <https://github.com/EUSurvey/EUSURVEY>
- Browsers offer encryption in secure contexts only: <https://developer.mozilla.org/en-US/docs/Web/API/Crypto/subtle>, and own measurement
- Sizes and times: own measurement, `docs/measurements/d56/README.md`
