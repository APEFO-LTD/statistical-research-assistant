---
title: Divi kategoriāli mainīgie
summary: Hī kvadrāta neatkarības tests, sagaidāmie biežumi, Fišera eksaktais tests un Kramēra V.
keywords: hī kvadrāts, šķērstabula, kontingences tabula, Fišera tests, Kramēra V, sagaidāmais biežums, kategorijas, procenti, chi-square, crosstabs
---
Lietojiet šo testu, ja abi mainīgie ir kategorijas: vai eksāmenu nokārtojušo daļa ir atkarīga no kursa formas?

## Ko tas salīdzina

Programma saskaita cilvēkus katrā tabulas šūnā un salīdzina šos *novērotos* skaitus ar *sagaidāmajiem*, kādi būtu, ja abi mainīgie nebūtu saistīti. Jo lielāka atšķirība, jo lielāks χ².

## Vispirms pārbaudiet

- Katrs cilvēks ir saskaitīts vienu reizi. Ja tie paši cilvēki jautāti divreiz, skat. [Jā vai nē pirms un pēc](change-of-share.md).
- Sagaidāmie biežumi nav pārāk mazi. Ja kāds ir zem 5, programma brīdina; tā ir piesardzīga sena likuma forma [@cochran1954]. Tabulai ar divām rindām un divām kolonnām tā tad pievieno Fišera eksakto testu.

## Piemērs

*Rokasgrāmatas pētījums*: `course_format` un `passed_first_try`.

> Pirmajā reizē eksāmenu nokārtoja {{chi.onsite_pct|local}}% klātienes un {{chi.online_pct|local}}% tiešsaistes studentu. Atšķirība nebija statistiski nozīmīga, χ²({{chi.df}}, *N* = {{chi.n}}) = {{chi.chi2|local}}, *p* {{chi.p|local}}, Kramēra *V* = {{chi.v|local}}, 95% TI [{{chi.v_low|local}}; {{chi.v_high|local}}].

## Kā to lasīt

- Norādiet procentus. χ² viens pats neko nepasaka par lielumu un virzienu.
- Kramēra *V* ir no 0 līdz 1. Tā nozīme ir atkarīga no tabulas lieluma, tāpēc nelietojiet visām tabulām vienus un tos pašus apzīmējumus [@cohen1988].
- Lielākā tabulā meklējiet šūnas, kurās novērotie un sagaidāmie biežumi atšķiras visvairāk.
- Ja ir divas grupas un “jā” vai “nē”, starpība procentpunktos pasaka vairāk nekā *V*: skat. [Procenti: viena daļa vai divu daļu starpība](proportions.md).

Vienam kategoriālam mainīgajam un sadalījumam, ko sagaidāt, skat. [Atbilstības tests: skaiti pret sagaidāmo sadalījumu](goodness-of-fit.md).

> [!WARNING]
> Apvienot kategorijas, lai sagaidāmie biežumi būtu lielāki, drīkst, ja apvienotajām grupām kopā ir jēga un tas izlemts pirms *p* apskates. Apvienot tās, lai iegūtu nozīmīgu rezultātu, nedrīkst.
