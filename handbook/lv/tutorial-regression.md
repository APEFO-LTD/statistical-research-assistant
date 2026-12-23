---
title: 4. pamācība: No korelācijas līdz regresijai
summary: Korelāciju saime, korekcija un modelis, kas nošķir savstarpēji pārklājošus prediktorus. Aptuveni 20 minūtes.
keywords: pamācība, korelācija, regresija, Holma, multikolinearitāte, vingrinājums, rokasgrāmatas pētījums, tutorial
---
Vajadzīgs *Rokasgrāmatas pētījums* ar rādītājiem `stress` un `engagement` no [2. pamācības](tutorial-scales.md).

## 1. Viens mainīgais ar vairākiem

1. Sadaļā *Visas metodes* atveriet *Korelācijas: viens mainīgais ar vairākiem*.
2. Kā pirmo mainīgo izvēlieties `stress`, kā pārējos – `sleep_hours`, `study_hours`, `engagement` un `exam_2`.
3. Izvēlieties Pīrsona *r* un korekciju atstājiet Holma. Apstipriniet, ka aplūkojāt linearitāti un izlēcējus, un palaidiet analīzi.

Stress ir saistīts ar miegu (*r* = {{corr_sleep.r}}) un ar iesaisti (*r* = {{corr_eng.r}}). Korelācijai ar otro eksāmenu (*r* = {{corr_exam.r}}) atsevišķi *p* {{corr_exam.p}}, bet pēc korekcijas {{holm.exam}}. Kāpēc tas ir svarīgi, skaidro raksts [Daudzi testi uzreiz](multiple-tests.md).

## 2. Vairāki prediktori kopā

1. Izvēlieties *Pēc jautājuma*, tad *Prognozēt rezultātu*.
2. Kā rezultāta mainīgo izvēlieties `exam_2`, kā prediktorus – `study_hours`, `sleep_hours` un `stress`.
3. Apstipriniet pārbaudes un palaidiet analīzi.

Modelis izskaidro *R*² = {{reg.r2}} dispersijas. Mācību stundām *B* = {{reg.hours_b}} (*p* {{reg.hours_p}}). Stresam *B* ir {{reg.stress_b}} (*p* {{reg.stress_p}}). Programma tos rāda ar trim zīmēm aiz komata; šeit tie ir noapaļoti kā atskaitē.

## 3. Kāpēc stress pazuda?

Stress un miegs korelē ar {{corr_sleep.r}}. Modelī katram pieskaita tikai to, ko otrs vēl nepasaka, un stresam atliek maz. Tas nenozīmē, ka stress nav svarīgs. Tas nozīmē, ka šie dati abus labi nošķirt nevar.

## 4. Aplūkojiet atlikumus

Atveriet attēlu. Vai punkti ir ap nulli bez līknes un piltuves? Tad izlasiet [Regresijas diagnostika](regression-diagnostics.md) un uzrakstiet par to vienu teikumu.

> [!WARNING]
> Vairāk nekā deviņas desmitdaļas dispersijas *nav* izskaidrotas. Eksāmenu vērtējumiem tas ir parasts rezultāts. Neslēpiet to un neatvainojieties par to.
