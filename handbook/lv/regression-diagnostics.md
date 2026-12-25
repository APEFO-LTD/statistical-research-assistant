---
title: Regresijas diagnostika
summary: Atlikumu grafiki, HC3 standartkļūdas, VIF un ietekmīgi gadījumi: četri skatieni uz katru regresiju.
keywords: atlikumi, homoskedasticitāte, heteroskedasticitāte, Breusch-Pagan, multikolinearitāte, VIF, linearitāte, HC3, residuals
---
Regresija vienmēr dod skaitļus, arī tad, ja modelis ir nepareizs. Vai tos var izmantot, rāda četras pārbaudes.

## 1. Vai sakarība ir taisna līnija?

Atlikumu grafikā pret prognozētajām vērtībām punktiem jābūt ap nulli bez zīmējuma. Līkne nozīmē, ka taisne sakarību neapraksta.

## 2. Vai izkliede ir nemainīga?

Piltuves forma nozīmē, ka izkliede mainās (*heteroskedasticitāte*). Koeficienti paliek nenobīdīti, bet parastās standartkļūdas nav uzticamas. Programma rāda arī Breusch–Pagan testu. Risinājums ir vienkāršs: izvēlieties *HC3 standartkļūdas*. Tās der gan nemainīgai, gan mainīgai izkliedei [@long2000].

## 3. Vai prediktori atkārto cits citu?

Ja prediktori ir cieši saistīti (*multikolinearitāte*), modelis nevar nošķirt to ieguldījumu: intervāli kļūst plati, un zīmes var pārsteigt. To mēra VIF. 1 nozīmē, ka pārklāšanās nav. Programma brīdina, ja tas ir virs 5; dažas mācību grāmatas pieļauj līdz 10. Abi ir aptuveni likumi [@obrien2007].

Piemērā no *Rokasgrāmatas pētījuma* rakstā [Lineārā regresija](linear-regression.md) lielākais VIF ir {{reg.vif}}. Tas ir nekaitīgi, kaut gan miegs un stress korelē ar {{corr_sleep.r}}.

## 4. Vai rezultātu izšķir viens gadījums?

Aplūkojiet Kuka attālumu; skat. [Izlēcēji un ietekmīgi gadījumi](outliers.md).

## Normāli atlikumi?

Tie ir svarīgi *p* vērtībām mazās izlasēs, nevis koeficientiem. Skat. [Sadalījumi un normalitāte](normality.md).

> [!TIP]
> Ja viss ir kārtībā, atskaitē pietiek ar vienu teikumu: *Atlikumu grafiki neuzrādīja izteiktas novirzes no linearitātes un nemainīgas dispersijas, un visas VIF vērtības bija zem 2.*
