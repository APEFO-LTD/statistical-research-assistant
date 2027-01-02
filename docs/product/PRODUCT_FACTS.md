# Product facts: what the program is and can do, for the website (D47)

`tools/product_facts.py` writes one JSON file about the program at one commit. The website reads it, compares it with what it shows, and prepares its update (in its own repository: `docs/SYNC.md`). The program does not need it, and the installer does not contain it.

```bash
python tools/product_facts.py --check                     # is the registry right?
```

```bash
python tools/product_facts.py --out product_facts.json    # the facts of the commit that is checked out
```

It refuses to write while changes are not committed, because the file names the commit it describes.

## Where the facts come from

| Part of the file | Read from |
|---|---|
| `product` | `app_identity.py` (name, version, channel of the build), `project_store.SCHEMA_VERSION` |
| `source` | git: repository, commit, date |
| `platforms`, `languages` | `user_settings.LANGUAGES`; the build's signature state |
| `methods` | `workspace_methods.METHODS` (roles, options, titles), with status, limits and evidence from the registry |
| `questionnaires` | `survey_storage.ALLOWED_TYPES`, the templates, the rules, `questionnaire_file.py` |
| `formats` | the lists behind the Open and Save dialogs |
| `handbook` | the articles of the Handbook in each language, the tutorials among them, with a digest of each |
| `documents` | the documents of this repository that the registry names as evidence, with their titles |
| `names` | names shown on screen that a website would repeat: pages, views, question types |
| `scenes` | `tools/workspace_scenarios.py` |
| `journeys` | the journeys through the packaged Windows program (`tools/windows_gui_e2e.py`) |
| `capabilities`, `statuses`, `not_verified`, `independent_validation` | [`capabilities.json`](./capabilities.json), written by hand |

`format` is `sayviq-product-facts`, `format_version` is 1, `made_at` is the moment it was written. A part that is added keeps the version; a part that changes its meaning gets a new one.

## The registry

`capabilities.json` holds what code cannot say of itself: how sure we are.

| Status | Meaning |
|---|---|
| `verified` | Works, and the project compared it with a calculation made elsewhere, or walked through it on the packaged Windows program. This is the project's own check and no independent validation |
| `implemented` | Works and has tests of its own; nothing independent confirms it yet |
| `partial` | Works for a part of what its name promises; the limits say which part is missing |
| `experimental` | Works in tests; how it does in real use is not known |
| `planned` | On the roadmap. There is nothing to use |
| `absent` | Not there and not planned |

- **Every entry names its evidence**: a test, a document or `journey:<name>`. `tests/test_product_facts.py` checks that each is there, that `verified` does not rest on a document alone, that `partial` and `experimental` say their limits, and that every method of the program is listed.
- **A function in the code, or a line in the roadmap, is not an offer.** What the public reads is decided on the website, from a status, by a person.
- **Nothing here says that people confirmed anything.** What no person has checked yet is in `not_verified`.
- **Independent validation stands apart, in `independent_validation`, and is empty.** An entry needs somebody outside the project, a date, the full commit, what was looked at and a document in `review/`; `tests/test_product_facts.py` refuses anything less. No status can stand for it.
- **The public pages show this registry:** the README (every analysis, every part with its status), `docs/KNOWN_LIMITATIONS.md` (every limit) and `CHANGELOG.md` (the notes of the next version, from `release-notes/unreleased.json`). After a change: `python tools/product_facts.py --readme`. A test compares them.
- **What is planned stands in `ROADMAP.md` by the same name.** A test looks for it.
- When a feature, a limit or a status changes, change the registry in the same commit.

## What is not in it

Names of people, addresses, paths, studies, data, keys, download links. A preview installer is unsigned and for testing within the project; the facts say `channel: preview` or `source` and give no link to it. The tool stops if a path or an e-mail address gets among the facts.
