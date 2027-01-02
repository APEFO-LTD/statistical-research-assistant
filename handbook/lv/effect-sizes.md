---
title: Efekta lielumi šajā programmā
summary: Kurš efekta lielums pieder pie kuras metodes, ko tas nozīmē un kā vērtēt, vai tas ir liels.
keywords: Koena d, Hedžesa g, eta kvadrāts, daļējais eta kvadrāts, epsilon kvadrāts, rangu biseriālais, Kramēra V, izredžu attiecība, mazs vidējs liels, praktiskā nozīme, effect size
---
*p* vērtība pasaka, vai efekts ir pamanīts. Efekta lielums pasaka, cik tas ir liels. Norādiet abus [@effect].

| Metode | Efekta lielums | Nozīme |
|---|---|---|
| Velča *t* tests | Hedžesa *g* | Vidējo starpība apvienotajās standartnovirzēs |
| Manna–Vitnija *U* | Rangu biseriālais *r* [@kerby2014] | Pāru daļa, kur pirmā grupa ir augstāka, mīnus daļa, kur tā ir zemāka |
| ANOVA, Velča ANOVA | η² | Dispersijas daļa starp grupām |
| Kraskela–Volisa tests | η²H, programmā redzama kā *Rank ε²* | (*H* − *k* + 1) / (*N* − *k*): rangu dispersijas daļa starp grupām |
| Pāru *t* tests | *d*z | Vidējā izmaiņa izmaiņu standartnovirzēs |
| Vilkoksona tests | Pāru rangu biseriālais *r* | Pieaugumi pret kritumiem pēc rangiem |
| Divfaktoru un atkārtotu mērījumu ANOVA, ANCOVA | Daļējais η² | Daļa, kad pārējie avoti atņemti |
| Frīdmana tests | Kendala *W* | Cilvēku vienprātība par secību, 0 līdz 1 |
| Viena izlase, *t* tests | Koena *d* | Vidējā attālums no atsauces vērtības standartnovirzēs |
| Korelācija, parciālā korelācija | *r*, ρ, τ | Koeficients pats ir efekta lielums |
| Hī kvadrāta tests | Kramēra *V* | Saistības ciešums, 0 līdz 1 |
| Atbilstības tests | Koena *w* | Daļu attālums no sagaidāmajām; 0 nozīmē, ka tā nav |
| Divas daļas, Maknemara tests | Starpība procentpunktos; attiecība; izredžu attiecība | Skat. [Procenti: viena daļa vai divu daļu starpība](proportions.md) |
| Regresija | *B*, *R*² | Izmaiņa uz vienu vienību; izskaidrotā dispersija |
| Loģistiskā regresija | Izredžu attiecība | Cik reižu mainās izredzes |

η² un daļējais η² ir dažādi lielumi. Nosauciet to, kuru norādāt.

Tāda pati uzmanība vajadzīga pēc Kraskela–Volisa testa. Mācību grāmatās ar ε² apzīmē arī citu formulu, *H* / (*N* − 1), kas dod nedaudz lielāku vērtību. Kopā ar skaitli norādiet formulu.

## Cik tas ir drošs?

Arī efekta lielums ir novērtējums. *g* 0.40 no 40 cilvēkiem var nozīmēt gandrīz neko vai lielu atšķirību, un to parāda tikai intervāls. *Rokasgrāmatas pētījuma* eksāmena vērtējumiem *g* = {{welch.g}} ar 95% TI no {{welch.g_low}} līdz {{welch.g_high}}. Katram intervālam šeit ir sava metode; tabula ir rakstā [Ticamības intervāli](confidence-intervals.md).

## Vai tas ir liels?

Koena [-@cohen1988] vārdi *d* lielumam ir .20 mazs, .50 vidējs, .80 liels; *r* lielumam .10, .30 un .50. Viņš tos piedāvāja gadījumiem, kad nekas labāks nav zināms. Labāki orientieri ir [@funder2019]:

- efekti agrākos pētījumos par to pašu jautājumu;
- mērvienības: {{welch.diff}} punkti starp abām kursa formām *Rokasgrāmatas pētījumā* (`exam_2`) var izšķirt starp divām atzīmēm;
- izmaksas: mazs bezmaksas pasākuma efekts tūkstošiem cilvēku var būt svarīgāks par lielu dārga pasākuma efektu.

> [!NOTE]
> Programma parāda lielumu un vārdu atstāj jums. Kas vienā jomā ir *mazs*, citā ir *liels*.
