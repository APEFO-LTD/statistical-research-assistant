---
title: Divi mērījumi tiem pašiem cilvēkiem
summary: Pāru t tests un Vilkoksona zīmju rangu tests pārmaiņām starp divām reizēm.
keywords: pāru t tests, atkarīgas izlases, pirms un pēc, Vilkoksona, dz, atkārtots mērījums, izmaiņas, paired t test, Wilcoxon
---
Lietojiet šos testus, ja katrā rindā ir divas viena cilvēka vai saskaņota pāra vērtības: pirms un pēc, kreisā un labā, vīrs un sieva.

## Kurš tests

- **Pāru *t* tests:** rezultāta mainīgais ir kvantitatīvs. Tas pārbauda, vai *starpību* vidējais ir nulle.
- **Vilkoksona zīmju rangu tests:** sarindo starpības pēc lieluma un salīdzina kāpumus ar kritumiem [@wilcoxon1945]. Tā nulles hipotēze ir, ka starpības izkliedētas *simetriski ap nulli* [@scipy]. Pārus bez pārmaiņām tas izlaiž.

Svarīgs ir starpību sadalījums, nevis abu kolonnu sadalījums.

## Ko pieņem Vilkoksona tests

- Pāri ir neatkarīgi cits no cita.
- Starpības var sakārtot pēc lieluma. Ordinālā atbilžu skalā tas nozīmē uzskatīt, ka solis no 1 uz 2 ir tikpat liels kā solis no 4 uz 5.
- Lai spriestu par izmaiņu *mediānu*, starpībām jābūt simetriskām. Ja tās ir nesimetriskas, maza *p* vērtība var rasties no šīs formas vien, kaut izmaiņu mediāna ir nulle. Aplūkojiet starpības, pirms rakstāt par mediānu.

Tests nav līdzeklis pret mazu izlasi: ar nedaudziem pāriem neviens no abiem testiem daudz neparādīs. Ja uzticēties var tikai izmaiņu virzienam, piemērots ir zīmju tests. Ielieciet starpības atsevišķā kolonnā un salīdziniet to ar 0; skat. [Viena grupa pret zināmu vērtību](one-sample.md).

## Piemērs

Vai vērtējums starp pirmo un otro eksāmenu mainījās? *Rokasgrāmatas pētījums*: `exam_1` un `exam_2`, pāru *t* tests.

> Vidējais vērtējums pirmajā eksāmenā bija {{paired.before|local}}, otrajā – {{paired.after|local}}. Vidējā izmaiņa ({{paired.change|local}} punkti) nebija statistiski nozīmīga, 95% TI [{{paired.low|local}}; {{paired.high|local}}], *t*({{paired.df}}) = {{paired.t|local}}, *p* {{paired.p|local}}, *d*z = {{paired.dz|local}}, 95% TI [{{paired.dz_low|local}}; {{paired.dz_high|local}}] (*N* = {{paired.n}}).

## Kā to lasīt

- Programma rēķina *pēc mīnus pirms*. Pozitīva izmaiņa ir pieaugums.
- Intervālā ir 0, tātad dati atbilst arī tam, ka izmaiņu nav. Tie atbilst arī {{paired.high}} punktu pieaugumam. *Nav nozīmīgs* nenozīmē *nav izmaiņu*; skat. [Ja rezultāts nav nozīmīgs](no-effect.md).
- *d*z dala vidējo izmaiņu ar izmaiņu standartnovirzi [@effect]. To nevar salīdzināt ar divu neatkarīgu grupu *g*.

Vilkoksona testam norādiet *W*, *p*, abas mediānas un rangu biseriālo *r* [@kerby2014]: tiem pašiem vērtējumiem *W* = {{wilcoxon.w}}, *p* {{wilcoxon.p}}, *r* = {{wilcoxon.r}}, 95% TI [{{wilcoxon.r_low}}, {{wilcoxon.r_high}}].

Ja rezultāts ir “jā” vai “nē”, neder neviens no abiem testiem: skat. [Jā vai nē pirms un pēc](change-of-share.md).

> [!WARNING]
> Pārmaiņām no “pirms” uz “pēc” var būt daudz iemeslu: vingrināšanās, laiks, vieglāks eksāmens. Bez salīdzinājuma grupas nevar teikt, ka tās izraisīja jūsu iejaukšanās.
