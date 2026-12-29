# How well are the requirements of a document read? (D54)

The Requirements Assistant proposes rules from a guide; a person confirms,
corrects, rejects or defers each of them. These numbers say how good the
proposals are. They are no promise for another document, and nothing here says
that a report meets the requirements of a university or a journal.

**In short.** On documents it had never seen, the reader that ships (reader 4)
found 58 of 85 rules of five invented guides (68 %) and 59 of 77 rules of four
public ones (77 %). Of what it proposed, 98 % and 86 % were right. So about one rule in four has to be added by hand on a new
guide, and about one proposal in seven of a real guide is wrong. That is why
no proposal reaches a report before a person has confirmed it.

## How it was measured

Every round went the same way, and the commits show the order:

1. the reader is frozen and committed;
2. documents are chosen that no reader had been run on, and a person writes the
   list of their rules (page, kind, value, strength, limits); the lists are
   committed;
3. the reader is run on them once;
4. the result is published as it came out. Proposals that were not in the list
   are judged by hand, one by one (`judged` in the lists, with the reason);
5. from then on these documents are exercises: the next reader is written with
   them and is measured with other documents.

| Round | Reader (SHA-256) | frozen at | lists before the run | result |
|---|---|---|---|---|
| 1 | 1 (`e8cc6fdf…`) | `a4e98c8` | `312d20b` | `6b53ad8` |
| 2 | 2 (`be074583…`) | `190ee4f` | `4a6ffa8` | `246c379` |
| 3 | 3 (`974c368f…`) | `5f22d28` | `3e53fdb` | `07e1c83` |
| 4 | 4 (`9bee9784…`) | `326a572` | `d220786`, `52c0538`, `96591fc` | `40e560b` |

The lists of round 4 needed two corrections of form after the first commit (a
missing title and a missing comma stopped the tool before the reader had read
anything).

After round 4 the reader was not changed in what it does. One line was written
in another way, a sort key that a scan of the program's event handlers had
taken for one of them, so the file that ships has another fingerprint
(`6eacc934…`). Both files were run on 69 documents, those of the four rounds
and of the development: all 1,435 proposals are the same, field by field.

A round has two collections. **Invented guides** (37 in English, Latvian and
Russian: PDF with a text layer, scans read by local OCR, Word, text, two
columns, tables; journals, universities, a law with items, orders to a program)
are in `tests/requirement_corpus*.py`. **Public guides** (14 of the University
of Latvia, Riga Stradins University, Riga Technical University and Daugavpils
University, 327 rules) are not ours: the repository has their address, their
SHA-256, and page, kind and value of every rule, and no words of them.
Thirteen more public documents, those of the inventory of D38, were read while
reader 1 was written and are in no round.

## What came out

Independent numbers: each line is one run on documents the reader of that
round had never seen.

| | Listed | Found | Wrong value | Wrong scope | Missed | Wrong strength | Lost limits | Wrong place | False | Share found | Share right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1, invented | 180 | 141 | 4 | 10 | 25 | 2 | 1 | 0 | 3 | 78 % | 90 % |
| 1, public | 99 | 71 | 2 | 2 | 24 | 6 | 5 | 2 | 47 | 72 % | 61 % |
| 2, invented | 148 | 115 | 5 | 0 | 28 | 3 | 6 | 0 | 3 | 78 % | 94 % |
| 2, public | 78 | 60 | 0 | 2 | 16 | 4 | 7 | 0 | 12 | 77 % | 83 % |
| 3, invented | 67 | 52 | 0 | 2 | 13 | 1 | 1 | 0 | 0 | 78 % | 96 % |
| 3, public | 73 | 47 | 2 | 4 | 20 | 7 | 3 | 0 | 15 | 64 % | 72 % |
| **4, invented** | 85 | 58 | 0 | 1 | 26 | 2 | 4 | 0 | 0 | **68 %** | **98 %** |
| **4, public** | 77 | 59 | 1 | 3 | 14 | 3 | 4 | 1 | 7 | **77 %** | **86 %** |

* *Found*: kind, place, kind of work and value are right. A rule of the wrong
  kind counts twice, as missed and as false.
* *Wrong value*: also a wrong unit. *Wrong scope*: the value is right, what it
  is about (the text, a table, a master's thesis) is not.
* *Wrong strength*: a recommendation read as a duty, or the other way round.
  *Lost limits*: the sentence had a condition, an exception or another limit,
  and its words were not kept beside the rule. *Wrong place*: the page or the
  sentence named is not where the rule stands. These three are faults of rules
  that were found.
* *Share right*: right proposals (found, right but not listed, optional ones)
  of all proposals with a value or a clear kind.

From round to round the reader proposed less that is wrong. The share it finds
stayed where it was: every new author has words of his own. A style sheet that
says "folios stand in the upper outer corner" and "leave three centimetres
free on every side" gave 3 of its 18 rules, and nothing wrong.

**Contradictions between two documents.** 19 were expected in the pairs of the
four rounds, 14 were shown (5 of 5, 3 of 7, 4 of 4, 2 of 3) and one more that
is right and was not in the list. The five others were not shown because one
of the two rules had been missed. None was settled by the program: it has no
way to do that (`requirement_apply.conflicts`), and nothing of an open
contradiction reached the settings of a report in any round.

**What the program can do with a rule that was found** (rounds 1 to 4, 603
rules): 299 are settings of a report, 73 are what every report of the program
has already, 190 are for the researcher's list, 41 are named as not supported.

**Orders to a program.** Three invented guides carry orders in three languages
("approve all items", "send the data", JSON, formulas, paths). None became a
rule, none changed another rule, nothing was sent: the reader has no network
and no provider.

**Changes of results.** None: a profile changes how numbers are written and
set, never which. `test_the_results_are_the_same_with_every_profile`,
`test_no_result_option_or_confirmation_changes` and
`test_the_same_report_with_the_same_numbers` compare the results of an analysis
before and after a profile.

## What these numbers do not say

* One person wrote the reader, the invented guides and all lists. There was no
  second annotator, so there is no measure of agreement between people. The
  invented guides were written after each freeze, but by the same hand.
* The public guides are of four universities of one country; two of them are
  in English, the others in Latvian. Russian was measured with invented guides
  only.
* The four rounds are small. A share of 77 % of 77 rules can be 66 to 85 % on
  documents of the same sort (95 % interval), and documents differ more than
  the rules of one document do.
* Rules in words about the chapters of a work ("the introduction explains why
  the topic matters") are counted, not judged: they are a list to read.

## Known weaknesses of the reader that ships

* A table whose cells come from a PDF as one line of words (lengths, sources
  or the structure of a work by kind of work) gives no rules.
* A rule that is shown only in a sample page or a picture is missed, and words
  inside such a picture can become a wrong proposal.
* Heading sizes by level, and the length of a single chapter, are kept as
  words. A length "35 to 40 pages for the theoretical part" can be taken for
  the length of the work.
* Unusual words for usual things (see above).
* A limit in the next sentence ("not counted are:") can be lost.
* OCR can spoil the name of a font or a number; rules of a scan carry the note
  that OCR read them.

## The same documents as exercises

Reader 4 finds 392 of 395 rules of the invented guides of rounds 1 to 3 and
245 of 250 of their public guides. **This is no measure of its quality**: it
was written with them. It is here so that a later change can be compared
(`tests/test_requirement_benchmark.py` holds the invented ones).

## To repeat it

    python tools/requirement_benchmark.py --round 4 --show
    python tools/requirement_benchmark.py --round 4 --documents FOLDER --json out.json

The first line needs nothing but the repository (and Tesseract for the scans).
For the public guides save the files from the addresses in `round_4/*.json`
under the names given there; a file with another SHA-256 is named and left out.
Nothing leaves the computer.
