---
title: Loģistiskā regresija
summary: “Jā” vai “nē” iznākuma prognozēšana: izredžu attiecības, modeļa atbilstība un vajadzīgais gadījumu skaits.
keywords: loģistiskā, binārs iznākums, izredžu attiecība, OR, logit, AUC, ROC, McFadden, notikumu skaits, klasifikācija, odds ratio
---
Lietojiet loģistisko regresiju, ja iznākumam ir divas vērtības, kodētas 0 (nē) un 1 (jā), un prediktori ir kvantitatīvi. Prediktoru, kuram ir tikai divas vērtības, piemēram, dzimumu vai kursa formu, šī versija nepieņem; tādam modelim izmantojiet R, jamovi vai JASP.

## Izredzes un izredžu attiecība

Ja no 100 cilvēkiem eksāmenu nokārto 80, izredzes ir 80 pret 20 jeb 4. *Izredžu attiecība* (OR) pasaka, cik reižu mainās izredzes, ja prediktors pieaug par vienu vienību. 1 nozīmē, ka nemainās, vairāk par 1 – lielākas izredzes, mazāk par 1 – mazākas.

> [!WARNING]
> Izredžu attiecība nav varbūtību attiecība. Ja iznākums ir biežs, OR 2 ir daudz mazāk nekā *divreiz varbūtīgāk* [@davies1998]. Rakstiet *lielākas izredzes*.

## Piemērs

*Rokasgrāmatas pētījums*: iznākums `passed_first_try`, prediktori `study_hours` un `sleep_hours`.

> Studentiem, kuri mācījās vairāk, bija lielākas izredzes nokārtot eksāmenu pirmajā reizē, OR = {{logit.hours_or|local}} par katru stundu nedēļā, 95% TI [{{logit.hours_low|local}}; {{logit.hours_high|local}}], *p* {{logit.hours_p|local}}; tāpat arī tiem, kuri gulēja ilgāk, OR = {{logit.sleep_or|local}} par katru miega stundu, 95% TI [{{logit.sleep_low|local}}; {{logit.sleep_high|local}}], *p* {{logit.sleep_p|local}}. Modelis datiem atbilda labāk nekā modelis bez prediktoriem, χ²({{logit.df}}) = {{logit.chi2|local}}, *p* {{logit.p|local}}, *N* = {{logit.n}}.

## Kā to lasīt

- Ja OR intervālā ir 1, dati atbilst arī tam, ka izmaiņu nav.
- *McFadden R²* (šeit {{logit.mcfadden}}) nav izskaidrotās dispersijas daļa. Vērtības, kas izskatās zemas, ir parastas.
- *AUC* (šeit {{logit.auc}}) pasaka, cik labi modelis atšķir “jā” no “nē” datos, uz kuriem tas pielāgots: .50 ir nejaušība, 1 – pilnīga atšķiršana [@hanley1982]. Jaunos datos tas parasti ir zemāks.

## Cik gadījumu

Saskaitiet retāko no abiem iznākumiem. Sens likums prasa desmit šādu gadījumu uz katru prediktoru; tas maz ko garantē [@peduzzi1996]. Ja to ir mazāk par desmit uz prediktoru, programma brīdina. Modeli tā nerēķina tikai tad, ja šādu gadījumu ir mazāk par 10 vai mazāk par 5 uz prediktoru, vai ja pilnu rindu ir mazāk par 50 (ar četriem prediktoriem 60, ar pieciem 72).

Ja kāds prediktors pilnīgi atdala “jā” no “nē”, modeli nevar novērtēt. Programma apstājas un to pasaka. Palīdz vairāk datu vai mazāk prediktoru.
