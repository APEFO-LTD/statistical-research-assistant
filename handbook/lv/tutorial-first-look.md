---
title: 1. pamācība: Pirmais ieskats datos
summary: Atveriet paraugu, apstipriniet līmeņus, aprakstiet mainīgos un atrodiet neparastu vērtību. Aptuveni 10 minūtes.
keywords: pamācība, iesācējs, vingrinājums, parauga dati, piemērs, pirmie soļi, rokasgrāmatas pētījums, tutorial
---
Iepazīsieties ar *Rokasgrāmatas pētījumu*: {{study.rows}} izdomāti studenti un {{study.columns}} mainīgie. Viņi atbildēja uz sešiem apgalvojumiem par stresu un pieciem par iesaisti un kārtoja divus eksāmenus.

## 1. Atveriet datus

1. Raksta augšā nospiediet *Atvērt parauga datus*. Lasāt drukāto rokasgrāmatu? Atveriet *Dati*, laukā *Parauga datu kopa* izvēlieties *Rokasgrāmatas pētījums* un nospiediet *Ielādēt parauga datus*.
2. Pārbaudiet kopsavilkumu: {{study.rows}} rindas un {{study.columns}} mainīgie.

## 2. Apstipriniet mērījumu līmeņus

1. Aplūkojiet ieteiktos līmeņus. Vai `works` (0 = nav darba, 1 = ir darbs) ir nomināls? Vai atbildes no `stress_1` līdz `stress_6` ir ordinālas?
2. Atzīmējiet *Es pārbaudīju šos līmeņus pēc anketas vai kodu grāmatas*.
3. Nospiediet *Izmantot ieteikumus neapstiprinātajiem mainīgajiem*.

`student_id` kļūst par identifikatoru. Analīzēs tas netiks piedāvāts.

## 3. Aprakstiet vairākus mainīgos uzreiz

1. Lapā *Analīze* izvēlieties *Visas metodes* un atveriet *Descriptive statistics of many variables*.
2. Atlasiet `age`, `sleep_hours`, `study_hours`, `exam_1` un `exam_2` un palaidiet analīzi.

Mainīgajam `sleep_hours` jābūt vidējam {{sleep.mean}} un standartnovirzei {{sleep.sd}} ar {{sleep.n}} vērtībām: {{sleep.missing}} studenti atbildi atstāja tukšu.

## 4. Atrodiet neparasto vērtību

1. Atveriet *Explore distributions* ar `study_hours`.
2. Viens punkts ir virs pārējiem: {{hours.max}} stundas nedēļā. Vidējais ir {{hours.mean}}.

Vai tā ir kļūda? Nekas par to neliecina: vērtība ir iespējama. Paturiet to un atcerieties vēlākam.

> [!TIP]
> Uzrakstiet atskaitei vienu teikumu tūlīt, kamēr redzat skaitļus: kas piedalījās, cik veci bija un cik gulēja. Salīdziniet ar piemēru rakstā [Izlases apraksts](describe-sample.md).
