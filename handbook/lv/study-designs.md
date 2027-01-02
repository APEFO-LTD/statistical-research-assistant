---
title: Pētījuma veidi un ko tie ļauj apgalvot
summary: Šķērsgriezuma, garengriezuma, eksperimentāls un kvazieksperimentāls pētījums un apgalvojumi, ko katrs var pamatot.
keywords: eksperiments, šķērsgriezuma, longitudināls, garengriezuma, kvazieksperiments, randomizācija, aptauja, cēloņsakarība, jaucējfaktors, study design
---
Tas, ko drīkstat apgalvot, atkarīgs no pētījuma plānojuma. Neviena statistikas metode nevar pievienot to, kas nav savākts.

| Veids | Kas notiek | Ko drīkst apgalvot |
|---|---|---|
| Šķērsgriezuma aptauja | Visus mēra vienu reizi | Mainīgie ir saistīti |
| Garengriezuma pētījums | Tos pašus cilvēkus mēra vairākas reizes | Pārmaiņas laikā; kas bija pirmais |
| Eksperiments | Cilvēkus nejauši sadala nosacījumos | Nosacījuma efekts |
| Kvazieksperiments | Nosacījumus salīdzina bez nejaušas sadales | Atšķirība, ko var izskaidrot arī citas grupu atšķirības |

## Kāpēc sakarība nav cēlonis

Miegs un stress var būt saistīti tāpēc, ka miega trūkums palielina stresu, tāpēc, ka stress traucē miegu, vai tāpēc, ka sesija dara abus. Trešais mainīgais, kas ietekmē abus, ir *jaucējfaktors*. Aptaujā varat izmērīt iespējamos jaucējfaktorus un [ņemt tos vērā modelī](linear-regression.md), bet tikai tos, par kuriem iedomājāties [@rohrer2018].

## Neatkarīgi vai atkārtoti?

Šī ir biežākā kļūda testa izvēlē.

- **Neatkarīgas grupas:** katrs cilvēks ir vienā grupā un dod vienu vērtību.
- **Atkārtoti mērījumi:** tie paši cilvēki dod divas vai vairākas vērtības, vai arī cilvēki ir sadalīti pāros.

Programma lūdz apstiprināt, kurš gadījums ir jums, jo skaitļi vien to neparāda.

> [!WARNING]
> Vienas klases skolēni, viena ārsta pacienti vai vienas maiņas darbinieki nav pilnīgi neatkarīgi cits no cita. Šīs programmas metodes pieņem, ka ir. Ja lielākā daļa datu nāk no šādām kopām, norādiet to un jautājiet statistiķim par daudzlīmeņu modeļiem.
