---
title: ANCOVA
summary: Grupu salīdzināšana, ņemot vērā kvantitatīvu kovariātu, un ko koriģētā starpība nozīmē jūsu pētījumā.
keywords: kovariāciju analīze, kovariāts, koriģētie vidējie, sākuma mērījums, vispārīgais lineārais modelis, slīpumu vienādība, daļējais eta kvadrāts, Lorda paradokss, analysis of covariance
---
ANCOVA salīdzina 2–6 grupu vidējos tā, kā tie izskatītos, ja visām grupām kovariāta vērtība būtu vienāda, piemēram, sākuma vērtējums.

## Ko nozīmē koriģētā starpība

Tas ir atkarīgs no tā, kā grupas izveidotas.

- **Cilvēki grupās iedalīti nejauši.** Sākumā grupas atšķiras tikai nejauši. Koriģētā starpība novērtē nosacījuma efektu, turklāt precīzāk nekā vienkāršā, jo kovariāts, kas cieši saistīts ar rezultātu, mazina troksni.
- **Grupas jau pastāvēja:** fakultātes, forma, ko cilvēki izvēlējās. Koriģētā starpība ir apraksts: cik daudz šo grupu cilvēki atšķiras, ja viņu pirmie vērtējumi ir vienādi? Tas nav grupas efekts. Viss, ko neizmērījāt, paliek neņemts vērā, un dažkārt nekāda korekcija nepadara salīdzināmas grupas, kas kovariātā patiešām atšķiras [@miller2001]. Cēloniskam lasījumam vajag pieņēmumus par to, kas ko ietekmē. Tos dod teorija, nevis modelis [@rohrer2018].

Kovariāts jāizmēra, pirms grupa varēja to ietekmēt. Nekad nekoriģējiet pēc tā, kas pats ir grupas sekas.

## Slīpumi

ANCOVA visām grupām lieto vienu kovariāta slīpumu (*slīpumu vienādība*). Programma vispirms pārbauda, vai slīpumi atšķiras, tas ir, grupas un kovariāta mijiedarbību.

- **Mijiedarbība ir nozīmīga:** parasto ANCOVA programma nerāda. Tās vietā tā piedāvā modeli ar mijiedarbību, jo grupu starpība tad ir atkarīga no kovariāta.
- **Tā nav nozīmīga:** analīze turpinās, bet tas nepierāda, ka slīpumi ir vienādi. Mazā izlasē tests nepamana īstas atšķirības. Lai redzētu, cik tālu slīpumi ir cits no cita, palaidiet arī modeli ar mijiedarbību: tikai tā attēlā katrai grupai ir sava līnija. Rakstiet *nav skaidru pierādījumu, ka slīpumi atšķiras*.

## Piemērs

*Rokasgrāmatas pētījums*: rezultāts `exam_2`, grupas `course_format`, kovariāts `exam_1`. Pieņemsim, ka pirmais eksāmens notika pirmajā nedēļā, kad mācības vēl nevarēja neko mainīt. Ja tas būtu noticis kursa vidū, tas pats varētu būt kursa formas sekas, un, to ņemot vērā, daļa atšķirības paliktu apslēpta:

> Ņemot vērā pirmo eksāmenu, klātienes studentu vērtējums (koriģētais *M* = {{ancova.mean_a|local}}) bija augstāks nekā tiešsaistes studentu (koriģētais *M* = {{ancova.mean_b|local}}), *F*({{ancova.df1}}; {{ancova.df2}}) = {{ancova.f|local}}, *p* {{ancova.p|local}}, daļējais η² = {{ancova.eta2|local}}. Skaidru pierādījumu, ka slīpumi atšķirtos, nebija, *p* {{ancova.slopes_p|local}}.

Salīdziniet to ar vienkāršu šo pašu grupu salīdzinājumu (*p* {{welch.p}}): starpība ir gandrīz tāda pati, bet tests ir precīzāks, jo pirmais eksāmens izskaidro lielu daļu studentu atšķirību.

> [!WARNING]
> Šie studenti kursa formu izvēlējās paši. Teikums iepriekš apraksta starpību starp divām grupām ar vienādiem pirmajiem vērtējumiem. Tas nepasaka, ko izraisīja kursa forma.
