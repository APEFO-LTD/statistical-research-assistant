---
title: Trūkstošie dati
summary: Kāpēc atbildes trūkst, ko programma dara ar nepilnām rindām un kas par to jāziņo.
keywords: trūkstošās vērtības, izlaistas atbildes, listwise, pairwise, pilnie gadījumi, MCAR, MAR, MNAR, imputācija, atbirums, missing data
---
## Trīs trūkuma veidi

- **Pilnīgi nejaušs:** viena lapa nav izdrukāta. Pārējie dati ir mazāka, bet godīga izlase.
- **Nejaušs, ja ņem vērā zināmo:** vecāki cilvēki biežāk izlaiž jautājumu par sociālajiem tīkliem, un vecumu jūs zināt.
- **Nav nejaušs:** cilvēki ar lieliem parādiem neatbild uz jautājumu par parādiem. Atlikušās atbildes ir nobīdītas, un dati vien neparāda, cik daudz.

Neviens tests nevar pierādīt, kurš veids ir jums. Padomājiet, kāpēc cilvēki neatbildēja.

## Ko dara programma

- Katra analīze izmanto rindas, kas ir pilnas *tās* mainīgajiem, un pasaka, cik rindu izlaists.
- Korelāciju tabulā katram pārim ir savs izlases apjoms.
- Skalas rādītājs ievēro jūsu noteikumu: atbildēti vismaz tik un tik apgalvojumi, citādi rādītāja nav.
- Nekas netiek aizpildīts. Daudzkārtējās imputācijas šeit nav; to dara specializēti rīki, piemēram, R pakotne *mice*.

## Cik ir par daudz?

Pamatotas vispārējas robežas nav. Daži procenti bez likumsakarības reti maina secinājumu. Ja trūkst vairāk, salīdziniet tos, kas atbildēja, ar tiem, kas neatbildēja, un pārrunājiet atšķirību.

> No {{study.rows}} studentiem {{exam2.missing}} nebija otrā eksāmena vērtējuma, un viņi nav iekļauti analīzēs, kurās to izmanto ({{exam2.n}} pilni gadījumi).

> [!WARNING]
> Neaizstājiet trūkstošās atbildes ar kolonnas vidējo. Tad datu izkliede izskatās mazāka, nekā ir, un p vērtības ir par mazām.
