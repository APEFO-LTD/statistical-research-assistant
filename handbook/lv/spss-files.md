---
title: SPSS faili: .sav, .zsav, .por, .sps un .spv
summary: Kurus SPSS failus te var atvērt, kas tajos saglabājas un ko darīt ar pārējiem.
keywords: SPSS, sav, zsav, por, sps, spv, SPSS imports, sintakse, izvade, viewer, konvertēt, PSPP
---
| Fails | Kas tas ir | Šeit |
|---|---|---|
| `.sav`, `.zsav` | Dati ar etiķetēm, kodiem un līmeņiem | Atver |
| `.sav` | Tas pats, lai atdotu SPSS | Var eksportēt |
| `.por` | Vecs pārnesamais datu formāts | Neatver: vispirms saglabājiet kā `.sav` |
| `.sps` | Sintakse: komandas tekstā | Neizpilda; lasiet kā recepti |
| `.spv` | Izvade: tabulas un diagrammas | Neatver; eksportējiet no SPSS |

## Kas saglabājas no .sav faila

Šos failus programma lasa un raksta ar atvērto bibliotēku pyreadstat [@pyreadstat].

- Visas vērtības; mainīgo un vērtību etiķetes.
- Kodi, kas norādīti kā *user-missing*. Tie tāpat kā SPSS [@spssdocs] nozīmē trūkstošu vērtību un paliek pierakstīti pie mainīgā. Importa iestatījums ļauj tos paturēt kā vērtības.
- Mērījumu līmenis. Programma to ierosina, un jūs apstiprināt.
- *Multiple response sets*: jautājums, tā kolonnas un kodi. Jūs tos apstiprināt lapā *Dati → Vairākas atbildes*. Skatiet [Jautājumi ar vairākām atbildēm](several-answers.md).

Nesaglabājas filtri, *split file* iestatījumi, svari un izvade. Ja programmā SPSS bija ieslēgts svars, programma to nosauc lapā *Dati*. Tās pašas rezultāti ir nesvērti, tāpēc no svērtas SPSS izvades tie atšķirsies.

## .por fails

Atveriet to programmā SPSS un izvēlieties *Save as*, veids `.sav`. Bez SPSS to pašu dara bezmaksas programma PSPP: `pspp-convert old.por new.sav` [@pspp]. Šajā vecajā formātā mainīgo nosaukumos ir ne vairāk kā astoņas zīmes.

## Sintakses fails

Šī programma nekad neizpilda komandas no faila. Sintakses fails tomēr ir vērtīgs: tas pasaka, kuri mainīgie pārkodēti un kuri testi palaisti. Izejiet to rindu pa rindai ar tabulu rakstā [SPSS izvēlnes un to atbilstība šeit](spss-menus.md).

## Izvades fails

Saglabājiet `.spv` un no SPSS eksportējiet to PDF vai Word formātā. Tad skaitļus varēsiet salīdzināt arī vēlāk bez licences.

## Dati atpakaļ uz SPSS

*Dati → Eksports → .sav* ieraksta nosaukumus, etiķetes, vērtību etiķetes, līmeņus un trūkstošo vērtību kodus. Pirms saglabāšanas ir saraksts ar visu, ko formāts nevar uzglabāt, piemēram, nosaukumiem, kas jāsaīsina. Jautājums ar vairākām atbildēm, ko esat apstiprinājis, tiek ierakstīts kā *multiple response set*. Tam, ko nozīmē tukša rinda un kam jautāts, tur nav vietas; tas ir kodu grāmatā.
