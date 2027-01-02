# Security

## Report a weakness in private

Please do not open an issue. Use GitHub's private form: [**Report a vulnerability**](https://github.com/APEFO-LTD/statistical-research-assistant/security/advisories/new) (the tab *Security* of this repository). Only the maintainers see it.

Say what somebody could do with it, the steps with an invented example, and the version or the commit. Never send the data of participants, a key or a password.

This is a small project, and no time for an answer is promised. The answer comes there, a repair is made before the weakness is published, and you are named if you want to be.

## Which versions are looked after

| Version | |
|---|---|
| `main` | yes |
| A published preview | the newest one; older ones are replaced by it and not repaired |
| Installers from the automatic checks, other branches | no: they are for testing within the project |

No version has been published yet.

## What is of interest

- a file from somebody else that makes the program do something: a project package (`.sra`), a questionnaire, a theme, an encrypted answer, a PDF, a Word, Excel or SPSS file;
- anything that leaves the computer without having been shown and allowed;
- the questionnaire as a file for participants and its encryption (experimental);
- the update: signature, versions, the way from GitHub to the installer;
- text in an imported document that the optional assistant would follow as an instruction;
- a key of the assistant or of a questionnaire that can be read by somebody else than its owner.

## What is known

- **No independent security specialist has looked at the program.** Two local reviews of the questionnaire as a file found five faults, which are repaired.
- Installers are not signed. The installer and its SHA-256 come from the page of the release.
- **Projects and backups are not encrypted.** Whoever can read your files can read them.
- The questionnaire as a file for participants is for trying out with invented answers only. What its encryption protects and what it cannot: [`docs/REMOTE_COLLECTION_SECURITY.md`](docs/REMOTE_COLLECTION_SECURITY.md).
- The part that draws PDF pages runs inside the program's own process, not apart from it.
- Automatic checks look too, and replace nobody: GitHub's CodeQL reads the code for every pull request into `main`, and every part of the program is asked about in the open lists of known weaknesses before a release is built ([`tools/known_weaknesses.py`](tools/known_weaknesses.py)).
