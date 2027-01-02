# Contributing to SAYVIQ

Thank you for looking at it. You do not have to write code to help. This page says what helps most, how to report something, and what a change needs.

## What helps most now

| If you are | Then |
|---|---|
| **a statistician or a methodologist** | look at the choices in the methods. The package in [`review/`](review/README.md) has the definitions, the data, scripts in R, the expected numbers and 20 questions of judgement. It needs R and not the program |
| **a native speaker of Latvian or Russian** who knows the vocabulary of statistics | read the texts of the program and of the [Handbook](docs/HANDBOOK.md). They are drafts |
| **somebody who uses a screen reader, or only the keyboard** | try a small study and tell us where you were stuck |
| **a student, a researcher or an analyst** | work through a [tutorial](handbook/en/tutorial-first-look.md) and write down every place where you did not understand the program |
| **a person with a phone** | the page for participants has been tried by machines only: [`docs/USABILITY_TRIAL_D57.md`](docs/USABILITY_TRIAL_D57.md) |
| **a developer** | see the [roadmap](ROADMAP.md) and ask in an issue before you begin something large: its scope and its order are the owner's decision |

## Three rules for everything you send

1. **No data of real people.** Not in an issue, not in a picture, not in a test. Make up an example that shows the same thing.
2. **No questionnaire that belongs to somebody**, and no parts of one, unless its licence allows it. The samples and tests here are invented for this reason.
3. **No secrets:** no keys, passwords or private paths. A weakness that could harm people who use the program is reported [in private](SECURITY.md), not in an issue.

## Report a problem

[Open an issue](https://github.com/APEFO-LTD/statistical-research-assistant/issues/new/choose). Three things are needed: what you did, what you expected, and what happened. Add your system and the version (*Help → About SAYVIQ → Copy diagnostics info* copies both, and nothing about your study), or the commit when you run it from source.

**A number that looks wrong** is the most valuable report of all. Please add the other program and its version, its options, and a small invented table on which the two differ.

## Set up the code

Install it as in [From source](docs/INSTALLATION.md#from-source), then add the packages for the tests:

```bash
python -m pip install --require-hashes -r requirements.txt -r requirements-dev.txt
```

One test module, while you work:

```bash
python -m unittest discover -s tests -p "test_documents.py"
```

The laboratory of the methods, about a minute:

```bash
python tools/lab.py regression
```

Everything takes the better part of an hour in one process. You do not have to wait for it: GitHub runs it for a pull request.

```bash
python -m unittest discover -s tests
```

Tests that need R, Tesseract, Node or a browser are skipped when they are not there.

### Where things are

| | |
|---|---|
| `app.py`, `research_app.py`, `workspace_*.py` | the window and its pages (Flet) |
| `*_analysis.py`, `analysis_runs.py`, `workspace_methods.py` | the calculations, without any interface, and the register of the methods |
| `project_store.py`, `survey_storage.py` | projects and questionnaires (SQLite) |
| `scientific_survey_import.py`, `ocr_*.py`, `page_tables.py` | the import of questionnaires |
| `respondent/`, `questionnaire_*.py` | the page for participants (experimental) |
| `handbook/` | the Handbook in three languages; the program and the PDF files read the same text |
| `validation/`, `review/` | comparisons with R and with formulas written apart |
| `docs/` | why things are as they are. Start with [the decisions](docs/product/sai/IMPLEMENTATION_DECISIONS.md) |

## What a change needs

- **A test that fails without it.** An assertion is not made weaker to let a change pass.
- **For a statistical method:** a definition with its source, a reference that is independent of this code (R, or a result that follows by calculation), what happens with missing values, ties and degenerate data, an effect with its interval where there is one, and a Handbook article. The full list is in the [roadmap](ROADMAP.md#p1-and-p2-more-statistics-d68). Automatic agreement is a comparison and no scientific approval.
- **For a text on the screen:** English, Latvian and Russian. If you do not know all of them, write the one you know and say so in the pull request.
- **For what the program can or cannot do:** its line in [`docs/product/capabilities.json`](docs/product/capabilities.json). The README, the known limitations and the release page are written from it:

  ```bash
  python tools/product_facts.py --readme
  ```

- **For a package:** its licence has to fit, and its version and SHA-256 go into the lock ([`docs/STAGE368_BUILD_LOCK.md`](docs/STAGE368_BUILD_LOCK.md)). The program must go on working without a network.
- **Never:** something that sends data without being asked, or words that promise more than was checked.

Documentation, code and commit messages are in English.

## Pull requests

Work on a branch or a fork and open the pull request against `main`. `main` changes only through pull requests. The checks start by themselves; [`docs/CI_COVERAGE.md`](docs/CI_COVERAGE.md) says what each of them shows and what to do when GitHub has no free computer for one. They take a little more than an hour, so please collect small changes of text in one pull request.

By sending a change you agree that it is published under the [MIT License](LICENSE) of the project.

Please be kind and concrete. Disagreement about a method is welcome, with a source.
