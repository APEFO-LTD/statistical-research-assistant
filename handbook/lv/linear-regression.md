---
title: Lineārā regresija
summary: Viens kvantitatīvs rezultāts un vairāki prediktori: koeficienti, izskaidrotā dispersija un tas, ko nozīmē “ņemot vērā pārējos”.
keywords: regresija, daudzfaktoru regresija, OLS, B, beta, R kvadrāts, prediktori, fiktīvie mainīgie, kovariāts, kontroles mainīgais, HC3, regression
---
Lineārā regresija apraksta, kā kvantitatīva rezultāta vidējais mainās līdz ar vienu vai vairākiem prediktoriem, katram ņemot vērā pārējos.

## Kura forma programmā

- *Lineārā regresija:* 1–5 kvantitatīvi prediktori.
- *Lineārais modelis ar kategoriāliem kovariātiem:* līdz 10 kvantitatīviem un 4 kategoriāliem prediktoriem un viens reizinājums. Kategoriju ievada kā 0/1 kolonnas pret atskaites kategoriju, kuru redzat rezultātā.

## Piemērs

Vai mācību stundas, miegs un stress prognozē otrā eksāmena vērtējumu? *Rokasgrāmatas pētījums*: rezultāts `exam_2`, prediktori `study_hours`, `sleep_hours` un rādītājs `stress` no [2. pamācības](tutorial-scales.md).

> Modelis izskaidroja {{reg.r2|local}} dispersijas, *F*({{reg.df1}}; {{reg.df2}}) = {{reg.f|local}}, *p* {{reg.p|local}}, *N* = {{reg.n}}. Katrai papildu mācību stundai nedēļā atbilda par {{reg.hours_b|local}} punktiem augstāks vērtējums, 95% TI [{{reg.hours_low|local}}; {{reg.hours_high|local}}], *p* {{reg.hours_p|local}}, ja miegs un stress nemainās.

## Kā to lasīt

- ***B*** ir rezultāta izmaiņa, ja prediktors pieaug par vienu vienību un pārējie prediktori nemainās. Tam ir mērvienība: punkti stundā.
- ***R*²** ir dispersijas daļa, ko modelis izskaidro šajā izlasē. *Koriģētais R²* ņem vērā prediktoru skaitu [@cohen2003].
- **Koeficients modelī var atšķirties no vienkāršas korelācijas.** Šeit stress korelē ar vērtējumu, *r* = {{corr_exam.r}}, bet tā koeficients modelī ir nenoteikts: *B* = {{reg.stress_b}}, 95% TI [{{reg.stress_low}}, {{reg.stress_high}}], *p* {{reg.stress_p}}. Stresam un miegam liela daļa informācijas ir kopīga, un šie dati tos nevar nošķirt.

## Vispirms pārbaudiet

Aplūkojiet atlikumu grafikus un izlasiet [Regresijas diagnostika](regression-diagnostics.md). Ja atlikumu izkliede mainās līdz ar prognozi, pirms *p* vērtību interpretācijas izvēlieties HC3 standartkļūdas [@long2000].

> [!WARNING]
> *Nemainās* ir aritmētika, nevis eksperiments. Modelis ņem vērā tikai to, kas tajā ir [@rohrer2018]. Nerakstiet, ka viena papildu mācību stunda *paaugstina* vērtējumu.
