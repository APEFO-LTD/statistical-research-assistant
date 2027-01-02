---
title: Divas neatkarīgas grupas
summary: Velča t tests un Manna–Vitnija U tests: kurš der, kā lasīt rezultātu un kā par to ziņot.
keywords: t tests, neatkarīgas izlases, Velča, Stjūdenta, Manna-Vitnija, Hedžesa g, Koena d, divu grupu salīdzināšana, Welch, Mann-Whitney, independent samples
---
Lietojiet šos testus, ja katrs cilvēks pieder vienai no divām grupām un dod vienu vērtību.

## Kurš tests

- **Velča *t* tests** salīdzina divus vidējos. Rezultāta mainīgais ir kvantitatīvs. Tas nepieņem, ka dispersijas ir vienādas, tāpēc programma to piedāvā Stjūdenta *t* testa vietā, kā tagad iesaka metodologi [@delacre2017].
- **Manna–Vitnija *U*** salīdzina rangus. Lietojiet to, ja rezultāta mainīgais ir ordināls vai ja jautājums ir par augstākām un zemākām vērtībām, nevis par vidējo. Maza izlase pati par sevi nav iemesls.

Tie atbild uz dažādiem jautājumiem. Velča tests jautā, vai atšķiras vidējie. Manna–Vitnija tests jautā, vai vienas grupas vērtības mēdz būt augstākas nekā otras [@mann1947]. Tas nav mediānu tests, ja vien abiem sadalījumiem nav vienāda forma [@divine2018].

## Vispirms pārbaudiet

- Abās grupās ir dažādi cilvēki, un neviens nav iekļauts divreiz.
- Sadalījumus, visrūpīgāk mazās grupās (zem aptuveni 30): stipra asimetrija vai dažas galējas vērtības var izmainīt vidējo un tā *p*. Tad norādiet rezultātu ar tām un bez tām; skat. [Sadalījumi un normalitāte](normality.md).

## Piemērs

Vai klātienes kursa studentu otrā eksāmena vērtējums atšķiras no tiešsaistes kursa studentu vērtējuma? *Rokasgrāmatas pētījums*: rezultāts `exam_2`, grupas `course_format`.

> Klātienes studentiem (*n* = {{welch.n_a}}, *M* = {{welch.mean_a|local}}, *SD* = {{welch.sd_a|local}}) vērtējums bija augstāks nekā tiešsaistes studentiem (*n* = {{welch.n_b}}, *M* = {{welch.mean_b|local}}, *SD* = {{welch.sd_b|local}}), *t*({{welch.df|local}}) = {{welch.t|local}}, *p* {{welch.p|local}}, vidējo starpība {{welch.diff|local}} punkti, 95% TI [{{welch.low|local}}; {{welch.high|local}}], Hedžesa *g* = {{welch.g|local}}, 95% TI [{{welch.g_low|local}}; {{welch.g_high|local}}].

## Kā to lasīt

- **Vidējo starpība:** {{welch.diff}} punkti, eksāmena mērvienībās. To lasītājs saprot vislabāk.
- **Intervāls:** dati atbilst patiesai starpībai no {{welch.low}} līdz {{welch.high}} punktiem. Apakšējais gals ir tikko manāms, augšējais ir būtisks. Pasakiet abus.
- **Hedžesa *g*:** starpība standartnoviržu vienībās, šeit {{welch.g}} [@effect].
- **Brīvības pakāpes:** skaitlis iekavās aiz *t*. Velča testā tas nav vesels skaitlis, un tas ir pareizi.
- **Virziens:** programma nosauc grupu, ko atņem. Pozitīva vērtība nozīmē, ka pirmajai grupai rādītājs ir augstāks.

Manna–Vitnija testam norādiet *U*, *p*, mediānas un rangu biseriālo *r* [@kerby2014]: tiem pašiem datiem *U* = {{mwu.u}}, *p* {{mwu.p}}, *r* = {{mwu.r}}, 95% TI [{{mwu.r_low}}, {{mwu.r_high}}]. Ja rezultātam ir divas kategorijas, skat. [Procenti: viena daļa vai divu daļu starpība](proportions.md).

> [!NOTE]
> Studenti kursa formu izvēlējās paši. Rezultāts rāda atšķirību, nevis kursa formas efektu; skat. [Pētījuma veidi](study-designs.md).
