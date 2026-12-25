---
title: Dispersiju vienādība un sfēriskums
summary: Levēna tests, kāpēc Velča testi to padara mazāk svarīgu un kāda korekcija ir atkārtotiem mērījumiem.
keywords: dispersiju homogenitāte, Levēna, Brauna-Forsaita, heteroskedasticitāte, vienādas dispersijas, sfēriskums, Mauchly, Grīnhausa-Geisera, Levene
---
## Vienādas dispersijas grupās

Klasiskais *t* tests un ANOVA pieņem, ka grupu dispersijas ir vienādas. Ja tās nav vienādas un arī grupu lielumi atšķiras, *p* vērtība var kļūdīties uz abām pusēm.

Velča varianti šo pieņēmumu neprasa un gandrīz neko nezaudē, ja tas ir spēkā [@delacre2017; @delacre2019]. Tāpēc programma tos iesaka neatkarīgi no Levēna testa.

## Levēna tests

To rāda *Sadalījuma izpēte*, ja izvēlaties grupu mainīgo. Programma mēra attālumus no *mediānas* – šo variantu sauc par Brauna–Forsaita testu –, jo tas labāk tiek galā ar asimetriskiem datiem [@brown1974]. SPSS šo variantu rāda kā *Based on Median* blakus tam, kas balstās uz vidējo.

- Maza *p* vērtība: izkliedes atšķiras. Norādiet Velča testu un standartnovirzes.
- Liela *p* vērtība: atšķirība nav atrasta. Mazās grupās tas pasaka maz.

## Sfēriskums atkārtotos mērījumos

Ja ir trīs vai vairāk mērījumu reižu, starpībām starp tām jāvariē vienādi. SPSS to pārbauda ar Mauchly testu. Šī programma to nedara. Tā vienmēr lieto Grīnhausa–Geisera korekciju, kas ir droša neatkarīgi no tā, vai pieņēmums ir spēkā [@gg]. Varat rakstīt, šeit paraugam *Trīs mērījumu reizes*:

> Brīvības pakāpes koriģētas ar Grīnhausa–Geisera metodi (ε = {{rm.epsilon|local}}).
