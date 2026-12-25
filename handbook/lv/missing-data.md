---
title: Trūkstošie dati
summary: Kāpēc atbildes trūkst, ko tas nodara rezultātam, ko programma dara ar nepilnām rindām un kas par to jāziņo.
keywords: trūkstošās vērtības, izlaistas atbildes, listwise, pairwise, pilnie gadījumi, MCAR, MAR, MNAR, imputācija, atbirums, missing data
---
## Trīs trūkuma veidi

Šo iedalījumu aizsāka Rubins [-@rubin1976]:

- **Pilnīgi nejaušs (MCAR):** viena lapa nav izdrukāta. Pārējie dati ir mazāka, bet godīga izlase.
- **Nejaušs, ja ņem vērā zināmo (MAR):** vecāki cilvēki biežāk izlaiž jautājumu par sociālajiem tīkliem, un vecumu jūs zināt. Analīze, kurā ņemts vērā vecums, to var izlīdzināt.
- **Nav nejaušs (MNAR):** cilvēki ar lieliem parādiem neatbild uz jautājumu par parādiem. Atlikušās atbildes ir nobīdītas, un dati vien neparāda, cik daudz.

Tests var liecināt pret pirmo veidu [@little1988]; šajā programmā tāda nav. Neviens tests nevar atšķirt otro veidu no trešā, jo atbilde slēpjas vērtībās, kuru jums nav. Padomājiet, kāpēc cilvēki neatbildēja, un pierakstiet to.

## Ko dara programma

- Katra analīze izmanto rindas, kas ir pilnas *tās* mainīgajiem, un pasaka, cik rindu izlaists.
- Korelāciju tabulā katram pārim ir savs izlases apjoms.
- Skalas rādītājs ievēro jūsu noteikumu: atbildēti vismaz tik un tik apgalvojumi, citādi rādītāja nav.
- Nekas netiek aizpildīts. Daudzkārtējās imputācijas šeit nav; to dara specializēti rīki, piemēram, R pakotne *mice*.

## Cik ir par daudz?

Procents vien uz to neatbild. Ko trūkstošas vērtības nodara rezultātam, ir atkarīgs no trim lietām kopā:

1. **Kāpēc to trūkst.** Daži procenti, kas zuduši iznākumam svarīga iemesla dēļ, var nobīdīt rezultātu vairāk nekā piektā daļa, kas zudusi pilnīgi nejauši.
2. **Kur to trūkst:** rezultāta mainīgajā vai prediktorā, vienā grupā vairāk nekā citā, vienā mērījumu reizē vai visās.
3. **Kādu analīzi lietojat.** Nepilnu rindu izlaišana vienmēr samazina precizitāti. Tā nerada nobīdi, ja vērtības trūkst pilnīgi nejauši, un regresijā arī tad, ja iemesls ir atkarīgs tikai no modeļa prediktoriem. Citādi tā nobīdi var radīt [@hughes2019; @schafer2002].

Tāpēc robežas, piemēram, 5% vai 10%, nav drošs noteikums, un trūkstošo vērtību daļai vienai pašai nevajadzētu noteikt metodi [@madleydowd2019]. Salīdziniet tos, kas atbildēja, ar tiem, kas neatbildēja, visā, ko par abiem zināt, un pārrunājiet atšķirību.

> No {{study.rows}} studentiem {{exam2.missing}} nebija otrā eksāmena vērtējuma, un viņi nav iekļauti analīzēs, kurās to izmanto ({{exam2.n}} pilni gadījumi).

Šis teikums apraksta `exam_2` datu kopā *Rokasgrāmatas pētījums*.

> [!WARNING]
> Neaizstājiet trūkstošās atbildes ar kolonnas vidējo. Tad datu izkliede izskatās mazāka, nekā ir, sakarības tiek izkropļotas, un *p* vērtības ir par mazām.
