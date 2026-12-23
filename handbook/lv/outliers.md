---
title: Izlēcēji un ietekmīgi gadījumi
summary: Kā atrast galējas vērtības, izlemt, ko ar tām darīt, un ziņot par lēmumu.
keywords: izlēcējs, galējā vērtība, kastes diagramma, kastu diagramma, Kuka attālums, ietekme, izslēgšana, z vērtība, outlier, Cook
---
Izlēcējs ir vērtība tālu no pārējām. Tā var būt kļūda, cita veida gadījums vai vienkārši parasta sadalījuma garākā aste.

## Atrast

- **Kastes diagramma** atzīmē punktus, kas no kastes ir tālāk par 1,5 kastes garumiem. 200 cilvēku izlasē viens vai divi tādi punkti ir parasti.
- **Izkliedes diagramma** parāda punktu, kas ir neparasts tikai kā kombinācija.
- **Kuka attālums** regresijā rāda, cik daudz mainītos rezultāts bez šī gadījuma [@cook1977]. Programma saskaita gadījumus virs ierastās robežas 4/*N*.

## Izlemt

1. **Kļūda?** Salīdziniet ar anketu vai žurnālu. Ja varat, izlabojiet, citādi uzskatiet vērtību par trūkstošu.
2. **Gadījums, kas te neiederas?** Cilvēku ārpus mērķgrupas var izslēgt pēc noteikuma, kas attiecas uz visiem.
3. **Īsta galēja vērtība?** Paturiet to un norādiet rezultātu ar to un bez tās.

## Ziņot

*Rokasgrāmatas pētījums*, `study_hours`. Šo salīdzinājumu veic [3. pamācībā](tutorial-compare-groups.md).

> Viens dalībnieks norādīja {{hours.max|local}} mācību stundas nedēļā. Vērtība ir iespējama, un secinājumi bez tās bija tādi paši.

> [!WARNING]
> Nekad neizņemiet vērtības tāpēc, ka bez tām rezultāts izskatās labāk [@simmons2011]. Izslēgšanas noteikumu uzrakstiet pirms analīzes un pasakiet, cik gadījumu tas izslēdza.
