---
title: Projekta pārcelšana no SPSS
summary: Astoņi soļi no SPSS faila līdz tiem pašiem skaitļiem šeit, ar pārbaudi beigās.
keywords: migrācija, pāreja no SPSS, pārcelt, kontrolsaraksts, konvertēt projektu, rezultātu pārbaude, migrate
---
1. **Saglabājiet oriģinālus.** Paturiet `.sav`, sintaksi `.sps` un izvadi `.spv` un izvadi eksportējiet PDF formātā.
2. **Programmā SPSS izslēdziet** filtrus, *split file* un svarus un saglabājiet datu failu.
3. **Atveriet .sav** šeit. Salīdziniet rindu un mainīgo skaitu.
4. **Pārbaudiet etiķetes un trūkstošo vērtību kodus** trim vai četriem mainīgajiem, kurus labi pazīstat.
5. **Apstipriniet mērījumu līmeņus.** SPSS failos bieži viss ir atzīmēts kā *Scale* vai līmenis nav norādīts.
6. **Izveidojiet skalas no jauna** sadaļā *Dati → Skalas* vai paturiet rādītājus, kas ir failā. Nejauciet abus.
7. **Atkārtojiet vienu analīzi,** kuras rezultātu zināt. Vispirms salīdziniet *N*, tad statistiku, tad *p*.
8. **Pierakstiet,** kas atšķiras un kāpēc; palīdzēs raksts [Kāpēc skaitlis var atšķirties no SPSS](spss-differences.md).

## Pārbaude ar Rokasgrāmatas pētījumu

Eksportējiet parauga datu kopu `.sav` formātā, atveriet to programmā SPSS un salīdziniet otrā eksāmena vērtējumu abās kursa formās. Rindā *Equal variances not assumed* jābūt *t* = {{welch.t}}, *df* = {{welch.df}} un *p* {{welch.p}}, vidējo starpībai {{welch.diff}}.

## Kad palikt pie SPSS

- Vadītājs vai žurnāls prasa SPSS izvadi.
- Jūs izmantojat sintakses failus, kas jāpalaiž katru mēnesi.
- Jums vajag metodi, kas rakstā [SPSS izvēlnes un to atbilstība šeit](spss-menus.md) minēta kā neesoša.

Varat lietot abas programmas: `.sav` no šejienes eksportēt var jebkurā laikā.
