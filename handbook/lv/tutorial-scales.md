---
title: 2. pamācība: Divu skalu aprēķins un ticamība
summary: Apgrieziet apgalvojumu, izveidojiet divus rādītājus un skatiet, ko ar α izdara aizmirsta apgriešana. Aptuveni 15 minūtes.
keywords: pamācība, skala, rādītājs, apgriezts apgalvojums, Kronbaha alfa, omega, ticamība, vingrinājums, rokasgrāmatas pētījums, tutorial
---
Uz *Rokasgrāmatas pētījuma* stresa apgalvojumiem atbild no 1 līdz 5. Pieci apraksta stresu. `stress_4` formulēts pretēji: augsta atbilde nozīmē *maz* stresa. Šī skala ir izdomāta, un izdomāti ir arī tās noteikumi. Īstam instrumentam ņemiet tos no tā rokasgrāmatas; skat. [Skalas aprēķināšana](scale-scoring.md).

## 1. Definējiet stresa skalu

1. Atveriet paraugu un apstipriniet līmeņus kā [1. pamācībā](tutorial-first-look.md).
2. Atveriet *Dati → Skalas* un nospiediet *Pievienot skalu*.
3. Rādītāju nosauciet par `stress` un atlasiet sešus apgalvojumus ar `All stress_*`.
4. Sadaļā *Apgrieztie apgalvojumi* atzīmējiet `stress_4`. Kā zemāko atbildes kodu ierakstiet 1, kā augstāko – 5.
5. Izvēlieties *Atbildēto apgalvojumu vidējais* un kā minimumu ierakstiet 5.
6. Atzīmējiet, ka apgalvojumi ir paredzēti viena konstrukta mērīšanai.

## 2. Definējiet iesaistes skalu

Pievienojiet otru skalu ar nosaukumu `engagement`: pieci iesaistes apgalvojumi, bez apgrieztajiem, vidējais, minimums 4. Arī te atzīmējiet apstiprinājumu.

## 3. Aprēķiniet un pārbaudiet

1. Nospiediet *Aprēķināt visas*. Kā jaunas kolonnas parādās divi rādītāji un apgrieztais apgalvojums `stress_4_reverse`.
2. Apstipriniet rādītājus kā kvantitatīvus.
3. Nospiediet *Pārbaudīt visu ticamību* un atveriet *Rezultāti*.

Stresam jābūt α = {{alpha.value}} un ω = {{omega.value}}, iesaistei α = {{alpha_eng.value}}. Stresa rādītāja vidējais ir {{stress.mean}} (*SD* = {{stress.sd}}).

## 4. Tīšām pieļaujiet kļūdu

Sadaļā *Visas metodes* palaidiet *Skalas kvalitāte* ar sešiem sākotnējiem apgalvojumiem, `stress_4_reverse` vietā ņemot `stress_4`. α nokrīt līdz {{alpha_raw.value}}, un `stress_4` koriģētā korelācija ar kopsummu ir {{item.raw4}}. Programma to atzīmē kā, iespējams, apgrieztu.

> [!NOTE]
> Tieši tā aizmirsta apgriešana izskatās īstos datos: viens izteikti negatīvs apgalvojums starp pozitīviem.
