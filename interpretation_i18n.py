"""Researcher-facing wizard guidance in Latvian and Russian.

English remains the canonical scientific export wording. Translation never
changes stable assumption keys or numeric calculation values.
"""

METHOD_TEXT = {
  "multiple_response": {
    "lv": {
      "rationale": "Saskaitiet atbildes uz jautājumu, kurā drīkst izvēlēties vairākas; katrai atbildei norādiet procentus no respondentiem un no visām atbildēm.",
      "limitation": "Procenti apraksta bāzē iekļautos cilvēkus. Viena cilvēka atbildes nav savstarpēji neatkarīgas, tāpēc parastie biežumu testi tām neder."
    },
    "ru": {
      "rationale": "Посчитайте ответы на вопрос, где можно выбрать несколько; для каждого ответа укажите процент от респондентов и от всех ответов.",
      "limitation": "Проценты описывают людей, вошедших в базу. Ответы одного человека не независимы, поэтому обычные критерии для частот к ним не подходят."
    }
  },
  "descriptive": {
    "lv": {
      "rationale": "Aprakstiet mainīgo atbilstoši tā apstiprinātajam mērījumu līmenim; aprakstošie grafiki un rādītāji nepārbauda ne cēloņsakarības, ne hipotēzes par grupām.",
      "limitation": "Sadalījums viens pats nepierāda ne cēloņsakarību, ne reprezentativitāti."
    },
    "ru": {
      "rationale": "Описывайте переменную по её подтверждённому уровню измерения; описательные графики и показатели не проверяют ни причинность, ни гипотезы о группах.",
      "limitation": "Распределение само по себе не доказывает ни причинность, ни репрезентативность."
    }
  },
  "one_sample": {
    "lv": {
      "rationale": "Salīdziniet vienu mainīgo ar vērtību, kas zināma no citurienes. T tests attiecas uz vidējo, zīmju rangu tests – uz simetriju ap šo vērtību, zīmju tests – uz mediānu.",
      "limitation": "Atšķirība no atsauces vērtības pati sevi neizskaidro, un salīdzinājums ir tikai tik labs, cik laba ir atsauce."
    },
    "ru": {
      "rationale": "Сравните одну переменную со значением, известным из другого источника. t-критерий относится к среднему, критерий знаковых рангов — к симметрии вокруг этого значения, критерий знаков — к медиане.",
      "limitation": "Отличие от опорного значения само себя не объясняет, и сравнение хорошо лишь настолько, насколько хорош ориентир."
    }
  },
  "one_proportion": {
    "lv": {
      "rationale": "Novērtējiet vienas kategorijas daļu un, ja ir no citurienes zināms procents, salīdziniet ar to.",
      "limitation": "Intervāls attiecas uz nejaušu izlasi; tas nekoriģē to, ka daļa cilvēku nepiedalījās."
    },
    "ru": {
      "rationale": "Оцените долю одной категории и, если есть процент, известный из другого источника, сравните с ним.",
      "limitation": "Интервал верен для случайной выборки; он не исправляет того, что часть людей не участвовала."
    }
  },
  "goodness_of_fit": {
    "lv": {
      "rationale": "Salīdziniet novēroto kategoriju biežumu ar biežumu, kas sagaidāms pēc pētnieka norādītajām daļām.",
      "limitation": "Tests attiecas uz visu sadalījumu; tas nepasaka, kāpēc kāda kategorija atšķiras."
    },
    "ru": {
      "rationale": "Сравните наблюдаемые частоты категорий с частотами, ожидаемыми по долям, которые указал исследователь.",
      "limitation": "Критерий относится ко всему распределению; он не говорит, почему какая-то категория отличается."
    }
  },
  "two_proportions": {
    "lv": {
      "rationale": "Salīdziniet vienas kategorijas daļu divās dažādu cilvēku grupās.",
      "limitation": "Atšķirības pašas par sevi nenozīmē cēlonisku efektu."
    },
    "ru": {
      "rationale": "Сравните долю одной категории в двух группах разных людей.",
      "limitation": "Различия сами по себе не означают причинный эффект."
    }
  },
  "mcnemar": {
    "lv": {
      "rationale": "Salīdziniet kategorijas daļu tiem pašiem cilvēkiem divos laikos; par izmaiņām kaut ko saka tikai tie, kuru atbilde mainījās.",
      "limitation": "Viena cilvēka vērtību izmaiņas pašas par sevi nepierāda iejaukšanās efektu."
    },
    "ru": {
      "rationale": "Сравните долю категории у одних и тех же людей в два момента; об изменении что-то говорят только те, у кого ответ изменился.",
      "limitation": "Изменения значений одного человека сами по себе не доказывают эффект вмешательства."
    }
  },
  "partial_correlation": {
    "lv": {
      "rationale": "Novērtējiet divu mainīgo saistību, kas paliek, kad kontroles mainīgie ar lineāro regresiju turēti nemainīgi.",
      "limitation": "Statistiski turēt mainīgos nemainīgus nav eksperiments: var palikt citi cēloņi."
    },
    "ru": {
      "rationale": "Оцените связь двух переменных, которая остаётся, когда контрольные переменные удерживаются постоянными с помощью линейной регрессии.",
      "limitation": "Статистически удерживать переменные постоянными — не эксперимент: другие причины могут остаться."
    }
  },
  "reliability": {
    "lv": {
      "rationale": "Novērtējiet to apgalvojumu iekšējo saskaņotību, kuri paredzēti viena konstrukta mērīšanai.",
      "limitation": "Alfa un omega nepierāda ne validitāti, ne ticamību atkārtotos mērījumos (test–retest)."
    },
    "ru": {
      "rationale": "Оцените внутреннюю согласованность пунктов, предназначенных для измерения одного конструкта.",
      "limitation": "Альфа и омега не доказывают ни валидность, ни ретестовую надёжность."
    }
  },
  "factor": {
    "lv": {
      "rationale": "Izpētiet kovariāciju struktūru (EFA) vai kopējās dispersijas komponentes (PCA); tās atbild uz dažādiem metodoloģiskiem jautājumiem.",
      "limitation": "Izpētošās analīzes slodzes neapstiprina mērījumu modeli."
    },
    "ru": {
      "rationale": "Исследуйте структуру ковариаций (EFA) или компоненты общей дисперсии (PCA); они отвечают на разные методологические вопросы.",
      "limitation": "Нагрузки поискового анализа не подтверждают измерительную модель."
    }
  },
  "correlation": {
    "lv": {
      "rationale": "Novērtējiet divu mainīgo saistību. Pīrsona koeficients attiecas uz lineāru, Spīrmena – uz monotonu rangu saistību.",
      "limitation": "Korelācija nepierāda cēloņsakarību."
    },
    "ru": {
      "rationale": "Оцените связь двух переменных. Коэффициент Пирсона относится к линейной, Спирмена — к монотонной ранговой связи.",
      "limitation": "Корреляция не доказывает причинность."
    }
  },
  "batch_correlation": {
    "lv": {
      "rationale": "Saistiet vienu mainīgo ar vairākiem citiem vienā aprēķinā; pāri veido vienu hipotēžu saimi ar norādītu daudzkārtējo salīdzinājumu korekciju.",
      "limitation": "Korelācijas nepierāda cēloņsakarību, un nenozīmīgs pāris nepierāda, ka saistības nav."
    },
    "ru": {
      "rationale": "Свяжите одну переменную с несколькими за один запуск; пары образуют одно семейство гипотез с указанной поправкой на множественные сравнения.",
      "limitation": "Корреляции не доказывают причинность, а незначимая пара не доказывает отсутствие связи."
    }
  },
  "batch_groups": {
    "lv": {
      "rationale": "Salīdziniet vienas un tās pašas grupas pēc vairākiem rezultāta mainīgajiem vienā aprēķinā; tie veido vienu saimi ar norādītu daudzkārtējo salīdzinājumu korekciju.",
      "limitation": "Grupu atšķirības nepierāda cēloņsakarību; nenozīmīgs rezultāts nepierāda, ka grupas ir vienādas."
    },
    "ru": {
      "rationale": "Сравните одни и те же группы по нескольким зависимым переменным за один расчёт; они образуют одно семейство с указанной поправкой на множественные сравнения.",
      "limitation": "Различия групп не доказывают причинность; незначимый результат не доказывает, что группы одинаковы."
    }
  },
  "matrix": {
    "lv": {
      "rationale": "Aplūkojiet vairākas pāru korelācijas, ņemot vērā daudzkārtējos salīdzinājumus un to, ka pāriem var būt atšķirīgs izlases apjoms.",
      "limitation": "Siltumkarte nepārbauda cēloņsakarību struktūru."
    },
    "ru": {
      "rationale": "Рассмотрите несколько попарных корреляций с учётом множественных сравнений и того, что размер выборки у пар может различаться.",
      "limitation": "Тепловая карта не проверяет причинную структуру."
    }
  },
  "groups": {
    "lv": {
      "rationale": "Salīdziniet divas neatkarīgas grupas ar testu, kas atbilst rezultāta mainīgā skalai.",
      "limitation": "Atšķirības pašas par sevi nenozīmē cēlonisku efektu."
    },
    "ru": {
      "rationale": "Сравните две независимые группы критерием, соответствующим шкале зависимой переменной.",
      "limitation": "Различия сами по себе не означают причинный эффект."
    }
  },
  "paired": {
    "lv": {
      "rationale": "Salīdziniet vienu un to pašu dalībnieku divus mērījumus; neatkarīgām izlasēm vajadzīga cita analīze.",
      "limitation": "Viena cilvēka vērtību izmaiņas pašas par sevi nepierāda iejaukšanās efektu."
    },
    "ru": {
      "rationale": "Сравните два измерения одних и тех же участников; для независимых выборок нужен другой анализ.",
      "limitation": "Изменения значений одного человека сами по себе не доказывают эффект вмешательства."
    }
  },
  "chi": {
    "lv": {
      "rationale": "Pārbaudiet kategoriālu mainīgo saistību pēc novērotajiem un sagaidāmajiem biežumiem šūnās.",
      "limitation": "Statistiska saistība nepierāda cēloņsakarību."
    },
    "ru": {
      "rationale": "Проверьте связь категориальных переменных по наблюдаемым и ожидаемым частотам в ячейках.",
      "limitation": "Статистическая связь не доказывает причинность."
    }
  },
  "omnibus": {
    "lv": {
      "rationale": "Salīdziniet trīs vai vairāk neatkarīgas grupas ar ANOVA vai rangu testu.",
      "limitation": "Kopējais tests nenorāda, kuras grupas atšķiras."
    },
    "ru": {
      "rationale": "Сравните три или более независимые группы с помощью ANOVA или рангового критерия.",
      "limitation": "Общий критерий не указывает, какие группы различаются."
    }
  },
  "regression": {
    "lv": {
      "rationale": "Ar lineāru modeli novērtējiet nepārtraukta rezultāta mainīgā un prediktoru nosacītās saistības.",
      "limitation": "Šajā izlasē izskaidrotā dispersija nenozīmē ne prognozi ārpus izlases, ne cēloņsakarību."
    },
    "ru": {
      "rationale": "С помощью линейной модели оцените условные связи непрерывной зависимой переменной с предикторами.",
      "limitation": "Дисперсия, объяснённая в этой выборке, не означает ни прогноза вне выборки, ни причинности."
    }
  },
  "logistic": {
    "lv": {
      "rationale": "Modelējiet skaidri kodēta bināra rezultāta mainīgā nosacītās izredzes.",
      "limitation": "Izredžu attiecība nav riska attiecība; ROC šajā izlasē nav ārēja validācija."
    },
    "ru": {
      "rationale": "Моделируйте условные шансы явно закодированной бинарной зависимой переменной.",
      "limitation": "Отношение шансов — не отношение рисков; ROC на этой выборке — не внешняя валидация."
    }
  },
  "logistic_model": {
    "lv": {
      "rationale": "Modelējiet pētnieka norādītā notikuma izredzes ar kvantitatīviem un kategoriāliem prediktoriem; katra kategorija tiek salīdzināta ar norādīto atsauces kategoriju.",
      "limitation": "Izredžu attiecības ir saistības pie pārējiem prediktoriem, nevis procentu attiecības; tās neparāda cēloni."
    },
    "ru": {
      "rationale": "Моделируйте шансы события, которое назвал исследователь, с количественными и категориальными предикторами; каждая категория сравнивается с указанной опорной.",
      "limitation": "Отношения шансов — это связи при остальных предикторах, а не отношения процентов; причины они не показывают."
    }
  },
  "factorial": {
    "lv": {
      "rationale": "Salīdziniet kvantitatīva rezultāta mainīgā vidējos pa diviem grupu mainīgajiem un to mijiedarbību ar pētnieka izvēlētajām kvadrātu summām.",
      "limitation": "Ja grupas nav veidotas nejauši, to atšķirībām var būt citi iemesli nekā grupu mainīgie."
    },
    "ru": {
      "rationale": "Сравните средние количественной зависимой переменной по двум группирующим переменным и их взаимодействию с суммами квадратов, которые выбрал исследователь.",
      "limitation": "Если группы сформированы не случайно, у их различий могут быть другие причины, чем группирующие переменные."
    }
  },
  "ancova": {
    "lv": {
      "rationale": "Novērtējiet koriģētās grupu atšķirības pie norādītajām kovariātu vērtībām.",
      "limitation": "Koriģētie vidējie ir modeļa nosacītie novērtējumi, nevis sākotnējie vidējie."
    },
    "ru": {
      "rationale": "Оцените скорректированные различия групп при указанных значениях ковариат.",
      "limitation": "Скорректированные средние — условные оценки модели, а не исходные средние."
    }
  },
  "repeated": {
    "lv": {
      "rationale": "Salīdziniet vienu un to pašu dalībnieku trīs vai vairāk mērījumus.",
      "limitation": "Atkārtoti novērojumi un izmaiņas laikā pašas par sevi neparāda cēloņsakarību."
    },
    "ru": {
      "rationale": "Сравните три или более измерений одних и тех же участников.",
      "limitation": "Повторные наблюдения и изменения во времени сами по себе не показывают причинность."
    }
  },
  "linear_model": {
    "lv": {
      "rationale": "Novērtējiet kvantitatīva rezultāta mainīgā nosacītās saistības ar kvantitatīviem prediktoriem un kategoriāliem kovariātiem, kas kodēti ar fiktīvajiem mainīgajiem pret norādītajām atsauces kategorijām.",
      "limitation": "Koeficienti ir saistības pie pārējiem modeļa locekļiem; tie nepierāda cēloņsakarību."
    },
    "ru": {
      "rationale": "Оцените условные связи количественной зависимой переменной с количественными предикторами и категориальными ковариатами, закодированными фиктивными переменными относительно указанных опорных категорий.",
      "limitation": "Коэффициенты — связи при остальных членах модели; они не доказывают причинность."
    }
  },
  "mediation": {
    "lv": {
      "rationale": "Novērtējiet pētnieka noteikto netiešo ceļu X → M → Y (PROCESS 4. modeļa struktūra) ar butstrapa procentiļu intervālu katram netiešajam efektam.",
      "limitation": "Netiešais efekts ir nosacītu saistību reizinājums; tas nerāda, ka viens mainīgais maina citu."
    },
    "ru": {
      "rationale": "Оцените заданный исследователем косвенный путь X → M → Y (структура модели 4 PROCESS) с процентильным бутстреп-интервалом для каждого косвенного эффекта.",
      "limitation": "Косвенный эффект — произведение условных связей; он не показывает, что одна переменная изменяет другую."
    }
  },
  "moderation": {
    "lv": {
      "rationale": "Novērtējiet, vai X saistība ar Y atšķiras pie dažādām W vērtībām (PROCESS 1. modeļa struktūra), ar vienkāršajiem slīpumiem un Džonsona–Neimana vērtībām.",
      "limitation": "Mijiedarbība apraksta, kā saistība atšķiras pie dažādām W vērtībām; tā nepierāda cēlonisku moderāciju."
    },
    "ru": {
      "rationale": "Оцените, различается ли связь X с Y при разных значениях W (структура модели 1 PROCESS), с простыми наклонами и значениями Джонсона–Неймана.",
      "limitation": "Взаимодействие описывает, как связь различается при разных W; оно не доказывает причинную модерацию."
    }
  },
  "conditional_process": {
    "lv": {
      "rationale": "Novērtējiet nosacītos netiešos efektus, kad pētnieks norāda, kuru ceļu moderē W (PROCESS 7. vai 14. modeļa struktūra), ar moderētās mediācijas indeksu.",
      "limitation": "Nosacītie netiešie efekti ir nosacītu saistību reizinājumi; tie nepierāda cēlonisku mediāciju."
    },
    "ru": {
      "rationale": "Оцените условные косвенные эффекты, когда исследователь указывает, какой путь модерирует W (структура модели 7 или 14 PROCESS), с индексом модерируемой медиации.",
      "limitation": "Условные косвенные эффекты — произведения условных связей; они не доказывают причинную медиацию."
    }
  }
}

ASSUMPTION_TEXT = {
  "Check that the event is the intended category and that every reference category suits the question": {
    "lv": "Pārbaudīt, vai notikums ir iecerētā kategorija un vai katra atsauces kategorija atbilst jautājumam",
    "ru": "Проверить, что событие — та категория, что задумана, и что каждая опорная категория подходит к вопросу"
  },
  "Inspect whether quantitative predictors change the log odds along straight lines, and influential cases": {
    "lv": "Aplūkot, vai kvantitatīvie prediktori izredžu logaritmu maina pa taisnēm, un ietekmīgos novērojumus",
    "ru": "Изучить, меняют ли количественные предикторы логарифм шансов по прямой, и влиятельные наблюдения"
  },
  "Check the number of people in the smaller category of the outcome for each column, and the overlap of the predictors (GVIF)": {
    "lv": "Pārbaudīt, cik cilvēku rezultāta mainīgā mazākajā kategorijā ir uz katru modeļa kolonnu, un prediktoru pārklāšanos (GVIF)",
    "ru": "Проверить, сколько человек в меньшей категории зависимой переменной приходится на столбец модели, и перекрытие предикторов (GVIF)"
  },
  "Check that every person is in one combination and that the observations are independent": {
    "lv": "Pārbaudīt, vai katrs cilvēks ir vienā kombinācijā un vai novērojumi ir neatkarīgi",
    "ru": "Проверить, что каждый человек входит в одно сочетание и что наблюдения независимы"
  },
  "Inspect the distributions, the spreads and the outliers in the combinations": {
    "lv": "Aplūkot sadalījumus, izkliedi un izlecošās vērtības kombinācijās",
    "ru": "Изучить распределения, разброс и выбросы в сочетаниях"
  },
  "Look at the interaction before writing about one variable alone": {
    "lv": "Aplūkot mijiedarbību, pirms rakstīt tikai par vienu mainīgo",
    "ru": "Изучить взаимодействие, прежде чем писать только об одной переменной"
  },
  "Confirm where the reference value comes from, and that it was chosen before the data were seen": {
    "lv": "Pārbaudīt, no kurienes nāk atsauces vērtība un vai tā izvēlēta, pirms redzēti dati",
    "ru": "Проверить, откуда взято опорное значение и что оно выбрано до просмотра данных"
  },
  "Check that the chosen test answers the question: mean, symmetry around the value, or median": {
    "lv": "Pārbaudīt, vai izvēlētais tests atbild uz jautājumu: vidējais, simetrija ap vērtību vai mediāna",
    "ru": "Проверить, что выбранный критерий отвечает на вопрос: среднее, симметрия вокруг значения или медиана"
  },
  "Confirm the category that is counted and what a missing answer means": {
    "lv": "Pārbaudīt, kura kategorija tiek skaitīta un ko nozīmē trūkstoša atbilde",
    "ru": "Проверить, какая категория считается и что значит отсутствие ответа"
  },
  "Confirm independent observations: one row for each person": {
    "lv": "Pārbaudīt, vai novērojumi ir neatkarīgi: katram cilvēkam viena rinda",
    "ru": "Проверить независимость наблюдений: одна строка на человека"
  },
  "Confirm where a reference percentage comes from": {
    "lv": "Pārbaudīt, no kurienes nāk atsauces procents",
    "ru": "Проверить, откуда взят опорный процент"
  },
  "Confirm where the expected shares come from: not from these data": {
    "lv": "Pārbaudīt, no kurienes nāk sagaidāmās daļas: ne no šiem datiem",
    "ru": "Проверить, откуда взяты ожидаемые доли: не из этих данных"
  },
  "Name the control variables from theory before seeing results, never by p-values": {
    "lv": "Noteikt kontroles mainīgos pēc teorijas pirms rezultātu apskates, nekad pēc p vērtībām",
    "ru": "Задать контрольные переменные по теории до просмотра результатов, никогда по p-значениям"
  },
  "Inspect linearity and outliers, also between the control variables and the others": {
    "lv": "Pārbaudīt linearitāti un izlecošās vērtības, arī starp kontroles mainīgajiem un pārējiem",
    "ru": "Проверить линейность и выбросы, в том числе между контрольными переменными и остальными"
  },
  "Check that no control variable is a consequence of both variables": {
    "lv": "Pārbaudīt, vai kāds kontroles mainīgais nav abu mainīgo sekas",
    "ru": "Проверить, что ни одна контрольная переменная не является следствием обеих переменных"
  },
  "Compare each column and its answer with the wording of the questionnaire": {
    "lv": "Salīdzināt katru kolonnu un tās atbildi ar aptaujas formulējumu",
    "ru": "Сверить каждый столбец и его ответ с формулировкой в анкете"
  },
  "Check what an empty row and a row of “not selected” mean in these data": {
    "lv": "Pārbaudīt, ko šajos datos nozīmē tukša rinda un rinda, kurā nekas nav izvēlēts",
    "ru": "Проверить, что в этих данных означают пустая строка и строка, где ничего не выбрано"
  },
  "Check who was asked and who did not answer": {
    "lv": "Pārbaudīt, kam jautājums uzdots un kas neatbildēja",
    "ru": "Проверить, кому задавали вопрос и кто не ответил"
  },
  "Confirm categorical, ordinal, or quantitative scale": {
    "lv": "Apstiprināt nominālu, ordinālu vai kvantitatīvu skalu",
    "ru": "Подтвердить номинальную, порядковую или количественную шкалу"
  },
  "Inspect missing values and outliers": {
    "lv": "Pārbaudīt trūkstošās vērtības un izlēcējus",
    "ru": "Проверить пропуски и выбросы"
  },
  "Check that any grouping is meaningful": {
    "lv": "Pārbaudīt, vai dalījumam grupās ir jēga",
    "ru": "Проверить, имеет ли смысл деление на группы"
  },
  "Confirm theoretical coherence and dimensionality of items": {
    "lv": "Pārbaudīt apgalvojumu teorētisko vienotību un dimensiju skaitu",
    "ru": "Проверить теоретическую согласованность пунктов и число измерений"
  },
  "Reverse-score keyed items before estimation": {
    "lv": "Pirms aprēķina pārkodēt apgrieztos apgalvojumus",
    "ru": "Перед расчётом перекодировать обратные пункты"
  },
  "Check missingness, sample size and factor-model assumptions": {
    "lv": "Pārbaudīt trūkstošos datus, izlases apjomu un faktoru modeļa pieņēmumus",
    "ru": "Проверить пропуски, размер выборки и допущения факторной модели"
  },
  "Verify sample adequacy and factorability": {
    "lv": "Pārbaudīt, vai izlase ir pietiekama un dati der faktoru analīzei",
    "ru": "Проверить, достаточна ли выборка и пригодны ли данные для факторного анализа"
  },
  "Review dimensionality, retention and rotation decisions": {
    "lv": "Pārskatīt lēmumus par faktoru skaitu, to atlasi un rotāciju",
    "ru": "Проверить решения о числе факторов, их отборе и вращении"
  },
  "Check measurement level, outliers and interpretation of factors": {
    "lv": "Pārbaudīt mērījumu līmeni, izlēcējus un faktoru interpretāciju",
    "ru": "Проверить уровень измерения, выбросы и интерпретацию факторов"
  },
  "Confirm measurement levels and independence": {
    "lv": "Apstiprināt mērījumu līmeņus un novērojumu neatkarību",
    "ru": "Подтвердить уровни измерения и независимость наблюдений"
  },
  "Inspect scatterplot, outliers and linearity/monotonicity": {
    "lv": "Aplūkot izkliedes diagrammu, izlēcējus un linearitāti/monotonitāti",
    "ru": "Посмотреть диаграмму рассеяния, выбросы и линейность/монотонность"
  },
  "Check how incomplete pairs were handled": {
    "lv": "Pārbaudīt, kā apstrādāti nepilnie pāri",
    "ru": "Проверить, как обработаны неполные пары"
  },
  "Review variable measurement levels": {
    "lv": "Pārskatīt mainīgo mērījumu līmeņus",
    "ru": "Проверить уровни измерения переменных"
  },
  "Confirm measurement levels and independence of observations": {
    "lv": "Apstiprināt mērījumu līmeņus un novērojumu neatkarību",
    "ru": "Подтвердить уровни измерения и независимость наблюдений"
  },
  "Inspect each pair's scatterplot for outliers and non-monotonic patterns": {
    "lv": "Katra pāra izkliedes diagrammā pārbaudīt izlēcējus un nemonotonas sakarības",
    "ru": "На диаграмме рассеяния каждой пары проверить выбросы и немонотонные зависимости"
  },
  "Report raw and adjusted p-values together with the family size": {
    "lv": "Norādīt nekoriģētās un koriģētās p vērtības kopā ar saimes lielumu",
    "ru": "Приводить исходные и скорректированные p-значения вместе с размером семейства"
  },
  "Confirm independent groups and the outcome measurement levels": {
    "lv": "Apstiprināt, ka grupas ir neatkarīgas, un rezultāta mainīgo mērījumu līmeņus",
    "ru": "Подтвердить независимость групп и уровни измерения зависимых переменных"
  },
  "Review group sizes: small or unequal groups limit the comparison": {
    "lv": "Pārbaudīt grupu lielumus: mazas vai nevienādas grupas ierobežo salīdzinājumu",
    "ru": "Проверить размеры групп: малые или неравные группы ограничивают сравнение"
  },
  "Report raw and adjusted p-values and the effect-size definitions": {
    "lv": "Norādīt nekoriģētās un koriģētās p vērtības un efekta lielumu definīcijas",
    "ru": "Приводить исходные и скорректированные p-значения и определения размеров эффекта"
  },
  "Inspect missing data and pairwise sample sizes": {
    "lv": "Pārbaudīt trūkstošos datus un katra pāra izlases apjomu",
    "ru": "Проверить пропуски и размер выборки каждой пары"
  },
  "Account for multiple testing before confirmatory claims": {
    "lv": "Pirms apstiprinošiem secinājumiem ņemt vērā daudzkārtējos salīdzinājumus",
    "ru": "Перед подтверждающими выводами учесть множественные сравнения"
  },
  "Confirm independent participants and grouping": {
    "lv": "Apstiprināt dalībnieku neatkarību un dalījumu grupās",
    "ru": "Подтвердить независимость участников и деление на группы"
  },
  "Review outcome scale, distributions and outliers": {
    "lv": "Pārbaudīt rezultāta mainīgā skalu, sadalījumus un izlēcējus",
    "ru": "Проверить шкалу зависимой переменной, распределения и выбросы"
  },
  "Check missingness and variance assumptions where relevant": {
    "lv": "Pārbaudīt trūkstošās vērtības un, ja vajadzīgs, pieņēmumus par dispersijām",
    "ru": "Проверить пропуски и, где нужно, допущения о дисперсиях"
  },
  "Verify subject-level matching and order of measurements": {
    "lv": "Pārbaudīt, vai abi mērījumi ir no viena dalībnieka, un to secību",
    "ru": "Проверить, что оба измерения — одного участника, и их порядок"
  },
  "Inspect paired differences and their distribution": {
    "lv": "Pārbaudīt pāru starpības un to sadalījumu",
    "ru": "Проверить парные разности и их распределение"
  },
  "Check missing pairs and unusual changes": {
    "lv": "Pārbaudīt trūkstošos pārus un neparastas izmaiņas",
    "ru": "Проверить неполные пары и необычные изменения"
  },
  "Confirm nominal/ordinal categories and independent observations": {
    "lv": "Apstiprināt nominālas/ordinālas kategorijas un neatkarīgus novērojumus",
    "ru": "Подтвердить номинальные/порядковые категории и независимость наблюдений"
  },
  "Check expected cell counts and sparse tables": {
    "lv": "Pārbaudīt sagaidāmos biežumus šūnās un reti aizpildītas tabulas",
    "ru": "Проверить ожидаемые частоты в ячейках и редко заполненные таблицы"
  },
  "Consider exact tests when asymptotic assumptions fail": {
    "lv": "Apsvērt eksaktos testus, ja asimptotiskie pieņēmumi neizpildās",
    "ru": "Рассмотреть точные критерии, если асимптотические допущения не выполняются"
  },
  "Confirm independence and outcome scale": {
    "lv": "Apstiprināt neatkarību un rezultāta mainīgā skalu",
    "ru": "Подтвердить независимость и шкалу зависимой переменной"
  },
  "Inspect group distributions and variance heterogeneity": {
    "lv": "Pārbaudīt grupu sadalījumus un dispersiju atšķirības",
    "ru": "Проверить распределения групп и различие дисперсий"
  },
  "Define post-hoc comparison family and adjustment": {
    "lv": "Noteikt post-hoc salīdzinājumu saimi un korekciju",
    "ru": "Определить семейство post-hoc сравнений и поправку"
  },
  "Inspect linearity, residual patterns and influential observations": {
    "lv": "Pārbaudīt linearitāti, atlikumus un ietekmīgus novērojumus",
    "ru": "Проверить линейность, остатки и влиятельные наблюдения"
  },
  "Check independence, multicollinearity and model specification": {
    "lv": "Pārbaudīt neatkarību, multikolinearitāti un modeļa specifikāciju",
    "ru": "Проверить независимость, мультиколлинеарность и спецификацию модели"
  },
  "Review heteroskedasticity and missing-data exclusions": {
    "lv": "Pārbaudīt heteroskedasticitāti un trūkstošo datu dēļ izslēgtās rindas",
    "ru": "Проверить гетероскедастичность и строки, исключённые из-за пропусков"
  },
  "Verify 0/1 outcome and events per predictor": {
    "lv": "Pārbaudīt rezultāta mainīgā kodējumu 0/1 un notikumu skaitu uz vienu prediktoru",
    "ru": "Проверить кодирование зависимой переменной 0/1 и число событий на один предиктор"
  },
  "Inspect separation, influential cases and linearity in the logit": {
    "lv": "Pārbaudīt pilnīgu atdalīšanu, ietekmīgus gadījumus un linearitāti logit skalā",
    "ru": "Проверить полное разделение, влиятельные случаи и линейность в шкале логита"
  },
  "Check calibration and external validation separately": {
    "lv": "Atsevišķi pārbaudīt kalibrāciju un ārējo validāciju",
    "ru": "Отдельно проверить калибровку и внешнюю валидацию"
  },
  "Review covariate measurement and group independence": {
    "lv": "Pārbaudīt kovariātu mērījumus un grupu neatkarību",
    "ru": "Проверить измерение ковариат и независимость групп"
  },
  "Check homogeneous slopes or use a justified interaction model": {
    "lv": "Pārbaudīt, vai slīpumi ir vienādi, vai lietot pamatotu modeli ar mijiedarbību",
    "ru": "Проверить, одинаковы ли наклоны, или использовать обоснованную модель с взаимодействием"
  },
  "Inspect residual assumptions and extrapolation": {
    "lv": "Pārbaudīt atlikumu pieņēmumus un ekstrapolāciju",
    "ru": "Проверить допущения об остатках и экстраполяцию"
  },
  "Verify a stable participant across each occasion": {
    "lv": "Pārbaudīt, vai katra rinda visās mērījumu reizēs ir viens un tas pats dalībnieks",
    "ru": "Проверить, что в каждой строке во всех измерениях один и тот же участник"
  },
  "Review missing complete cases and time ordering": {
    "lv": "Pārbaudīt trūkstošos pilnos gadījumus un mērījumu secību laikā",
    "ru": "Проверить недостающие полные случаи и порядок измерений во времени"
  },
  "Check sphericity or justified correction for RM ANOVA": {
    "lv": "Pārbaudīt sfēriskumu vai pamatotu korekciju atkārtotu mērījumu ANOVA",
    "ru": "Проверить сферичность или обоснованную поправку для ANOVA повторных измерений"
  },
  "Check every reference category and the number of cases in each category": {
    "lv": "Pārbaudīt katru atsauces kategoriju un gadījumu skaitu katrā kategorijā",
    "ru": "Проверить каждую опорную категорию и число случаев в каждой категории"
  },
  "Name the mediators from theory before seeing results, never by p-values": {
    "lv": "Noteikt mediatorus pēc teorijas pirms rezultātu apskates, nekad pēc p vērtībām",
    "ru": "Задать медиаторы по теории до просмотра результатов, никогда по p-значениям"
  },
  "Inspect linearity, residuals and influential cases in every equation": {
    "lv": "Pārbaudīt linearitāti, atlikumus un ietekmīgos gadījumus katrā vienādojumā",
    "ru": "Проверить линейность, остатки и влиятельные случаи в каждом уравнении"
  },
  "Remember that cross-sectional data cannot establish temporal order or causal mediation": {
    "lv": "Atcerēties, ka šķērsgriezuma dati nevar noteikt laika secību vai cēlonisku mediāciju",
    "ru": "Помнить, что одномоментные данные не устанавливают временной порядок или причинную медиацию"
  },
  "Name the moderator from theory before seeing results": {
    "lv": "Noteikt moderatoru pēc teorijas pirms rezultātu apskates",
    "ru": "Задать модератор по теории до просмотра результатов"
  },
  "Check that simple slopes are read where W has data": {
    "lv": "Pārbaudīt, ka vienkāršie slīpumi tiek lasīti tur, kur W ir dati",
    "ru": "Проверить, что простые наклоны читаются там, где у W есть данные"
  },
  "Choose the moderated path (Model 7 or 14) from theory, before seeing results": {
    "lv": "Izvēlēties moderēto ceļu (7. vai 14. modelis) pēc teorijas pirms rezultātu apskates",
    "ru": "Выбрать модерируемый путь (модель 7 или 14) по теории до просмотра результатов"
  }
}


def translate_method(section: str, field: str, original: str, language: str) -> str:
    return METHOD_TEXT.get(section, {}).get(language, {}).get(field, original)


def translate_assumption(original: str, language: str) -> str:
    return ASSUMPTION_TEXT.get(original, {}).get(language, original)
