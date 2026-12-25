---
title: Datu faila sagatavošana
summary: Kā sakārtot tabulu, lai tā atvērtos bez kļūdām un katra kolonna nozīmētu vienu lietu.
keywords: CSV, Excel, xlsx, importēt, atvērt failu, tabula, kolonnas, rindas, kodi, kodu grāmata, import
---
## Tabulas forma

- Viena rinda katram cilvēkam vai gadījumam.
- Viena kolonna katram mainīgajam, tā nosaukums – pirmajā rindā.
- Atkārtoti mērījumi blakus: `exam_1`, `exam_2`. Tas ir *platais* formāts.
- Tabulā nav kopsummu, piezīmju un sapludinātu šūnu.

Programma atver CSV, TSV, Excel (`.xlsx`, `.xlsm`) un SPSS (`.sav`, `.zsav`) failus. Jūsu fails tiek tikai lasīts, nekad mainīts: katra jauna kolonna nonāk darba kopijā.

## Nosaukumi un kodi

- Īsi nosaukumi bez atstarpēm der visur: `sleep_hours`, `stress_1`.
- Veidojiet kodu grāmatu: ko nozīmē katra kolonna, kādas vērtības iespējamas un ko nozīmē katrs kods.
- Trūkstošu atbildi atstājiet kā tukšu šūnu. Ja failā ir kodi, piemēram, 99 vai −9, pirms aprēķiniem norādiet, ka tie nozīmē trūkstošu vērtību (*Dati → Sagatavošana*).
- Visā failā lietojiet vienu decimālzīmi – punktu vai komatu. Programma atpazīst abas.

## Pēc atvēršanas

Lapā “Dati” pārbaudiet trīs lietas:

1. Rindu skaits ir vienāds ar cilvēku skaitu.
2. Mainīgo skaits ir pareizs, un neviena kolonna kļūdas dēļ nav nolasīta kā teksts.
3. Mazākās un lielākās vērtības ir iespējamas. Vecums 210 ir drukas kļūda.

> [!TIP]
> Identifikators, piemēram, studenta numurs, nav mērījums. Programma to atzīmē kā identifikatoru un analīzēs nepiedāvā.
