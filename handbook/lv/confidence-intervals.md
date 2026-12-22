---
title: Ticamības intervāli
summary: Kā lasīt intervālu, uz ko attiecas 95% un kādus intervālus programma aprēķina.
keywords: TI, CI, 95% ticamības intervāls, precizitāte, kļūdas robeža, butstrapa metode, nenoteiktība, confidence interval
---
Novērtējums no izlases nekad nav precīzs. 95% ticamības intervāls rāda patieso vērtību diapazonu, kas samērā labi atbilst jūsu datiem.

## Kā to lasīt

Klātienes un tiešsaistes studentu vērtējums atšķīrās par {{welch.diff}} punktiem, 95% TI [{{welch.low}}, {{welch.high}}].

- **Vidus** ir labākais atsevišķais novērtējums.
- **Platums** ir precizitāte. Šaurs intervāls rodas, ja cilvēku ir daudz vai vērtību izkliede ir maza.
- **Nulle** ārpus intervāla nozīmē, ka tam pašam testam *p* < .05.
- **Gali** ir vērti katrs savu teikumu: vai {{welch.low}} punktu starpība būtu svarīga? Vai {{welch.high}}?

## Uz ko attiecas 95%

Uz metodi, nevis uz šo vienu intervālu. Ja pētījumu atkārtotu daudz reižu, aptuveni 95% šādi aprēķinātu intervālu ietvertu patieso vērtību. Jūsējais to ietver vai neietver; to uzzināt nevar.

## Kādus intervālus iegūstat

| Novērtējums | Metode |
|---|---|
| Vidējo starpība, vidējā izmaiņa | Pēc *t* sadalījuma |
| Pīrsona *r* | Fišera *z* |
| Spīrmena, Kendala (*one variable with several*) | Butstrapa metode |
| Kronbaha α | Feldta metode |
| Makdonalda ω | Butstrapa metode |
| Regresijas koeficienti | Pēc *t* sadalījuma |
| Izredžu attiecības | Valda metode |
| Netiešie efekti | Butstrapa metode, 5000 izlases |

Hedžesa *g*, rangu biseriālais *r*, η² un Kramēra *V* šajā versijā ir bez intervāla. Ja jūsu studiju programma to prasa, aprēķiniet to ar citu rīku un pasakiet, ar kuru.

> [!TIP]
> Ja divu grupu intervāli pārklājas, tas nepierāda, ka grupas ir vienādas. Skatieties uz *starpības* intervālu.
