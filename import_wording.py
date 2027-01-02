"""The importer's own texts in the language of the interface (docs D49).

Reading a questionnaire writes notes at its questions, warnings of a form,
problems of a scale and reasons why a file cannot be read. They are written in
English and stay so in the review, where some of them are also looked for by
their words ("Edited manually", "not a shared scale"). The import page says
the same in its own language: each sentence is recognised by its template
here, as the results are in :mod:`result_language` (D35)::

    "Prompt joined from {n:n} wrapped source lines."
        →  "Формулировка собрана из нескольких строк источника: {n}."

What stands in the fields goes over as it is: numbers, codes, and the words of
the document (``{x:own}``). A sentence that is not recognised stays in English
as a whole; nothing is translated in part or guessed at.
``tests/test_import_wording.py`` reads the importer's source and fails when one
of its texts has no translation here.

A value of :data:`SENTENCES` holds the text in Latvian and Russian; with three
texts the first is what the English interface shows, where the importer's own
sentence speaks of what only the program knows ("matrix pdf_text_layer-p1 row
r1") or of the classic interface.

LV/RU drafts: they need a native review before a release
(``docs/product/sai/DRAFT_TEXTS.md``).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
import re

from result_language import LANGUAGES, Wording, _Catalogue, _catalogue

# Kinds of fields beside those of result_language: a list of words, each with
# its translation. ``evidence`` is added from the texts of the interface.
WORDS: dict[str, dict[str, tuple[str, str]]] = {
    "binary": {
        "True / False": ("Patiesi / Nepatiesi", "Верно / Неверно"),
        "Yes / No": ("Jā / Nē", "Да / Нет"),
    },
}
# Where a form documents its answers, as the importer notes it; a table that
# confirms it adds "+matrix".
_EVIDENCE = ("header", "row", "legend", "instruction", "matrix", "item_block",
             "item_block+legend", "item_block+header")

SENTENCES: dict[str, tuple[str, ...]] = {
    # ------------------------------------------------------ notes at a question
    "Shared scale {id:own} ({labels:own}) from {where:evidence} evidence on page {page:n}"
    " — proposed, not verified.": (
        "A shared scale is proposed: {labels} ({where}, page {page}). You have not confirmed "
        "it yet.",
        "Piedāvāta kopīga skala: {labels} ({where}, {page}. lappuse). Tā vēl nav "
        "apstiprināta.",
        "Предложена общая шкала: {labels} ({where}, страница {page}). Вы её ещё не "
        "подтвердили."),
    "Shared scale {id:own} (labels missing) from {where:evidence} evidence on page {page:n}"
    " — proposed, not verified.": (
        "A shared scale without labels is proposed ({where}, page {page}). Enter its labels "
        "in the step for the scale.",
        "Piedāvāta kopīga skala bez etiķetēm ({where}, {page}. lappuse). Ierakstiet etiķetes "
        "skalas solī.",
        "Предложена общая шкала без подписей ({where}, страница {page}). Впишите подписи на "
        "шаге со шкалой."),
    "Linked to matrix {matrix:own} row {row:own}; shared scale {id:own} proposed, not verified.": (
        "Read from a row of a table. A shared scale is proposed; you have not confirmed it yet.",
        "Nolasīts no tabulas rindas. Piedāvāta kopīga skala; tā vēl nav apstiprināta.",
        "Прочитан из строки таблицы. Предложена общая шкала, вы её ещё не подтвердили."),
    "Researcher marked this item as not a shared scale.": (
        "You marked that this item has no shared scale.",
        "Jūs atzīmējāt, ka šim jautājumam nav kopīgas skalas.",
        "Вы отметили, что у этого пункта нет общей шкалы."),
    "Edited manually; verify against source.": (
        "Labots ar roku; salīdziniet ar avotu.",
        "Исправлено вручную; сверьте с источником."),
    "Added by the researcher; compare with the source.": (
        "You added this item; compare it with the source.",
        "Jūs pievienojāt šo jautājumu; salīdziniet to ar avotu.",
        "Вы добавили этот пункт; сверьте его с источником."),
    "The source prints no number at this question.": (
        "The source prints no number at this question.",
        "Avotā pie šī jautājuma nav numura.",
        "В источнике у этого вопроса нет номера."),
    "The source prints no numbers at its {n:n} questions: they were found by the place for the "
    "answer and numbered 1–{last:n} in their order.": (
        "The source prints no numbers. The program found {n} questions by the place left for the "
        "answer and numbered them 1–{last} in their order.",
        "Avotā numuru nav. Programma atrada jautājumus ({n}) pēc atbildei atstātās vietas un "
        "sanumurēja tos secīgi no 1 līdz {last}.",
        "В источнике номеров нет. Программа нашла вопросы ({n}) по месту для ответа и "
        "пронумеровала их по порядку от 1 до {last}."),
    "Check that no question is missing, and compare each one with the source.": (
        "Check that no question is missing, and compare each one with the source.",
        "Pārbaudiet, vai netrūkst neviena jautājuma, un salīdziniet katru ar avotu.",
        "Проверьте, что ни один вопрос не пропущен, и сверьте каждый с источником."),
    "Letter-spacing of the PDF text layer was repaired in {n:n} source line(s) of this item "
    "(whitespace only); the original text is kept in the import review.": (
        "Spaces between letters of the PDF were repaired in the lines of this item ({n}). "
        "Nothing but spaces was changed.",
        "Šī jautājuma rindās ({n}) labotas atstarpes starp PDF burtiem. Mainītas tikai "
        "atstarpes.",
        "В строках этого пункта ({n}) исправлены пробелы между буквами PDF. Изменены только "
        "пробелы."),
    "Binary answers {kind:binary} ({labels:own}) from this item's own row; labels kept as "
    "printed, no codes assigned.": (
        "Two answers, {kind} ({labels}), stand in the row of this item. The labels are kept as "
        "printed; no codes are assigned.",
        "Divas atbildes {kind} ({labels}) ir šī jautājuma rindā. Etiķetes atstātas, kā "
        "iespiestas; kodi nav piešķirti.",
        "Два ответа {kind} ({labels}) стоят в строке этого пункта. Подписи оставлены как "
        "напечатаны; коды не назначены."),
    "Binary answers {kind:binary} ({labels:own}) from the shared header “{header:own}” on page "
    "{page:n}; labels kept as printed, no codes assigned.": (
        "Two answers, {kind} ({labels}), come from the header “{header}” on page {page}. The "
        "labels are kept as printed; no codes are assigned.",
        "Divas atbildes {kind} ({labels}) ir no galvenes “{header}” {page}. lappusē. Etiķetes "
        "atstātas, kā iespiestas; kodi nav piešķirti.",
        "Два ответа {kind} ({labels}) взяты из заголовка «{header}» на странице {page}. Подписи "
        "оставлены как напечатаны; коды не назначены."),
    "The line “{line:own}” under this item was not taken for its text; compare the wording with "
    "the source page.": (
        "The line “{line}” stands under this item and was not taken for its text. Compare the "
        "wording with the source.",
        "Rinda “{line}” ir zem šī jautājuma un nav iekļauta tā tekstā. Salīdziniet formulējumu ar "
        "avotu.",
        "Строка «{line}» стоит под этим пунктом и не взята в его текст. Сверьте формулировку с "
        "источником."),
    "Possible wrapped text omitted: question exceeded limit.": (
        "A part of the text may be missing: the question is longer than 300 characters.",
        "Var trūkt daļas teksta: jautājums ir garāks par 300 rakstzīmēm.",
        "Часть текста может отсутствовать: вопрос длиннее 300 знаков."),
    "Printed answer choices differ: {what:s}.": (
        "Iespiestās atbildes atšķiras: {what}.",
        "Напечатанные ответы отличаются: {what}."),
    "only {n:n} of {size:n} answer choices were found (missing {codes:own})": (
        "atrasto atbilžu skaits: {n} no {size} (trūkst {codes})",
        "найдено ответов: {n} из {size} (нет {codes})"),
    "choice {code:own} reads “{label:own}” (OCR variant of “{target:own}”)": (
        "answer {code} was read by OCR as “{label}” instead of “{target}”",
        "atbildi {code} OCR nolasīja kā “{label}”, nevis “{target}”",
        "ответ {code} OCR прочитал как «{label}» вместо «{target}»"),
    "choice {code:own} reads “{label:own}” instead of “{target:own}”": (
        "answer {code} is “{label}” instead of “{target}”",
        "atbilde {code} ir “{label}”, nevis “{target}”",
        "ответ {code} — «{label}» вместо «{target}»"),
    "choice {code:own} reads “(no label)” instead of “{target:own}”": (
        "answer {code} has no label “{target}”",
        "atbildei {code} nav etiķetes “{target}”",
        "у ответа {code} нет подписи «{target}»"),
    "No item number was recognized before this item; {n:n} was inferred from the order — check "
    "the source.": (
        "Pirms šī jautājuma numurs nav atpazīts; {n} noteikts pēc secības — salīdziniet ar "
        "avotu.",
        "Перед этим пунктом номер не распознан; {n} определён по порядку — сверьте с "
        "источником."),
    "Prompt joined from {n:n} wrapped source lines.": (
        "Formulējums salikts no vairākām avota rindām: {n}.",
        "Формулировка собрана из нескольких строк источника: {n}."),
    "The item number was read as “{read:own}”; it was taken as {n:n} because it continues the "
    "numbered sequence.": (
        "Jautājuma numurs nolasīts kā “{read}”; pieņemts numurs {n}, jo tas turpina numerāciju.",
        "Номер пункта прочитан как «{read}»; принят номер {n}, потому что он продолжает "
        "нумерацию."),
    "OCR read the item number as “{read:own}”; it was taken as {n:n} because it continues the "
    "numbered sequence.": (
        "Jautājuma numuru OCR nolasīja kā “{read}”; pieņemts numurs {n}, jo tas turpina "
        "numerāciju.",
        "Номер пункта OCR прочитал как «{read}»; принят номер {n}, потому что он продолжает "
        "нумерацию."),
    "OCR read “{read:own}” in the number column, which does not continue the numbered sequence; "
    "{n:n} was inferred from the row order.": (
        "Numuru kolonnā OCR nolasīja “{read}”, kas neturpina numerāciju; {n} noteikts pēc rindu "
        "secības.",
        "В столбце номеров OCR прочитал «{read}», это не продолжает нумерацию; {n} определён по "
        "порядку строк."),
    "No readable item number in the number column; {n:n} was inferred from the row order.": (
        "Numuru kolonnā nav salasāma numura; {n} noteikts pēc rindu secības.",
        "В столбце номеров нет разборчивого номера; {n} определён по порядку строк."),
    "Check this number on the source page.": (
        "Pārbaudiet šo numuru avota lappusē.",
        "Проверьте этот номер на странице источника."),
    "OCR read “{read:own}” in the answer columns; these marks were left out of the item "
    "wording.": (
        "Atbilžu kolonnās OCR nolasīja “{read}”; šīs zīmes nav iekļautas formulējumā.",
        "В столбцах ответов OCR прочитал «{read}»; эти знаки не включены в формулировку."),
    "Compare the item with the source page.": (
        "Salīdziniet jautājumu ar avota lappusi.",
        "Сверьте пункт со страницей источника."),
    # ------------------------------------------------------ warnings of a form
    "Shared response scale(s) detected and proposed for the linked questions — NOT verified.": (
        "Shared response scales were found and proposed. They are NOT confirmed.",
        "Atrastas un piedāvātas kopīgas atbilžu skalas. Tās NAV apstiprinātas.",
        "Найдены и предложены общие шкалы ответов. Они НЕ подтверждены."),
    "Confirm each scale in Response scale review before importing; numeric codes and reverse "
    "keys need separate confirmation.": (
        "Confirm each scale in step 2; numeric codes and reverse-keyed items are confirmed "
        "separately.",
        "Katru skalu apstipriniet 2. solī; skaitliskos kodus un apgriezti vērtējamos jautājumus "
        "apstiprina atsevišķi.",
        "Каждую шкалу подтвердите на шаге 2; числовые коды и обратные пункты подтверждаются "
        "отдельно."),
    "Question {n:n} is empty or too long and was not imported.": (
        "Jautājums {n} ir tukšs vai pārāk garš; tas nav importēts.",
        "Пункт {n} пустой или слишком длинный; он не импортирован."),
    "Question {n:n}: the answer “{label:own}” is printed twice; it was taken once.": (
        "Jautājums {n}: atbilde “{label}” ir iespiesta divreiz; tā paņemta vienreiz.",
        "Пункт {n}: ответ «{label}» напечатан дважды; он взят один раз."),
    "Question {n:n} has {count:n} printed answers; the first {most:n} were taken. "
    "Not taken: {labels:own}.": (
        "Jautājumam {n} iespiestu atbilžu: {count}; paņemtas pirmās {most}. Nav paņemtas: {labels}.",
        "У пункта {n} напечатано ответов: {count}; взяты первые {most}. Не взяты: {labels}."),
    "Question {n:n} has only one detected option.": (
        "Jautājumam {n} atrasta tikai viena atbilde.",
        "У пункта {n} найден только один вариант ответа."),
    "Candidate sequence does not begin at item 1.": (
        "The numbering does not begin with item 1.",
        "Numerācija nesākas ar 1. jautājumu.",
        "Нумерация начинается не с пункта 1."),
    "It may be incomplete; verify the source.": (
        "Forma var būt nepilnīga; salīdziniet ar avotu.",
        "Форма может быть неполной; сверьте с источником."),
    "Binary answer columns converted to labelled choices ({what:s}).": (
        "Columns with two answers became choices with labels ({what}).",
        "Kolonnas ar divām atbildēm pārveidotas par izvēlēm ar etiķetēm ({what}).",
        "Столбцы с двумя ответами стали вариантами с подписями ({what})."),
    "{n:n} item(s) {labels:own} from their own rows": (
        "{labels} from the rows of the items: {n}",
        "{labels} no jautājumu rindām: {n}",
        "{labels} из строк пунктов: {n}"),
    "{n:n} item(s) {labels:own} from a shared header": (
        "{labels} from the header: {n}",
        "{labels} no galvenes: {n}",
        "{labels} из заголовка: {n}"),
    "Labels are kept as printed; numeric 1/0 codes, answer keys and reverse scoring are NOT "
    "applied automatically.": (
        "Etiķetes atstātas, kā iespiestas; kodi 1/0, atslēga un apgrieztā vērtēšana automātiski "
        "NETIEK lietoti.",
        "Подписи оставлены как напечатаны; коды 1/0, ключ и обратный подсчёт автоматически НЕ "
        "применяются."),
    "The instructions mention {kind:binary} ({labels:own}) answers, but no answer columns were "
    "found.": (
        "Instrukcijā minētas atbildes {kind} ({labels}), bet atbilžu kolonnas nav atrastas.",
        "В инструкции названы ответы {kind} ({labels}), но столбцы ответов не найдены."),
    "{n:n} item(s) stay text until you review and apply the binary format.": (
        "Items that stay text: {n}. Choose their answers in the editor of the draft.",
        "Jautājumi, kas paliek kā teksts: {n}. To atbildes izvēlieties melnraksta redaktorā.",
        "Пунктов, оставшихся текстом: {n}. Ответы для них выберите в редакторе черновика."),
    "Numeric anchors were found in a mixed or short questionnaire; automatic rating conversion "
    "disabled.": (
        "Numbered answers were found in a mixed or short questionnaire; they were not made a "
        "rating scale.",
        "Jauktā vai īsā anketā atrastas numurētas atbildes; vērtējuma skala no tām nav "
        "izveidota.",
        "В смешанной или короткой анкете найдены ответы с номерами; оценочная шкала из них не "
        "создана."),
    "Candidates must be edited before publishing: {error:t}": (
        "Correct the items before publishing: {error}",
        "Pirms publicēšanas izlabojiet jautājumus: {error}",
        "Исправьте пункты перед публикацией: {error}"),
    "Item number(s) {items:l} missing from the numbered sequence {first:n}–{last:n}; check the "
    "source page.": (
        "Item numbers {items} are missing between {first} and {last}; check the source page.",
        "Numerācijā {first}–{last} trūkst jautājumu: {items}; pārbaudiet avota lappusi.",
        "В нумерации {first}–{last} нет пунктов: {items}; проверьте страницу источника."),
    "Item number(s) {items:own} missing from the numbers of the source; check the source page.": (
        "Items {items} are missing between the numbers of the source; check the source page.",
        "Starp avota numuriem trūkst jautājumu: {items}; pārbaudiet avota lappusi.",
        "Среди номеров источника нет пунктов: {items}; проверьте страницу источника."),
    "The source numbers its items in two levels ({first:own} to {last:own}); they are counted in "
    "their order here, and each keeps the number of the source.": (
        "The source numbers its items in two levels ({first} to {last}). They are counted in "
        "their order here, and each keeps the number that the source prints.",
        "Avotā jautājumi numurēti divos līmeņos ({first} līdz {last}). Šeit tie skaitīti pēc "
        "kārtas, un katram ir saglabāts avota numurs.",
        "В источнике пункты пронумерованы в два уровня (от {first} до {last}). Здесь они "
        "считаются по порядку, и у каждого сохранён номер источника."),
    "The source introduces this item and those after it with “{text:own}”; a name in the "
    "questionnaire has only its beginning.": (
        "The source introduces this item and those after it with “{text}”. The questionnaire "
        "has only its beginning as a name.",
        "Avotā pirms šī un nākamajiem jautājumiem ir teksts “{text}”. Anketas nosaukumā ir tikai "
        "tā sākums.",
        "В источнике перед этим пунктом и следующими стоит «{text}». В названии здесь только "
        "начало этого текста."),
    "Compare it with the source page.": (
        "Salīdziniet to ar avota lappusi.", "Сверьте его со страницей источника."),
    "Review copyright/licensing before reproducing this scale.": (
        "Pirms šīs skalas izmantošanas pārbaudiet autortiesības un licenci.",
        "Перед использованием этой шкалы проверьте авторские права и лицензию."),
    "A conditional instruction was detected.": (
        "Atrasts nosacījums, kam jāatbild uz jautājumu.",
        "Найдено условие, кому отвечать на вопрос."),
    "Its skip logic must be configured manually.": (
        "Set its rule in the draft, under “Logic”.",
        "Iestatiet to melnrakstā, sadaļā “Nosacījumi”.",
        "Настройте его в черновике, в разделе «Условия»."),
    "Item {n:n} was not recognized; check the source page.": (
        "Jautājums {n} nav atpazīts; pārbaudiet avota lappusi.",
        "Пункт {n} не распознан; проверьте страницу источника."),
    "Item(s) {items:l} appear in more than one documented scoring group.": (
        "These items belong to more than one documented subscale: {items}.",
        "Šie jautājumi ir vairākās dokumentētās apakšskalās: {items}.",
        "Эти пункты входят в несколько описанных подшкал: {items}."),
    "Documented scoring is review-only evidence from this document; it is NOT applied.": (
        "The document describes how the form is scored. That is NOT applied.",
        "Dokumentā aprakstīts, kā formu vērtē. Tas NETIEK lietots.",
        "В документе описан подсчёт баллов. Он НЕ применяется."),
    "Editions and translations differ — verify it in the manual.": (
        "Izdevumi un tulkojumi atšķiras — pārbaudiet to rokasgrāmatā.",
        "Издания и переводы различаются — сверьте с руководством."),
    "Word table {table:n} prints no item numbers: its {n:n} statement rows were numbered "
    "1–{last:n} in table order (the header row is not an item).": (
        "Table {table} of the Word document prints no item numbers. Its rows were numbered "
        "1–{last} in their order.",
        "Word dokumenta {table}. tabulā jautājumu numuru nav. Tās rindas numurētas 1–{last} to "
        "secībā.",
        "В таблице {table} документа Word нет номеров пунктов. Её строки пронумерованы "
        "1–{last} по порядку."),
    "The table on page {page:n} prints no item numbers: its {n:n} statement rows were numbered "
    "1–{last:n} in their order (the header row is not an item).": (
        "The table on page {page} prints no item numbers. Its rows were numbered 1–{last} in "
        "their order.",
        "{page}. lappuses tabulā jautājumu numuru nav. Tās rindas numurētas 1–{last} to secībā.",
        "В таблице на странице {page} нет номеров пунктов. Её строки пронумерованы 1–{last} по "
        "порядку."),
    "Check the order against the source.": (
        "Salīdziniet secību ar avotu.", "Сверьте порядок с источником."),
    "Words of the column labels stand divided between two lines of a narrow column; they were "
    "joined.": (
        "A narrow column splits some words of the answer labels between two lines. They were "
        "joined.",
        "Šaurā kolonnā daži atbilžu etiķešu vārdi ir sadalīti divās rindās. Tie ir savienoti.",
        "В узкой колонке некоторые слова в подписях ответов разорваны на две строки. Они "
        "соединены."),
    "Compare the labels with the source page.": (
        "Salīdziniet etiķetes ar avota lappusi.", "Сверьте подписи со страницей источника."),
    "This row is much shorter than the others and has no answers printed; it may be a heading "
    "of the rows under it.": (
        "This row is much shorter than the others, and no answers are printed in it. It may be a "
        "heading of the rows under it.",
        "Šī rinda ir daudz īsāka par citām, un atbilžu tajā nav. Tas var būt nākamo rindu "
        "virsraksts.",
        "Эта строка намного короче других, и ответов в ней нет. Возможно, это заголовок "
        "следующих строк."),
    "The answer columns of this table repeat: it asks more than one question about every "
    "statement.": (
        "The answer columns of this table repeat. The table asks more than one question about "
        "every statement.",
        "Atbilžu kolonnas šajā tabulā atkārtojas. Par katru apgalvojumu tabulā ir vairāki "
        "jautājumi.",
        "Столбцы ответов в этой таблице повторяются. О каждом утверждении таблица задаёт "
        "несколько вопросов."),
    "No scale was proposed.": ("Skala nav piedāvāta.", "Шкала не предложена."),
    "Compare the form with the source page.": (
        "Salīdziniet formu ar avota lappusi.", "Сверьте форму со страницей источника."),
    "Table row {k:n} is a row of sums (“{cells:own}”); it was not counted as an item.": (
        "Row {k} of the table is a total (“{cells}”) and not an item.",
        "Tabulas rinda {k} ir kopsumma (“{cells}”), nevis jautājums.",
        "Строка {k} таблицы – итог («{cells}»), а не пункт."),
    "Table row {k:n} prints no answer cells; it was not counted as an item.": (
        "Row {k} of the table has no answers; it was not counted as an item.",
        "Tabulas rindā {k} atbilžu nav; tā nav skaitīta kā jautājums.",
        "В строке {k} таблицы нет ответов; она не считается пунктом."),
    "The table prints no answers in this row; those of the other rows were taken. Check the "
    "source page.": (
        "The table has no answers in this row. It got those of the other rows; check the source.",
        "Tabulā šajā rindā atbilžu nav. Tai pievienotas pārējo rindu atbildes; pārbaudiet avotā.",
        "В этой строке таблицы нет ответов. Пункт получил ответы других строк; проверьте по "
        "источнику."),
    "Table row {k:n} names the rows under it (“{cells:own}”); it was not counted as an item.": (
        "Row {k} of the table is a heading (“{cells}”) and not an item.",
        "Tabulas rinda {k} ir virsraksts (“{cells}”), nevis jautājums.",
        "Строка {k} таблицы – заголовок («{cells}»), а не пункт."),
    "Table row {k:n} prints different answer cells ({cells:own}).": (
        "Row {k} of the table has other answers ({cells}).",
        "Tabulas rindā {k} ir citas atbildes ({cells}).",
        "В строке {k} таблицы другие ответы ({cells})."),
    "Table rows were rebuilt from OCR word positions on page(s) {pages:l}: {n:n} rows from the "
    "item-number column and the statement column.": (
        "The rows of the scanned table were rebuilt from the positions of its words: {n} rows "
        "(pages: {pages}).",
        "Skenētās tabulas rindas atjaunotas pēc vārdu izvietojuma: {n} (lappuses: {pages}).",
        "Строки отсканированной таблицы собраны по расположению слов: {n} (страницы: {pages})."),
    "Table rows were rebuilt from OCR word positions on page(s) {pages:l}: {n:n} rows from the "
    "item-number column and the statement column; answer tokens printed in {k:n} rows were left "
    "out of the statements by their position and shape.": (
        "The rows of the scanned table were rebuilt from the positions of its words: {n} rows "
        "(pages: {pages}). The answers printed in {k} rows were left out of the wording.",
        "Skenētās tabulas rindas atjaunotas pēc vārdu izvietojuma: {n} (lappuses: {pages}). "
        "Rindas, kuru iespiestās atbildes nav iekļautas formulējumā: {k}.",
        "Строки отсканированной таблицы собраны по расположению слов: {n} (страницы: {pages}). "
        "Строк, чьи напечатанные ответы не включены в формулировку: {k}."),
    "{n:n} wrapped statement(s) were joined from their lines.": (
        "Statements of several lines that were joined: {n}.",
        "No vairākām rindām salikti jautājumi: {n}.",
        "Пунктов, собранных из нескольких строк: {n}."),
    "Item number(s) {items:l} were read through scan artifacts or inferred from the order; each "
    "is flagged “check this number”.": (
        "Item numbers that were hard to read or follow from the order: {items}. Check them on "
        "the source page.",
        "Grūti salasāmi vai pēc secības noteikti jautājumu numuri: {items}. Pārbaudiet tos avota "
        "lappusē.",
        "Номера пунктов, прочитанные с трудом или определённые по порядку: {items}. Проверьте их "
        "на странице источника."),
    "The answer legend {labels:own} read by OCR (page {page:n}) is proposed as this table's "
    "shared response scale — not confirmed; the legend lines are not items.": (
        "The legend {labels}, read by OCR on page {page}, is proposed as the shared scale of "
        "this table. It is not confirmed.",
        "Leģenda {labels}, ko OCR nolasīja {page}. lappusē, piedāvāta kā šīs tabulas kopīgā "
        "skala. Tā nav apstiprināta.",
        "Легенда {labels}, прочитанная OCR на странице {page}, предложена как общая шкала этой "
        "таблицы. Она не подтверждена."),
    "The answer legend {labels:own} read by OCR (page {page:n}, repeated on page(s) {more:l}) is "
    "proposed as this table's shared response scale — not confirmed; the legend lines are not "
    "items.": (
        "The legend {labels}, read by OCR on page {page} and again on {more}, is proposed as the "
        "shared scale of this table. It is not confirmed.",
        "Leģenda {labels}, ko OCR nolasīja {page}. lappusē un vēlreiz lappusēs {more}, piedāvāta "
        "kā šīs tabulas kopīgā skala. Tā nav apstiprināta.",
        "Легенда {labels}, прочитанная OCR на странице {page} и снова на страницах {more}, "
        "предложена как общая шкала этой таблицы. Она не подтверждена."),
    # ------------------------------------------------------ problems of a scale
    "The code legend printed for this instrument ({legend:own}) differs from the answer choices "
    "printed after every item; check which labels the source uses.": (
        "The legend of the codes ({legend}) differs from the answers printed after every item; "
        "check which labels the source uses.",
        "Kodu leģenda ({legend}) atšķiras no atbildēm, kas iespiestas pēc katra jautājuma; "
        "pārbaudiet, kuras etiķetes lietotas avotā.",
        "Легенда кодов ({legend}) отличается от ответов, напечатанных после каждого пункта; "
        "проверьте, какие подписи в источнике."),
    "Printed answer choices differ on item(s) {items:l} ({what:s}); check them on the source page "
    "before confirming.": (
        "The printed answers differ at items {items} ({what}); check them on the source page "
        "before you confirm.",
        "Iespiestās atbildes atšķiras jautājumos {items} ({what}); pirms apstiprināšanas "
        "pārbaudiet tās avota lappusē.",
        "Напечатанные ответы отличаются у пунктов {items} ({what}); перед подтверждением "
        "проверьте их на странице источника."),
    "item {n:n}: {what:t}": (
        "jautājums {n}: {what}", "пункт {n}: {what}"),
    "Printed answer choices differ on item(s) {items:l}; check them on the source page.": (
        "The printed answers differ at items {items}; check them on the source page.",
        "Iespiestās atbildes atšķiras jautājumos {items}; pārbaudiet tās avota lappusē.",
        "Напечатанные ответы отличаются у пунктов {items}; проверьте их на странице источника."),
    "Printed answer cells differ on item(s) {items:l}; check them on the source page.": (
        "The printed answers differ at items {items}; check them on the source page.",
        "Iespiestās atbildes atšķiras jautājumos {items}; pārbaudiet tās avota lappusē.",
        "Напечатанные ответы отличаются у пунктов {items}; проверьте их на странице источника."),
    "Some answer choices have no printed label; enter the labels.": (
        "Dažām atbildēm nav iespiestas etiķetes; ierakstiet tās.",
        "У некоторых ответов нет напечатанной подписи; впишите подписи."),
    "Answer choices were read by OCR; compare every label with the source.": (
        "Atbildes nolasīja OCR; salīdziniet katru etiķeti ar avotu.",
        "Ответы прочитал OCR; сверьте каждую подпись с источником."),
    "Abbreviations {what:own} are not defined in this document; enter the labels.": (
        "Saīsinājumi {what} šajā dokumentā nav paskaidroti; ierakstiet etiķetes.",
        "Сокращения {what} в этом документе не объяснены; впишите подписи."),
    "Column abbreviations {what:own} are not defined in this document; enter the labels.": (
        "Kolonnu saīsinājumi {what} šajā dokumentā nav paskaidroti; ierakstiet etiķetes.",
        "Сокращения столбцов {what} в этом документе не объяснены; впишите подписи."),
    "Answer letters {what:own} are not defined in this document; enter the labels.": (
        "Atbilžu burti {what} šajā dokumentā nav paskaidroti; ierakstiet etiķetes.",
        "Буквы ответов {what} в этом документе не объяснены; впишите подписи."),
    "OCR read the header as “{header:own}”; it was matched to this document's legend "
    "({legend:own}) — verify.": (
        "Galveni OCR nolasīja kā “{header}”; tā saskaņota ar šī dokumenta leģendu ({legend}) — "
        "pārbaudiet.",
        "Заголовок OCR прочитал как «{header}»; он сопоставлен с легендой этого документа "
        "({legend}) — проверьте."),
    "Header label(s) {what:own} may be incomplete (two-line header?); check the source.": (
        "These labels of the header may be incomplete: {what}. Check the source.",
        "Šīs galvenes etiķetes var būt nepilnīgas: {what}. Pārbaudiet avotu.",
        "Эти подписи заголовка могут быть неполными: {what}. Проверьте источник."),
    "Category labels were not printed in a header; enter them.": (
        "The labels of the answers are not printed in a header; enter them.",
        "Atbilžu etiķetes galvenē nav iespiestas; ierakstiet tās.",
        "Подписи ответов в заголовке не напечатаны; впишите их."),
    "Some matrix columns have no printed label; enter them.": (
        "Some columns of the table have no label; enter it.",
        "Dažām tabulas kolonnām nav etiķetes; ierakstiet to.",
        "У некоторых столбцов таблицы нет подписи; впишите её."),
    "Some column headers overlap neighbouring columns; check the labels.": (
        "Dažas kolonnu galvenes sniedzas pāri blakus kolonnām; pārbaudiet etiķetes.",
        "Некоторые заголовки заходят на соседние столбцы; проверьте подписи."),
    "Item {n:n}, {label:own}: could not be read (possibly dropped text)": (
        "Item {n}, {label}: could not be read",
        "Jautājums {n}, {label}: neizdevās nolasīt",
        "Пункт {n}, {label}: прочитать не удалось"),
    "Item {n:n}, {label:own}: shows “{text:own}”": (
        "Jautājums {n}, {label}: ir “{text}”", "Пункт {n}, {label}: стоит «{text}»"),
    "Item {n:n}, column {c:n}: could not be read (possibly dropped text)": (
        "Item {n}, column {c}: could not be read",
        "Jautājums {n}, {c}. kolonna: neizdevās nolasīt",
        "Пункт {n}, столбец {c}: прочитать не удалось"),
    "Item {n:n}, column {c:n}: shows “{text:own}”": (
        "Jautājums {n}, {c}. kolonna: ir “{text}”", "Пункт {n}, столбец {c}: стоит «{text}»"),
    "All answer boxes are blank (expected for an unfilled form).": (
        "Visas atbilžu ailes ir tukšas (neaizpildītai formai tā arī jābūt).",
        "Все клетки ответов пусты (для незаполненной формы так и должно быть)."),
    "Matrix columns ({labels:own}) differ from the header text; check which labels the source "
    "uses.": (
        "The columns of the table ({labels}) differ from the text of the header; check which "
        "labels the source uses.",
        "Tabulas kolonnas ({labels}) atšķiras no galvenes teksta; pārbaudiet, kuras etiķetes "
        "lietotas avotā.",
        "Столбцы таблицы ({labels}) отличаются от текста заголовка; проверьте, какие подписи в "
        "источнике."),
    "The instruction lists {n:n} answer options but the table has {size:n} answer columns; check "
    "the source.": (
        "Instrukcijā atbilžu skaits ir {n}, bet tabulā atbilžu kolonnu skaits ir {size}; "
        "pārbaudiet avotu.",
        "В инструкции ответов: {n}, а столбцов ответов в таблице: {size}; проверьте источник."),
    "The instruction ({said:own}) names other answer options than the table header "
    "({labels:own}); check which the form uses.": (
        "Instrukcijā ({said}) ir citas atbildes nekā tabulas galvenē ({labels}); pārbaudiet, "
        "kuras lieto forma.",
        "В инструкции ({said}) другие ответы, чем в заголовке таблицы ({labels}); проверьте, "
        "какие использует форма."),
    "The table cells print the codes {codes:own} but the instruction numbers the options "
    "{said:own}; check the source.": (
        "Tabulas šūnās ir kodi {codes}, bet instrukcijā atbildes numurētas {said}; pārbaudiet "
        "avotu.",
        "В клетках таблицы коды {codes}, а в инструкции ответы пронумерованы {said}; проверьте "
        "источник."),
    "The answer legend was read by OCR; compare every label with the source page.": (
        "Atbilžu leģendu nolasīja OCR; salīdziniet katru etiķeti ar avota lappusi.",
        "Легенду ответов прочитал OCR; сверьте каждую подпись со страницей источника."),
    "The legend on page {page:n} reads differently ({labels:own}); check which one the form "
    "uses.": (
        "Leģenda {page}. lappusē ir citāda ({labels}); pārbaudiet, kuru lieto forma.",
        "Легенда на странице {page} другая ({labels}); проверьте, какую использует форма."),
    "Most rows print the answer codes {codes:own} but the legend lists {said:own}; check the "
    "source.": (
        "Vairumā rindu ir kodi {codes}, bet leģendā ir {said}; pārbaudiet avotu.",
        "В большинстве строк коды {codes}, а в легенде {said}; проверьте источник."),
    "A shared scale needs 2–11 categories.": (
        "A shared scale needs 2 to 11 answers.",
        "Kopīgai skalai vajadzīgas 2 līdz 11 atbildes.",
        "Общей шкале нужно от 2 до 11 ответов."),
    "Every category needs a label.": (
        "Every answer needs a label.",
        "Katrai atbildei vajadzīga etiķete.", "Каждому ответу нужна подпись."),
    "Category labels are only numbers; enter the documented wording.": (
        "The labels are only numbers; enter the words of the source.",
        "Etiķetes ir tikai skaitļi; ierakstiet avota vārdus.",
        "Подписи состоят только из чисел; впишите слова источника."),
    "Abbreviations are not defined in this document; enter the labels.": (
        "Saīsinājumi šajā dokumentā nav paskaidroti; ierakstiet etiķetes.",
        "Сокращения в этом документе не объяснены; впишите подписи."),
    "Category labels must be distinct.": (
        "Two answers have the same label.",
        "Divām atbildēm ir viena un tā pati etiķete.", "У двух ответов одинаковая подпись."),
    # ------------------------------------------ what a review of a scale refuses
    "Numeric code “{code:own}” must be an integer such as 1 or 0.": (
        "Kodam “{code}” jābūt veselam skaitlim, piemēram, 1 vai 0.",
        "Код «{code}» должен быть целым числом, например 1 или 0."),
    "Select a detected response scale.": (
        "Izvēlieties atrastu atbilžu skalu.", "Выберите найденную шкалу ответов."),
    "Keep one label per category.": (
        "Every answer needs one label.",
        "Katrai atbildei vajadzīga viena etiķete.", "Каждому ответу нужна одна подпись."),
    "Keep one code field per category.": (
        "Every answer needs one code.",
        "Katrai atbildei vajadzīgs viens kods.", "Каждому ответу нужен один код."),
    "Reverse-keyed items must be questions on this scale.": (
        "Apgriezti vērtējamiem jautājumiem jābūt šajā skalā.",
        "Обратные пункты должны относиться к этой шкале."),
    "Confirm numeric coding before reverse scoring.": (
        "Vispirms apstipriniet skaitliskos kodus, tad apgriezti vērtējamos jautājumus.",
        "Сначала подтвердите числовые коды, затем обратные пункты."),
    "Confirm the scale structure before numeric coding.": (
        "Vispirms apstipriniet skalas struktūru un etiķetes, tad kodus.",
        "Сначала подтвердите структуру и подписи шкалы, затем коды."),
    "Enter a numeric code for every category (as printed in the source).": (
        "Enter a code for every answer, as printed in the source.",
        "Ierakstiet kodu katrai atbildei, kā iespiests avotā.",
        "Впишите код для каждого ответа, как напечатано в источнике."),
    "Numeric codes must be unique.": (
        "Two answers have the same code.",
        "Divām atbildēm ir viens un tas pats kods.", "У двух ответов одинаковый код."),
    "List the reverse-keyed items documented in the source.": (
        "Ierakstiet apgriezti vērtējamos jautājumus, kas norādīti avotā.",
        "Впишите обратные пункты, указанные в источнике."),
    "This scale has no linked questions.": (
        "Šai skalai nav saistītu jautājumu.", "С этой шкалой не связан ни один пункт."),
    "The number of an item is 1 to 999.": (
        "Enter the number of the item: a whole number from 1 to 999.",
        "Ierakstiet jautājuma numuru: veselu skaitli no 1 līdz 999.",
        "Впишите номер пункта: целое число от 1 до 999."),
    "Item {n:n} is there already.": (
        "Item {n} is in the list already.",
        "Jautājums {n} sarakstā jau ir.",
        "Пункт {n} в списке уже есть."),
    "Only an item that was read can be left out like this.": (
        "Only an item that was read from the document can be left out like this.",
        "Tā var neiekļaut tikai jautājumu, kas nolasīts no dokumenta.",
        "Так можно убрать только пункт, прочитанный из документа."),
    "Only an item that was taken out can be put back.": (
        "This line is in the questionnaire already.",
        "Šī rinda jau ir anketā.", "Эта строка уже в анкете."),
    "A form keeps at least one item.": (
        "This is the last item of the form. If it is no questionnaire, choose another form or "
        "discard the review.",
        "Šis ir formas pēdējais jautājums. Ja tā nav anketa, izvēlieties citu formu vai atmetiet "
        "šo pārbaudi.",
        "Это последний пункт формы. Если это не анкета, выберите другую форму или удалите эту "
        "проверку."),
    "Item {n:own} is there already.": (
        "Item {n} is in the list already.",
        "Jautājums {n} sarakstā jau ir.",
        "Пункт {n} в списке уже есть."),
    "No item of this form has the number {n:own}.": (
        "No item of this form has the number {n}.",
        "Šajā formā nav jautājuma ar numuru {n}.",
        "В этой форме нет пункта с номером {n}."),
    "This question is there already.": (
        "This question is in the list already.",
        "Šis jautājums sarakstā jau ir.",
        "Этот вопрос в списке уже есть."),
    "Only a line of the document can be taken as a question.": (
        "Only a line of the document can be taken as a question.",
        "Kā jautājumu var ņemt tikai dokumenta rindu.",
        "Взять как вопрос можно только строку документа."),
    "Only an item that you added can be taken out.": (
        "Izņemt var tikai jautājumu, ko pievienojāt jūs.",
        "Убрать можно только пункт, который добавили вы."),
    # --------------------------------------------- what the questionnaire refuses
    "Question {key:own} needs a prompt of 2–300 characters.": (
        "The wording needs 2 to 300 characters.",
        "Formulējumam jābūt no 2 līdz 300 rakstzīmēm.",
        "Формулировка должна содержать от 2 до 300 знаков."),
    "Choice questions need 2–12 options.": (
        "Jautājumam ar izvēlēm vajadzīgas 2 līdz 12 atbildes.",
        "Вопросу с выбором нужно от 2 до 12 вариантов."),
    "Choice labels must be 1–120 characters.": (
        "A label needs 1 to 120 characters.",
        "Etiķetei jābūt no 1 līdz 120 rakstzīmēm.",
        "Подпись должна содержать от 1 до 120 знаков."),
    "Choice options must be unique.": (
        "Two answers are the same.", "Divas atbildes ir vienādas.", "Два ответа одинаковы."),
    "Custom rating scales need 2–11 labeled values.": (
        "Vērtējuma skalai vajadzīgas 2 līdz 11 atbildes ar etiķetēm.",
        "Оценочной шкале нужно от 2 до 11 ответов с подписями."),
    "Rating codes must be unique integers from -100 to 100.": (
        "The codes must be different whole numbers from −100 to 100.",
        "Kodiem jābūt atšķirīgiem veseliem skaitļiem no −100 līdz 100.",
        "Коды должны быть разными целыми числами от −100 до 100."),
    "Value labels must be 1–100 characters.": (
        "A label of a rating needs 1 to 100 characters.",
        "Vērtējuma etiķetei jābūt no 1 līdz 100 rakstzīmēm.",
        "Подпись оценки должна содержать от 1 до 100 знаков."),
    "Numeric scale value labels must be distinct.": (
        "Two answers of the scale have the same label.",
        "Divām skalas atbildēm ir viena un tā pati etiķete.",
        "У двух ответов шкалы одинаковая подпись."),
    "Create between 1 and 200 questions.": (
        "A questionnaire has 1 to 200 questions.",
        "Anketā ir no 1 līdz 200 jautājumiem.", "В анкете от 1 до 200 вопросов."),
    "Item {items:l} is missing from the numbered sequence {first:n}–{last:n}. Check the source "
    "page, add the item(s) or confirm that the source omits them before importing.": (
        "Item {items} is missing in the numbering {first}–{last}. Check the source: if the item "
        "is there, add it; if not, confirm the item count.",
        "Numerācijā {first}–{last} trūkst jautājuma {items}. Pārbaudiet avotu: ja jautājums tur "
        "ir, pievienojiet to; ja nav, apstipriniet jautājumu skaitu.",
        "В нумерации {first}–{last} нет пункта {items}. Сверьтесь с источником: если пункт там "
        "есть, добавьте его; если нет, подтвердите число пунктов."),
    "Item {items:l} are missing from the numbered sequence {first:n}–{last:n}. Check the source "
    "page, add the item(s) or confirm that the source omits them before importing.": (
        "Items {items} are missing in the numbering {first}–{last}. Check the source: if the items "
        "are there, add them; if not, confirm the item count.",
        "Numerācijā {first}–{last} trūkst jautājumu {items}. Pārbaudiet avotu: ja jautājumi tur "
        "ir, pievienojiet tos; ja nav, apstipriniet jautājumu skaitu.",
        "В нумерации {first}–{last} нет пунктов {items}. Сверьтесь с источником: если пункты там "
        "есть, добавьте их; если нет, подтвердите число пунктов."),
    "Item {items:own} is missing from the numbers of the source. Check the source "
    "page, add the item(s) or confirm that the source omits them before importing.": (
        "Item {items} is missing between the numbers of the source. Check the source: if the "
        "item is there, add it; if not, confirm the item count.",
        "Starp avota numuriem trūkst jautājuma {items}. Pārbaudiet avotu: ja jautājums tur ir, "
        "pievienojiet to; ja nav, apstipriniet jautājumu skaitu.",
        "Среди номеров источника нет пункта {items}. Сверьтесь с источником: если пункт там "
        "есть, добавьте его; если нет, подтвердите число пунктов."),
    "Item {items:own} are missing from the numbers of the source. Check the source "
    "page, add the item(s) or confirm that the source omits them before importing.": (
        "Items {items} are missing between the numbers of the source. Check the source: if the "
        "items are there, add them; if not, confirm the item count.",
        "Starp avota numuriem trūkst jautājumu {items}. Pārbaudiet avotu: ja jautājumi tur ir, "
        "pievienojiet tos; ja nav, apstipriniet jautājumu skaitu.",
        "Среди номеров источника нет пунктов {items}. Сверьтесь с источником: если пункты там "
        "есть, добавьте их; если нет, подтвердите число пунктов."),
    # --------------------------------------------------- why a file is not read
    "Failed to load document (PDFium: Data format error).": (
        "the file is damaged or is not a PDF.",
        "fails ir bojāts vai nav PDF.", "файл повреждён, или это не PDF."),
    "Failed to load document (PDFium: Incorrect password error).": (
        "the PDF is protected by a password. Save a copy without the password and open the copy.",
        "PDF ir aizsargāts ar paroli. Saglabājiet kopiju bez paroles un atveriet to.",
        "PDF защищён паролем. Сохраните копию без пароля и откройте её."),
    "Failed to load document (PDFium: {why:own}).": (
        "the PDF could not be opened ({why}).",
        "PDF neizdevās atvērt ({why}).", "PDF не удалось открыть ({why})."),
    "Password-protected PDF cannot be imported.": (
        "the PDF is protected by a password. Save a copy without the password and open the copy.",
        "PDF ir aizsargāts ar paroli. Saglabājiet kopiju bez paroles un atveriet to.",
        "PDF защищён паролем. Сохраните копию без пароля и откройте её."),
    "File is not a zip file": (
        "the file is damaged or is not a Word document (.docx).",
        "fails ir bojāts vai nav Word dokuments (.docx).",
        "файл повреждён, или это не документ Word (.docx)."),
    "There is no item named '{part:own}' in the archive": (
        "the file is damaged or is not a Word document (.docx).",
        "fails ir bojāts vai nav Word dokuments (.docx).",
        "файл повреждён, или это не документ Word (.docx)."),
    "Maximum {what:own} reached: {n:n} > {most:n}.": (
        "a part of the file asks for more memory than the program allows; the file may be "
        "damaged.",
        "kāda faila daļa prasa vairāk atmiņas, nekā programma atļauj; fails var būt bojāts.",
        "часть файла требует больше памяти, чем разрешает программа; файл может быть "
        "повреждён."),
    "Choose a DOCX, DOC or PDF document.": (
        "choose a PDF or a Word document.",
        "izvēlieties PDF vai Word dokumentu.", "выберите документ PDF или Word."),
    "No readable file bytes or file over 20 MB.": (
        "the file is empty, or larger than 20 MB.",
        "fails ir tukšs vai lielāks par 20 MB.", "файл пуст или больше 20 МБ."),
    "PDF is empty or over the 20 MB limit.": (
        "the file is empty, or larger than 20 MB.",
        "fails ir tukšs vai lielāks par 20 MB.", "файл пуст или больше 20 МБ."),
    "Source must be nonempty and at most 20 MB.": (
        "the file is empty, or larger than 20 MB.",
        "fails ir tukšs vai lielāks par 20 MB.", "файл пуст или больше 20 МБ."),
    "PDF exceeds the 80-page review limit.": (
        "the PDF has more than 80 pages.",
        "PDF ir vairāk nekā 80 lappušu.", "в PDF больше 80 страниц."),
    "PDF exceeds the 80-page limit.": (
        "the PDF has more than 80 pages.",
        "PDF ir vairāk nekā 80 lappušu.", "в PDF больше 80 страниц."),
    "Invalid PDF page size.": (
        "a page of the PDF has no usable size.",
        "kādai PDF lappusei nav derīga izmēra.", "у страницы PDF нет пригодного размера."),
    "Cannot render this oversized page.": (
        "a page of the PDF is too large to be shown.",
        "PDF lappuse ir pārāk liela, lai to parādītu.",
        "страница PDF слишком большая, чтобы её показать."),
    "Rendered page exceeds the image size limit.": (
        "a page of the PDF is too large to be shown.",
        "PDF lappuse ir pārāk liela, lai to parādītu.",
        "страница PDF слишком большая, чтобы её показать."),
    "Unsupported Word document.": (
        "this is not a Word document that can be read.",
        "tas nav nolasāms Word dokuments.", "это не тот документ Word, который можно прочитать."),
    "Word file exceeds the import size limit.": (
        "the Word document unpacks to more than the program reads.",
        "Word dokuments izpakots ir lielāks, nekā programma nolasa.",
        "распакованный документ Word больше, чем читает программа."),
    "Word document has no visible paragraphs or table cells.": (
        "the Word document has no text.",
        "Word dokumentā nav teksta.", "в документе Word нет текста."),
    "Word document exceeds 80 visual preview segments.": (
        "the Word document is too long.",
        "Word dokuments ir pārāk garš.", "документ Word слишком длинный."),
    "Document has too many text lines.": (
        "the document has too many lines.",
        "dokumentā ir pārāk daudz rindu.", "в документе слишком много строк."),
    "Document text exceeds safety limit.": (
        "the document has too much text.",
        "dokumentā ir pārāk daudz teksta.", "в документе слишком много текста."),
    "One instrument exceeds the 200-item limit.": (
        "a form of the document has more than 200 items.",
        "kādai dokumenta formai ir vairāk nekā 200 jautājumu.",
        "в одной из форм документа больше 200 пунктов."),
    "Legacy Word .doc files cannot be read on this computer.": (
        "older Word files (.doc) cannot be read on this computer.",
        "vecākus Word failus (.doc) šajā datorā nevar nolasīt.",
        "старые файлы Word (.doc) на этом компьютере прочитать нельзя."),
    "This legacy Word .doc file could not be converted on this computer.": (
        "this older Word file (.doc) could not be converted on this computer.",
        "šo vecāko Word failu (.doc) šajā datorā neizdevās pārveidot.",
        "этот старый файл Word (.doc) не удалось преобразовать на этом компьютере."),
    "Open the file in Word or LibreOffice and save it as .docx or PDF, then import that file.": (
        "Atveriet failu programmā Word vai LibreOffice, saglabājiet to kā .docx vai PDF un "
        "importējiet to.",
        "Откройте файл в Word или LibreOffice, сохраните его как .docx или PDF и импортируйте "
        "его."),
    # ------------------------------------------------- why a scan is not read
    "Cannot OCR an encrypted PDF.": (
        "the PDF is protected by a password.",
        "PDF ir aizsargāts ar paroli.", "PDF защищён паролем."),
    "Choose an installed OCR language.": (
        "the language data for this OCR is not installed.",
        "šīs valodas dati OCR nav instalēti.", "данные этого языка для OCR не установлены."),
    "OCR was cancelled.": ("OCR ir atcelta.", "распознавание отменено."),
    "No results were applied.": ("Nekas nav mainīts.", "Ничего не изменено."),
    "Local OCR exceeded its time limit.": (
        "OCR took longer than the time allowed.",
        "OCR ilga pārāk ilgi.", "распознавание заняло слишком много времени."),
    "Local OCR output exceeded the safety limit.": (
        "OCR gave more text than one page can hold.",
        "OCR deva vairāk teksta, nekā lappusē var būt.",
        "OCR выдал больше текста, чем бывает на одной странице."),
    "OCR input image exceeds the limit.": (
        "the picture of the page is too large.",
        "lappuses attēls ir pārāk liels.", "изображение страницы слишком большое."),
    "OCR layout output exceeds the safety limit.": (
        "OCR gave more text than one page can hold.",
        "OCR deva vairāk teksta, nekā lappusē var būt.",
        "OCR выдал больше текста, чем бывает на одной странице."),
    "Tesseract did not return TSV layout data.": (
        "OCR gave no usable result.",
        "OCR nedeva izmantojamu rezultātu.", "OCR не дал пригодного результата."),
    "Unexpected Tesseract TSV columns.": (
        "OCR gave no usable result.",
        "OCR nedeva izmantojamu rezultātu.", "OCR не дал пригодного результата."),
    "OCR layout is missing page dimensions.": (
        "OCR gave no usable result.",
        "OCR nedeva izmantojamu rezultātu.", "OCR не дал пригодного результата."),
    "OCR found no characters on this page.": (
        "OCR found no text on this page.",
        "OCR šajā lappusē neatrada tekstu.", "OCR не нашёл текста на этой странице."),
    "OCR found no selectable characters on this page.": (
        "OCR found no text on this page.",
        "OCR šajā lappusē neatrada tekstu.", "OCR не нашёл текста на этой странице."),
    "Try a clearer scan, another rotation or edit the questionnaire manually.": (
        "Try a clearer or turned scan, or write the questions by hand.",
        "Mēģiniet skaidrāku vai pagrieztu skenējumu vai ierakstiet jautājumus ar roku.",
        "Попробуйте более чёткий или повёрнутый скан или впишите вопросы вручную."),
    "Try a clearer scan or edit the questionnaire manually.": (
        "Try a clearer scan, or write the questions by hand.",
        "Mēģiniet skaidrāku skenējumu vai ierakstiet jautājumus ar roku.",
        "Попробуйте более чёткий скан или впишите вопросы вручную."),
    "Local OCR is disabled by SRA_DISABLE_OCR.": (
        "OCR is switched off on this computer (SRA_DISABLE_OCR).",
        "OCR šajā datorā ir izslēgta (SRA_DISABLE_OCR).",
        "OCR на этом компьютере выключен (SRA_DISABLE_OCR)."),
    "TESSERACT_CMD is set but does not point to an executable: {path:own} Alternatively select a "
    "document with a text layer.": (
        "TESSERACT_CMD does not lead to a program: {path}. Or choose a document whose text can be "
        "selected.",
        "TESSERACT_CMD nenorāda uz programmu: {path}. Vai izvēlieties dokumentu, kura tekstu var "
        "atlasīt.",
        "TESSERACT_CMD не указывает на программу: {path}. Или выберите документ, текст которого "
        "можно выделить."),
    "Local Tesseract OCR is not installed.": (
        "OCR is not installed.", "OCR nav instalēta.", "OCR не установлен."),
    "The Windows desktop package includes it; for a source checkout install Tesseract with the "
    "eng, lav and rus language packs or set TESSERACT_CMD.": (
        "The Windows program includes it; elsewhere install Tesseract with the language data "
        "eng, lav and rus.",
        "Windows programmā tā ir iekļauta; citur instalējiet Tesseract ar valodu datiem eng, lav "
        "un rus.",
        "В программе для Windows он есть; в других случаях установите Tesseract с языковыми "
        "данными eng, lav и rus."),
    "Alternatively select a document with a text layer.": (
        "Or choose a document whose text can be selected.",
        "Vai izvēlieties dokumentu, kura tekstu var atlasīt.",
        "Или выберите документ, текст которого можно выделить."),
    "The OCR engine could not start.": (
        "OCR could not start.", "OCR neizdevās palaist.", "OCR не удалось запустить."),
    "A bundled DLL may be missing or blocked: {why:own}": (
        "A file of the program may be missing or blocked: {why}",
        "Kāds programmas fails var trūkt vai būt bloķēts: {why}",
        "Возможно, файл программы отсутствует или заблокирован: {why}"),
    "Local OCR failed.": ("OCR did not work.", "OCR neizdevās.", "OCR не сработал."),
    "Confirm the Tesseract path and installed language packs. {said:own}": (
        "Check that its language data is installed. OCR says: {said}",
        "Pārbaudiet, vai ir instalēti valodu dati. OCR ziņo: {said}",
        "Проверьте, установлены ли языковые данные. OCR сообщает: {said}"),
    "Confirm the Tesseract path and installed language packs.": (
        "Check that its language data is installed.",
        "Pārbaudiet, vai ir instalēti valodu dati.",
        "Проверьте, установлены ли языковые данные."),
    # ----------------------------------------- the picture of a Word document
    "WORD STRUCTURE · segment {n:n}/{total:n} — not original page layout": (
        "The text of the Word document, part {n} of {total}. Its pages look different.",
        "Word dokumenta teksts, {n}. daļa no {total}. Dokumenta lappuses izskatās citādi.",
        "Текст документа Word, часть {n} из {total}. Страницы документа выглядят иначе."),
    "Use the segment selector for more source text.": (
        "The arrows beside the page number show the other parts.",
        "Citas daļas rāda bultiņas pie lappuses numura.",
        "Другие части показывают стрелки у номера страницы."),
    # -------------------------- the section of a draft whose source names none
    "Imported questions": ("Importētie jautājumi", "Импортированные вопросы"),
}

# What the importer adds to the name of a form it knows, or to the second form
# without a name in one file. Any other title is the document's own.
TITLES: dict[str, tuple[str, str]] = {
    "{title:own} — version unverified": (
        "{title} — versija nav pārbaudīta", "{title} — версия не проверена"),
    "{title:own} — short questionnaire (version unverified)": (
        "{title} — īsā forma (versija nav pārbaudīta)",
        "{title} — краткая форма (версия не проверена)"),
    "{title:own} — original": (
        "{title} — sākotnējā versija", "{title} — первоначальная версия"),
    "{title:own} — part {n:n}": ("{title} — {n}. daļa", "{title} — часть {n}"),
}


@lru_cache(maxsize=None)
def _phrases(language: str) -> _Catalogue:
    index = LANGUAGES.index(language)
    words = {kind: {word: (word, *texts)[index] for word, texts in rows.items()}
             for kind, rows in WORDS.items()}
    words["evidence"] = {evidence: evidence_text(language, evidence)
                         for first in _EVIDENCE for evidence in (first, first + "+matrix")}
    return _catalogue(((source, texts[index - 3] if index or len(texts) == 3 else source)
                       for source, texts in SENTENCES.items()), words)


@lru_cache(maxsize=None)
def _titles(language: str) -> _Catalogue:
    index = LANGUAGES.index(language)
    return _catalogue(((source, (source, *texts)[index]) for source, texts in TITLES.items()), {})


def evidence_text(language: str, evidence: str) -> str:
    """Where a form documents its answer options ("instruction before the
    table"); the engine's evidence kinds may be joined ("header+matrix")."""
    from workspace_text import T, t

    return " + ".join(t(language, f"imp.evidence.{part}") if f"imp.evidence.{part}" in T
                      else part for part in str(evidence or "").split("+") if part)


def message(error) -> str:
    """What an exception says (a ``KeyError`` puts its text in quotes)."""
    text = error.args[0] if isinstance(error, KeyError) and error.args else error
    return " ".join(str(text).split())


class ImportWording(Wording):
    """The importer's texts in one language of the interface. Call it with a
    note, a warning or a problem; :meth:`reason` and :meth:`unread` take what
    went wrong, :meth:`title` the name of a form."""

    def _sentence_catalogue(self) -> _Catalogue:
        return _phrases(self.language)

    def _written(self, line: str, heads: tuple[str, ...]) -> tuple[str, tuple[str, ...]]:
        """A line of the importer is a text; it is never the row of a table."""
        return self._sentences(line) if line.strip() else line, ()

    def reason(self, error) -> str:
        """Why something was refused, for a place after a colon or in
        brackets: no full stop where the message had lost its own."""
        text = message(error)
        if self._text(text) is None and not text.endswith((".", "!", "?")):
            whole = self._text(text + ".")
            if whole is not None:
                return whole.removesuffix(".")
        return self(text)

    def unread(self, error: BaseException) -> str:
        """Why a file cannot be read. What a library or the system says in its
        own words stands in brackets behind a sentence for the reader."""
        from workspace_text import t

        if isinstance(error, FileNotFoundError):
            return t(self.language, "imp.unread.gone")
        if isinstance(error, PermissionError):
            return t(self.language, "imp.unread.locked")
        text = message(error)
        if isinstance(error, OSError):
            return t(self.language, "imp.unread.failed",
                     detail=error.strerror or text or type(error).__name__)
        if self._text(text) is None:
            return t(self.language, "imp.unread.damaged", detail=text or type(error).__name__)
        return self(text)

    def title(self, title: str, filename: str = "") -> str:
        """The name of a form, with what the importer added to it in this
        language. A name the document prints stays as it is."""
        from scientific_survey_import import VALID_HEADINGS

        named = title in {known for _, known in VALID_HEADINGS} or re.fullmatch(
            re.escape(Path(filename).stem[:60]) + r" — part \d+", title)
        return (self._one(title, _titles(self.language)) if named else None) or title


@lru_cache(maxsize=None)
def import_wording(language: str) -> ImportWording:
    """The wording of the import page in ``language``."""
    return ImportWording(language)
