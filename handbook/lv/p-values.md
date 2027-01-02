---
title: Ko pasaka p vērtība
summary: p nozīme, četri izplatīti pārpratumi un kā par to ziņot.
keywords: p vērtība, nozīmība, statistiski nozīmīgs, alfa, .05, nulles hipotēze, I veida kļūda, II veida kļūda, zvaigznītes, p value
---
*p* ir varbūtība iegūt vismaz tik galēju rezultātu kā jūsu, ja nulles hipotēze un visi testa pieņēmumi būtu patiesi [@pvalue]. Maza *p* vērtība saka: ja efekta nebūtu, šādi dati būtu reti.

## Ko tā nepasaka

Četri izplatīti pārpratumi; garāks saraksts ir stundas vērts [@greenland2016]:

- **Tā nav** varbūtība, ka nulles hipotēze ir patiesa.
- **Tā nav** varbūtība, ka jūsu rezultāts ir nejaušs.
- **Tā nav** efekta lielums: ar 10 000 cilvēku arī sīkumam var būt *p* < .001.
- **Tā nesola,** ka atkārtots pētījums dos to pašu.

## Līmenis α

α ir viltus trauksmes risks, ko pieņemat pirms pētījuma gadījumam, ja nulles hipotēze ir patiesa, parasti .05. Tā nav robeža starp patiesību un kļūdu: *p* = .049 un *p* = .051 ir gandrīz vienāds pierādījums. Programma ar α salīdzina precīzo *p*, nevis noapaļoto. Ja ar trim cipariem iznāktu .050, tā raksta vairāk ciparu, .0497 vai .0503, lai būtu redzama puse.

Iespējamas divas kļūdas:

- **I veida:** ziņojat par efektu, kura nav. Tās risks ir α.
- **II veida:** nepamanāt efektu, kas ir. Lielāka izlase to padara retāku.

## Kā ziņot

- Norādiet precīzu vērtību ar trim cipariem aiz komata: *p* {{welch.p|local}} *Rokasgrāmatas pētījumā*, raksta [Divas neatkarīgas grupas](two-groups.md) piemērā. Ja tā ir zem .001, rakstiet *p* < 0,001, nekad *p* = 0,000.
- Kopā ar to norādiet efekta lielumu un intervālu.
- Rakstiet *statistiski nozīmīgs*, nevis tikai *nozīmīgs*, ko lasa kā *svarīgs*.
- Nerakstiet *ļoti nozīmīgs* vai *gandrīz nozīmīgs*.
