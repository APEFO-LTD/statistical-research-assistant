---
title: Izpētošā faktoru analīze un PCA
summary: Kā noskaidrot, cik lietu mēra apgalvojumu kopa: piemērotība, faktoru skaits, rotācija un slodzes.
keywords: EFA, PCA, galvenās komponentes, KMO, Bartlett, scree, paralēlā analīze, varimax, oblimin, faktoru slodzes, rotācija, factor analysis
---
Izpētošā faktoru analīze (EFA) jautā, kuras apgalvojumu grupas mainās kopā un tātad cik konstrukciju ir anketā.

## EFA vai PCA?

- **EFA** meklē slēptas konstrukcijas, kas izskaidro, kāpēc apgalvojumi ir saistīti. Lietojiet to anketām.
- **PCA** daudzus mainīgos saspiež dažos. Lietojiet to datu samazināšanai. SPSS to piedāvā pirmo, bet tā nav faktoru analīze.

## Soli pa solim

1. **Piemērotība.** KMO jābūt virs .60; Bartlett testam jābūt nozīmīgam, un lielā izlasē tas tāds gandrīz vienmēr ir. Programma neveic analīzi, ja pilnu gadījumu ir mazāk par 60 vai mazāk par 8 uz apgalvojumu. Tās ir zemākās robežas, nevis ieteikums: ja gadījumu ir mazāk par aptuveni 200, slodzes bieži ir nestabilas, un rezultāts ir tikai pirmais priekšstats.
2. **Cik faktoru?** Salīdziniet scree grafiku ar paralēlo analīzi, kas rāda, ko dotu nejauši dati. Vārds ir arī teorijai. Skaitu ievadāt jūs; programma to neizvēlas. Senais likums *īpašvērtība virs 1* bieži dod par daudz.
3. **Rotācija.** *Oblimin* ļauj faktoriem būt saistītiem, kādi vairums sociālo zinātņu konstrukciju ir. *Varimax* tos tur nesaistītus.
4. **Slodzes.** Slodze pasaka, cik stipri apgalvojums pieder pie faktora. Virs .40 to parasti uzskata par skaidru. Apgalvojums ar slodzi divos faktoros jāaplūko vēlreiz.

## Piemērs

> Izpētošā faktoru analīze (galveno asu metode, oblimin) ar 11 apgalvojumiem (*N* = {{efa.n}}, KMO = {{efa.kmo|local}}) un diviem faktoriem, kā ieteica paralēlā analīze, nošķīra stresu no iesaistes: slodzes savā faktorā bija no {{efa.own_low|local}} līdz {{efa.own_high|local}}, otrā – ne vairāk kā {{efa.cross_high|local}}. Faktoru savstarpējās korelācijas lielums bija {{efa.phi|local}}.

## Ierobežojumi

- Programma vienā reizē apstrādā 3–12 apgalvojumus.
- Atbildes tā uzskata par skaitļiem. Ja atbilžu variantu ir ļoti maz, labāka būtu ordināliem datiem paredzēta analīze; šajā programmā tās nav.
- EFA struktūru iesaka. Lai to *apstiprinātu*, vajag jaunus datus un apstiprinošo faktoru analīzi, piemēram, ar R pakotni *lavaan* vai JASP.
