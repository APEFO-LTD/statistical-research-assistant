---
title: Kāpēc skaitlis var atšķirties no SPSS
summary: Sešpadsmit vietas, kur pareizas programmas dod dažādus skaitļus, un ar kuru SPSS rindu salīdzināt.
keywords: SPSS atšķirība, cits rezultāts, nesakrīt, kvartiles, procentiles, equal variances not assumed, Bonferroni, eksakts, asimptotisks, SPSS difference
---
Divas pareizas programmas var rādīt dažādus skaitļus, jo lieto atšķirīgas definīcijas vai noklusējumus. Labā kolonna balstās uz SPSS dokumentāciju [@spssdocs]. Salīdziniet vienādu ar vienādu:

| Analīze | Šajā programmā | Programmā SPSS salīdziniet ar |
|---|---|---|
| Divas grupas, vidējie | Velča *t* tests | Rinda *Equal variances not assumed* |
| Levēna tests | Attālumi no mediānas | *Based on Median* sadaļā Explore |
| Hedžesa *g* | Izplatīts korekcijas tuvinājums | *Hedges’ correction*; trešais cipars aiz komata var atšķirties |
| Manna–Vitnija *U* | Pirmās grupas *U* | SPSS rāda mazāko no divām vērtībām; *p* ir tāda pati |
| Kraskela–Volisa pāri | Danna tests ar Holma korekciju | SPSS koriģē pēc Bonferroni, tāpēc tās koriģētā *p* ir tikpat liela vai lielāka |
| Divi grupu mainīgie | II vai III tipu izvēlaties jūs | *Univariate* lieto III tipu, ja vien to nemaina sadaļā *Model* |
| Atkārtoti mērījumi | Grīnhausa–Geisera korekcija | Rinda *Greenhouse-Geisser* |
| Spīrmena ρ | *p* ar permutācijām līdz 500 gadījumiem | SPSS lieto tuvinājumu; to piedāvā arī *Korelācijas: viens mainīgais ar vairākiem* |
| 2 × 2 tabula | Pīrsona χ² bez korekcijas | *Pearson Chi-Square*, nevis *Continuity Correction* |
| Loģistiskā regresija ar kategorijām | Atsauces kategoriju nosaucat jūs | *Categorical* ņem pēdējo, ja vien to nemaina; ar citu atsauci atšķiras izredžu attiecības, bet ne modelis |
| Maknemara tests | *p* no binomiālā sadalījuma jebkuram izmaiņu skaitam | *2 Related Samples* to lieto tikai tad, ja mainījās mazāk nekā 25 cilvēki; šeit var izvēlēties χ² |
| Viena vai divas procentu vērtības | Vilsona un Ņūkomba intervāls | *Proportions* piedāvā vairākus: izvēlieties *Wilson Score* un *Newcombe* |
| Kvartiles | Lineāra interpolācija (7. tips) [@hyndman1996] | SPSS lieto citu definīciju; mazās izlasēs atšķirība ir redzama |
| Makdonalda ω | Maksimālā ticamība uz korelācijām | Cits novērtētājs; otrais cipars aiz komata var atšķirties |
| EFA | Faktoru skaitu izvēlaties jūs | Iestatiet to pašu metodi, skaitu un rotāciju; zīmes var būt pretējas |
| Butstrapa intervāli | Nemainīga sākumvērtība (*seed*) | Cita nejauša izloze; atšķiras pēdējie cipari |

## Ja atšķirība ir liela

Tad atšķiras kaut kas cits. Pārbaudiet šādā secībā:

1. **Gadījumu skaits.** Atšķirīgs *N* nozīmē, ka ar trūkstošajām vērtībām rīkojās atšķirīgi.
2. **Trūkstošo vērtību kodi.** Vai 99 vienā programmā ir kods, bet otrā – vērtība?
3. **Apgrieztie apgalvojumi.** Vai tie apgriezti, pirms veidots rādītājs?
4. **Filtrs vai svari,** kas SPSS vēl ir ieslēgti.
5. **Mainīgie.** Varbūt tā ir vecāka faila versija?

## p vērtība .000

SPSS rāda .000, ja *p* ir mazāka par .0005. Rakstiet *p* < 0,001.

> [!TIP]
> Atskaitē norādiet programmu un versiju un precīzi nosauciet metodi: *Velča t tests*, nevis tikai *t tests*. Tad lasītājs nelielu atšķirību varēs izskaidrot.
