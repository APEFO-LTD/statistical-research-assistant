---
title: Izlases apraksts
summary: Kādi skaitļi apraksta mainīgo, kāda diagramma tam der un kā uzrakstīt rezultātu pirmo rindkopu.
keywords: aprakstošā statistika, vidējais, mediāna, standartnovirze, kvartiles, biežums, procenti, histogramma, kastes diagramma, kastu diagramma, 1. tabula, descriptive statistics
---
Rezultātu nodaļa sākas ar aprakstu: kas piedalījās un kā izskatās galvenie mainīgie.

## Kādi skaitļi

| Mainīgais | Ko norādīt | Diagramma |
|---|---|---|
| Nominālais | Katras kategorijas skaitu un procentus | Stabiņu diagramma |
| Ordinālais | Mediānu un kvartiles vai katras atbildes skaitu | Stabiņu diagramma |
| Kvantitatīvais | Vidējo, standartnovirzi, minimumu, maksimumu | Histogramma vai kastes diagramma |
| Kvantitatīvais, ļoti asimetrisks | Arī mediānu un kvartiles | Kastes diagramma |

*Vidējais* līdzsvaro visas vērtības un seko galējām. *Mediāna* ir vidū esošā vērtība un tām neseko. Ja tie stipri atšķiras, sadalījums ir asimetrisks; norādiet abus. Aplūkojiet katra mainīgā diagrammu, pirms rēķināt ko citu [@wilkinson1999].

*Standartnovirze* (SD) pasaka, cik tālu no vidējā parasti ir vērtības. Tā nav *standartkļūda*, kas pasaka, cik precīzi novērtēts vidējais [@uncertainty].

## Programmā

- *Aprakstošā statistika* apraksta vienu mainīgo ar diagrammu.
- *Daudzu mainīgo aprakstošā statistika* izveido vienu tabulu līdz 60 mainīgajiem: noslēguma darba 1. tabulu.
- *Sadalījuma izpēte* pievieno kastes diagrammu, Q–Q grafiku un normalitātes un dispersiju vienādības testus.

## Piemērs

*Rokasgrāmatas pētījums*: `age` un `sleep_hours`, metode *Daudzu mainīgo aprakstošā statistika*.

> Izlasi veidoja {{study.rows}} studenti vecumā no {{age.min}} līdz {{age.max}} gadiem (*M* = {{age.mean|local}}, *SD* = {{age.sd|local}}). Vidēji viņi gulēja {{sleep.mean|local}} stundas naktī (*SD* = {{sleep.sd|local}}, *n* = {{sleep.n}}).

> [!TIP]
> Vienmēr norādiet, cik cilvēku ir aiz katra vidējā [@appelbaum2018]. Viena pētījuma diviem mainīgajiem izlases apjoms bieži atšķiras.
