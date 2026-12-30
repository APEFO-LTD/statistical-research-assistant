---
title: Viena grupa pret zināmu vērtību
summary: Vienas izlases t tests, Vilkoksona zīmju rangu tests un zīmju tests: trīs dažādi jautājumi par vienu mainīgo.
keywords: vienas izlases t tests, viena izlase, atsauces vērtība, norma, zināms vidējais, zīmju tests, Vilkoksona tests, mediāna, skalas vidus, pseidomediāna, one-sample t test, sign test
---
Lietojiet šos testus, ja jums ir viena grupa un skaitlis, ar ko to salīdzināt: instrumenta norma, agrākas aptaujas rādītājs, skalas vidus. Skaitlim jānāk no ārpuses, nevis no jūsu datiem, un to nosauc, pirms datus aplūko. Ja skaitli nolasa savā tabulā, tests atkārto to, ko jau redzējāt.

## Trīs testi, trīs jautājumi

| Tests | Ko tas jautā | Kas tam vajadzīgs |
|---|---|---|
| Vienas izlases *t* tests | Vai *vidējais* ir atsauces vērtība? | Kvantitatīvas vērtības un vidējais, ko nenosaka dažas galējas vērtības |
| Vilkoksona zīmju rangu tests | Vai vērtības izvietotas *simetriski ap* atsauces vērtību? [@wilcoxon1945] | Attālumi no tās, ko var sakārtot pēc lieluma |
| Zīmju tests | Vai vērtības *virs* un *zem* tās ir vienlīdz iespējamas? [@dixon1946] | Tikai secība |

Tās nav viena testa trīs pakāpes. Izvēlieties pēc jautājuma un mērījumu līmeņa un izvēli ierakstiet plānā. Kvantitatīvam mainīgajam programma piedāvā *t* testu, ordinālam – zīmju testu, nosauc pārējos un pasaka, ko tie jautā. Datu dēļ tā nekad neaizstāj vienu ar otru.

## Vispirms pārbaudiet

- Cilvēki ir neatkarīgi cits no cita: viena rinda, viens cilvēks.
- Atsauces vērtība attiecas uz to pašu instrumentu, to pašu aprēķinu un līdzīgu grupu. Norma no citas valsts vai pirms trīsdesmit gadiem atbild uz citu jautājumu.
- Publicētā vērtība pati ir novērtējums. Tests to uzskata par precīzu.

## Piemērs

Paraugdati *Pirms un pēc semināra* (`sample_workshop.csv`) satur 120 studentu izdomātas atbildes. Pieņemsim, ka agrāka aptauja tajā pašā fakultātē konstatēja vidēji 7,5 stundas miega. Mainīgais ir `sleep_hours`.

> Studenti gulēja vidēji {{one.mean|local}} stundas (*SD* = {{one.sd|local}}, *n* = {{one.n}}), mazāk nekā agrākajā aptaujā konstatētās 7,5 stundas, *t*({{one.df}}) = {{one.t|local}}, *p* {{one.p|local}}, vidējā starpība {{one.difference|local}}, 95% TI [{{one.difference_low|local}}; {{one.difference_high|local}}], *d* = {{one.d|local}}, 95% TI [{{one.d_low|local}}; {{one.d_high|local}}].

Intervāls pasaka vairāk nekā *p*: starpība ir no piecām līdz 24 minūtēm. Vai tas ir svarīgi, ir jautājums par miegu, nevis par statistiku.

`confidence_after` ir atbilde no 1 līdz 7, un 4 ir vidus:

> Pēc semināra {{sign.above}} studenti izvēlējās atbildi virs vidus un {{sign.below}} – zem tā; {{sign.equal}} izvēlējās pašu vidu. Biežākas bija atbildes virs vidus, zīmju tests, *p* {{sign.p|local}}, *Mdn* = {{sign.median|local}}.

## Vērtības, kas vienādas ar atsauces vērtību

Zīmju tests un Vilkoksona tests tās izlaiž, jo tās nerunā ne par vienu pusi. Programma tās saskaita un par to pasaka. Ja tādu ir daudz, zīmju tests var būt nozīmīgs, kaut mediāna *ir* atsauces vērtība: virs tās ir vairāk atbilžu nekā zem tās, un tas ir viss, ko tests saka.

Tām pašām atbildēm Vilkoksona tests dod *W*⁺ = {{one.w|local}}, *p* {{one.w_p|local}} un rangu biseriālo *r* = {{one.r|local}}, 95% TI [{{one.r_low|local}}; {{one.r_high|local}}]. Tā novērtējums ir *pseidomediāna* [@hodges1963] – visu vērtību pāru vidējo mediāna. Ar mediānu tā sakrīt tikai tad, ja sadalījums ir simetrisks.

## Biežas kļūdas

- **Atsauces vērtību izvēlas pēc datiem.** Ja 7 izskatās labāk nekā 7,5, testam vairs nav jēgas.
- **Ar skalas vidu grib pierādīt, ka cilvēki “piekrīt”.** Tas parāda, ka vidējais ir virs vidus, nevis ka vairums piekrīt. Norādiet arī atbilžu daļas.
- **Par vienpusēju testu izlemj vēlu.** Puse pieder pie hipotēzes. Programma testa pusi salīdzina ar jūsu saglabāto plānu.
- **“Nav nozīmīgs” lasa kā “vienāds”.** Skat. [Ja rezultāts nav nozīmīgs](no-effect.md).

> [!NOTE]
> Ja tiem pašiem cilvēkiem ir divi mērījumi, salīdziniet tos savā starpā, nevis katru ar normu; skat. [Divi mērījumi tiem pašiem cilvēkiem](paired-measurements.md).
