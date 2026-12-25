---
title: Ko pieņēmumu pārbaude pasaka un ko ne
summary: Kāpēc programma lūdz kaut ko apstiprināt un kāpēc testam nevajadzētu izvēlēties jūsu testu.
keywords: pieņēmumi, nosacījumi, apstiprinājums, priekšnoteikumi, sākotnējais tests, robustums, neatkarība, assumptions
---
Katra metode kaut ko pieņem par pētījuma plānojumu un datiem. Dažus pieņēmumus programma var pārbaudīt. Svarīgākos zināt tikai jūs.

## Divi veidi

- **Plānojums:** grupas ir neatkarīgas; tie paši cilvēki mērīti divreiz; apgalvojumi rakstīti vienam konstruktam. Skaitļi to neparāda. To apstiprināt jūs.
- **Dati:** sadalījumi, galējās vērtības, vienādas izkliedes, lineāras sakarības. Programma parāda grafikus un testus; jūs aplūkojat un izvērtējat [@wilkinson1999].

Apstiprinājums pieder pie mainīgajiem, kuriem to devāt. Ja mainīgos nomaināt, programma jautā vēlreiz.

## Kāpēc neļaut izlemt testam?

Šķiet kārtīgi vispirms pārbaudīt normalitāti un tad izvēlēties vienu no divām metodēm. Tam ir divi trūkumi:

- **Izlemj izlases apjoms.** Mazā izlasē tests nepamana nopietnas novirzes. Lielā izlasē tas ziņo par nekaitīgām.
- **Divi testi pēc kārtas maina** otrā testa kļūdu īpatsvaru [@rasch2011].

Metodi izvēlieties pēc jautājuma, plānojuma un mērījumu līmeņa. Ar pārbaudēm noskaidrojiet, vai rezultātam var uzticēties, un pieminiet, ko redzējāt.

## Ko darīt, ja kaut kas nav kārtībā

| Jūs redzat | Apsveriet |
|---|---|
| Dažas galējas vērtības | Pārbaudiet drukas kļūdas; norādiet rezultātu ar tām un bez tām |
| Stipra asimetrija | Vai jautājums ir par vidējiem vai par augstākām un zemākām vērtībām; rangi atbild tikai uz otro |
| Grupās atšķirīgas izkliedes | Velča testu, ko programma iesaka tāpat [@delacre2017] |
| Līkne atlikumos | Citu modeli; jautājiet darba vadītājam |
| Cilvēku kopas | Daudzlīmeņu modeli, kura šajā programmā nav |

**Maza izlase nav iemesls mainīt metodi.** Tā padara vāju jebkuru testu, un rangu testiem ir savi pieņēmumi. Labāk pasakiet, cik nedroša ir atbilde: tam domāts intervāls.

> [!TIP]
> *p* > .05 pārbaudē nepierāda, ka pieņēmums ir spēkā. Rakstiet *izteiktas novirzes netika novērotas*, nevis *dati ir normāli*.
