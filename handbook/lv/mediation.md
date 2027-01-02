---
title: Mediācija
summary: Netiešā ceļa X → M → Y pārbaude, butstrapa intervāla lasīšana un kāpēc šķērsgriezuma dati to nevar pierādīt.
keywords: mediators, starpnieks, netiešais efekts, PROCESS, 4. modelis, butstrapa metode, ceļu analīze, tiešais efekts, kopējais efekts, mediation, bootstrap
---
Mediācijas modelis jautā, vai X ir saistīts ar Y *caur* trešo mainīgo M: vai miegs ir saistīts ar iesaisti caur stresu?

## Četri skaitļi

| Ceļš | Nozīme | Piemērs |
|---|---|---|
| *a* | X → M | Vairāk miega, mazāk stresa: {{med.a}} |
| *b* | M → Y, ņemot vērā X | Vairāk stresa, mazāka iesaiste: {{med.b}} |
| *a* × *b* | Netiešais efekts | {{med.indirect}} |
| *c*′ | Tiešais efekts, X → Y, ņemot vērā M | {{med.direct}} |

Modelim ir tāda pati *struktūra* kā 4. modelim Hayes makrosā PROCESS, kas paredzēts SPSS, SAS un R [@hayes2022]: tie paši ceļi un vienādojumi, ar vienu līdz četriem paralēliem mediatoriem. Netiešā efekta intervālu iegūst ar butstrapa metodi no 5000 izlasēm ar nemainīgu sākumvērtību, tāpēc katru reizi iegūstat to pašu intervālu.

**Tā pati struktūra nav tā pati programma.** Koeficienti un to *p* vērtības izriet no vienādojumiem, un tiem jāsakrīt ar PROCESS, ja gadījumi, kodējums un standartkļūdu veids ir vienādi. Butstrapa intervāli ir atkarīgi no nejaušās izvēles un sakrīt tikai aptuveni. Šeit veiktie aprēķini pārbaudīti ar citiem atvērtiem rīkiem, bet nekad ar pašu makrosu. Tāpēc rakstiet *ceļu modelis ar PROCESS 4. modeļa struktūru, aprēķināts šajā programmā*, nevis *lietots PROCESS*.

## Piemērs

*Rokasgrāmatas pētījums*: X `sleep_hours`, M rādītājs `stress`, Y rādītājs `engagement`. Abus rādītājus izveido [2. pamācībā](tutorial-scales.md).

> Miega netiešā saistība ar iesaisti caur stresu bija {{med.indirect|local}}, 95% butstrapa TI [{{med.low|local}}; {{med.high|local}}], *N* = {{med.n}}. Tiešā saistība nebija statistiski nozīmīga, *c*′ = {{med.direct|local}}, *p* {{med.direct_p|local}}.

## Kā to lasīt

- Izšķir *a* × *b* intervāls, nevis atsevišķo ceļu *p* vērtības. Ja tajā nav 0, dati atbalsta netiešu saistību.
- Nesauciet mediāciju par *pilnīgu* vai *daļēju*. Tas, ka tiešais efekts nav nozīmīgs, nenozīmē, ka tas ir nulle.

## Mediatoru nosauciet vispirms

Programma lūdz apstiprināt, ka mediatoru noteica teorija, nevis *p* vērtību tabula. Ja izmēģina visus mainīgos un patur to, kas *strādā*, mediatori rodas nejauši.

> [!WARNING]
> Aptaujā, kur viss izmērīts reizē, stress tikpat labi var būt pirms miega. Modelis atbilst abiem stāstiem [@maxwell2007]. Rakstiet *netieša saistība* un norādiet, ka mainīgo secība ir pieņēmums.
