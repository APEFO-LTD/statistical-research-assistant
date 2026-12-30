---
title: Atbilstības tests: skaiti pret sagaidāmo sadalījumu
summary: Hī kvadrāta atbilstības tests: vai jūsu kategorijas ievēro daļas, ko sagaidījāt?
keywords: atbilstības tests, hī kvadrāts, sagaidāmais sadalījums, sagaidāmie biežumi, populācijas daļas, reprezentativitāte, vienādas daļas, Montekarlo, Koena w, viens kategoriāls mainīgais, goodness of fit
---
Lietojiet šo testu vienam kategoriālam mainīgajam un sadalījumam, ko varat nosaukt: daļas populācijā, attiecība, ko paredz teorija, vai vienādas daļas.

## Sagaidāmo nosakāt jūs

Programma sagaidāmo sadalījumu neuzmin. Jūs izvēlaties vienu no trim veidiem un redzat skaitļus, pirms tests sākas:

- **Vienādas daļas.** Arī tas ir apgalvojums: *neviena no četrām atbildēm nav iecienītāka*.
- **Savas daļas** procentos. Kopā tām jābūt 100; programma pasaka, ja tā nav. Attiecībai, piemēram, 9 : 3 : 3 : 1, ievadiet 56,25, 18,75, 18,75 un 6,25.
- **Savi skaiti.** Kopā tiem jābūt tik, cik izlasē ir cilvēku.

Tekstā norādiet sagaidāmo daļu avotu. Ja sagaidāmās daļas aprēķinātas no tās pašas izlases, vajadzīgs cits brīvības pakāpju skaits, un šis tests to nezina.

Kategorija, ko sagaidāt un ko neviens neizvēlējās, testā paliek ar skaitu 0. Kategorija, ko esat izlaidis, testu aptur, jo tad daļas nav veselā daļas.

## Ko tas aprēķina

χ² saskaita attālumus starp novērotajiem un sagaidāmajiem skaitiem, katru attiecinot pret sagaidāmo [@pearson1900]. Ja sagaidāmie skaiti ir mazi, χ² sadalījums ir tikai aptuveni pareizs [@cochran1954]. Programma brīdina, ja kāds sagaidāmais skaits ir zem 5, un piedāvā *p* vērtību no simulētām izlasēm [@hope1968]; tās sākumvērtība tiek saglabāta, tāpēc skaitli var atkārtot.

Koena *w* [@cohen1988] pasaka, cik tālu daļas ir no sagaidāmajām; 0 nozīmē, ka attāluma nav. Tabula parāda, kur: katrai kategorijai ir tās daļa ar intervālu, sagaidāmā daļa un koriģētais atlikums. Atlikums ārpus −2 un 2 norāda uz kategoriju, kas izceļas; tas nav atsevišķs tests.

## Piemērs

Paraugdati *Pirms un pēc semināra* (`sample_workshop.csv`), `programme`. Pieņemsim, ka universitātē 40% studē biznesu, 35% inženierzinātnes un 25% sociālās zinātnes.

> Dalībnieki no trim programmām nāca apmēram tā, kā sagaidāms pēc daļām universitātē (40%, 35% un 25%), χ²({{fit.df}}, *N* = {{fit.n}}) = {{fit.chi2|local}}, *p* {{fit.p|local}}, *w* = {{fit.w|local}}, 95% TI [{{fit.w_low|local}}; {{fit.w_high|local}}].

## Kā to lasīt

- *Nav nozīmīgs* nepierāda, ka izlase ir maza populācijas kopija. *w* intervāls parāda, kādi attālumi paliek iespējami.
- *Nozīmīgs* saka, ka atšķiras vismaz viena daļa, nevis kura. Aplūkojiet atlikumus.
- Izlase var atbilst populācijai pēc studiju programmas un atšķirties visā pārējā. Tests runā par šo vienu mainīgo.

> [!NOTE]
> Diviem kategoriāliem mainīgajiem vajadzīgs neatkarības tests: [Divi kategoriāli mainīgie](chi-square.md). Vienai kategorijai pret zināmu daļu skat. [Procenti: viena daļa vai divu daļu starpība](proportions.md).
