---
title: Ja rezultāts nav nozīmīgs
summary: Ko drīkst secināt no p > .05 un kā intervāls palīdz to labi pateikt.
keywords: nav nozīmīgs, nulles rezultāts, atšķirības nav, pierādījumu trūkums, ekvivalence, TOST, neizdevās, H0 pieņemta, non-significant
---
*p* > .05 nozīmē, ka dati nulles hipotēzei nerunā pretī pietiekami skaidri. Tas nenozīmē, ka nulles hipotēze ir patiesa [@altman1995].

## Aplūkojiet intervālu

Diviem rezultātiem *p* var būt vienāds, bet nozīme – ļoti atšķirīga.

- **Šaurs intervāls ap nulli:** ja efekts ir, tas droši vien ir mazs. Tas ir noderīgi.
- **Plats intervāls ap nulli:** pētījums nevar atbildēt. Vajag lielāku.

*Rokasgrāmatas pētījumā* studentu ar darbu un bez tā (`works`) rādītājs `engagement` no [2. pamācības](tutorial-scales.md) atšķīrās par {{null.diff}} punktiem skalā no 1 līdz 5, 95% TI [{{null.low}}, {{null.high}}], *p* {{null.p}}. Dati atbilst tam, ka atšķirības nav. Tie atbilst arī aptuveni trešdaļas punkta atšķirībai, bet ne vesela punkta.

## Kā to uzrakstīt

> Statistiski nozīmīga iesaistes atšķirība starp studentiem bez darba un ar darbu netika atrasta, *t*({{null.df|local}}) = {{null.t|local}}, *p* {{null.p|local}}, Hedžesa *g* = {{null.g|local}}, starpības 95% TI [{{null.low|local}}; {{null.high|local}}].

Izvairieties no:

- *Atšķirības nav.* To jūs neparādījāt.
- *Rezultāts gandrīz sasniedza nozīmību.*
- *Hipotēze bija nepareiza.* Šajā pētījumā tā netika apstiprināta.

## Ja gribat parādīt, ka būtiska efekta nav

Vajadzīgs *ekvivalences tests*: iepriekš nosakāt mazāko atšķirību, kas būtu svarīga, un pārbaudāt, vai efekts ir mazāks par to [@lakens2018]. Šajā programmā tā nav; ir R pakotnē *TOSTER* un programmā jamovi.

Rezultāts, kas nav nozīmīgs, noslēguma darbā iederas tāpat kā jebkurš cits. Ja tas labi aprakstīts, nākamais students zinās, ko gaidīt.
