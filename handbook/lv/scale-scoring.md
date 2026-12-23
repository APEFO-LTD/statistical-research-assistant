---
title: Skalas aprēķināšana
summary: No atbildēm līdz vienam rādītājam. Apgrieztos apgalvojumus, summu vai vidējo un trūkstošo atbilžu noteikumu nosaka pats instruments.
keywords: rādītājs, punktu summa, vidējais, apgriezt, apgriezts apgalvojums, pārkodēt, atslēga, skala, apgalvojumi, Likerta, trūkstošas atbildes, scoring, reverse
---
Skala vairākas atbildes pārvērš vienā rādītājā. Katram solim vajag noteikumu, un tas pieder pie instrumenta: tā rokasgrāmatas, atslēgas vai raksta, kurā tas publicēts. Tas nekad nenāk no datiem, un noteikums, kas der vienam instrumentam, citam var būt nepareizs. Pirms aprēķina noskaidrojiet:

1. kuri apgalvojumi ir apgriezti;
2. vai rādītājs ir summa, vidējais vai kas cits, piemēram, svērta summa vai pārrēķina tabula;
3. cik atbilžu drīkst trūkt un ko tad darīt;
4. kāds ir iespējamais diapazons un ko nozīmē augsta vērtība.

## Apgrieztie apgalvojumi

Ja pieci apgalvojumi apraksta stresu, bet viens – mieru, augsta atbilde uz pēdējo nozīmē mazu stresu. Apgrieziet to, pirms saskaitāt:

> apgrieztā atbilde = zemākais kods + augstākais kods − atbilde

Kodi ir atbilžu skalas kodi, nevis mazākā un lielākā atbilde, kas gadījusies jūsu datos. Skalā no 1 līdz 5 atbilde 2 kļūst par 1 + 5 − 2 = 4. Programma rezultātu ieraksta jaunā kolonnā un oriģinālu atstāj, kā bija. Apgrieztos apgalvojumus nosaucat jūs; programma tos nekad nepieņem pati.

## Summa vai vidējais?

Dariet, kā teikts rokasgrāmatā: normas un robežvērtības der tikai tam rādītājam, kuram tās veidotas. Ja noteikuma nav, abi cilvēkus sarindo vienādi, kamēr neviens neko nav izlaidis. Vidējais saglabā atbilžu vienības. Summa ir atkarīga no apgalvojumu skaita, tāpēc šeit tai jābūt atbildētiem visiem apgalvojumiem.

## Trūkstošās atbildes

Dažas rokasgrāmatas pieļauj vienu vai divas trūkstošas atbildes, dažas dod formulu, dažas aizliedz rādītāju ar jebkādu robu. Ievērojiet savējo. Ja tā par to klusē, nosakiet minimumu, pirms redzat rezultātus, atskaitē nosauciet to par savu lēmumu un pārbaudiet, vai secinājums mainās, ja izmanto tikai pilnas atbildes. Atbildēto apgalvojumu vidējais klusi pieņem, ka uz izlaistajiem atbildētu tāpat kā uz pārējiem [@schafer2002].

## Programmā

*Dati → Skalas → Pievienot skalu* to visu glabā vienuviet: apgalvojumus, apgrieztos, noteikumu un minimumu. Minimumu tā neiesaka, jo jūsu instrumentu nepazīst. *Aprēķināt visas* aprēķina visas definētās skalas. Definīcija saglabājas projektā un nonāk eksportētajā kodu grāmatā.

## Piemērs

*Rokasgrāmatas pētījuma* skalas ir izdomātas, un izdomāti ir arī to noteikumi: vismaz 5 no 6 atbildēm rādītājam `stress` un 4 no 5 rādītājam `engagement`. Nepārnesiet šos skaitļus uz īstu instrumentu.

> [!WARNING]
> Aizmirstu apgriešanu ir viegli nepamanīt. Rokasgrāmatas pētījumā α ir {{alpha_raw.value}}, ja `stress_4` atstāj, kā atbildēts, un {{alpha.value}}, kad tas apgriezts. Ja α pārsteidz, vispirms pārbaudiet to.
