---
title: Izpētošā faktoru analīze un PCA
summary: Divas metodes, ko bieži jauc, faktoru skaits, rotācija un slodzes un kā šeit darbojas paralēlā analīze.
keywords: EFA, PCA, galvenās komponentes, KMO, Bartlett, scree, paralēlā analīze, varimax, oblimin, faktoru slodzes, rotācija, dimensionalitāte, Horna, factor analysis
---
Kuri anketas apgalvojumi turas kopā un cik konstruktu tajos ir? Divas metodes izvadē izskatās līdzīgi, bet atbild uz dažādiem jautājumiem [@factor].

## EFA vai PCA?

| Aspekts | Izpētošā faktoru analīze (EFA) | Galveno komponenšu analīze (PCA) |
|---|---|---|
| Mērķis | Atrast konstruktus, kas izskaidro, *kāpēc* apgalvojumi ir saistīti | Saspiest daudzus mainīgos dažos jaunos |
| Ko tā modelē | Dispersiju, kas apgalvojumiem ir kopīga; pārējais ir katra paša daļa un kļūda | Visu dispersiju, arī kļūdu |
| Rezultāts | *Faktori*, kurus nenovēro tieši | *Komponentes*, mainīgo svērtas summas |
| Kam to lietot | Jautājumiem par anketas struktūru | Datu samazināšanai |

Atšķiras arī skaitļi: komponenšu slodzes parasti ir nedaudz lielākas par faktoru slodzēm. Uzrakstiet, kuru metodi lietojāt, un nesauciet komponentes par faktoriem. SPSS izvēlnē *Factor* sāk ar PCA. Programma piedāvā EFA ar galveno asu metodi un PCA bez rotācijas.

## Soli pa solim

1. **Piemērotība.** KMO rāda, cik lielā mērā apgalvojumu korelācijas ir kopīgas; vērtības zem .50 parasti sauc par nepieņemamām un sākot ar aptuveni .60 – par lietojamām [@kaiser1974]. Šie vārdi ir vienošanās. Bartlett tests lielā izlasē ir nozīmīgs gandrīz vienmēr, tāpēc pierāda maz. Programma neveic analīzi, ja pilnu gadījumu ir mazāk par 60 vai mazāk par 8 uz apgalvojumu. Tās ir zemākās robežas, nevis ieteikums: ja gadījumu ir mazāk par aptuveni 200, slodzes bieži ir nestabilas, un rezultāts ir tikai pirmais priekšstats.
2. **Cik faktoru?** Izmantojiet kopā teoriju, scree grafiku un paralēlo analīzi. Skaitu ievadāt jūs; programma to neizvēlas. Senais likums *īpašvērtība virs 1* bieži dod par daudz.
3. **Rotācija.** *Oblimin* ļauj faktoriem būt saistītiem, kādi vairums sociālo zinātņu konstruktu ir. *Varimax* tos tur nesaistītus.
4. **Slodzes.** Slodze pasaka, cik stipri apgalvojums pieder pie faktora. .40 bieži uzskata par skaidras slodzes robežu, bet tas nav likums. Apgalvojums ar slodzi divos faktoros jāaplūko vēlreiz.

## Ko šeit dara paralēlā analīze

Paralēlā analīze jautā, cik lielas būtu īpašvērtības, ja apgalvojumiem nebūtu nekā kopīga [@horn1965]. Programma

- ņem jūsu apgalvojumu korelāciju matricas īpašvērtības, tās pašas, ko lieto PCA, arī tad, ja izvēlējāties EFA;
- izveido 150 datu kopas ar nejaušiem, nesaistītiem, normāli sadalītiem mainīgajiem, kurās ir tikpat rindu un kolonnu kā jūsējā, vienmēr ar to pašu sākumvērtību;
- katrai vietai ņem nejaušo īpašvērtību 95. procentili, kas ir stingrāk nekā Horna sākotnējais vidējais [@glorfeld1995];
- saskaita, cik jūsu īpašvērtību ir lielākas.

Stingri ņemot, šis skaits attiecas uz komponentēm. EFA tas ir labs orientieris [@hayton2004], bet tikai orientieris. Atskaitē pasakiet, ka analīze balstīta uz komponentēm un izmantota 95. procentile.

## Piemērs

11 *Rokasgrāmatas pētījuma* apgalvojumi: no `stress_1` līdz `stress_6`, kur `stress_4` ir apgriezts, un no `engagement_1` līdz `engagement_5`.

> Izpētošā faktoru analīze (galveno asu metode, oblimin) ar 11 apgalvojumiem (*N* = {{efa.n}}, KMO = {{efa.kmo|local}}) un diviem faktoriem, kā ieteica paralēlā analīze, nošķīra stresu no iesaistes: slodzes savā faktorā bija no {{efa.own_low|local}} līdz {{efa.own_high|local}}, otrā – ne vairāk kā {{efa.cross_high|local}}. Faktoru savstarpējās korelācijas lielums bija {{efa.phi|local}}.

## Ierobežojumi

- Programma vienā reizē apstrādā 3–12 apgalvojumus.
- Atbildes tā uzskata par skaitļiem. Ja atbilžu variantu ir ļoti maz, labāka būtu ordināliem datiem paredzēta analīze; šajā programmā tās nav.
- EFA struktūru iesaka. Lai to *apstiprinātu*, vajag jaunus datus un apstiprinošo faktoru analīzi, piemēram, ar R pakotni *lavaan* vai JASP.
