---
title: Divi grupu mainīgie uzreiz
summary: Divfaktoru ANOVA: atšķirība pēc katra mainīgā, vai viena atšķirība ir atkarīga no otra un ko nozīmē II un III tips.
keywords: divfaktoru ANOVA, daudzfaktoru ANOVA, divi faktori, mijiedarbība, galvenais efekts, vienkāršie efekti, II tips, III tips, kvadrātu summas, nevienādas grupas, novērtētie vidējie, daļējais eta kvadrāts, two-way ANOVA
---
Lietojiet divfaktoru ANOVA, ja kvantitatīvu rezultāta mainīgo salīdzina pēc diviem grupu mainīgajiem, piemēram, pēc fakultātes un kursa formas. Tā atbild uz trim jautājumiem. Vai rezultāts atšķiras pēc pirmā mainīgā? Vai tas atšķiras pēc otrā? Un vai viena atšķirība ir atkarīga no otra? Pēdējā ir *mijiedarbība*, un divi atsevišķi testi uz šo jautājumu atbildēt nevar.

Lapā *Analīze* izvēlieties *Salīdzināt grupas* un pievienojiet *otru grupu mainīgo*.

## Vispirms mijiedarbība

Pieņemsim, ka tiešsaistes studentiem vienā fakultātē vērtējums ir zemāks, bet citā – tāds pats. Tad vienas atšķirības starp formām nav, un teikumā par formu jānosauc fakultāte. Ja atšķirība visur ir apmēram vienāda, datus labi apraksta viena vidējā atšķirība.

- **Ja mijiedarbība ir,** salīdziniet kategorijas katrā otra mainīgā kategorijā. Šos salīdzinājumus sauc par *vienkāršajiem efektiem*.
- **Ja tās nav,** pietiek ar vidējiem. Nenozīmīga mijiedarbība nepierāda, ka tās nav: lai atrastu mijiedarbību, vajag daudz vairāk cilvēku nekā atšķirībai.

> [!WARNING]
> *Vienā grupā nozīmīgi, otrā ne* nav mijiedarbība. Abas atšķirības salīdzina tikai mijiedarbības tests [@gelman2006].

## II vai III tips

Programma jautā, kādas *kvadrātu summas* lietot, un neizvēlas jūsu vietā. Ja katrā kombinācijā ir vienāds cilvēku skaits, abi veidi dod vienu un to pašu rezultātu. Citādi tie atbild uz dažādiem jautājumiem:

| Veids | Ko pārbauda | Kad tas der |
|---|---|---|
| II tips | Katru mainīgo pēc otra, pieņemot, ka mijiedarbības nav | Jautājat par katru mainīgo un mijiedarbību negaidāt; tad tas atšķirības atrod vieglāk [@langsrud2003] |
| III tips | Katru mainīgo pēc otra un mijiedarbības; visām kombinācijām vienāds svars | Jautājat par vidējo, kurā katrai grupai ir vienāds svars; SPSS to lieto pēc noklusējuma |

Izlemiet, pirms redzat rezultātu, un atskaitē nosauciet tipu. Mijiedarbības tests abos ir viens un tas pats.

## Piemērs

*Rokasgrāmatas pētījums*: rezultāta mainīgais `exam_2`, grupu mainīgie `faculty` un `course_format`, III tips.

> Eksāmena vērtējumi atšķīrās pēc kursa formas, *F*(1; {{two.error}}) = {{two.format_f|local}}, *p* {{two.format_p|local}}, daļējais η² = {{two.format_eta|local}}, 95% TI [{{two.format_low|local}}; {{two.format_high|local}}], un pēc fakultātes, *F*(2; {{two.error}}) = {{two.faculty_f|local}}, *p* {{two.faculty_p|local}}, daļējais η² = {{two.faculty_eta|local}}, 95% TI [{{two.faculty_low|local}}; {{two.faculty_high|local}}]. Mijiedarbība nebija nozīmīga, *F*(2; {{two.error}}) = {{two.both_f|local}}, *p* {{two.both_p|local}}, daļējais η² = {{two.both_eta|local}}, 95% TI [{{two.both_low|local}}; {{two.both_high|local}}]. Vidēji pa fakultātēm klātienes studentu vērtējums bija par {{two.gap|local}} punktiem augstāks nekā tiešsaistes studentiem, 95% TI [{{two.gap_low|local}}; {{two.gap_high|local}}].

Pa fakultātēm atšķirība bija {{two.social_gap}} punkti sociālajās zinātnēs (*p* {{two.social_p}}), {{two.business_gap}} biznesā (*p* {{two.business_p}}) un {{two.engineering_gap}} inženierzinātnēs (*p* {{two.engineering_p}}; Holma korekcija). Būtu kļūda rakstīt, ka kursa formai ir nozīme tikai sociālajās zinātnēs: mijiedarbība, kas salīdzina šīs trīs atšķirības, nav nozīmīga.

## Kurus vidējos salīdzina

*Vidējo salīdzinājums* pievieno novērtētos vidējos un to starpības:

- **Vidēji pa otra mainīgā kategorijām.** Jūs sakāt, kā: katrai kategorijai vienāds svars vai tik liels, cik bieži tā ir jūsu datos. Pirmais atbild uz jautājumu par pašām kategorijām, otrais – par cilvēkiem, kādi ir jūsu izlasē [@searle1980].
- **Katrā otra mainīgā kategorijā.** Izvēlieties to, ja jūsu jautājums ir mijiedarbība.

Visas vienas tabulas starpības ir viena saime, un tās koriģē kopā. To intervāli nav koriģēti.

## Kā to lasīt

- *Daļējais η²* ir dispersijas daļa, ko mainīgais izskaidro, kad pārējie efekti atņemti. Tas nav vienfaktora ANOVA η², un vērtības kopā nedod 100%.
- 95% intervāls var sākties ar 0, kaut *p* ir zem .05, jo *F* testam atbilst 90% intervāls [@steiger2004].
- Attēlā līnijas, kas iet blakus, nozīmē, ka jūsu izlasē mijiedarbības nav. Līnijas, kas krustojas vai attālinās, uz to norāda; vai to varēja radīt nejaušība vien, pasaka tests.

## Kas tai vajadzīgs

- Katrā mainīgajā 2–6 grupas un katrā kombinācijā vismaz divi cilvēki. Ja kādā kombinācijā nav neviena, programma apstājas un to pasaka; apvienojiet kategorijas.
- Visās kombinācijās dažādi cilvēki. Grupu mainīgajam kopā ar atkārtotiem mērījumiem vajag jaukto modeli, kura šai programmai nav.
- Līdzīga izkliede. Programma rāda Levēna testu un pasaka, ja kombināciju lielums ir ļoti atšķirīgs, jo tad nevienāda izkliede kaitē vairāk.
- Bez kovariāta. Diviem grupu mainīgajiem ar kovariātu izvēlieties *Lineāro modeli ar kategoriāliem kovariātiem*.
