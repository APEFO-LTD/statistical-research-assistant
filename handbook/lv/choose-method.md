---
title: Kura metode atbild uz manu jautājumu?
summary: Tabula no jautājuma un mērījumu līmeņa līdz metodei un tas, kā programma iesaka metodi.
keywords: testa izvēle, kuru testu, lēmums, metodes izvēle, ieteikums, statistiskais tests, pēc jautājuma, which test
---
Līdz metodei noved trīs fakti: jūsu jautājums, rezultāta mainīgā mērījumu līmenis un tas, vai vērtības nāk no dažādiem vai no tiem pašiem cilvēkiem.

| Jautājums | Rezultāta mainīgais | Plānojums | Metode |
|---|---|---|---|
| Vai divas grupas atšķiras? | Kvantitatīvs | Dažādi cilvēki | Velča *t* tests |
| Vai divas grupas atšķiras? | Ordināls | Dažādi cilvēki | Manna–Vitnija *U* |
| Vai 3–8 grupas atšķiras? | Kvantitatīvs | Dažādi cilvēki | Velča ANOVA |
| Vai 3–8 grupas atšķiras? | Ordināls | Dažādi cilvēki | Kraskela–Volisa tests |
| Vai cilvēki mainījās? | Kvantitatīvs | Tie paši cilvēki, divreiz | Pāru *t* tests |
| Vai cilvēki mainījās? | Ordināls | Tie paši cilvēki, divreiz | Vilkoksona zīmju rangu tests |
| Vai cilvēki mainījās? | Kvantitatīvs | Tie paši cilvēki, 3–8 reizes | Atkārtotu mērījumu ANOVA |
| Vai cilvēki mainījās? | Ordināls | Tie paši cilvēki, 3–8 reizes | Frīdmana tests |
| Vai divas lietas ir saistītas? | Abi kvantitatīvi | Viena katra vērtība cilvēkam | Pīrsona *r* |
| Vai divas lietas ir saistītas? | Vismaz viens ordināls | Viena katra vērtība cilvēkam | Spīrmena ρ |
| Vai divas kategorijas ir saistītas? | Nomināls | Dažādi cilvēki | Hī kvadrāta tests |
| Kas prognozē daudzumu? | Kvantitatīvs | Dažādi cilvēki | Lineārā regresija |
| Kas prognozē “jā” vai “nē”? | Kodēts 0/1 | Dažādi cilvēki | Loģistiskā regresija |

**Cilvēku skaita šajā tabulā nav.** Maza izlase viena pati nekad nepārvērš jautājumu par vidējiem jautājumā par rangiem. Tā tikai padara jebkuru atbildi mazāk drošu. Ja uz jūsu jautājumu vienlīdz labi atbild divas metodes, ņemiet vienkāršāko [@wilkinson1999].

## Kā programma iesaka

Lapā *Analīze* režīms *Pēc jautājuma* prasa jūsu jautājumu un mainīgos. Tad tas nosauc metodi, pamatojumu un alternatīvas. Noteikumi balstās uz plānojumu un jūsu apstiprinātajiem līmeņiem. Tie nekad neskatās uz *p* vērtību un neļauj normalitātes testam izvēlēties metodi jūsu vietā [@rasch2011].

*Visas metodes* atver jebkuru metodi tieši. Tur metodi var atrast arī pēc angļu nosaukuma, piemēram, *Wilcoxon*.

## Ja atbildes tabulā nav

Dažiem pētījumiem vajag metodi, kuras šai programmai nav: divi faktori ar atkārtotiem mērījumiem, klasterizēti dati, strukturālo vienādojumu modeļi, apstiprinošā faktoru analīze, laikrindas, izdzīvošanas laiks. Nespiediet šādus datus vienkāršākā testā. Jautājiet statistiķim vai izmantojiet tam paredzētu rīku.
