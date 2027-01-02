---
title: Korelācija
summary: Pīrsona, Spīrmena un Kendala koeficients: kad lietot kuru, kā tos lasīt un ko tie nepasaka.
keywords: Pīrsona r, Spīrmena ro, Kendala tau, sakarība, saistība, izkliedes diagramma, korelāciju matrica, Pearson, Spearman, correlation
---
Korelācija pasaka, cik cieši divi mainīgie ir saistīti, no −1 līdz 1 [@rodgers1988]. Zīme rāda virzienu, attālums no 0 – ciešumu.

## Kurš koeficients

- **Pīrsona *r*:** abi mainīgie ir kvantitatīvi, un sakarība ir aptuveni taisna līnija.
- **Spīrmena ρ:** vismaz viens mainīgais ir ordināls, vai arī sakarība vienmērīgi pieaug, bet ne pa taisni. Tas izmanto rangus, tāpēc galējās vērtības to ietekmē mazāk [@spearman].
- **Kendala τ-b:** uz to pašu jautājumu atbild citādi nekā Spīrmena ρ un labi tiek galā ar daudzām vienādām vērtībām. To piedāvā metode *Korelācijas: viens mainīgais ar vairākiem*.

## Vispirms aplūkojiet izkliedes diagrammu

Viens skaitlis var paslēpt līkni, divas atsevišķas grupas vai vienu galēju punktu. Programma diagrammu uzzīmē pie katras korelācijas. Aplūkojiet to, pirms lasāt koeficientu.

## Kā to lasīt

*Rokasgrāmatas pētījums*: `sleep_hours` un rādītājs `stress`, ko izveido [2. pamācībā](tutorial-scales.md).

> Studentiem, kuri gulēja vairāk, stress bija mazāks, *r* = {{corr_sleep.r|local}}, 95% TI [{{corr_sleep.low|local}}; {{corr_sleep.high|local}}], *p* {{corr_sleep.p|local}}, *N* = {{corr_sleep.n}}.

- Zīme ir negatīva: vairāk miega – mazāk stresa.
- Intervāls ir tālu no 0, tāpēc virziens šajos datos ir pārliecinošs.
- *r*² ir kopīgā dispersija: korelācija .60 nozīmē, ka mainīgajiem ir kopīgi 36% dispersijas.

Koens [-@cohen1988] .10 nosauca par mazu, .30 par vidēju un .50 par lielu. Šos vārdus viņš piedāvāja gadījumiem, kad nekā labāka nav. Ja varat, salīdziniet ar agrākiem to pašu mainīgo pētījumiem.

## Vairākas korelācijas uzreiz

*Korelācijas: viens mainīgais ar vairākiem* un *Korelāciju matrica ar TI un koriģēto p* aprēķina daudzas korelācijas kā vienu saimi un koriģē *p* vērtības pēc to skaita; skat. [Daudzi testi uzreiz](multiple-tests.md).

Ar matricu studiju darbos parasti sākas rezultāti. Atskaite to raksta kā trīsstūri ar katra mainīgā *n*, *M* un *SD*, jo bez tiem korelāciju grūti novērtēt. Izlemiet, kā rīkoties ar trūkstošajām atbildēm:

- **Pa pāriem:** katra korelācija izmanto visus, kam ir abi mainīgie. Neviena atbilde nezūd, bet korelācijas ir par nedaudz atšķirīgiem cilvēkiem, un to *n* atšķiras.
- **Pilnie gadījumi:** tikai cilvēki, kam ir visi mainīgie. Visām korelācijām ir viens *n*, un tas var būt daudz mazāks.

*Rokasgrāmatas pētījumā* `sleep_hours`, `study_hours`, `stress` un `exam_2` korelācijas pa pāriem ir par {{table.fewest}} līdz {{table.most}} cilvēkiem, bet pēc pilnajiem gadījumiem – par {{table.complete}}. Tabula pasaka, kurš veids lietots, un nosauc *n*. Ja abi veidi rāda skaidri atšķirīgu ainu, atbildes, iespējams, netrūkst nejauši: skat. [Trūkstošie dati](missing-data.md).

Programmai, kas matricu ņem kā ievadi, piemēram, faktoru analīzei, vajadzīga pilno gadījumu matrica: pa pāriem veidota matrica var būt tāda, kāda nevienai īstai cilvēku grupai nav iespējama.

## Ko tā nepasaka

- Kurš mainīgais ir otra cēlonis: skat. [Vārdi, kas sola par daudz](causal-wording.md).
- Vai aiz abiem stāv trešais mainīgais. Kā to turēt nemainīgu, skat. [Korelācija, ja citi mainīgie ir nemainīgi](partial-correlation.md).
- Ka sakarības nav, ja *r* ir tuvu 0: tā var būt izliekta.
- Neko par cilvēkiem ārpus izmērītā diapazona.
