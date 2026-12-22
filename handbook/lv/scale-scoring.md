---
title: Skalas aprēķināšana
summary: No atbildēm līdz vienam rādītājam: apgrieztie apgalvojumi, summa vai vidējais un noteikums trūkstošām atbildēm.
keywords: rādītājs, punktu summa, vidējais, apgriezt, apgriezts apgalvojums, pārkodēt, atslēga, skala, apgalvojumi, Likerta, scoring, reverse
---
Skala vairākas atbildes pārvērš vienā rādītājā. Katram solim vajag noteikumu, un tas nāk no instrumenta rokasgrāmatas, nevis no datiem.

## 1. Apgrieziet to, kas formulēts pretēji

Ja pieci apgalvojumi apraksta stresu, bet viens – mieru, augsta atbilde uz pēdējo nozīmē mazu stresu. Apgrieziet to, pirms saskaitāt:

> apgrieztā atbilde = zemākais kods + augstākais kods − atbilde

Skalā no 1 līdz 5 atbilde 2 kļūst par 1 + 5 − 2 = 4. Programma rezultātu ieraksta jaunā kolonnā un oriģinālu atstāj, kā bija. Apgrieztos apgalvojumus nosaucat jūs; programma tos nekad nepieņem pati.

## 2. Summa vai vidējais?

- **Summa:** ja rokasgrāmatā normas vai robežvērtības dotas summām. Jābūt atbildētiem visiem apgalvojumiem.
- **Atbildēto apgalvojumu vidējais:** ja rādītāju gribat atbilžu vienībās vai ja trūkst dažu atbilžu.

Abi cilvēkus sarindo vienādi, ja neviens neko nav izlaidis.

## 3. Trūkstošās atbildes

Nosakiet mazāko atbildēto apgalvojumu skaitu, ar kuru rādītājam vēl ir jēga, piemēram, 5 no 6. Kas atbildējis uz mazāk, rādītāju nesaņem. Ja rokasgrāmatā ir noteikums, lietojiet to.

## Programmā

*Dati → Skalas → Pievienot skalu* to visu glabā vienuviet: apgalvojumus, apgrieztos, noteikumu un minimumu. *Aprēķināt visas* aprēķina visas definētās skalas. Definīcija saglabājas projektā un nonāk eksportētajā kodu grāmatā.

> [!WARNING]
> Aizmirsta apgriešana ir biežākā aprēķina kļūda, un to ir viegli nepamanīt. Rokasgrāmatas pētījumā α ir {{alpha_raw.value}}, ja `stress_4` atstāj, kā atbildēts, un {{alpha.value}}, kad tas apgriezts. Ja α pārsteidz, vispirms pārbaudiet to.
