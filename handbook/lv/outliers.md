---
title: Izlēcēji un ietekmīgi gadījumi
summary: Kā atrast galējas vērtības, izlemt, ko ar tām darīt, un ziņot par lēmumu.
keywords: izlēcējs, galējā vērtība, kastes diagramma, kastu diagramma, Kuka attālums, ietekme, izslēgšana, z vērtība, outlier, Cook
---
Izlēcējs ir vērtība tālu no pārējām. Tā var būt kļūda, cita veida gadījums vai vienkārši parasta sadalījuma garākā aste.

## Atrast

- **Kastes diagramma** atzīmē punktus, kas no kastes ir tālāk par 1,5 kastes garumiem. 200 cilvēku izlasē viens vai divi tādi punkti ir parasti.
- **Izkliedes diagramma** parāda punktu, kas ir neparasts tikai kā kombinācija.
- **Kuka attālums** regresijā rāda, cik daudz mainītos rezultāts bez šī gadījuma. Programma saskaita gadījumus virs ierastās robežas 4/*N*.

## Izlemt

1. **Kļūda?** Salīdziniet ar anketu vai žurnālu. Ja varat, izlabojiet, citādi uzskatiet vērtību par trūkstošu.
2. **Gadījums, kas te neiederas?** Cilvēku ārpus mērķgrupas var izslēgt pēc noteikuma, kas attiecas uz visiem.
3. **Īsta galēja vērtība?** Paturiet to. Salīdziniet rezultātu ar to un bez tās vai lietojiet uz rangiem balstītu metodi.

## Ziņot

> Viens dalībnieks norādīja 32 mācību stundas nedēļā. Vērtība ir iespējama, un secinājumi bez tās bija tādi paši.

> [!WARNING]
> Nekad neizņemiet vērtības tāpēc, ka bez tām rezultāts izskatās labāk. Izslēgšanas noteikumu uzrakstiet pirms analīzes un pasakiet, cik gadījumu tas izslēdza.
