---
title: Trīs vai vairāk atkārtoti mērījumi
summary: Atkārtotu mērījumu ANOVA un Frīdmana tests tiem pašiem cilvēkiem 3–8 reizēs.
keywords: atkārtotu mērījumu ANOVA, Frīdmana, sfēriskums, Grīnhausa-Geisera, Kendala W, daļējais eta kvadrāts, longitudināls, mērījumu reizes, repeated measures, Friedman
---
Katram cilvēkam ir 3–8 viena rādītāja vērtības, katrai reizei sava kolonna.

## Kurš tests

- **Atkārtotu mērījumu ANOVA:** rezultāta mainīgais ir kvantitatīvs. Tā salīdzina reižu vidējos.
- **Frīdmana tests:** mainīgais ir ordināls. Tas salīdzina rangus katra cilvēka ietvaros.

Abi izmanto tikai cilvēkus, kas izmērīti visās reizēs.

## Sfēriskums – par to parūpējas programma

Atkārtotu mērījumu ANOVA pieņem, ka starpības starp reizēm variē vienādi (*sfēriskums*). Programma to netestē, lai pēc tam izlemtu. Tā vienmēr koriģē brīvības pakāpes pēc Grīnhausa un Geisera. Koeficients ε rāda korekcijas lielumu: 1 nozīmē, ka tās nav.

## Piemērs

Paraugā *Trīs mērījumu reizes* ir 32 cilvēku stress pirms kursa, tā laikā un pēc tā; vienam trūkst vērtības.

> Stress mērījumu reizēs atšķīrās, *F*({{rm.df1|local}}; {{rm.df2|local}}) = {{rm.f|local}}, *p* {{rm.p|local}} (ar Grīnhausa–Geisera korekciju, ε = {{rm.epsilon|local}}), daļējais η² = {{rm.eta2|local}}, *N* = {{rm.n}}.

Frīdmana testam: χ²({{friedman.df}}, *N* = {{friedman.n}}) = {{friedman.chi2}}, *p* {{friedman.p}}, Kendala *W* = {{friedman.w}}.

## Kuras reizes atšķiras

Programma salīdzina katru reižu pāri ar pāru *t* testiem vai Vilkoksona testiem un koriģē *p* vērtības pēc Holma.

> [!NOTE]
> Diviem faktoriem (piemēram, laikam un grupai) vajag jauktu plānojumu, kura šai programmai nav. Ja grupas katrā reizē salīdzina atsevišķi, tas neatbild uz jautājumu, vai tās mainījās atšķirīgi.
