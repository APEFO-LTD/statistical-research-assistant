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

Programma aprēķina to pašu modeli, ko PROCESS 4. modelis, ar vienu līdz četriem paralēliem mediatoriem. Netiešā efekta intervālu tā iegūst ar butstrapa metodi: 5000 izlases ar nemainīgu sākumvērtību, tāpēc katru reizi iegūstat to pašu intervālu.

## Piemērs

> Miega netiešā saistība ar iesaisti caur stresu bija {{med.indirect|local}}, 95% butstrapa TI [{{med.low|local}}; {{med.high|local}}], *N* = {{med.n}}. Tiešā saistība nebija statistiski nozīmīga, *c*′ = {{med.direct|local}}, *p* {{med.direct_p|local}}.

## Kā to lasīt

- Izšķir *a* × *b* intervāls, nevis atsevišķo ceļu *p* vērtības. Ja tajā nav 0, dati atbalsta netiešu saistību.
- Nesauciet mediāciju par *pilnīgu* vai *daļēju*. Tas, ka tiešais efekts nav nozīmīgs, nenozīmē, ka tas ir nulle.

## Mediatoru nosauciet vispirms

Programma lūdz apstiprināt, ka mediatoru noteica teorija, nevis *p* vērtību tabula. Ja izmēģina visus mainīgos un patur to, kas *strādā*, mediatori rodas nejauši.

> [!WARNING]
> Aptaujā, kur viss izmērīts reizē, stress tikpat labi var būt pirms miega. Modelis atbilst abiem stāstiem. Rakstiet *netieša saistība* un norādiet, ka mainīgo secība ir pieņēmums.
