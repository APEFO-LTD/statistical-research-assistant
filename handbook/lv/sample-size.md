---
title: Cik dalībnieku vajag?
summary: Četri godīgi veidi, kā pamatot izlases apjomu, un kāpēc īkšķa likums ir tikai sākums.
keywords: jauda, statistiskā jauda, izlases apjoms, izlases lielums, N, G*Power, precizitāte, minimālā izlase, sample size, power
---
Izlases apjomu izlemiet pirms datu vākšanas un pierakstiet pamatojumu. Šī programma to iepriekš neaprēķina; to dara bezmaksas rīki, piemēram, G\*Power [@faul2007].

## Četri pamatojuma veidi

Prakses pārskatā minēti šie un vēl citi [@lakens2022]:

- **Jauda.** Izvēlieties mazāko efektu, kas jums būtu svarīgs, α = .05 un jaudu vismaz .80, un aprēķiniet vajadzīgo apjomu.
- **Precizitāte.** Izvēlieties, cik platu ticamības intervālu varat pieņemt.
- **Visi.** Jūs mērāt visu interesējošo grupu, piemēram, visus viena uzņēmuma darbiniekus.
- **Iespējas.** Jūsu rīcībā esošajā laikā var sasniegt 90 cilvēkus. Tas ir pieņemami. Pasakiet, kādus efektus šāda izlase var atklāt.

## Ko nozīmē jauda

Jauda ir varbūtība, ka tests atradīs noteikta lieluma efektu, ja tas tiešām pastāv [@cohen1988]. Divām grupām un divpusējam testam ar α = .05 un jaudu .80 vajag aptuveni:

| Efekts (Koena *d*) | Cilvēki katrā grupā |
|---|---|
| 0.80 | 26 |
| 0.50 | 64 |
| 0.20 | 394 |

Uz pusi mazākam efektam vajag aptuveni četras reizes vairāk cilvēku. Mazi efekti ir ierasti, tāpēc mazas izlases tos bieži nepamana.

Korelācijai ar to pašu α un jaudu vajag aptuveni 30 cilvēku, lai atklātu koeficientu .50, aptuveni 85 koeficientam .30 un aptuveni 780 koeficientam .10. Izlase ar 50 cilvēkiem ar šādu jaudu atklāj tikai korelācijas no aptuveni .39.

## Jūsu programmas prasības

Dažas studiju programmas nosaka minimumu, piemēram, 30 cilvēku katrā salīdzināmajā grupā vai 50 korelācijai; skat. [Jūsu universitātes prasības](university-requirements.md). Uztveriet šādu skaitli kā zemāko robežu, nevis kā pierādījumu, ka izlase ir pietiekama.

> [!WARNING]
> Jauda, kas pēc pētījuma aprēķināta no jūsu pašu rezultāta, neko jaunu nepasaka: tā citiem vārdiem atkārto p vērtību [@hoenig2001]. Norādiet ticamības intervālu.
