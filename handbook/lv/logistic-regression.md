---
title: Loģistiskā regresija
summary: “Jā” vai “nē” iznākuma prognozēšana: izredžu attiecības, kategorijas pret atsauci, modeļa atbilstība un vajadzīgais gadījumu skaits.
keywords: loģistiskā, binārs iznākums, izredžu attiecība, OR, logit, AUC, ROC, McFadden, notikumu skaits, klasifikācija, odds ratio, kategoriāls prediktors, atsauces kategorija, separācija, koriģētie procenti, GVIF
---
Lietojiet loģistisko regresiju, ja iznākumam ir divas kategorijas, piemēram, nokārtots un nenokārtots. Prediktori var būt kvantitatīvi, kategoriāli vai abu veidu. Ja prediktori ir tikai kvantitatīvi un iznākums kodēts 0 (nē) un 1 (jā), programma iesaka *Bināro loģistisko regresiju*. Tiklīdz kādam prediktoram ir kategorijas, tā iesaka *Loģistisko regresiju ar kategoriāliem prediktoriem*.

## Izredzes un izredžu attiecība

Ja no 100 cilvēkiem eksāmenu nokārto 80, izredzes ir 80 pret 20 jeb 4. *Izredžu attiecība* (OR) pasaka, cik reižu mainās izredzes, ja prediktors pieaug par vienu vienību. 1 nozīmē, ka nemainās, vairāk par 1 – lielākas izredzes, mazāk par 1 – mazākas.

> [!WARNING]
> Izredžu attiecība nav varbūtību attiecība. Ja iznākums ir biežs, OR 2 ir daudz mazāk nekā *divreiz varbūtīgāk* [@davies1998]. Rakstiet *lielākas izredzes*.

## Piemērs

*Rokasgrāmatas pētījums*: iznākums `passed_first_try`, prediktori `study_hours` un `sleep_hours`.

> Studentiem, kuri mācījās vairāk, bija lielākas izredzes nokārtot eksāmenu pirmajā reizē, OR = {{logit.hours_or|local}} par katru stundu nedēļā, 95% TI [{{logit.hours_low|local}}; {{logit.hours_high|local}}], *p* {{logit.hours_p|local}}; tāpat arī tiem, kuri gulēja ilgāk, OR = {{logit.sleep_or|local}} par katru miega stundu, 95% TI [{{logit.sleep_low|local}}; {{logit.sleep_high|local}}], *p* {{logit.sleep_p|local}}. Modelis datiem atbilda labāk nekā modelis bez prediktoriem, χ²({{logit.df}}) = {{logit.chi2|local}}, *p* {{logit.p|local}}, *N* = {{logit.n}}.

## Kategorijām vajag atsauci

Kategorijai nav *vienas vienības vairāk*. Katru kategoriju salīdzina ar *atsauces kategoriju*, un to nosaucat jūs: programma to neizvēlas. Vislabāk der bieža kategorija ar skaidru nozīmi. Jūs arī norādāt, kura iznākuma kategorija ir *notikums*, kura izredzes skaidro. Abas izvēles maina to, kā skaitļi lasāmi, nevis modeli.

Tas pats pētījums, blakus `study_hours` ir `faculty` un `course_format`; atsauces fakultāte ir Business:

> Ar vienādām mācību stundām un kursa formu inženierzinātņu studentu izredzes nokārtot eksāmenu nozīmīgi neatšķīrās no biznesa studentu izredzēm, OR = {{logcat.engineering_or|local}}, 95% TI [{{logcat.engineering_low|local}}; {{logcat.engineering_high|local}}], *p* {{logcat.engineering_p|local}}. Fakultāte kopumā modelim neko nozīmīgu nepievienoja, χ²({{logcat.faculty_df}}) = {{logcat.faculty_chi2|local}}, *p* {{logcat.faculty_p|local}}.

Trīs fakultātes dod divas izredžu attiecības, bet jautājums ir viens: vai fakultātei vispār ir nozīme? Uz to atbild tabula *Katrs prediktors kopumā*.

## Procenti izredžu vietā

Izredžu attiecības ir grūti iztēloties. Laukā *Koriģētie procenti pēc* izvēlieties kategoriālu prediktoru. Programma parādīs, cik bieži notikums būtu katrā kategorijā, ja pārējie prediktori būtu vienādi: šeit {{logcat.share_business}}% biznesa, {{logcat.share_engineering}}% inženierzinātņu un {{logcat.share_social}}% sociālo zinātņu fakultātē. Pa pārējiem kategoriālajiem prediktoriem aprēķina vidējo, un jūs sakāt, kā: visas kombinācijas vienādi vai tik bieži, cik tās ir jūsu datos [@searle1980].

## Kā to lasīt

- Ja OR intervālā ir 1, dati atbilst arī tam, ka izmaiņu nav.
- *McFadden R²* (pirmajā piemērā {{logit.mcfadden}}) nav izskaidrotās dispersijas daļa. Vērtības, kas izskatās zemas, ir parastas.
- *AUC* (tur {{logit.auc}}) pasaka, cik labi modelis atšķir “jā” no “nē” datos, uz kuriem tas pielāgots: .50 ir nejaušība, 1 – pilnīga atšķiršana [@hanley1982]. Jaunos datos tas parasti ir zemāks.
- *GVIF* pasaka, cik daudz prediktors pārklājas ar pārējiem; 1 nozīmē, ka nemaz [@fox1992]. Ja pārklāšanās ir liela, abu izredžu attiecības ir nenoteiktas, lai cik labi modelis atbilstu datiem.
- Sadaļā *Visas metodes* var pievienot arī divu prediktoru reizinājumu. Tas pārbauda, vai viena izredžu attiecība ir atkarīga no otra. Tad viena izredžu attiecība neapraksta nevienu no tiem; skatieties koriģētos procentus. Šādā modelī viena prediktora izredžu attiecība attiecas uz vietu, kur otrs ir 0. Ja tādas vērtības nav nevienam, piemēram, gadskaitlim vai vecumam, ļaujiet programmai to centrēt ap vidējo: tad tā attiecas uz vidējo vērtību.

## Cik gadījumu

Saskaitiet retāko no abiem iznākumiem. Sens likums prasa desmit šādu gadījumu uz katru prediktoru; tas maz ko garantē [@peduzzi1996]. Ja to ir mazāk par desmit uz prediktoru, programma brīdina. Kategoriālu prediktoru skaita vienreiz par katru kategoriju, izņemot atsauces kategoriju. Modeli programma nerēķina, ja šādu gadījumu ir mazāk par 10 vai mazāk par 5 uz prediktoru. *Binārajai loģistiskajai regresijai* vajag arī 50 pilnas rindas (ar četriem prediktoriem 60, ar pieciem 72).

## Ja izredžu attiecības nav

Ja kādā kategorijā eksāmenu nokārtoja visi, izredzes tur ir bezgalīgas, un tāda ir arī izredžu attiecība. To sauc par *separāciju*, un to var radīt arī vairāki prediktori kopā. Programma to meklē, pirms novērtē modeli ar kategorijām, nosauc prediktorus un apstājas [@heinze2002]. Apvienojiet kategorijas, izlaidiet prediktoru vai savāciet vairāk datu. Modelis ar soda funkciju (*Firth* metode) novērtējumu tomēr var dot; tam izmantojiet citu programmu, piemēram, R.

Ja nošķīrums ir tikai gandrīz pilnīgs, novērtējums ir, piemēram, kad nelielā kategorijā ir viens vienīgs “nē” vai kad reizinājums sadala datus mazās daļās. Taču dati to gandrīz nenosaka: intervāls var sniegties no gandrīz nulles līdz miljoniem. Tad programma šīs izredžu attiecības nosauc brīdinājumu saraksta sākumā. Nevērtējiet tās kā lielumus, lai kāda būtu to *p* vērtība.
