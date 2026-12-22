---
title: ANCOVA
summary: Grupu salīdzināšana, ņemot vērā kvantitatīvu kovariātu, un kad šāds salīdzinājums ir godīgs.
keywords: kovariāciju analīze, kovariāts, koriģētie vidējie, sākumvērtība, vispārīgais lineārais modelis, slīpumu vienādība, daļējais eta kvadrāts, analysis of covariance
---
ANCOVA salīdzina 2–6 grupu vidējos tā, kā tie izskatītos, ja visām grupām kovariāta vērtība būtu vienāda, piemēram, sākuma vērtējums.

## Kāpēc to lietot

- **Precizitāte.** Kovariāts, kas cieši saistīts ar rezultātu, mazina troksni, tāpēc īstu atšķirību pamanīt ir vieglāk.
- **Godīgums.** Tā ņem vērā atšķirību, kas starp grupām bija jau sākumā.

Kovariāts jāizmēra, pirms grupa varēja to ietekmēt. Nekad nekoriģējiet pēc tā, kas ir grupas sekas.

## Nosacījums, kas jāpārbauda

Kovariātam visās grupās jādarbojas vienādi: līnijām jābūt paralēlām (*slīpumu vienādība*). Programma to pārbauda vispirms. Ja slīpumi atšķiras, tā parastu ANCOVA nerāda un tās vietā piedāvā modeli ar mijiedarbību.

## Piemērs

Eksāmena vērtējums pēc kursa formas, ņemot vērā pirmo eksāmenu. Pieņemsim, ka šis eksāmens notika pirmajā nedēļā, kad mācības vēl nevarēja atšķirties. Ja tas būtu noticis kursa vidū, tas pats varētu būt kursa formas sekas, un, to ņemot vērā, daļa atšķirības paliktu apslēpta:

> Ņemot vērā pirmo eksāmenu, klātienes studentu vērtējums (koriģētais *M* = {{ancova.mean_a|local}}) bija augstāks nekā tiešsaistes studentu (koriģētais *M* = {{ancova.mean_b|local}}), *F*({{ancova.df1}}; {{ancova.df2}}) = {{ancova.f|local}}, *p* {{ancova.p|local}}, daļējais η² = {{ancova.eta2|local}}. Slīpumi statistiski nozīmīgi neatšķīrās (*p* {{ancova.slopes_p|local}}).

Salīdziniet to ar vienkāršu šo pašu grupu salīdzinājumu (*p* {{welch.p}}): starpība ir gandrīz tāda pati, bet tests ir precīzāks, jo pirmais eksāmens izskaidro lielu daļu studentu atšķirību.

> [!WARNING]
> Ja grupas nav veidotas nejauši, korekcija novērš tikai izmērītās atšķirības. Vienādas grupas tā nepadara.
