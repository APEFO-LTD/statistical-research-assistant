---
title: Sadalījumi un normalitāte
summary: Kam jābūt normālam, kā lasīt Q–Q grafiku un ko papildus dod Šapiro–Vilka tests.
keywords: normālais sadalījums, Šapiro-Vilka, Kolmogorova-Smirnova, Q-Q grafiks, asimetrija, ekscess, histogramma, Shapiro-Wilk, normality
---
## Kam jābūt normālam?

Nevis pašam mainīgajam, bet tam, ar ko strādā tests: vērtībām katrā grupā *t* testam vai ANOVA, starpībām pāru testam, atlikumiem regresijai. Prediktoriem noteikts sadalījums nav vajadzīgs.

Jo lielāka izlase, jo mazāk tas svarīgi. Ja katrā grupā ir aptuveni 30 vai vairāk vērtību un nav galēju izlēcēju, vidējo testi ir diezgan noturīgi. Mazās grupās skatieties rūpīgāk.

## Kā lasīt Q–Q grafiku

Programma to zīmē metodē *Explore distributions* un pie katras regresijas.

- Punkti gar līniju: tuvu normālam.
- Izliekums kā loks: asimetrisks sadalījums.
- Gali, kas atraujas no līnijas: vairāk galējo vērtību nekā normālā sadalījumā.
- Pakāpieni: mainīgajam ir maz dažādu vērtību, kā īsām skalām.

Neliela svārstība galos ir parasta.

## Šapiro–Vilka tests

Maza *p* vērtība saka, ka dati normālam sadalījumam atbilst vāji. Tests ir grafika pavadonis, nevis tiesnesis. Rokasgrāmatas pētījuma otrajam eksāmenam ({{exam2.n}} vērtības, *M* = {{exam2.mean}}, *Mdn* = {{exam2.median}}) vidējais un mediāna gandrīz sakrīt, un grafikā redzama gandrīz taisna līnija.

## Asimetrija un ekscess

Asimetrija ir 0 simetriskam sadalījumam, pozitīva, ja garā aste ir pa labi, un negatīva, ja tā ir pa kreisi. Programma rāda arī ekscesu, kas normālam sadalījumam ir 0. Dažas studiju programmas nosaka robežas, bieži ±1 vai ±2. Ja jūsu programma to dara, nosauciet robežas avotu.
