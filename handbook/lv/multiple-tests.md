---
title: Daudzi testi uzreiz
summary: Kāpēc kļūdainas atradnes risks aug līdz ar testu skaitu un ko katra korekcija spēj un ko nespēj.
keywords: daudzkārtējie salīdzinājumi, Bonferroni, Holma, Benjamini-Hochberg, FDR, saimes kļūda, korekcija, koriģētā p vērtība, nekoriģētā p vērtība, multiple testing
---
Testam ar α = .05 ir 5% viltus trauksmes risks, *ja tā nulles hipotēze ir patiesa*. Tagad ņemsim desmit *neatkarīgus* testus, kuros *nav neviena* no desmit efektiem. Statistiķi to sauc par *globālo nulles hipotēzi*. Varbūtība, ka būs vismaz viena viltus trauksme, tad ir 1 − .95¹⁰, aptuveni 40%.

Svarīgi ir abi nosacījumi. Testi ar tiem pašiem cilvēkiem parasti ir saistīti; tad šī varbūtība ir kaut kur starp 5% un 50%. Un, ja daži efekti patiešām ir, viltus trauksmju var būt mazāk. Piemērs rāda virzienu, nevis jūsu precīzo risku.

## Testu saime

Testi, kas atbild uz *vienu jautājumu*, veido saimi: piemēram, stresa korelācijas ar četriem citiem mainīgajiem. Koriģējiet saimes ietvaros. Atsevišķiem, iepriekš plānotiem jautājumiem daudzi metodologi kopīgu korekciju neprasa, taču dažādās nozarēs rīkojas atšķirīgi [@shaffer1995]. Jautājiet darba vadītājam un darbā pasakiet, ko koriģējāt un ko ne.

## Kura korekcija

| Korekcija | Ko tā ierobežo | Kad tā ir spēkā | Tās robežas |
|---|---|---|---|
| **Holma** | Risku iegūt kaut vienu viltus trauksmi saimē | Vienmēr, lai kā testi būtu saistīti [@holm] | Īstus efektus palaiž garām biežāk nekā bez korekcijas |
| **Bonferroni** | To pašu | Vienmēr [@dunn1961] | Nekad nav labāka par Holma korekciju, bieži stingrāka. Tās priekšrocība ir vienkāršība: *p* reiz testu skaits |
| **Benjamini–Hochberg** | Gaidāmo kļūdaino atradņu *daļu* starp nozīmīgajiem rezultātiem | Testiem, kas ir neatkarīgi vai saistīti pozitīvi [@benjamini1995; @benjamini2001] | Neko nepasaka par atsevišķu atradumu: no 20 nozīmīgiem rezultātiem ar .05 vidēji viens var būt kļūdains |

Programma lieto Holma korekciju, ja neizvēlaties citu. Benjamini–Hochberg der izpētes darbam ar daudziem testiem, kur atradumus pārbaudīs nākamais pētījums. Tā neder apgalvojumam, kam jābūt spēkā katrai atsevišķai hipotēzei.

## Ko nespēj neviena korekcija

- Tā aptver tikai tos testus, ko nosaucat. Analīzes, kas izmēģinātas un atskaitē nav minētas, paliek nekoriģētas.
- Tā nemaina ne koeficientu, ne tā ticamības intervālu. Intervāli paliek *individuāli*; skat. [Ticamības intervāli](confidence-intervals.md).
- Tā neizlabo nobīdītu izlasi, vāju mērījumu vai nepareizu modeli.
- Nekoriģējiet divreiz: pāru salīdzinājumi pēc ANOVA un Kraskela–Volisa testa jau ir koriģēti.

## Piemērs

*Rokasgrāmatas pētījumā* `stress` korelēts ar `sleep_hours`, `engagement`, `exam_2` un `study_hours`, lietojot Pīrsona *r*, vienā metodes *Korelācijas: viens mainīgais ar vairākiem* reizē. Rādītājus `stress` un `engagement` izveido [2. pamācībā](tutorial-scales.md).

| Mainīgais | *r* | *p* bez korekcijas | *p* pēc Holma |
|---|---|---|---|
| Miegs | {{corr_sleep.r}} | {{corr_sleep.p}} | {{holm.sleep}} |
| Iesaiste | {{corr_eng.r}} | {{corr_eng.p}} | {{holm.eng}} |
| Otrais eksāmens | {{corr_exam.r}} | {{corr_exam.p}} | {{holm.exam}} |
| Mācību stundas | {{corr_hours.r}} | {{corr_hours.p}} | {{holm.hours}} |

Korelācija ar eksāmenu viena pati ir zem .05, bet pēc korekcijas vairs nav. Ziņojiet, ka šajā saimē tā nav statistiski nozīmīga. Pats koeficients nemainās.

## Kā ziņot

> Četru korelāciju *p* vērtības koriģētas ar Holma metodi; 95% ticamības intervāli ir individuāli.

Nekad nerakstiet koriģētu *p* vērtību, to nepasakot, un arī nekoriģētu, ko lasītājs varētu uzskatīt par koriģētu. Programma nosauc abas: *p (bez korekcijas)* un *p (Holma korekcija)*.

> [!WARNING]
> Izlemiet, kas ir saime, pirms redzat rezultātus. Sadalīt vienu saimi mazākās, lai izvairītos no korekcijas, ir pretrunā tās jēgai.
