---
title: Kā padarīt analīzi atkārtojamu
summary: Ko saglabāt un ko nodot, lai cits cilvēks iegūtu tos pašus skaitļus.
keywords: reproducējamība, atkārtojamība, izcelsme, SHA-256, sākumvērtība, sēkla, seed, pakete, versija, atvērtā zinātne, replikācija, vadītājs, R kods, reproducibility
---
Analīze ir atkārtojama, ja kāds cits ar jūsu datiem un aprakstu iegūst jūsu skaitļus [@sandve2013]. Pirmais, kam tas būs vajadzīgs, parasti esat jūs pēc trim mēnešiem.

## Ko programma pieraksta pie katra rezultāta

- Datu kopu ar tās pirkstu nospiedumu (SHA-256), kas mainās, ja mainās kaut viena šūna.
- Metodi, mainīgos, to apstiprinātos līmeņus un visus iestatījumus.
- Katras nejaušās procedūras *sākumvērtību* (*seed*), lai butstrapa metode atkal dotu to pašu intervālu.
- Jūsu apstiprinājumus un to laiku.
- Programmas un tās bibliotēku versijas. Lielāko daļu testu aprēķina ar atvērto bibliotēku SciPy [@scipy].

To redzat sadaļā *Izcelsme*. Ja dati vēlāk mainās, rezultāts tiek atzīmēts kā pārskatāms.

## Ko nodot

- **Vadītājam:** projekta paketi (`.sra`). To var atvērt tikai lasīšanai un komentēt, to nemainot.
- **Pielikumam vai arhīvam:** reproducējamības paketi no sadaļas *Eksports*: dati, kodu grāmata, rezultāti, atskaite un attēli atvērtos formātos. Pīrsona korelācijai, lineārajai regresijai, Velča *t* testam un vienfaktora ANOVA tā pievieno R kodu, kas aprēķinu atkārto.

> [!WARNING]
> Paketē ir dati. Pirms tā pamet jūsu datoru, pārbaudiet, vai kāda kolonna neatklāj cilvēku; skat. [Piekrišana, privātums un datu aizsardzība](ethics-data.md).

## Pirkstu nospiedums nav zīmogs

SHA-256 rāda, ka fails ir tāds pats kā iepriekš. Tas nerāda, kurš to izveidoja un vai dati ir patiesi.

## Labi ieradumi

1. Nekad nerediģējiet oriģinālo failu. Glabājiet to, kā saņēmāt.
2. Pierakstiet katru izslēgšanu un pārkodēšanu.
3. Failu nosaukumos lieciet datumu: `survey_2026-03-14.csv`.
4. Glabājiet kopiju otrā vietā.
