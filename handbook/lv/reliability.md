---
title: Ticamība: α un ω
summary: Ko par skalu pasaka Kronbaha α un Makdonalda ω un ar ko atšķiras saskaņotība, stabilitāte, dimensionalitāte un validitāte.
keywords: Kronbaha alfa, Makdonalda omega, iekšējā saskaņotība, atkārtots mērījums, stabilitāte, dimensionalitāte, validitāte, drošums, Feldta, 0.70, Cronbach alpha, reliability, test-retest
---
*Vai šī skala ir laba?* ir četri jautājumi, un katram vajag savus pierādījumus:

| Jautājums | Nosaukums | Pierādījumi |
|---|---|---|
| Vai atbildes uz apgalvojumiem vienā reizē mainās kopā? | Iekšējā saskaņotība | α, ω |
| Vai tie paši cilvēki citā reizē iegūst līdzīgus rādītājus? | Atkārtota testa ticamība (test–retest) | Otrs mērījums un parasti iekšklases korelācija [@koo2016] |
| Cik dažādu lietu mēra apgalvojumi? | Dimensionalitāte | [Faktoru analīze](factor-analysis.md) |
| Vai rādītāji nozīmē to, ko jūs apgalvojat? | Validitāte | Teorija, sakarības ar citiem mērījumiem, zināmas grupas [@messick1995] |

Neviens no četriem neizriet no cita. Šī programma aprēķina α un ω un piedāvā izpētošo faktoru analīzi. Atkārtota testa saskaņas koeficientu un modeļa atbilstības rādītājus tā neaprēķina.

## Divi koeficienti

- **Kronbaha α** ir rādītāja ticamība tikai tad, ja katrs apgalvojums konstruktu atspoguļo vienlīdz stipri un apgalvojumu kļūdas nav saistītas [@cronbach; @mcneish2018]. To gaida lielākā daļa lasītāju.
- **Makdonalda ω** pieļauj, ka daži apgalvojumi ir labāki par citiem. To iegūst no viena faktora modeļa, tāpēc tā maz ko nozīmē, ja viens faktors apgalvojumus neapraksta [@omega].

Programmā abus dod *Skalas kvalitāte: α, ω un apgalvojumu diagnostika*. ω vajag 3–12 apgalvojumus.

## Piemērs

Seši *Rokasgrāmatas pētījuma* stresa apgalvojumi, no `stress_1` līdz `stress_6`; `stress_4` ir apgriezts kā [2. pamācībā](tutorial-scales.md):

> Sešu apgalvojumu stresa skalai Kronbaha α bija {{alpha.value|local}}, 95% TI [{{alpha.low|local}}; {{alpha.high|local}}], un Makdonalda ω bija {{omega.value|local}}, 95% TI [{{omega.low|local}}; {{omega.high|local}}], *N* = {{alpha.n}}.

## Cik augsts ir pietiekami augsts?

Nav skaitļa, kas derētu katrai skalai un katram nolūkam. Robežu .70 min visur, bet darbi, kuriem to piedēvē, to nepiedāvāja kā vispārēju noteikumu [@lance2006]. Labāk jautājiet:

- **Kam rādītājs vajadzīgs?** Grupu salīdzināšanai der mazāk precīzi rādītāji nekā lēmumam par vienu cilvēku.
- **Kāda ir skala?** Gara skala ar līdzīgiem apgalvojumiem viegli sasniedz augstu α. Īsa skala, kas aptver plašu konstruktu, nesasniedz, un tomēr var būt labāks mērījums.
- **Ko ieguva citi** ar to pašu instrumentu, valodu un līdzīgiem cilvēkiem?
- **Cik plats ir intervāls?** Ar sešiem apgalvojumiem un 40 cilvēkiem α = .72 95% intervāls ir aptuveni no .56 līdz .84.

Ja robežu nosaka jūsu studiju programma, ievērojiet to un atsaucieties uz to kā uz programmas noteikumu.

## Ko augsta vērtība nepierāda

- Ka skala mēra *vienu* lietu. α var būt augsta arī skalai no divām tēmām [@sijtsma2009].
- Ka tā mēra *pareizo* lietu.
- Ka rādītāji laika gaitā ir stabili.

Ļoti augsta vērtība var nozīmēt arī to, ka apgalvojumi atkārto cits citu.

## Norādiet savu vērtību

Ticamība pieder pie izlases rādītājiem, nevis pie anketas. Norādiet vērtību savos datos arī tad, ja rokasgrāmatā ir cita, un pasakiet, kurš koeficients tas ir.
