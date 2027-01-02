---
title: 3. pamācība: Salīdziniet divas grupas, tad trīs
summary: Jautājums, ieteikta metode, rezultāts ar intervālu un pāru salīdzinājumi. Aptuveni 15 minūtes.
keywords: pamācība, t tests, Velča, ANOVA, Games-Howell, grupu salīdzināšana, vingrinājums, rokasgrāmatas pētījums, tutorial
---
## 1. Divas grupas

*Vai klātienes un tiešsaistes studentu vērtējums otrajā eksāmenā atšķīrās?*

1. Atveriet paraugu *Rokasgrāmatas pētījums* un apstipriniet līmeņus kā [1. pamācībā](tutorial-first-look.md).
2. Lapā *Analīze* palieciet režīmā *Pēc jautājuma* un izvēlieties *Salīdzināt grupas*.
3. Kā rezultāta mainīgo izvēlieties `exam_2`, kā grupu mainīgo – `course_format`.
4. Izlasiet, kāpēc programma iesaka Velča *t* testu.
5. Apstipriniet, ka grupas ir neatkarīgas un ka aplūkojāt sadalījumus, un palaidiet testu.

Jābūt *t*({{welch.df}}) = {{welch.t}}, *p* {{welch.p}}, vidējo starpībai {{welch.diff}} punkti ar 95% TI no {{welch.low}} līdz {{welch.high}} un *g* = {{welch.g}}.

Pirms lasāt tālāk, pasakiet to vienā teikumā. Vai nosaucāt virzienu un mērvienību? Salīdziniet ar rakstu [Divas neatkarīgas grupas](two-groups.md).

## 2. Trīs grupas

*Vai trīs fakultāšu studenti mācās atšķirīgu stundu skaitu?*

1. Vēlreiz izvēlieties *Salīdzināt grupas*, tagad ar `study_hours` un `faculty`.
2. Apstipriniet plānojumu un palaidiet Velča ANOVA: *F*({{anova.df1}}, {{anova.df2}}) = {{anova.f}}, *p* {{anova.p}}.
3. Rezultātā atveriet *Tabulas* un nospiediet *Palaist post-hoc salīdzinājumus*.

Inženierzinātnes atšķiras no abām pārējām fakultātēm. Uzņēmējdarbība un sociālās zinātnes statistiski nozīmīgi neatšķiras (*p* {{gh.bs_p}}).

## 3. Neparastā vērtība

Pirmajā pamācībā atradāt studentu ar {{hours.max}} mācību stundām, no inženierzinātnēm. Vai bez šī cilvēka secinājums mainītos? Programmā atsevišķas rindas atfiltrēt nevar, tāpēc izveidojiet otru failu:

1. Lapā *Dati* atveriet *Eksports* un saglabājiet paraugu kā Excel darbgrāmatu.
2. Atveriet to izklājlapu programmā. Lapā *Data* izdzēsiet rindu, kurā `study_hours` ir {{hours.max}}, un saglabājiet failu ar citu nosaukumu.
3. Atveriet jauno failu šeit. Tajā ir {{without.n}} rindas, un jūsu apstiprinātie mērījumu līmeņi ir saglabāti.
4. Atkārtojiet *Salīdzināt grupas* ar `study_hours` un `faculty` un pāru salīdzinājumus.

Velča *F* tagad ir {{without.f}}, un atšķiras tie paši divi pāri. Tagad varat rakstīt, ka secinājums nav atkarīgs no viena cilvēka.
