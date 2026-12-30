---
title: Jautājumi ar vairākām atbildēm
summary: Kolonnas un kodi, “nav izvēlēta” vai nav atbildes, kurus procentus norādīt un kā salīdzināt grupas.
keywords: vairākas atbildes, vairākatbilžu jautājums, daudzizvēles jautājums, atzīmējiet visu, procenti no respondentiem, procenti no atbildēm, bāze, saucējs, multiple response, check all that apply, multiple dichotomy, percent of cases, MRSETS
---
*Kur jūs meklējāt literatūru? Atzīmējiet visu, kas atbilst.* Viens cilvēks var neizvēlēties nevienu, izvēlēties vienu vai piecas atbildes. Tāds jautājums tabulā aizņem vairākas kolonnas, un tam ir divējādi procenti.

## Kā atbildes ir tabulā

| Veids | Tabulā | Programmā SPSS |
|---|---|---|
| Kolonna katrai atbildei | `sources_1`, `sources_2` un tā tālāk: 1 izvēlēta, 0 nav izvēlēta | *Multiple dichotomy set* |
| Kolonna katram minējumam | Pirmā, otrā un trešā iemesla kods | *Multiple category set* |
| Visas atbildes vienā šūnā | *Veikals; Piegāde* | Nav: vispirms sadaliet šūnu |

Lapā *Dati → Vairākas atbildes* norādiet, kuras kolonnas pieder jautājumam un ko nozīmē to kodi. Salīdziniet katru atbildi ar anketu un tad apstipriniet. Jautājums no šajā programmā veidotas anketas jau ir definēts.

## Nav izvēlēta vai nav atbildes?

Nulle nozīmē, ka cilvēks atbildi redzēja un neizvēlējās. Tukša šūna var nozīmēt to pašu, vai to, ka jautājums izlaists, vai to, ka tas nav uzdots. No tabulas to uzzināt nevar; var no tā, kā atbildes vāktas. Programma šādas rindas saskaita un jautā, ko tās nozīmē.

- Anketā piedāvājiet *Nekas no minētā*. Tad jautājums bez atzīmes ir trūkstoša atbilde.
- Ja jautāja tikai daļai cilvēku, nosauciet kolonnu, kas parāda, kuriem. Pārējiem *nav jautāts*, un tā nav trūkstoša atbilde.
- Svarīga ir jautājuma forma. Ja par katru atbildi jāsaka jā vai nē, cilvēki izvēlas vairāk atbilžu nekā tad, ja atzīmē tās sarakstā [@smyth2006]. Šo divu formu procentus nesalīdziniet.

## Divējādi procenti

| Procenti | Dala ar | Uz kuru jautājumu atbild |
|---|---|---|
| % no respondentiem | Cilvēku skaitu bāzē | Cik cilvēku izvēlējās šo atbildi? |
| % no atbildēm | Visu izvēlēto atbilžu skaitu | Kāda daļa no visām izvēlēm ir šī atbilde? |

Procenti no respondentiem kopā var pārsniegt 100%; procenti no atbildēm kopā ir 100%. Vārdiem pasakiet, kas ir bāzē. Šeit tie ir visi, kas atbildēja, arī tie, kas neko neizvēlējās. SPSS cilvēku, kas no *multiple dichotomy set* neko neizvēlējās, uzskata par trūkstošu [@spssdocs], tāpēc tās *percent of cases* var būt lielāki. Šādu bāzi dod iestatījums *kā SPSS*.

## Piemērs

Parauga datu kopa *Studenti* (`sample_students.csv`), kolonnas `sources_1` līdz `sources_6`; sestā ir *None of these*.

> No {{mr.asked}} studentiem uz jautājumu atbildēja {{mr.answered}}. Vidējais nosaukto avotu skaits bija {{mr.mean|local}}. Visbiežāk izvēlēti kursa materiāli ({{mr.course_pct|local}}% no respondentiem, 95% TI [{{mr.course_low|local}}; {{mr.course_high|local}}]). Nevienu no nosauktajiem avotiem nebija izmantojuši {{mr.none}} studenti ({{mr.none_pct|local}}%).

*Why do you work?* (`work_reasons_1` līdz `work_reasons_4`) jautāja tikai {{mr.work_asked}} studentiem, kas strādā; {{mr.work_answered}} no viņiem atbildēja, un viņi ir bāze.

## Grupas līdzās

*Arī katrai grupai pēc* pievieno kolonnu katrai grupai, šeit – katrai studiju programmai (`programme`). Katrai grupai ir sava bāze: pirmā rinda rāda, cik tās cilvēku atbildēja, un procenti ir no viņiem. Pie katras procentu vērtības ir intervāls. Grupa, kurā ir mazāk nekā desmit cilvēku, tiek nosaukta, jo tajā viens cilvēks maina procentus vairāk nekā par desmit punktiem.

> Universitātes bibliotēku izmantoja {{mr.psychology_pct|local}}% psiholoģijas studentu (*n* = {{mr.psychology_n}}) un {{mr.business_pct|local}}% uzņēmējdarbības studentu (*n* = {{mr.business_n}}), kas atbildēja uz jautājumu.

Tabula grupas apraksta, nevis salīdzina. Divi intervāli līdzās nav tests.

## Grupu pārbaude

Izvēlieties testu sadaļā *Grupu salīdzinājums*. Tas atbild uz diviem jautājumiem:

- **Katra atbilde:** vai to visās grupās izvēlas vienlīdz bieži? Katrai atbildei ir savs χ² un Kramēra *V*, un *p* vērtības ir koriģētas pēc atbilžu skaita; skat. [Daudzi testi uzreiz](multiple-tests.md).
- **Viss jautājums:** vai grupas atšķiras kādā no atbildēm? Programma saskaita visu atbilžu χ². Viens cilvēks dod vairākas atbildes, tāpēc summu koriģē pēc tā, kā atbildes saistītas (Rao–Skota korekcija) [@bilder2004].

Abi var nesakrist. Izvēlieties to, par kuru ir jūsu hipotēze, un ierakstiet to plānā.

> Četrās studiju programmās lietoja atšķirīgus avotus, χ²({{mr.whole_df|local}}) = {{mr.whole|local}} ar Rao–Skota korekciju, *p* {{mr.whole_p|local}}. Universitātes bibliotēka bija viena no atbildēm, kurās tās atšķīrās, Kramēra *V* = {{mr.library_v|local}}, *p* {{mr.library_p|local}} ar Holma korekciju piecām atbildēm.

Mazām grupām izvēlieties *permutācijas*. Programma tos pašus cilvēkus no jauna sadala grupās, līdz 10 000 reižu, un saskaita, cik bieži grupas tad atšķiras vismaz tikpat stipri. Sākumvērtība tiek saglabāta, tāpēc skaitli var atkārtot.

- Cilvēks drīkst piederēt tikai vienai grupai.
- Atbilde, ko izvēlējās visi vai neviens, nevar atšķirties, un to izlaiž.
- Tos, kam jautāja un kas neatbildēja, nesalīdzina: atbildes trūkums nav atteikums no visām atbildēm.

## Ko skaitļi nepasaka

- Katrs intervāls ir par vienu procentu vērtību. Tas ir Vilsona intervāls [@wilson1927], kas ir labāks par mācību grāmatu formulu, īpaši nelielās izlasēs [@brown2001].
- Viens cilvēks dod vairākas atbildes, tāpēc atbildes nav neatkarīgas. Parasts hī kvadrāta tests ar atbilžu skaitiem neder [@bilder2004], un programma to nepiedāvā. Iepriekš aprakstītais tests skaita cilvēkus, nevis atbildes.

> [!WARNING]
> Atbilde, ko izvēlējās tikai viens vai divi cilvēki, var atklāt, kas viņi ir. Pirms dalāties ar tabulu, apvienojiet retās atbildes.
