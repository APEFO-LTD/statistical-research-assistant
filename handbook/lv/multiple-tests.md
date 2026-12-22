---
title: Daudzi testi uzreiz
summary: Kāpēc kļūdainas atradnes risks aug līdz ar testu skaitu un kā to ierobežo Holma korekcija.
keywords: daudzkārtēji salīdzinājumi, Bonferroni, Holma, Benjamini-Hochberg, FDR, saimes kļūda, korekcija, koriģētā p vērtība, multiple testing
---
Katram testam ar α = .05 ir 5% viltus trauksmes risks, ja efekta nav. Desmit šādiem testiem kopā risks ir aptuveni 40%.

## Testu saime

Testi, kas atbild uz *vienu jautājumu*, veido saimi: piemēram, stresa korelācijas ar četriem citiem mainīgajiem. Koriģējiet saimes ietvaros. Atsevišķiem, iepriekš plānotiem jautājumiem daudzi metodologi kopīgu korekciju neprasa, taču dažādās nozarēs rīkojas atšķirīgi. Jautājiet darba vadītājam un darbā pasakiet, ko koriģējāt un ko ne.

## Kura korekcija

- **Holma** korekcija ierobežo risku iegūt kaut vienu viltus trauksmi. Tā programmā ir noklusējums, un tās jauda nekad nav mazāka nekā Bonferroni korekcijai.
- **Benjamini–Hochberg** ierobežo gaidāmo kļūdaino atradņu daļu starp nozīmīgajiem rezultātiem. Tā der izpētes darbam ar daudziem testiem.
- **Bonferroni** katru *p* reizina ar testu skaitu. Tā ir vienkārša un stingra.

## Piemērs

Stress korelēts ar četriem Rokasgrāmatas pētījuma mainīgajiem:

| Mainīgais | *r* | *p* | *p* pēc Holma |
|---|---|---|---|
| Miegs | {{corr_sleep.r}} | {{corr_sleep.p}} | {{holm.sleep}} |
| Iesaiste | {{corr_eng.r}} | {{corr_eng.p}} | {{holm.eng}} |
| Otrais eksāmens | {{corr_exam.r}} | {{corr_exam.p}} | {{holm.exam}} |
| Mācību stundas | {{corr_hours.r}} | {{corr_hours.p}} | {{holm.hours}} |

Korelācija ar eksāmenu viena pati ir zem .05, bet pēc korekcijas vairs nav. Ziņojiet, ka šajā saimē tā nav statistiski nozīmīga. Pats koeficients nemainās.

## Kā ziņot

> Četru korelāciju *p* vērtības koriģētas ar Holma metodi.

> [!WARNING]
> Izlemiet, kas ir saime, pirms redzat rezultātus. Sadalīt vienu saimi mazākās, lai izvairītos no korekcijas, ir pretrunā tās jēgai.
