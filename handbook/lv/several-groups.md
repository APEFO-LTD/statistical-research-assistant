---
title: Trīs vai vairāk grupas
summary: Velča ANOVA, klasiskā ANOVA un Kraskela–Volisa tests ar pāru salīdzinājumiem, kas tiem seko.
keywords: ANOVA, dispersiju analīze, F tests, Velča ANOVA, Kraskela-Volisa, post hoc, Tjūkija, Games-Howell, Danna, eta kvadrāts, grupu salīdzināšana, Kruskal-Wallis
---
Kopējais tests jautā vienu: vai grupas vispār atšķiras? Pāru salīdzinājumi pēc tam jautā, kuras.

## Kurš tests

- **Velča ANOVA** salīdzina 3–8 vidējos, nepieņemot vienādas dispersijas. To programma iesaka kvantitatīvam rezultāta mainīgajam.
- **Vienfaktora ANOVA** pieņem vienādas dispersijas. Lietojiet to, ja jūsu nozarē to sagaida un izkliedes ir līdzīgas.
- **Kraskela–Volisa tests** salīdzina rangus un ir paredzēts ordināliem mainīgajiem. Programma to iesaka arī tad, ja kādā grupā ir mazāk par piecām vērtībām. Tik maz datu neviens tests daudz neparādīs, un maza izlase pati par sevi nav iemesls izvēlēties rangus.

Kāpēc ne vairākus *t* testus? Katram ir savs kļūdainas atradnes risks, un tie summējas.

## Kuri pāri atšķiras

Kopējā testa rezultātā atveriet *Tabulas* un nospiediet *Palaist post-hoc salīdzinājumus*. Programma lieto tos, kas pieder pie testa, un visi ir koriģēti pēc pāru skaita:

| Kopējais tests | Pāru salīdzinājumi |
|---|---|
| Vienfaktora ANOVA | Tjūkija (nevienādām grupām – Tjūkija–Krāmera) |
| Velča ANOVA | Games–Howell |
| Kraskela–Volisa tests | Danna tests ar Holma korekciju |

## Piemērs

Vai trīs fakultāšu studenti nedēļā mācās atšķirīgu stundu skaitu?

> Mācību stundu skaits nedēļā fakultātēs atšķīrās, Velča *F*({{anova.df1}}; {{anova.df2|local}}) = {{anova.f|local}}, *p* {{anova.p|local}}, η² = {{anova.eta2|local}}. Inženierzinātņu studenti (*M* = {{anova.mean_engineering|local}}) mācījās vairāk nekā uzņēmējdarbības studenti (*M* = {{anova.mean_business|local}}; Games–Howell *p* {{gh.be_p|local}}) un sociālo zinātņu studenti (*M* = {{anova.mean_social|local}}; *p* {{gh.es_p|local}}). Pēdējās divas grupas statistiski nozīmīgi neatšķīrās (*p* {{gh.bs_p|local}}).

## Kā to lasīt

- *F* un *p* runā par visām grupām kopā. Tie nepasaka, kuras grupas atšķiras.
- η² ir dispersijas daļa, kas ir starp grupām, šeit {{anova.eta2}}.
- Pāru *p* vērtības jau ir koriģētas. Nekoriģējiet tās vēlreiz.
- Kopējais tests var būt nozīmīgs, kaut nav neviena nozīmīga pāra, un otrādi. Ziņojiet, ko atradāt.
