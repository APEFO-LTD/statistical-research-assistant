---
title: Korelācija, ja citi mainīgie ir nemainīgi
summary: Parciālā korelācija: kas starp diviem mainīgajiem paliek, kad atņem to taisnās sakarības ar kontroles mainīgajiem.
keywords: parciālā korelācija, kontroles mainīgie, kovariāti, trešais mainīgais, jaucējfaktors, nulles kārtas korelācija, supresors, kolaiders, parciālais Spīrmens, partial correlation
---
Studentiem, kas vairāk vingrinās, rezultāti ir labāki. Varbūt viņi jau agrāk bija labāki. Parciālā korelācija jautā: vai vingrināšanās un rezultāts ir saistīti arī *starp cilvēkiem ar vienādu agrāko rezultātu*?

## Ko dara programma

Tā novelk taisni vai plakni no kontroles mainīgajiem uz katru no abiem mainīgajiem un korelē to, kas paliek pāri. Ja neviens no abiem nav saistīts ar kontroles mainīgajiem, nekas nemainās. Par katru kontroles mainīgo brīvības pakāpju skaits samazinās par vienu.

- **Parciālais Pīrsona *r*:** kvantitatīvi mainīgie un taisnas sakarības.
- **Parciālais Spīrmena ρ:** tas pats ar rangiem. Tas tur nemainīgus kontroles mainīgo *rangus*, un tas ir cits jautājums. Abi koeficienti nav viena skaitļa varianti.

Intervāls izmanto Fišera *z*, izlases lielumu samazinot par kontroles mainīgo skaitu [@cohen2003].

## Piemērs

Paraugdati *Pirms un pēc semināra* (`sample_workshop.csv`): `practice_hours` un `test_score`, `prior_score` paliekot nemainīgam.

> Vingrināšanās un testa rezultāts korelēja ar *r* = {{partial.plain|local}}. Ja agrākais rezultāts bija nemainīgs, korelācija bija *r*({{partial.df}}) = {{partial.r|local}}, 95% TI [{{partial.r_low|local}}; {{partial.r_high|local}}], *p* {{partial.p|local}} (*n* = {{partial.n}}).

Vienmēr norādiet abus skaitļus. Lasītājs grib redzēt, ko kontroles mainīgais mainīja.

## Kontroles mainīgo izvēle

Šim lēmumam vajadzīgas jūsu zināšanas par tēmu; nekāda skaitļu tabula to nepieņems [@rohrer2018].

- **Turiet nemainīgu** to, kas var ietekmēt abus mainīgos un bija pirms tiem, piemēram, agrākās zināšanas.
- **Neturiet nemainīgu** to, kas ir ceļā no viena uz otru. Ja vingrināšanās uzlabo pierakstus un pieraksti uzlabo rezultātu, tad nemainīgi pieraksti atņem daļu no tā, ko meklējat.
- **Neturiet nemainīgas** abu kopīgās *sekas*. Tās var radīt korelāciju, kuras nav.

Kontroles mainīgos ierakstiet plānā. Izmēģināt vairākus komplektus un paturēt to, kuram *p* ir mazs, ir slēpta testu saime; skat. [Daudzi testi uzreiz](multiple-tests.md).

## Ko pārbaudīt

- Aplūkojiet diagrammu ar to, kas paliek pāri. Līkne vai viens galējs punkts maldina tāpat kā jebkurā korelācijā.
- Ja kontroles mainīgie izskaidro mainīgo gandrīz pilnībā, korelēt nav gandrīz ko. Programma pasaka, cik paliek, un apstājas, ja nepaliek nekas.
- Tiek ņemti tikai cilvēki ar visām vērtībām, tāpēc abas piemēra korelācijas ir par tiem pašiem cilvēkiem.
- Kontroles mainīgais, kas mērīts ar kļūdu, ir nemainīgs tikai daļēji [@westfall2016]. Viens jautājums par agrākām zināšanām labu daļu no tām atstāj rezultātā.

> [!WARNING]
> *Nemainīgs* ir aritmētika, nevis eksperiments. Tas, ko neizmērījāt, nemainīgs nav, un parciālā korelācija cēloni neparāda.

Ja interesē vairāk nekā divi mainīgie vai vajadzīga prognoze, lietojiet [lineāro regresiju](linear-regression.md). Tā prediktorus tur nemainīgus tāpat un dod koeficientu iznākuma mērvienībās.
