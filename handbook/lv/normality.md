---
title: Sadalījumi un normalitāte
summary: Kam jābūt normālam, kā lasīt Q–Q grafiku un ko papildus dod Šapiro–Vilka tests.
keywords: normālais sadalījums, Šapiro-Vilka, Kolmogorova-Smirnova, Q-Q grafiks, asimetrija, ekscess, histogramma, Shapiro-Wilk, normality
---
## Kam jābūt normālam?

Nevis pašam mainīgajam, bet tam, ar ko strādā tests: vērtībām katrā grupā *t* testam vai ANOVA, starpībām pāru testam, atlikumiem regresijai. Prediktoriem noteikts sadalījums nav vajadzīgs.

Vidējo testam tas ir jo mazāk svarīgi, jo lielāka izlase: ja katrā grupā ir aptuveni 30 vai vairāk vērtību un nav galēju izlēcēju, šādi testi parasti ir noturīgi. Tas ir aptuvens likums, un stiprai asimetrijai vajag vairāk cilvēku. Mazās grupās skatieties rūpīgāk. Nepārejiet uz rangiem tikai tāpēc, ka grupa ir maza; tie atbild uz citu jautājumu.

## Kā lasīt Q–Q grafiku

Programma to zīmē metodē *Sadalījuma izpēte* un pie katras regresijas.

- Punkti gar līniju: tuvu normālam.
- Izliekums kā loks: asimetrisks sadalījums.
- Gali, kas atraujas no līnijas: vairāk galējo vērtību nekā normālā sadalījumā.
- Pakāpieni: mainīgajam ir maz dažādu vērtību, kā īsām skalām.

Neliela svārstība galos ir parasta.

## Šapiro–Vilka tests

Maza *p* vērtība saka, ka dati normālam sadalījumam atbilst vāji [@shapiro]. Tests ir grafika pavadonis, nevis tiesnesis. *Rokasgrāmatas pētījuma* otrajam eksāmenam (`exam_2`, {{exam2.n}} vērtības, *M* = {{exam2.mean}}, *Mdn* = {{exam2.median}}) vidējais un mediāna gandrīz sakrīt, un grafikā redzama gandrīz taisna līnija.

## Asimetrija un ekscess

Asimetrija ir 0 simetriskam sadalījumam, pozitīva, ja garā aste ir pa labi, un negatīva, ja tā ir pa kreisi. Programma rāda arī ekscesu, kas normālam sadalījumam ir 0. Dažas studiju programmas nosaka robežas, bieži ±1 vai ±2. Tās ir vienošanās, nevis testi. Ja jūsu studiju programmai tāda ir, nosauciet to kā avotu.
