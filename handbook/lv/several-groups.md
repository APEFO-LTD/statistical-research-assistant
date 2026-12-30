---
title: Trīs vai vairāk grupas
summary: Velča ANOVA, klasiskā ANOVA un Kraskela–Volisa tests ar pāru salīdzinājumiem, kas tiem seko.
keywords: ANOVA, dispersiju analīze, F tests, Velča ANOVA, Kraskela-Volisa, post hoc, Tjūkija, Games-Howell, Danna, eta kvadrāts, grupu salīdzināšana, Kruskal-Wallis
---
Kopējais tests jautā vienu: vai grupas vispār atšķiras? Pāru salīdzinājumi pēc tam jautā, kuras.

## Kurš tests

- **Velča ANOVA** salīdzina 3–8 vidējos, nepieņemot vienādas dispersijas [@delacre2019]. To programma iesaka kvantitatīvam rezultāta mainīgajam.
- **Vienfaktora ANOVA** pieņem vienādas dispersijas. Lietojiet to, ja jūsu nozarē to sagaida un izkliedes ir līdzīgas.
- **Kraskela–Volisa tests** salīdzina rangus un ir paredzēts ordināliem mainīgajiem [@kruskal1952]. Tas atbild uz citu jautājumu nekā ANOVA: vai dažu grupu vērtības mēdz būt augstākas, nevis vai atšķiras vidējie.

Kāpēc ne vairākus *t* testus? Katram ir savs kļūdainas atradnes risks, un varbūtība iegūt vismaz vienu aug līdz ar testu skaitu; skat. [Daudzi testi uzreiz](multiple-tests.md).

Ja grupas veido divi mainīgie, piemēram, fakultāte un kursa forma, salīdziniet tos vienā analīzē: [Divi grupu mainīgie uzreiz](two-way-anova.md).

> [!NOTE]
> Šī programma neveic ANOVA, ja kādā grupā ir mazāk par piecām vērtībām. Tās vietā tā piedāvā Kraskela–Volisa testu ar permutāciju *p*. Tā ir programmas robeža, nevis padoms: maza grupa nav iemesls izvēlēties rangus, un ar tik maz vērtībām neviens tests daudz neparādīs. Apsveriet, vai šādu grupu neaprakstīt bez testa.

## Kuri pāri atšķiras

Kopējā testa rezultātā atveriet *Tabulas* un nospiediet *Palaist post-hoc salīdzinājumus*. Programma lieto tos, kas pieder pie testa, un visi ir koriģēti pēc pāru skaita:

| Kopējais tests | Pāru salīdzinājumi |
|---|---|
| Vienfaktora ANOVA | Tjūkija (nevienādām grupām – Tjūkija–Krāmera) |
| Velča ANOVA | Games–Howell [@games1976] |
| Kraskela–Volisa tests | Danna tests ar Holma korekciju [@dunn1964] |

## Piemērs

Vai trīs fakultāšu studenti nedēļā mācās atšķirīgu stundu skaitu? *Rokasgrāmatas pētījums*: rezultāts `study_hours`, grupas `faculty`.

> Mācību stundu skaits nedēļā fakultātēs atšķīrās, Velča *F*({{anova.df1}}; {{anova.df2|local}}) = {{anova.f|local}}, *p* {{anova.p|local}}, η² = {{anova.eta2|local}}. Inženierzinātņu studenti (*M* = {{anova.mean_engineering|local}}) mācījās vairāk nekā uzņēmējdarbības studenti (*M* = {{anova.mean_business|local}}; Games–Howell *p* {{gh.be_p|local}}) un sociālo zinātņu studenti (*M* = {{anova.mean_social|local}}; *p* {{gh.es_p|local}}). Pēdējās divas grupas statistiski nozīmīgi neatšķīrās (*p* {{gh.bs_p|local}}).

## Kā to lasīt

- *F* un *p* runā par visām grupām kopā. Tie nepasaka, kuras grupas atšķiras.
- η² ir dispersijas daļa, kas ir starp grupām, šeit {{anova.eta2}}. Parastais η² intervāls pieņem vienādas dispersijas, tāpēc programma to dod tikai klasiskajai ANOVA; tur tas ir no {{eta.value_low}} līdz {{eta.value_high}} [@steiger2004].
- Pāru *p* vērtības jau ir koriģētas. Nekoriģējiet tās vēlreiz.
- Kopējais tests var būt nozīmīgs, kaut nav neviena nozīmīga pāra, un otrādi. Ziņojiet, ko atradāt.
