---
title: Divi mērījumi tiem pašiem cilvēkiem
summary: Pāru t tests un Vilkoksona zīmju rangu tests pārmaiņām starp divām reizēm.
keywords: pāru t tests, atkarīgas izlases, pirms un pēc, Vilkoksona, dz, atkārtots mērījums, izmaiņas, paired t test, Wilcoxon
---
Lietojiet šos testus, ja katrā rindā ir divas viena cilvēka vai saskaņota pāra vērtības: pirms un pēc, kreisā un labā, vīrs un sieva.

## Kurš tests

- **Pāru *t* tests:** rezultāta mainīgais ir kvantitatīvs. Tas pārbauda, vai *starpību* vidējais ir nulle.
- **Vilkoksona zīmju rangu tests:** mainīgais ir ordināls, vai starpībās ir galējas vērtības. Tas sarindo starpības un izlaiž pārus bez pārmaiņām.

Svarīgs ir starpību sadalījums, nevis abu kolonnu sadalījums.

## Piemērs

Vai vērtējums starp pirmo un otro eksāmenu mainījās?

> Vidējais vērtējums pirmajā eksāmenā bija {{paired.before|local}}, otrajā – {{paired.after|local}}. Vidējā izmaiņa ({{paired.change|local}} punkti) nebija statistiski nozīmīga, 95% TI [{{paired.low|local}}; {{paired.high|local}}], *t*({{paired.df}}) = {{paired.t|local}}, *p* {{paired.p|local}}, *d*z = {{paired.dz|local}} (*N* = {{paired.n}}).

## Kā to lasīt

- Programma rēķina *pēc mīnus pirms*. Pozitīva izmaiņa ir pieaugums.
- Intervālā ir 0, tātad dati atbilst arī tam, ka izmaiņu nav. Tie atbilst arī {{paired.high}} punktu pieaugumam. *Nav nozīmīgs* nenozīmē *nav izmaiņu*; skat. [Ja rezultāts nav nozīmīgs](no-effect.md).
- *d*z dala vidējo izmaiņu ar izmaiņu standartnovirzi. To nevar salīdzināt ar divu neatkarīgu grupu *g*.

> [!WARNING]
> Pārmaiņām no “pirms” uz “pēc” var būt daudz iemeslu: vingrināšanās, laiks, vieglāks eksāmens. Bez salīdzinājuma grupas nevar teikt, ka tās izraisīja jūsu iejaukšanās.
