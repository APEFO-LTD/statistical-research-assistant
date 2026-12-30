---
title: Jā vai nē pirms un pēc
summary: Maknemara tests tiem pašiem cilvēkiem, kam jautāts divreiz: pārmaiņas var parādīt tikai tie, kuru atbilde mainījās.
keywords: Maknemara tests, saistītas daļas, pirms un pēc, dihotoms, jā nē, saskaņoti pāri, diskordanti pāri, mid-p, daļas izmaiņa, atkārtots mērījums, McNemar
---
Lietojiet šo testu, ja tie paši cilvēki vai saskaņoti pāri divreiz atbildēja ar jā vai nē: gatavs eksāmenam pirms un pēc kursa, smēķētājs sākumā un pēc gada.

## Kāpēc ne hī kvadrāta tests

Hī kvadrāta neatkarības testam vajadzīgas divas dažādas grupas. Šeit katrs cilvēks ir abās kolonnās. Tāpēc salieciet atbildes pāru tabulā:

| Atbilde | Pēc: jā | Pēc: nē |
|---|---|---|
| **Pirms: jā** | palika *jā* | mainījās uz *nē* |
| **Pirms: nē** | mainījās uz *jā* | palika *nē* |

Cilvēki, kas divreiz atbildēja vienādi, par pārmaiņām neko nesaka. Tests skatās tikai uz tiem, kuru atbilde mainījās: ja virziena nav, pārmaiņas abos virzienos ir vienlīdz iespējamas [@mcnemar1947].

## Kura p vērtība

| Izvēle | Kad |
|---|---|
| Eksaktais binomiālais tests | Šeit parastais; tas nekad nesola par daudz |
| Mid-*p* | Mazāk piesardzīgs, mazās izlasēs tuvāk 5% [@fagerland2013] |
| χ² bez nepārtrauktības korekcijas vai ar to | Lai salīdzinātu ar citu programmu vai vecāku rakstu |

Izvēlieties, pirms redzat rezultātu, un izvēli nosauciet. Ja pārmaiņu ir maz, tie var nonākt abās .05 pusēs.

## Piemērs

Paraugdati *Pirms un pēc semināra* (`sample_workshop.csv`), `ready_before` un `ready_after`.

> Pirms semināra eksāmenam gatavi jutās {{mcnemar.before|local}}% studentu, pēc tā – {{mcnemar.after|local}}% (*n* = {{mcnemar.n}} ar abām atbildēm). {{mcnemar.gained}} studentiem atbilde mainījās no *nē* uz *jā* un {{mcnemar.lost}} – no *jā* uz *nē*. Daļa pieauga par {{mcnemar.change|local}} procentpunktiem, 95% TI [{{mcnemar.change_low|local}}; {{mcnemar.change_high|local}}], eksaktais Maknemara tests, *p* {{mcnemar.p|local}}.

Intervāls ir Ņūkomba intervāls saistītām daļām [@newcombe1998b]. Tas ņem vērā visus {{mcnemar.n}} cilvēkus, tests – tikai tos {{mcnemar.gained}} un {{mcnemar.lost}}, kuru atbilde mainījās.

## Kā to lasīt

- Norādiet abas daļas, abu pārmaiņu skaitus un starpību. *p* viens pats noslēpj, ka {{mcnemar.unchanged}} cilvēkiem nekas nemainījās.
- Saistītu atbilžu *izredžu attiecība* dala viena veida pārmaiņas ar otra veida. Tā nav abu daļu izredžu attiecība.
- Cilvēkus, kam trūkst vienas atbildes, izlaiž. Ja atbirušie ir tie, kas nejutās gatavi, pieaugums ir par lielu.

> [!WARNING]
> Tā var salīdzināt tikai divas kategorijas. Ja jautājumam bija trīs atbildes, divu apvienošana ir jūsu lēmums; pieņemiet to pirms analīzes un par to ziņojiet. Programma tās jūsu vietā nesadala.

Pieaugums pēc kursa vēl nav kursa efekts: skat. [Vārdi, kas sola par daudz](causal-wording.md).
