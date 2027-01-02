---
title: Procenti: viena daļa vai divu daļu starpība
summary: Viena procenta intervāls, tests pret zināmu daļu un divu grupu atšķirība procentpunktos.
keywords: daļa, procenti, proporcija, vienas daļas tests, divas daļas, binomiālais tests, Vilsona intervāls, risku starpība, risku attiecība, izredžu attiecība, procentpunkti, proportion, two proportions
---
*Vai jūs ieteiktu šo semināru?* Atbilde ir kategorija, un ziņojat jūs daļu: cik no tiem, kas atbildēja, teica *jā*.

## Viena daļa

Katram izlases procentam pienākas intervāls. Programma dod Vilsona intervālu [@wilson1927]. Tas paliek starp 0 un 100%, nav simetrisks un mazās izlasēs tur solīto daudz labāk nekā mācību grāmatu formula [@brown2001]. Blakus ir Klopera un Pīrsona eksaktais intervāls: tas nekad neaptver par maz un tāpēc ir platāks.

Daļu var pārbaudīt pret vērtību, ko zināt no citurienes. Tad *p* vērtība ir eksaktā binomiālā, lai cik liela būtu izlase.

## Divas grupas

Divām neatkarīgām grupām programma rāda abas daļas, to starpību *procentpunktos* ar Ņūkomba intervālu [@newcombe1998] un testu. Tests ir Fišera eksaktais tests, kas der arī maziem skaitiem. Tā vietā var izvēlēties *z* testu; tas ir Pīrsona χ² bez korekcijas, un tam vajadzīgi sagaidāmie biežumi apmēram no 5. Intervālu un testu aprēķina dažādi, tāpēc pie robežas tie var nesakrist.

Daļas salīdzina vēl divi skaitļi, un tie nav viens un tas pats:

- **Attiecība** dala vienu daļu ar otru.
- **Izredžu attiecība** dala izredzes, *jā* pret *nē*. Ja kategorija ir bieža, tā ir daudz tālāk no 1 nekā attiecība.

Vispirms norādiet abus procentus. Attiecība 2 var nozīmēt 40% pret 20% vai 2% pret 1%.

## Piemērs

Paraugdati *Pirms un pēc semināra* (`sample_workshop.csv`), `would_recommend` un `format`. Pieņemsim, ka iepriekšējos gados semināru ieteica 70% dalībnieku.

> Semināru ieteiktu {{share.count}} no {{share.n}} studentiem, kas atbildēja ({{share.value|local}}%, 95% TI [{{share.value_low|local}}; {{share.value_high|local}}]), vairāk nekā 70% iepriekšējos gados, eksaktais binomiālais tests, *p* {{share.p|local}}. Pēc nedēļas nogales formas to ieteica {{shares.pct_b|local}}%, pēc vakara formas {{shares.pct_a|local}}%, starpība {{shares.more|local}} procentpunkti, 95% TI [{{shares.more_low|local}}; {{shares.more_high|local}}], Fišera eksaktais tests, *p* {{shares.p|local}}.

Abu daļu attiecība, vakara pret nedēļas nogales, ir {{shares.ratio|local}}, izredžu attiecība – {{shares.odds|local}}. Nelasiet izredžu attiecību kā “četras reizes retāk”: 73 un 92 no simta neatšķiras četras reizes.

Formu studenti izvēlējās paši. Atšķirība var rasties no tā, kam patīk nedēļas nogale.

## Ja skaits ir 0 vai visi

Neviens no 30 cilvēkiem neziņo par blakusparādību. Daļa ir 0%, un intervāls tomēr sniedzas no 0 līdz 11%. No tā neizriet, ka *tā nenotiek nekad*. Programma tādus intervālus parāda un pasaka, ja attiecību nevar aprēķināt.

## Vispirms pārbaudiet

- Viens cilvēks, viena atbilde. Tiem pašiem cilvēkiem divos laikos skat. [Jā vai nē pirms un pēc](change-of-share.md); jautājumam ar vairākām atbildēm skat. [Jautājumi ar vairākām atbildēm](several-answers.md).
- Pasakiet, kas ir bāzē. Programma dala ar tiem, kas atbildēja, un nosauc, cik neatbildēja.
- Nosauciet kategoriju, ko skaitāt. *31% nē* un *69% jā* ir viens un tas pats rezultāts, bet to attiecības ne.

> [!WARNING]
> Arī aptaujai, kurā atbildēja tas, kurš uzklikšķināja uz saites, ir intervāls. Tas apraksta nejaušas izlases nenoteiktību, nevis atšķirību starp tiem, kas atbildēja, un tiem, kas ne.
