# What was tried for D56A

A throwaway prototype, to find out whether the design of `docs/REMOTE_COLLECTION.md` can work. **It is not part of the program**, is not packaged, listens on this computer only (127.0.0.1) and was never given an answer of a person. 169 lines do the work (`page.mjs`, `rules.mjs`, `seal.mjs`, `make_page.py`, `box.py`); the files beside them test it.

    python docs/measurements/d56/prototype/run.py [axe.min.js]

It needs node with Playwright and the program's own libraries, and takes about 20 seconds. By hand were measured: the sizes of the two web clients, and where a browser allows encryption (a page from this computer's address in its network, over HTTP). Measured on 2026-12-30 with Python 3.12, `cryptography` 50.0.2, node 22 and Chromium, on Linux.

| Question | What came out |
|---|---|
| Can the rules of the program (which question is asked, what is a valid answer) be kept equal in a second language? | 62 lines of JavaScript. 6,000 random questionnaires with 72,000 sets of answers, a third of them valid: the same decision and the same stored answer every time |
| How much does a respondent load? | 21 KB for the page with a questionnaire of 13 questions, 7 KB compressed. The web client of the interface library (Flet 1.1.2) is 5 MB compressed before the first question (3.0 MB of script, 2.1 MB of drawing engine), and Python for the browser (Pyodide 314.0.8) 6.5 MB |
| Does it work on a phone and without a network? | In Chromium's emulation of a phone (412 and 320 pixels wide) and on a desktop, opened as a file, with the network switched off: yes; nothing wider than the screen; ready in less than 0.1 s. **No real phone, no Safari and no Firefox was tried** |
| Is it accessible? | axe-core finds no fault against WCAG 2.2 A and AA on the five screens. That is an automatic check, not a person with a screen reader |
| Can the page send answers somewhere else? | Its content security policy names its one script and style by their hash and forbids every connection (or all but the box). A request to another address was blocked |
| Can the browser seal a response so that only the researcher opens it? | HPKE (RFC 9180) from the functions every browser has, 17 lines; opened by the library the program already ships. 503 of 503 responses. With one byte changed, at each of the 588 places of one response in turn, none opens; nor does one that was sealed for another study |
| Where does the browser allow this? | From a file and over HTTPS (and localhost). **Not** over plain HTTP from an address in the local network: there `crypto.subtle` does not exist |
| Does the whole way keep every answer? | 500 invented respondents, 20 at a time, through a box on this computer: 500 responses opened, checked by the program's own rules, and equal to what was answered, answer by answer. 39 sent twice were counted once |
| What of what should not get in? | Ten kinds were refused, each with its reason: no consent, an unknown question, a code that is not offered, an answer to a question that was not asked, another version, another study, a later format, another identifier inside, random bytes, broken JSON. The box refused what is too large, too small, at another address, or asked for without the secret |
| Can the box read anything? | A search of its files for words of the answers and names of questions finds none. After the import the responses are deleted; after closing nothing is taken |

## What it does not show

- Anything about real phones, slow networks, many people over weeks, or attackers with time.
- That a box is safe on the internet. This one has no TLS, no limits on the number of requests and one secret for everything.
- That two versions of the rules stay equal by themselves. They were equal because random questionnaires compared them; that comparison has to run with every change.

## Three things the prototype taught

1. The stored form of consent is `1`, and the rules accept only `true`. A response file has to carry the answers as they are given, not as they are stored.
2. The program's rule for a number takes everything that Python reads as one (`1_000`, digits of other scripts). The page takes decimal numbers only. The page may be stricter than the program, never the other way round.
3. A response can be made by anybody who has the page: sealing hides it and shows a change on the way, but does not say who wrote it. Only codes given to participants can.
