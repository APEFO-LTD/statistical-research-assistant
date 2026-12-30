---
title: Cik dalībnieku vajag?
summary: Četri godīgi veidi, kā pamatot izlases apjomu, kā to plānot programmā un kāpēc īkšķa likums ir tikai sākums.
keywords: jauda, jaudas analīze, statistiskā jauda, izlases apjoms, izlases lielums, N, G*Power, precizitāte, jutīgums, minimālā izlase, atbirums, izlases plānošana, sample size, power
---
Izlases apjomu izlemiet pirms datu vākšanas un pierakstiet pamatojumu. To aprēķina *Izlases plānošana*: atveriet to no sākuma lapas vai no projekta. Dati tai nav vajadzīgi, un efektu tā nepiedāvā.

## Četri pamatojuma veidi

Prakses pārskatā minēti šie un vēl citi [@lakens2022]:

- **Jauda.** Izvēlieties mazāko efektu, kas jums būtu svarīgs, α = .05 un jaudu vismaz .80, un aprēķiniet vajadzīgo apjomu.
- **Precizitāte.** Izvēlieties, cik platu ticamības intervālu varat pieņemt.
- **Visi.** Jūs mērāt visu interesējošo grupu, piemēram, visus viena uzņēmuma darbiniekus.
- **Iespējas.** Jūsu rīcībā esošajā laikā var sasniegt 90 cilvēkus. Tas ir pieņemami. Pasakiet, kādus efektus šāda izlase var atklāt.

## Ko nozīmē jauda

Jauda ir varbūtība, ka tests atradīs noteikta lieluma efektu, ja tas tiešām pastāv [@cohen1988]. Divām grupām un divpusējam testam ar α = .05 un jaudu .80 vajag aptuveni:

| Efekts (Koena *d*) | Cilvēki katrā grupā |
|---|---|
| 0.80 | 26 |
| 0.50 | 64 |
| 0.20 | 394 |

Uz pusi mazākam efektam vajag aptuveni četras reizes vairāk cilvēku. Mazi efekti ir ierasti, tāpēc mazas izlases tos bieži nepamana.

Korelācijai ar to pašu α un jaudu vajag aptuveni 30 cilvēku, lai atklātu koeficientu .50, aptuveni 85 koeficientam .30 un aptuveni 780 koeficientam .10. Izlase ar 50 cilvēkiem ar šādu jaudu atklāj tikai korelācijas no aptuveni .39.

## No kurienes ņemt efektu

Šis lēmums ir vissvarīgākais, un neviena programma to nepieņems:

- **Mazākais efekts, kas būtu svarīgs.** Sākot ar kādu starpību kāds rīkotos citādi? Tas ir labākais sākumpunkts.
- **Agrāki pētījumi.** Publicētie efekti mēdz būt par lielu, jo mazus publicē retāk. Plānojiet ar mazāku, nekā izlasījāt, piemēram, ar tā intervāla apakšējo galu.
- **Izmēģinājuma pētījums** pastāsta par norisi un izkliedi, bet maz par efektu: tā intervāls ir daudz par platu.
- **Vispārpieņemta vērtība**, piemēram, *d* 0.50, par jūsu jautājumu neko nezina.

## Piemērs

Jūs salīdzināt vērtējumus divām kursa formām. 5 punktu starpība mainītu to, ko katedra dara, un agrākos kursos vērtējumu standartnovirze bija 10. No uzaicinātajiem 15% nedos derīgus datus.

> Lai ar 80% jaudu divpusējā Velča *t* testā pie α = 0,05 atklātu 5 punktu starpību (*SD* = 10), vajadzīgi 64 cilvēki katrā grupā, kopā 128. Tā kā sagaidāms, ka 15% nedos derīgus datus, uzaicināti 152 cilvēki.

Tie ir divi skaitļi ar divām nozīmēm: 128 cilvēki *analīzei*, 152 *piesaistīšanai*.

Atbilde ir atkarīga no pieņēmuma. Ja patiesā starpība ir 4 punkti, tie paši 128 cilvēki to atklāj 61% šādu pētījumu, un vajadzētu 200 cilvēku. Tabula un attēls zem atbildes to parāda mazākiem efektiem. Aplūkojiet tos, pirms lemjat.

## Ja var sasniegt tikai noteiktu skaitu cilvēku

Apgrieziet jautājumu: *Ko varu atklāt ar cilvēkiem, kurus varu sasniegt?* Ar 50 cilvēkiem katrā no divām grupām mazākā starpība, ko atklāj ar 80% jaudu, ir *d* 0.57. Salīdziniet to ar efektu, kas ir svarīgs. Ja jūsu efekts ir mazāks, pētījumu tomēr var būt vērts veikt; jau iepriekš pasakiet, ka tas var efektu palaist garām.

## Precizitāte testa vietā

Ja jūs aprakstāt un neko nepārbaudāt, plānojiet, cik šauram jābūt intervālam. Procentam ap 50% ar 5 punktiem uz katru pusi vajag 381 cilvēku; 10 punktiem uz katru pusi – 93.

## Jūsu programmas prasības

Dažas studiju programmas nosaka minimumu, piemēram, 30 cilvēku katrā salīdzināmajā grupā vai 50 korelācijai; skat. [Jūsu universitātes prasības](university-requirements.md). Uztveriet šādu skaitli kā zemāko robežu, nevis kā pierādījumu, ka izlase ir pietiekama. *Izlases plānošana* apstiprinātu noteikumu parāda blakus aprēķinam. Noteikums neko nezina par efektu, ko meklējat, un aprēķins – par noteikumu: lemjat jūs un pasakāt, kāpēc.

## Saglabājiet plānu

Saglabājiet to projektā kopā ar pieņēmuma avotu un savu pamatojumu. Tad atskaitē ir sadaļa *Izlases lielums*. Ja plānu saista ar hipotēzi, programma pasaka, ja analizēts mazāk cilvēku, nekā plānots. Plāns, kas saglabāts pēc pirmā testa, ir attiecīgi atzīmēts: tas nav plāns no laika pirms pētījuma.

## Ko programma neaprēķina

Atkārtotus mērījumus vairākām grupām, klasteru izlases, regresiju un citus modeļus, rangu testus un ekvivalences testus. Dažus no tiem plāno citi rīki, piemēram, G\*Power [@faul2007]. Nosauciet to, kuru lietojāt.

> [!WARNING]
> Jauda, kas pēc pētījuma aprēķināta no jūsu pašu rezultāta, neko jaunu nepasaka: tā citiem vārdiem atkārto p vērtību [@hoenig2001]. Norādiet ticamības intervālu.
