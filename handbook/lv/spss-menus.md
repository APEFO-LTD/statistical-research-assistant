---
title: SPSS izvēlnes un to atbilstība šeit
summary: Biežākās SPSS izvēlnes komandas un to vieta šajā programmā, arī tas, kā nav.
keywords: SPSS izvēlne, Analyze, Transform, Data, Graphs, atbilstība, kur ir, crosstabs, frequencies, recode, compute, select cases, SPSS menu
---
Kreisajā kolonnā ir SPSS angļu izvēlnes komandas [@spssdocs].

| Programmā SPSS | Šeit |
|---|---|
| Variable View: Measure | *Dati → Mainīgie*, mērījumu līmenis |
| Transform → Recode into Different Variables | *Dati → Sagatavošana*, pārkodēšana |
| Transform → Compute, `MEAN.5(…)` | *Dati → Skalas*, vidējais ar atbildēto apgalvojumu minimumu |
| Frequencies, Descriptives | *Aprakstošā statistika*, viens mainīgais vai daudzi |
| Explore | *Sadalījuma izpēte* |
| Multiple Response → Define Variable Sets, Frequencies | *Dati → Vairākas atbildes* un *Jautājumi ar vairākām atbildēm* |
| Multiple Response → Crosstabs | Turpat, *Arī katrai grupai pēc*; ar grupu testu, ja to izvēlaties |
| Crosstabs ar hī kvadrātu | *Hī kvadrāta neatkarības tests* |
| One-Sample T Test | *Viena izlase pret zināmu vērtību*, *t* |
| One-Sample Proportions | *Viena daļa* |
| Independent-Samples Proportions | *Divas neatkarīgas daļas* |
| Independent-Samples T Test | *Divas neatkarīgas grupas*, Velča *t* |
| Paired-Samples T Test | *Divi saistīti mērījumi* |
| One-Way ANOVA ar post hoc testiem | *Trīs vai vairākas grupas* un tās pāru salīdzinājumi |
| Univariate ar kovariātu | *ANCOVA* |
| Univariate ar diviem fiksētiem faktoriem | *Divi grupu mainīgie (divfaktoru ANOVA)* |
| Repeated Measures, viens faktors | *Trīs vai vairāki atkārtoti mērījumi* |
| Nonparametric: 2 Independent Samples | *Divas neatkarīgas grupas*, Manna–Vitnija *U* |
| Nonparametric: K Independent Samples | *Trīs vai vairākas grupas*, Kraskela–Volisa tests |
| Nonparametric: 2 Related Samples | *Divi saistīti mērījumi*, Vilkoksona tests |
| Nonparametric: K Related Samples | *Trīs vai vairāki atkārtoti mērījumi*, Frīdmana tests |
| Nonparametric: Chi-Square | *Sadalījums pret sagaidāmo* |
| Nonparametric: 2 Related Samples, McNemar | *Daļas izmaiņa tiem pašiem cilvēkiem* |
| Correlate → Bivariate | *Korelācija* vai daudzu korelāciju tabula |
| Correlate → Partial | *Parciālā korelācija* |
| Regression → Linear | *Lineārā regresija*; ar kategorijām – *Lineārais modelis ar kategoriāliem kovariātiem* |
| Regression → Binary Logistic | *Binārā loģistiskā regresija*; ar kategorijām – *Loģistiskā regresija ar kategoriāliem prediktoriem* |
| Dimension Reduction → Factor | *Izpētošā faktoru / komponentu analīze* |
| Scale → Reliability Analysis | *Skalas kvalitāte: α, ω un apgalvojumu diagnostika* |
| PROCESS 1., 4., 7. un 14. modelis | *Moderācija*, *Mediācija*, *Nosacīts process* |
| Chart Builder | *Rediģēt diagrammu* pie rezultāta |

## Kas šeit nav pieejams

- Select Cases, Split File un Weight Cases: apakškopu sagatavojiet pirms faila atvēršanas.
- ANOVA ar trim vai vairāk faktoriem, MANOVA, jauktie plānojumi un jauktie modeļi.
- Testi vairāk nekā divām kategorijām tiem pašiem cilvēkiem, piemēram, McNemar–Bowker un Cochran *Q*.
- Ordinālā un multinominālā regresija, izdzīvošanas analīze, klasteru analīze.
- Sintakse un makro.

Ja jums vajag kādu no tiem, palieciet pie SPSS vai šim solim izmantojiet R, jamovi vai JASP un to norādiet atskaitē.

> [!NOTE]
> SPSS un PROCESS ir citu uzņēmumu un autoru produkti. Šī programma ar tiem nav saistīta un pilnībā neaizstāj nevienu no tiem.
