---
title: Moderācija un nosacītie procesa modeļi
summary: Kad sakarība ir atkarīga no trešā mainīgā: mijiedarbība, vienkāršie slīpumi un 7. un 14. modelis.
keywords: moderators, mijiedarbība, vienkāršie slīpumi, Džonsona-Neimana, PROCESS 1. modelis, 7. modelis, 14. modelis, moderēta mediācija, centrēšana, interaction
---
Moderācija jautā, vai sakarība starp X un Y ir *atkarīga no* W: vai studentiem bez darba miegs ar stresu ir saistīts ciešāk nekā strādājošajiem?

## Moderators vai mediators?

- **Mediators** izskaidro, *kā* X un Y ir saistīti. Tas atrodas uz ceļa.
- **Moderators** pasaka, *kam* vai *kad* tie ir saistīti. Tas maina ceļa stiprumu.

## Piemērs

*Rokasgrāmatas pētījums*: X `sleep_hours`, W `works` (0 nav darba, 1 ir darbs), Y rādītājs `stress` no [2. pamācības](tutorial-scales.md).

> Sakarība starp miegu un stresu nebija nozīmīgi atkarīga no tā, vai studentam ir darbs, mijiedarbība *b* = {{mod.b|local}}, 95% TI [{{mod.low|local}}; {{mod.high|local}}], *p* {{mod.p|local}}, *N* = {{mod.n}}.

## Kā to lasīt

- Moderācijas tests ir mijiedarbības loceklis. Kad modelī ir mijiedarbība, X un W koeficienti vieni paši apraksta gadījumu, kad otrs ir 0.
- *Vienkāršie slīpumi* rāda sakarību pie izvēlētām W vērtībām. Ja W ir divas vērtības, kā piemērā, tie ir slīpumi abās grupās. Kvantitatīvam W tos aprēķina pie vidējā ± 1 SD un pie 16., 50. un 84. procentiles.
- *Džonsona–Neimana* vērtības ir tikai kvantitatīvam W [@hayes2022]. Tās rāda, kurā W vietā sakarība kļūst nozīmīga.
- Centrēšana pēc vidējā atvieglo koeficientu lasīšanu. Mijiedarbības testu tā nemaina.
- Mijiedarbībām vajag lielas izlases. Rezultāts, kas nav nozīmīgs, ir vājš pierādījums tam, ka sakarība visiem ir vienāda.

## Moderēta mediācija

Ja W moderē vienu mediācijas ceļu, izvēlieties ceļu pēc teorijas:

- **7. modelis:** W maina pirmo ceļu, X → M.
- **14. modelis:** W maina otro ceļu, M → Y.

Programma starp tiem neizvēlas un lūdz apstiprināt jūsu izvēli. *Moderētās mediācijas indekss* ar butstrapa intervālu pasaka, vai netiešais efekts ir atkarīgs no W. Modeļu numuri ir tādi paši kā PROCESS. Tie nosauc to pašu struktūru, nevis to pašu programmu; skat. [Mediācija](mediation.md).
