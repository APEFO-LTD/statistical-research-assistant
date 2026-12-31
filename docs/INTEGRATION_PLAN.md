# From the development branch into `main`, and to a first public preview

For the owner and for the independent reviewer. State of 2026-12-31. **Nothing described here has been done to `main`:** nothing is merged, tagged or published by this work. What was tried is said; what was not is said too.

## 1. In short

- **One merge brings everything.** `claude/sai-continuation` (PR #82) contains every open branch of this repository but one, which adds documents only, and it contains `main`.
- **The merge changes nothing that was not checked.** `main` was taken into the branch, so the files that a merge into `main` leaves are exactly the files of the branch. What the hosted checks say about the branch's head they say about `main` after the merge.
- **What is missing is not code:** a person in front of the program on Windows, a few decisions, and one key.
- **A preview can be released only after the merge**, because GitHub starts `release.yml` only when it is on the default branch.

## 2. What lies where

```mermaid
graph BT
  main["main"]
  stack["27 stacked branches, #15 to #71 (Stages 32 to 37)"] --> main
  integration["claude/stage37-integration, #79"] --> stack
  sai["claude/sai-continuation, #82"] --> integration
  main -. "taken in on 2026-12-31 (908940d)" .-> sai
  brand["gemini/sai-product-ux-strategy, #81"] -. "taken in" .-> sai
  review["claude/stage37-review, #72: 3 commits, documents only"] -. "not in" .-> integration
```

| Branch | State |
|---|---|
| `main` | Stage 31 and, since then, the licence and the introduction of the README (`3aa939c`). It has two workflows and no `release.yml`. It is not protected |
| `claude/stage37-integration` (PR #79) | `fb00e61`, 14 of 14 checks. Everything of it is in PR #82 |
| `claude/sai-continuation` (PR #82) | the candidate. The commit with the last full round of checks is named in [`product/sai/IMPLEMENTATION_STATUS.md`](product/sai/IMPLEMENTATION_STATUS.md) (*Tests and CI*) |
| Every other open pull request, #15 to #78 and #81 | each head is an ancestor of the candidate |
| `claude/stage37-review` (PR #72) | three commits of 2026-11-13: a review of Stage 37, options for a licence and notes of a pause. **Not in the candidate.** The licence has been chosen since (MIT), and what the review found was worked on from its text. It merges without a conflict. Recommended: close it without merging and keep the branch as a record; the owner decides |
| `feature/stage23…31`, `fix/…` | squash-merged into `main` in November as #1 to #13 |

Anybody can repeat this:

```bash
git fetch origin '+refs/heads/*:refs/remotes/origin/*'
for b in $(git branch -r --format='%(refname:short)' | grep -v HEAD); do
  echo "$(git rev-list --count origin/claude/sai-continuation..$b) commits outside: $b"
done
```

## 3. Conflicts

| | |
|---|---|
| **In the text of files** | none, for `main` and for `claude/stage37-review` (`git merge-tree --write-tree`) |
| **In what the files say** | the README. Both sides had an introduction, and the one of `main` called everything below it *the earlier version*. The candidate has one README now: the introduction, the manuals and *Review and contribute* as the reviewer wrote them, with links that do not name a branch and so stay right after the merge, and below them what the program is today. Three sentences had to go because they are about two versions side by side. The notes of the earlier stages are in [`HISTORY.md`](HISTORY.md), whole |
| **In the settings of the repository** | the check for updates asked the address that the repository had before it moved. It asks this repository now; no public release had the old one |
| **Later** | when `main` gets another commit before the merge, take `main` into the branch again and run the checks; a clean merge of the README still has to be read by a person |

## 4. What depends on what

1. **The release on the merge:** `release.yml` can be started only from `main`, and it now refuses any other branch and any commit whose checks have not passed.
2. **Updates on a key:** without the secret `SRA_UPDATE_SIGNING_KEY` no release is built (section 7).
3. **A stable version on a certificate.** A preview needs none and is called unsigned everywhere.
4. **The builds on the outside:** the toolkit and Flutter from their releases, packages from PyPI, the OCR engine from MSYS2. Each is locked by its SHA-256, so a file that is taken away stops a build and cannot change it.
5. **The website on the checked commit:** its facts are read from the program at one commit; it is in its own private repository and not published from here.

## 5. What has to be true before the merge

*Automatic* names what the checks of the candidate show. *Open* is what no check can show. The issues stay open until the owner closes them.

| Issue | What it asks for | Automatic | Open |
|---|---|---|---|
| [#80](https://github.com/APEFO-LTD/statistical-research-assistant/issues/80) scales crash, migration window unreadable | no crash in long work with 98 variables, contrast, one corrected installer | both repaired with tests that failed before; the journeys *psychometrics* and *variable-picker*, and *installed-data* for the window that takes over older data | **the owner's own word**, on Windows |
| [#62](https://github.com/APEFO-LTD/statistical-research-assistant/issues/62) release candidate | every journey, installer, update, numbers and three languages from one commit; a person's acceptance beside it | the round of the candidate | **the owner's scenarios 1 to 71** ([`OWNER_ACCEPTANCE.md`](OWNER_ACCEPTANCE.md)) |
| [#14](https://github.com/APEFO-LTD/statistical-research-assistant/issues/14), [#18](https://github.com/APEFO-LTD/statistical-research-assistant/issues/18), [#20](https://github.com/APEFO-LTD/statistical-research-assistant/issues/20), [#31](https://github.com/APEFO-LTD/statistical-research-assistant/issues/31) import of questionnaires | scans, scales in a table, versions kept apart, nothing published unconfirmed | ten journeys with invented documents; real OCR | the owner's own documents, on the owner's computer only |
| [#16](https://github.com/APEFO-LTD/statistical-research-assistant/issues/16), [#17](https://github.com/APEFO-LTD/statistical-research-assistant/issues/17) black window, slow start | a visible window at once | the start is photographed twice a second; four sizes of the display | a computer of a person, Windows 10 and 11 |
| [#19](https://github.com/APEFO-LTD/statistical-research-assistant/issues/19), [#30](https://github.com/APEFO-LTD/statistical-research-assistant/issues/30), [#32](https://github.com/APEFO-LTD/statistical-research-assistant/issues/32), [#68](https://github.com/APEFO-LTD/statistical-research-assistant/issues/68), [#70](https://github.com/APEFO-LTD/statistical-research-assistant/issues/70) the workspace | few decisions, no jump, no lost work | journeys, the harness, pictures | *"Never claim design is approved without user evaluation"* (#19): nobody has evaluated it |
| [#24](https://github.com/APEFO-LTD/statistical-research-assistant/issues/24), [#39](https://github.com/APEFO-LTD/statistical-research-assistant/issues/39), [#40](https://github.com/APEFO-LTD/statistical-research-assistant/issues/40) projects | nothing mixed, nothing lost through an update | journeys *project-a* and *project-b*; update, removal and new installation keep the data | – |
| [#23](https://github.com/APEFO-LTD/statistical-research-assistant/issues/23) size | smaller, without a change of a number | a limit for the size, the numbers inside the package against those from source | – |
| [#41](https://github.com/APEFO-LTD/statistical-research-assistant/issues/41), [#63](https://github.com/APEFO-LTD/statistical-research-assistant/issues/63), [#66](https://github.com/APEFO-LTD/statistical-research-assistant/issues/66) methods, hypotheses | independent numbers, no advice by a p value, a whole study | R and formulas written apart (`validation/`, `review/`), journeys | **a statistician outside the project** |
| [#42](https://github.com/APEFO-LTD/statistical-research-assistant/issues/42), [#67](https://github.com/APEFO-LTD/statistical-research-assistant/issues/67) reports and exchange | files that open elsewhere with the same numbers | the files are read back by other libraries, also by GNU PSPP | Microsoft Word, Excel and IBM SPSS Statistics themselves |
| [#43](https://github.com/APEFO-LTD/statistical-research-assistant/issues/43), [#69](https://github.com/APEFO-LTD/statistical-research-assistant/issues/69) assistant, library | nothing leaves without consent, every answer has its source | simulated providers; the library without a network | a real provider, with the owner's key |
| [#44](https://github.com/APEFO-LTD/statistical-research-assistant/issues/44) installer | one click, no loss, signed before a public release | installed, updated, removed on a clean Windows | **the certificate**, for a stable version |
| [#45](https://github.com/APEFO-LTD/statistical-research-assistant/issues/45) updates | A to B, refusals, rollback | with a key that is made for the check | **the owner's key**, and a first published manifest |
| [#46](https://github.com/APEFO-LTD/statistical-research-assistant/issues/46) display, themes, accessibility | 125 % and 150 % in the real program | `native-dpi` | **a screen reader**; a screen in front of a person |

**The least for the merge,** as this work sees it: the full round of checks on the candidate, the reviewer's integration review, and the owner's word on #80. The other open points do not make `main` worse than it is; they belong to the release (section 7) or later. That is the owner's and the reviewer's to decide.

## 6. The merge, step by step

1. **Freeze.** Name the candidate by its full SHA. From here only repairs go in, and each starts the checks again.
2. **Review** by the independent reviewer, on that SHA.
3. **Accept** by the owner on Windows, with the installer that the checks of that SHA built.
4. **Retarget PR #82 from `claude/stage37-integration` to `main`.** GitHub then runs every check on the merge with `main`. Nothing else changes in the pull request.
5. **Merge with *Create a merge commit*.** Not squash and not rebase: `IMPLEMENTATION_STATUS.md` names the evidence by commit, and both would leave those names pointing nowhere. The merge needs the owner's own word on that day.
6. **Look at `main`:** `git diff origin/main origin/claude/sai-continuation` is empty; **every check runs once more there, on the merge itself** (about 70 minutes). A release can only be made from a commit on `main` that has them all.
7. **Close what is superseded:** the other open pull requests, #15 to #81, with one sentence that names the merge. Their branches stay until the first public preview has been out for a while.
8. **Protect `main`** (a ruleset: changes by pull request only, with the checks). It is not protected today.
9. **The About text and the README** by the reviewer.

**The way back:** `git revert -m 1 <the merge>` gives `main` its old files in one commit. Nothing outside depends on `main` before the first release.

**Why not one pull request after the other:** the stack has 29 steps. Each is contained in the next, none can be released alone, and the checks would run on 29 states that nobody uses.

## 7. The first public preview

A preview is an unsigned *pre-release* on GitHub. It is not built by hand: `release.yml` makes a draft, the owner reads it and publishes it, or does not.

| | |
|---|---|
| **Ready** | the installer and its checks; the workflow, which writes a draft only from `main` and only after passed checks; a **rehearsal** of all of it in every pull request, with a key that is thrown away and without the right to write anything; the page of the release, written from the register, so that it cannot promise more; the list of parts with their licences, and the texts of all of them in the installed program; **a question to the open lists of known weaknesses** about every Python package, OpenSSL and SQLite, on the day itself: one that is known stops the draft, unless a reason is written down (`tools/known_weaknesses.py`). No open list knows the libraries of the OCR engine, which gets only pictures that the program has drawn; **the sources of the OCR engine's libraries under the GPL and the LGPL** as a file of the release; the draft of what is new and what is known to be wrong, in three languages (`release-notes/unreleased.json`) |
| **The owner's** | 1. *The key for updates*, once, on the owner's computer: [`IN_APP_UPDATES.md`](IN_APP_UPDATES.md), *Owner setup*. Never in a chat or a file of the repository. 2. *The version.* Recommended: `1.0.0-preview.300`. It has to be higher than every installer handed out for testing, or those who tested are not offered the update. Each round of checks builds the next one (199 to 201 on 2026-12-31), so look at the last number before you decide. 3. *The name.* The program calls itself SAYVIQ, the installer, its folder and its shortcuts still *Statistical Research Assistant*. A check of SAYVIQ as a trademark is open (D44); a public release under it is hard to take back. 4. *The word to publish* |
| **The reviewer's** | the assessment whether it is ready; the public pages. The product page of the company names 24 procedures of the build of December 22; the program has 33 analyses now |
| **Would be good first** | the owner's scenarios; somebody who has never seen the program and installs it on Windows 11; a screen reader; a way to report a weakness in private (`SECURITY.md` and GitHub's private reports) |
| **Not needed for a preview** | the certificate, a package for a Mac, the statistician's review. The page says that they are missing |

Then:

1. Write `release-notes/<version>.json` from `unreleased.json`, set the version, merge.
2. Wait until the checks of that commit on `main` have passed. One that GitHub had no computer for is cancelled, not passed: run it again ([`CI_COVERAGE.md`](CI_COVERAGE.md), *When a check stops*). Then *Actions → Release (draft) → Run workflow*, on `main`, with the version and *preview*. It stops at once and names every check that is missing, still runs or did not pass.
3. Read the draft. Install its file on a computer that has never seen the program.
4. Publish. A second workflow then tells installed previews of it.
   The product's website, where it is published by then, says on its page *Downloads* that there is nothing to download and that the first public version will be signed. Both sentences change on the same day, or it does not name the preview.
5. **When it is wrong:** take the release back into a draft and publish the next, higher version. The program never installs an older one ([`STAGE368_RELEASE_CHECKLIST.md`](STAGE368_RELEASE_CHECKLIST.md), section 7).

## 8. Risks that remain

| Risk | What limits it | Whose |
|---|---|---|
| Nobody has worked with the whole program on a real Windows computer | 71 written scenarios, invented files for them | the owner |
| A method is right in its numbers and wrong in its advice | the package in `review/`; the page says that no statistician has looked | a statistician |
| The questionnaire as a file is taken for a safe way to collect real answers | it is called a trial in the program, on every page and in the release | the owner; a security specialist and a lawyer before any real use |
| Windows warns before an unsigned installer, and people learn to click it away | the SHA-256 beside it, the words on the page | the owner: a certificate |
| The Latvian and Russian texts mislead | they are called drafts | native readers |
| The key for updates gets lost or known | lost: no update can be offered to those who have the program; known: somebody could offer one of their own | the owner: one copy on paper or in a safe |
| A newer toolkit changes what was checked | the version is locked (Flet 1.1.2). **The preview inside the program (D57, S7) waits for this reason:** it needs Flet 1.2, which came out on 2026-12-24, had three repairs within the next six days, brings another Flutter and changes the lists on every page. It comes after the first preview, with every check and the scenarios again | this work, then the owner |
| A file made to do harm: a PDF, a picture, a project package | current parts, asked about at every release; limits of size, pages and time; a package from somebody else cannot make the program do anything (D64). The part that draws PDFs runs in the program's own process | this work; a security specialist |
| `main` can be changed by a push | – | the owner: a ruleset |

## 9. What was tried for this plan

- Every branch was fetched and compared by ancestry on 2026-12-31. Both merges were tried with `git merge-tree`, without touching a branch.
- `main` was taken into the candidate (`908940d`), and the README of both was made one by hand.
- **After the merge `main` is the tree that was checked.** Because `main` is inside the candidate, `git merge-tree --write-tree origin/main <candidate>` gives the tree of the candidate itself, byte for byte. That holds as long as nobody changes `main`; ask again just before the merge.
- The licence: `LICENSE` in both branches is the same MIT text, and no merge touches it. The 42 Python packages of the program are under permissive licences, one (`certifi`) under the MPL.
- The results of the checks, with their commit, are in [`product/sai/IMPLEMENTATION_STATUS.md`](product/sai/IMPLEMENTATION_STATUS.md). What each of them shows, and that a browser engine is not the program, is in [`CI_COVERAGE.md`](CI_COVERAGE.md).
- **Not tried:** the release itself, a key of the owner, a retargeted pull request, `main` after the merge.

## 10. For the reviewer: where to begin

| To see | Look at, or run |
|---|---|
| what the program claims, and who checked it | [`product/capabilities.json`](product/capabilities.json); `independent_validation` in it is empty and waits for entries such as yours |
| what each hosted check really runs | [`CI_COVERAGE.md`](CI_COVERAGE.md) |
| the last round, commit by commit, with what failed before | [`product/sai/IMPLEMENTATION_STATUS.md`](product/sai/IMPLEMENTATION_STATUS.md), *Tests and CI* |
| the program on Windows and on a Mac in pictures | the artifacts of a round: `windows-gui-e2e` and `windows-installer-evidence` (every step of every journey), `macos-application-evidence` |
| what a release would consist of | the artifact `release-rehearsal`: its page, its list of parts, its manifest |
| whether the numbers are right | `python tools/lab.py regression` (about a minute), [`../validation/README.md`](../validation/README.md); with R and without the program: [`../review/README.md`](../review/README.md) |
| why something is as it is | [`product/sai/IMPLEMENTATION_DECISIONS.md`](product/sai/IMPLEMENTATION_DECISIONS.md), D1 to D65 |

From source, without the hosted checks, in PowerShell or a shell with Python 3.12:

```bash
python -m pip install --require-hashes -r requirements.txt -r requirements-dev.txt
python -m unittest discover -s tests
```

What helps most is what no check can do: install the preview on a computer that has never seen it, work through a study with the Handbook beside it, and write down every place where the program was not understood.
