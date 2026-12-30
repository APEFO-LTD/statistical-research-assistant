---
title: Ticamības intervāli
summary: Kā lasīt intervālu, kad tas saskan ar testu un kāpēc vairums intervālu runā tikai par vienu novērtējumu.
keywords: TI, CI, 95% ticamības intervāls, precizitāte, kļūdas robeža, butstrapa metode, nenoteiktība, individuāls intervāls, vienlaicīgs intervāls, confidence interval
---
Novērtējums no izlases nekad nav precīzs. 95% ticamības intervāls rāda patieso vērtību diapazonu, kas samērā labi atbilst jūsu datiem un modelim.

## Kā to lasīt

*Rokasgrāmatas pētījumā* klātienes un tiešsaistes studentu (`course_format`) otrā eksāmena vērtējums (`exam_2`) atšķīrās par {{welch.diff}} punktiem, 95% TI [{{welch.low}}, {{welch.high}}].

- **Novērtējums** ir skaitlis {{welch.diff}}, nevis intervāla vidus. Šeit tie sakrīt, jo intervāls pēc *t* sadalījuma ir simetrisks. Daudzi intervāli tādi nav; skat. tālāk.
- **Platums** ir precizitāte. Šaurs intervāls rodas, ja cilvēku ir daudz vai vērtību izkliede ir maza.
- **Gali** ir vērti katrs savu teikumu: vai {{welch.low}} punktu starpība būtu svarīga? Vai {{welch.high}}?

## Nesimetriski intervāli

Korelāciju, α, izredžu attiecību un ar butstrapa metodi iegūtie intervāli var sniegties tālāk uz vienu pusi no novērtējuma. Piemērs no raksta [Loģistiskā regresija](logistic-regression.md): miega izredžu attiecība ir {{logit.sleep_or}}, 95% TI [{{logit.sleep_low}}, {{logit.sleep_high}}]. Šī intervāla vidus būtu {{logit.sleep_middle}}, un tas nav nekā novērtējums. Vienmēr norādiet pašu novērtējumu un abus galus.

## Uz ko attiecas 95%

Uz metodi, nevis uz šo vienu intervālu. Ja pētījumu atkārtotu daudz reižu un visi pieņēmumi būtu spēkā, aptuveni 95% šādi aprēķinātu intervālu ietvertu patieso vērtību [@greenland2016]. Jūsējais to ietver vai neietver; to uzzināt nevar.

## Kad intervāls un tests saskan

*Nulle ir ārpus 95% intervāla* un *p < .05* saka vienu un to pašu tikai tad, ja abi nāk no viena aprēķina: tas pats novērtējums un standartkļūda, tas pats sadalījums, divpusējs tests ar .05 un bez korekcijas vairākiem testiem.

- **Tie vienmēr saskan** Velča *t* testam, pāru *t* testam un lineārās regresijas koeficientiem.
- **Pie robežas tie var nesaskanēt** korelācijai, kurā intervālu un *p* aprēķina atšķirīgi, un visur, kur intervāls iegūts ar butstrapa metodi, bet *p* – pēc formulas.
- **Attiecībai,** piemēram, izredžu attiecībai, *efekta nav* ir 1, nevis 0.

## Viens intervāls vai saime

Šīs programmas tabulās gandrīz katrs intervāls ir *individuāls*: 95% attiecas tikai uz šo vienu novērtējumu. Ja *p* vērtības koriģē [daudziem testiem](multiple-tests.md), intervāli no tā platāki nekļūst. Tāpēc intervāls bez nulles var stāvēt blakus koriģētai *p* vērtībai virs .05. Rokasgrāmatas pētījumā tāda ir stresa korelācija ar otro eksāmenu: *r* = {{corr_exam.r}}, 95% TI [{{corr_exam.low}}, {{corr_exam.high}}], *p* {{corr_exam.p}} pati par sevi un *p* {{holm.exam}} pēc Holma korekcijas četru testu saimē. Pareizi ir abi. Intervāls runā par vienu koeficientu, koriģētā *p* – par saimi. Zem šādas tabulas uzrakstiet, ka intervāli ir individuāli.

Izņēmums ir pāru salīdzinājumi pēc ANOVA: Tjūkija un Games–Howell intervāli ir *vienlaicīgi*, veidoti visiem pāriem kopā. Un, ja ziņojat tikai par intervāliem, kas šķita interesanti, tie patieso vērtību ietver retāk nekā 95% gadījumu [@benjamini2005].

## Kādus intervālus iegūstat

| Novērtējums | Metode |
|---|---|
| Vidējo starpība, vidējā izmaiņa | Pēc *t* sadalījuma |
| Pāru starpības pēc ANOVA | Tjūkija, Games–Howell: vienlaicīgi |
| Pīrsona *r*, parciālā korelācija | Fišera *z* |
| Viena procentu vērtība | Vilsona intervāls [@wilson1927] |
| Divu procentu starpība | Ņūkomba metode [@newcombe1998] |
| Vienas izlases mediāna | Eksakts, pēc sakārtotajām vērtībām |
| Spīrmena, Kendala (*viens mainīgais ar vairākiem*) | Butstrapa metode |
| Kronbaha α | Feldta metode [@feldt1987] |
| Makdonalda ω | Butstrapa metode |
| Regresijas koeficienti | Pēc *t* sadalījuma |
| Izredžu attiecības | Valda metode |
| Loģistiskā modeļa koriģētie procenti | Valda metode izredžu logaritmam, pārvērsta procentos |
| Netiešie efekti | Butstrapa metode, 5000 izlases |
| Hedžesa *g*, Koena *d*, *d*z | Apgriezts necentrālais *t* sadalījums |
| Klasiskās ANOVA η², divfaktoru ANOVA daļējais η² | Necentrālais *F* sadalījums [@steiger2004] |
| Kramēra *V*, Koena *w* | Necentrālais χ² sadalījums; lielas izlases |
| Rangu biseriālais *r*, divas grupas | Dispersija pēc DeLong [@delong1988] logita skalā |
| Rangu biseriālais *r*, pāri vai viena izlase | *Jackknife*: katrreiz izlaiž vienu pāri |

Bez intervāla ir Velča ANOVA η², Kraskela–Volisa η²H, daļējais η² un Kendala *W*, jo neviena metode tiem šeit nav pārbaudīta. Rezultāts to pasaka. Ja jūsu studiju programma to prasa, aprēķiniet to ar citu rīku un pasakiet, ar kuru.

*g* intervāls pieņem, ka abās grupās izkliede ir vienāda. Ja mazākajā grupā tā ir daudz lielāka, intervāls ir par šauru. Tad rakstiet par vidējo starpību: tās intervāls ir pēc Velča metodes, un tam vienāda izkliede nav vajadzīga.

η² un *V* intervāls nevar būt zem 0, un η² ir .00 vai lielāks arī tad, ja grupas neatšķiras. Intervāls no .00 tātad saka, ka dati atbilst arī tam, ka *efekta nav*, nevis ka tas ir.

> [!TIP]
> Ja divu grupu intervāli pārklājas, tas nepierāda, ka grupas ir vienādas. Skatieties uz *starpības* intervālu [@uncertainty].
