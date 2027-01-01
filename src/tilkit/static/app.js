"use strict";
const strings={
ru:{
nav_clean:"Очистка и аудит",nav_dictionary:"Словарь",nav_docs:"Документация",local:"Локальная обработка",
clean_title:"Очистка и аудит данных",clean_desc:"Подготовьте текстовый датасет, сохраняя исходные данные.",example:"Загрузить пример",
input:"Исходные данные",paste:"Вставить текст",upload:"Загрузить файл",one_line:"Одна строка = одна запись.",pick_file:"Выберите файл",delimiter:"Разделитель CSV",text_field:"Поле текста",
settings:"Правила обработки",nfc:"Unicode NFC",nfc_desc:"Стандартная форма символов",spaces:"Лишние пробелы",spaces_desc:"Нормализация горизонтальных пробелов",dedup:"Удалять дубликаты",dedup_desc:"Только точные совпадения; первое сохраняется",empty:"Исключать пустые записи",empty_desc:"По умолчанию сохраняются",warning:"Орфография, кыргызские буквы и пунктуация не изменяются автоматически.",process:"Обработать данные",processing:"Обработка…",
results:"Результаты обработки",preview_note:"Первые 100 записей. Статистика учитывает весь файл.",done:"Обработано",preview:"Предпросмотр",original:"Исходный текст",normalized:"Нормализовано",status:"Статус",no_rows:"Нет записей",export:"Экспорт данных",format:"Формат",download:"Скачать датасет",report:"JSON-отчёт",replace_field:"Заменить текст на нормализованный (оригинал в метаданных)",csvsafe:"CSV: защита от формул (изменяет опасные значения)",
dictionary_title:"Словарь KY · RU · EN",dictionary_desc:"Поиск по лицензированным языковым данным и собственным CSV-наборам.",licensed:"Лицензированные данные",import_dict:"Импорт словаря CSV",reset_dict:"Встроенный словарь",search:"Найти",dictionary_notice:"CLDR: названия регионов, валют, языков, месяцев и дней. Это не общеязыковой словарь; записи не проверены командой TilKit.",matches:"Результаты поиска",source:"Источник / лицензия",dict_prompt:"Введите слово или название.",dict_notfound:"Совпадений не найдено.",dict_records:"записей",imported:"Импортированный словарь; лицензии и статус указаны владельцем файла.",
docs_title:"Документация",docs_desc:"Локальная библиотека для подготовки многоязычных датасетов.",quick:"Быстрый старт",quick_desc:"Запустите Studio или используйте библиотеку Python и CLI. Python 3.11+; без API-ключей.",privacy_title:"Приватность и данные",privacy_desc:"Приложение работает на localhost. Входные файлы не сохраняются и не отправляются внешним сервисам. Изменения отображаются отдельно; дубликаты удаляются только по выбору.",license_title:"Лицензии",license_desc:"Исходный код TilKit — MIT. Встроенная терминология CLDR — Unicode-3.0; права на импортируемые данные проверяет пользователь.",limits_title:"Ограничения beta",limits_desc:"TXT, CSV, JSONL до 10 MiB и 100 000 записей. Нет машинного перевода или исправления орфографии. Похожий текст не считается дубликатом.",
input_rows:"Записей на входе",changed_rows:"Изменено",flagged_rows:"С предупреждениями",duplicate_candidates:"Дубликаты",output_rows:"Записей на выходе",unchanged:"Без изменений",changed:"Изменено",excluded:"Исключено",duplicate:"Дубликат строки",mixed_script:"Смешаны кириллица и латиница",replacement_character:"Символ замены",control_or_invisible:"Управляющий / невидимый символ",empty_text:"Пустая запись",duplicate_metadata_differs:"Дубликат с разными метаданными",selected_file:"Файл",file_ready:"записей",choose_file:"Выберите файл",too_large:"Файл превышает 10 MiB",upstream:"Источник CLDR 48.0 · Unicode-3.0 · не проверено TilKit",human_verified:"Проверено по отметке источника",unreviewed:"Без независимой проверки",txt_note:"TXT содержит только обработанный текст; метаданные не сохраняются."
},
en:{
nav_clean:"Clean & audit",nav_dictionary:"Dictionary",nav_docs:"Documentation",local:"Local processing",
clean_title:"Clean & audit datasets",clean_desc:"Prepare text datasets while preserving the original data.",example:"Load example",
input:"Input data",paste:"Paste text",upload:"Upload file",one_line:"One line = one record.",pick_file:"Choose file",delimiter:"CSV delimiter",text_field:"Text column",
settings:"Processing rules",nfc:"Unicode NFC",nfc_desc:"Canonical Unicode normalization",spaces:"Extra whitespace",spaces_desc:"Collapse horizontal whitespace",dedup:"Remove duplicates",dedup_desc:"Exact matches only; keep the first",empty:"Exclude empty records",empty_desc:"Preserved by default",warning:"Spelling, Kyrgyz letters and punctuation are never corrected automatically.",process:"Process dataset",processing:"Processing…",
results:"Processing results",preview_note:"First 100 records. Statistics include the whole file.",done:"Processed",preview:"Preview",original:"Original text",normalized:"Normalized",status:"Status",no_rows:"No records",export:"Export data",format:"Format",download:"Download dataset",report:"JSON report",replace_field:"Replace the text field (original retained in metadata)",csvsafe:"CSV: spreadsheet formula protection (may alter values)",
dictionary_title:"Dictionary KY · RU · EN",dictionary_desc:"Search licensed language data and your own CSV dictionaries.",licensed:"Licensed data",import_dict:"Import dictionary CSV",reset_dict:"Bundled dictionary",search:"Search",dictionary_notice:"CLDR locale labels: regions, currencies, languages, months and weekdays. Not a general dictionary; not independently reviewed by TilKit.",matches:"Search results",source:"Source / license",dict_prompt:"Enter a word or name.",dict_notfound:"No matches found.",dict_records:"entries",imported:"Imported dictionary; source and license are supplied by its author.",
docs_title:"Documentation",docs_desc:"Local toolkit for multilingual dataset preparation.",quick:"Quick start",quick_desc:"Launch Studio or use the Python API and CLI. Python 3.11+; no API keys.",privacy_title:"Privacy & data",privacy_desc:"Runs on localhost. Input files are not persisted or sent to external services. Changes are shown separately and duplicates are removed only when selected.",license_title:"Licenses",license_desc:"TilKit code is MIT. Bundled CLDR terminology is Unicode-3.0; verify permissions for imported dictionaries.",limits_title:"Beta limitations",limits_desc:"TXT, CSV, JSONL up to 10 MiB and 100,000 records. No machine translation or spell correction. Similar text is not an exact duplicate.",
input_rows:"Input records",changed_rows:"Changed",flagged_rows:"With warnings",duplicate_candidates:"Duplicates",output_rows:"Output records",unchanged:"Unchanged",changed:"Changed",excluded:"Excluded",duplicate:"Duplicate of row",mixed_script:"Mixed Cyrillic and Latin",replacement_character:"Replacement character",control_or_invisible:"Control / invisible character",empty_text:"Empty record",duplicate_metadata_differs:"Different duplicate metadata",selected_file:"File",file_ready:"records",choose_file:"Choose a file",too_large:"File exceeds 10 MiB",upstream:"CLDR 48.0 · Unicode-3.0 · not TilKit-reviewed",human_verified:"Verified per source label",unreviewed:"Not independently reviewed",txt_note:"TXT exports normalized text only; other metadata is not retained."
},
ky:{
nav_clean:"Тазалоо жана текшерүү",nav_dictionary:"Сөздүк",nav_docs:"Документтер",local:"Жергиликтүү иштетүү",
clean_title:"Маалыматтарды тазалоо жана текшерүү",clean_desc:"Баштапкы маалыматтарды сактап, тексттерди даярдаңыз.",example:"Мисалды жүктөө",
input:"Баштапкы маалыматтар",paste:"Текст киргизүү",upload:"Файл жүктөө",one_line:"Ар бир сап — бир жазуу.",pick_file:"Файлды тандоо",delimiter:"CSV бөлгүчү",text_field:"Текст талаасы",
settings:"Иштетүү эрежелери",nfc:"Unicode NFC",nfc_desc:"Символдордун стандарттык формасы",spaces:"Ашыкча боштуктар",spaces_desc:"Боштуктарды иреттөө",dedup:"Кайталанган тексттерди алып салуу",dedup_desc:"Так дал келүүлөр гана; биринчи жазуу сакталат",empty:"Бош жазууларды алып салуу",empty_desc:"Демейки боюнча сакталат",warning:"Орфография, кыргыз тамгалары жана тыныш белгилери автоматтык түрдө өзгөрбөйт.",process:"Маалыматтарды иштетүү",processing:"Иштетилүүдө…",
results:"Иштетүүнүн жыйынтыгы",preview_note:"Алгачкы 100 жазуу. Статистика бардык файлды камтыйт.",done:"Иштетилди",preview:"Алдын ала көрүү",original:"Баштапкы текст",normalized:"Нормалдаштырылган",status:"Абалы",no_rows:"Жазуулар жок",export:"Маалыматтарды экспорттоо",format:"Формат",download:"Маалымат топтомун жүктөө",report:"JSON отчёту",replace_field:"Текстти нормалдаштырылган түргө алмаштыруу (баштапкысы метамаалыматта)",csvsafe:"CSV: формуладан коргоо (кооптуу маанилер өзгөрүшү мүмкүн)",
dictionary_title:"Сөздүк KY · RU · EN",dictionary_desc:"Лицензияланган тил маалыматтарынан жана өзүңүздүн CSV сөздүктөрүңүздөн издеңиз.",licensed:"Лицензияланган маалыматтар",import_dict:"CSV сөздүктү импорттоо",reset_dict:"Камтылган сөздүк",search:"Издөө",dictionary_notice:"CLDR: аймактардын, валюталардын, тилдердин, айлардын жана күндөрдүн аталыштары. Жалпы тил сөздүгү эмес; TilKit тобу текшере элек.",matches:"Издөөнүн жыйынтыгы",source:"Булак / лицензия",dict_prompt:"Сөз же аталыш киргизиңиз.",dict_notfound:"Дал келген сөздөр табылган жок.",dict_records:"жазуу",imported:"Импорттолгон сөздүк; булак жана лицензия файлда көрсөтүлгөн.",
docs_title:"Документтер",docs_desc:"Көп тилдүү маалыматтарды даярдоочу жергиликтүү курал.",quick:"Тез баштоо",quick_desc:"Studio, Python API же CLI колдонуңуз. Python 3.11+; API ачкычтары талап кылынбайт.",privacy_title:"Купуялык жана маалыматтар",privacy_desc:"Тиркеме localhost аркылуу иштейт. Файлдар сакталбайт жана тышкы сервистерге жөнөтүлбөйт.",license_title:"Лицензиялар",license_desc:"TilKit коду — MIT. CLDR терминдери — Unicode-3.0; импорттолгон сөздүктүн укуктарын колдонуучу текшерет.",limits_title:"Beta чектөөлөрү",limits_desc:"TXT, CSV, JSONL: 10 MiB жана 100 000 жазууга чейин. Машина аркылуу которуу же орфографияны оңдоо жок.",
input_rows:"Баштапкы жазуулар",changed_rows:"Өзгөртүлдү",flagged_rows:"Эскертүүлөр менен",duplicate_candidates:"Кайталануулар",output_rows:"Жыйынтык жазуулар",unchanged:"Өзгөргөн жок",changed:"Өзгөрдү",excluded:"Чыгарылды",duplicate:"Кайталанган сап",mixed_script:"Кирилл жана латын аралашкан",replacement_character:"Алмаштыруу белгиси",control_or_invisible:"Башкаруучу / көрүнбөгөн белги",empty_text:"Бош жазуу",duplicate_metadata_differs:"Метамаалыматтары айырмаланат",selected_file:"Файл",file_ready:"жазуу",choose_file:"Файл тандаңыз",too_large:"Файл 10 MiB чегинен ашты",upstream:"CLDR 48.0 · Unicode-3.0 · TilKit текшере элек",human_verified:"Булакта текшерилген деп белгиленген",unreviewed:"Өз алдынча текшериле элек",txt_note:"TXT форматында иштетилген текст гана сакталат."
}};

Object.assign(strings.ru,{clean_title:"Очистка текста",clean_desc:"Удалите лишние пробелы и повторы, не меняя смысл.",guide1:"Вставьте текст или файл",guide2:"Обработайте данные",guide3:"Проверьте и скачайте",input:"1. Исходный текст",settings:"2. Настройки очистки",results:"3. Результат",process:"Очистить и проверить",dedup_desc:"Точные совпадения; разные метаданные защищены",advanced:"Дополнительные настройки",conflict_opt:"Разрешить удаление одинакового текста с разными метаданными",cleaned_text:"Готовый текст · первые записи",summary:"{input} записей → {output} сохранено. Удалено: {removed}. Защищено от удаления: {protected}.",protected:"Сохранено: метаданные различаются",category:"Категория",all_categories:"Все категории",prev:"Назад",next:"Далее",annotation:"Предметы, животные и символы",region:"Страны и территории",currency:"Валюты",language:"Языки",script:"Письменности",month:"Месяцы",weekday:"Дни недели",other:"Другие",dictionary_notice:"Встроенные данные CLDR: наименования объектов, продуктов, животных, языков и символов. Не все значения слов; независимая языковая проверка ещё не проведена.",upstream:"CLDR 48 · Unicode-3.0 · не проверено TilKit",licensed:"CLDR · Unicode-3.0",replace_field:"Экспортировать очищенный текст (оригинал сохранится в метаданных)",dict_prompt:"Словарь можно просматривать без запроса.",before_truncated:"Первые записи; остальное доступно в экспорте."});
Object.assign(strings.en,{clean_title:"Clean your text",clean_desc:"Remove extra whitespace and repeated records without changing meaning.",guide1:"Paste text or choose a file",guide2:"Run the clean-up",guide3:"Review and download",input:"1. Input text",settings:"2. Clean-up settings",results:"3. Results",process:"Clean and check",dedup_desc:"Exact matches; different metadata is protected",advanced:"Advanced settings",conflict_opt:"Allow removal of equal text with different metadata",cleaned_text:"Clean text · first records",summary:"{input} records → {output} kept. Removed: {removed}. Protected: {protected}.",protected:"Kept: metadata differs",category:"Category",all_categories:"All categories",prev:"Previous",next:"Next",annotation:"Objects, animals & symbols",region:"Countries & regions",currency:"Currencies",language:"Languages",script:"Scripts",month:"Months",weekday:"Weekdays",other:"Other",dictionary_notice:"CLDR object, food, animal, language and symbol labels. Not all word senses; not independently reviewed.",upstream:"CLDR 48 · Unicode-3.0 · not TilKit-reviewed",licensed:"CLDR · Unicode-3.0",replace_field:"Export clean text (original is preserved in metadata)",dict_prompt:"Browse the dictionary without a search.",before_truncated:"First records only; the export contains the complete result."});
Object.assign(strings.ky,{clean_title:"Текстти тазалоо",clean_desc:"Тексттин маанисин өзгөртпөй, ашыкча боштуктарды жана кайталанууларды тазалаңыз.",guide1:"Текст же файл киргизиңиз",guide2:"Маалыматты иштетиңиз",guide3:"Текшерип, жүктөп алыңыз",input:"1. Баштапкы текст",settings:"2. Тазалоо жөндөөлөрү",results:"3. Жыйынтык",process:"Тазалоо жана текшерүү",dedup_desc:"Так дал келүү; айырмаланган метамаалымат сакталат",advanced:"Кошумча жөндөөлөр",conflict_opt:"Метамаалыматы айырмаланган кайталанууларды алып салууга уруксат берүү",cleaned_text:"Тазаланган текст · алгачкы жазуулар",summary:"{input} жазуу → {output} сакталды. Алып салынды: {removed}. Корголду: {protected}.",protected:"Сакталды: метамаалыматтары айырмаланат",category:"Категория",all_categories:"Бардык категориялар",prev:"Артка",next:"Кийинки",annotation:"Буюмдар, жаныбарлар жана символдор",region:"Өлкөлөр жана аймактар",currency:"Валюталар",language:"Тилдер",script:"Жазуулар",month:"Айлар",weekday:"Апта күндөрү",other:"Башкалар",dictionary_notice:"CLDR буюмдардын, тамактардын, жаныбарлардын, тилдердин жана символдордун аталыштары. TilKit тобу өз алдынча текшере элек.",upstream:"CLDR 48 · Unicode-3.0 · TilKit текшере элек",licensed:"CLDR · Unicode-3.0",replace_field:"Тазаланган текстти экспорттоо (баштапкысы метамаалыматта)",dict_prompt:"Издөө сөзүсүз да сөздүктү көрө аласыз.",before_truncated:"Алгачкы жазуулар; бардыгы экспортто."});

Object.assign(strings.ru,{"compare_fields": "Поля сравнения: auto / none / source,category", "fix_homoglyphs": "Исправлять однозначные гомоглифы", "skip_invalid": "Пропускать битые записи", "language_filter": "Фильтр языка", "all_languages": "Все языки", "language_other": "Другой", "strip_html": "Удалять HTML", "mask_pii": "Маскировать email, URL, телефоны", "min_chars": "Мин. символов", "max_chars": "Макс. символов", "min_words": "Мин. слов", "near_duplicates": "Группы почти-дубликатов (не удаляются)", "show_info": "Показывать информационные флаги", "invalid_rows": "Битые записи", "export_mode": "Режим экспорта", "annotated": "Исходный + метаданные", "clean_mode": "Очищенный без метаданных", "bom": "CSV с BOM для Excel", "pii_notice": "Annotated сохраняет исходный текст. Для маскировки выберите Clean и проверьте остальные поля.", "encoding": "Кодировка", "ky_homoglyph": "Похожий символ", "ky_foreign_letter": "Буква другого языка", "ky_missing_special_letters": "Возможно, нет кыргызской раскладки", "language_ky": "Кыргызский", "language_ru": "Русский", "language_kk": "Казахский", "language_en": "Английский", "symbol": "Технические символы", "it": "ИИ и IT (черновик)", "education": "Образование (черновик)", "everyday": "Быт (черновик)", "local_override": "Локальная правка", "emoji_warning": "Подпись к эмодзи, не все значения слова", "draft_unreviewed": "Черновик — не проверен", "all_categories": "Без технических символов", "upstream": "2 489 терминов CLDR + 300 черновых авторских терминов", "dictionary_notice": "Термины CLDR и авторские черновики не проверены носителями; подписи эмодзи не являются общеязыковыми переводами.", "limits_desc": "Studio: 10 MiB / 100 000 записей. CLI: потоковый JSONL/TXT. Почти-дубли не удаляются.", "license_desc": "Код MIT; CLDR Unicode-3.0; авторский черновик CC-BY-4.0.", "warning": "Преобразования применяются только согласно настройкам. Замены гомоглифов и маскировка по умолчанию выключены."});
Object.assign(strings.en,{"compare_fields": "Compare fields: auto / none / source,category", "fix_homoglyphs": "Repair unambiguous homoglyphs", "skip_invalid": "Skip invalid records", "language_filter": "Language filter", "all_languages": "All languages", "language_other": "Other", "strip_html": "Strip HTML", "mask_pii": "Mask email, URL, phone", "min_chars": "Min characters", "max_chars": "Max characters", "min_words": "Min words", "near_duplicates": "Near-duplicate groups (not removed)", "show_info": "Show information flags", "invalid_rows": "Invalid records", "export_mode": "Export mode", "annotated": "Original + metadata", "clean_mode": "Clean, no metadata", "bom": "CSV BOM for Excel", "pii_notice": "Annotated retains original text. For masking select Clean and review other fields.", "encoding": "Encoding", "ky_homoglyph": "Lookalike character", "ky_foreign_letter": "Foreign alphabet letter", "ky_missing_special_letters": "Possible missing Kyrgyz keyboard", "language_ky": "Kyrgyz", "language_ru": "Russian", "language_kk": "Kazakh", "language_en": "English", "symbol": "Technical symbols", "it": "AI / IT (draft)", "education": "Education (draft)", "everyday": "Everyday (draft)", "local_override": "Local override", "emoji_warning": "Emoji label, not all word senses", "draft_unreviewed": "Unreviewed draft", "all_categories": "Excluding technical symbols", "upstream": "2,489 CLDR terms + 300 author drafts", "dictionary_notice": "CLDR and author drafts are not independently reviewed; emoji labels are not general translations.", "limits_desc": "Studio: 10 MiB / 100,000 records. CLI: streaming JSONL/TXT. Near-duplicates not removed.", "license_desc": "MIT code; CLDR Unicode-3.0; author draft CC-BY-4.0.", "warning": "Transformations follow settings. Homoglyph repair and masking are off by default."});
Object.assign(strings.ky,{"compare_fields": "Салыштыруу талаалары: auto / none / source,category", "fix_homoglyphs": "Так окшош белгилерди оңдоо", "skip_invalid": "Жараксыз жазууларды өткөрүү", "language_filter": "Тил боюнча чыпка", "all_languages": "Бардык тилдер", "language_other": "Башка", "strip_html": "HTML алып салуу", "mask_pii": "Email, URL, телефонду жашыруу", "min_chars": "Белгилердин минимуму", "max_chars": "Белгилердин максимуму", "min_words": "Сөздөрдүн минимуму", "near_duplicates": "Окшош жазуулар (алып салынбайт)", "show_info": "Маалыматтык белгилерди көрсөтүү", "invalid_rows": "Жараксыз жазуулар", "export_mode": "Экспорт режими", "annotated": "Баштапкы текст + метамаалымат", "clean_mode": "Тазаланган, метамаалыматсыз", "bom": "Excel үчүн CSV BOM", "pii_notice": "Annotated баштапкы текстти сактайт. Жашыруу үчүн Clean тандап, башка талааларды текшериңиз.", "encoding": "Коддоо", "ky_homoglyph": "Окшош белги", "ky_foreign_letter": "Башка тилдин тамгасы", "ky_missing_special_letters": "Кыргыз тамгалары жетишпеши мүмкүн", "language_ky": "Кыргызча", "language_ru": "Орусча", "language_kk": "Казакча", "language_en": "Англисче", "symbol": "Техникалык белгилер", "it": "ЖИ жана IT (долбоор)", "education": "Билим берүү (долбоор)", "everyday": "Тиричилик (долбоор)", "local_override": "Жергиликтүү оңдоо", "emoji_warning": "Эмодзинин аталышы, сөздүн бардык мааниси эмес", "draft_unreviewed": "Текшерилбеген долбоор", "all_categories": "Техникалык белгилерсиз", "upstream": "2 489 CLDR термини + 300 автордук долбоор", "dictionary_notice": "CLDR жана автордук терминдер текшериле элек; эмодзи аталыштары жалпы котормо эмес.", "limits_desc": "Studio: 10 MiB / 100 000 жазуу. CLI: JSONL/TXT агым түрүндө. Окшош жазуулар өчүрүлбөйт.", "license_desc": "Код MIT; CLDR Unicode-3.0; автордук долбоор CC-BY-4.0.", "warning": "Өзгөртүүлөр жөндөөлөр боюнча жүргүзүлөт. Окшош белгилерди оңдоо жана жашыруу башында өчүк."});
Object.assign(strings.ru,{normalize_newlines:"Нормализовать переносы строк"});
Object.assign(strings.en,{normalize_newlines:"Normalize newlines"});
Object.assign(strings.ky,{normalize_newlines:"Сап өтүүлөрүн нормалдаштыруу"});
Object.assign(strings.ru,{language_filter:"Экспериментальный фильтр языка",language_uncertain:"Неуверенно",language_filter_strict:"Строгий: исключать неопределённый язык",mask_pii:"Маскировать email, URL, телефон, карту, ПИН и паспорт"});
Object.assign(strings.en,{language_filter:"Experimental language filter",language_uncertain:"Uncertain",language_filter_strict:"Strict: also exclude uncertain language",mask_pii:"Mask email, URL, phone, card and ID"});
Object.assign(strings.ky,{language_filter:"Эксперименттик тил чыпкасы",language_uncertain:"Белгисиз",language_filter_strict:"Катуу чыпка: белгисиз тилди чыгаруу",mask_pii:"Email, URL, телефон, карта жана ID жашыруу"});
const $=id=>document.getElementById(id);
let lang="ru",page="clean",mode="text",fileData=null,fileName="",snapshot=null,lastResult=null,dictData=null,dictResult=null,dictInfo=null,changeId=0,dictSeq=0,dictOffset=0,busy=false;
const t=k=>strings[lang][k]||strings.en[k]||k;
const show=(id,on)=>$(id).hidden=!on;
const error=(id,msg)=>{$(id).textContent=msg||"";show(id,!!msg)};
function elem(tag,text,cls){const el=document.createElement(tag);if(text!==undefined)el.textContent=text;if(cls)el.className=cls;return el}
function translate(){
  document.documentElement.lang=lang;
  document.querySelectorAll("[data-i]").forEach(e=>{e.textContent=t(e.dataset.i)});
  $("breadcrumb").textContent=t("nav_"+page);
  $("process").textContent=t(busy?"processing":"process");
  if(lastResult)renderResults(lastResult);
  if(dictInfo)renderDictInfo(dictInfo);
  if(dictResult)renderDictionary(dictResult);
  if(fileName)$("file-info").textContent=t("selected_file")+": "+fileName;
}
document.querySelectorAll(".nav").forEach(button=>button.addEventListener("click",()=>{
  page=button.dataset.page;
  document.querySelectorAll(".nav").forEach(b=>{b.classList.toggle("active",b===button);if(b===button)b.setAttribute("aria-current","page");else b.removeAttribute("aria-current")});
  document.querySelectorAll(".page").forEach(p=>p.hidden=p.id!==page);
  $("breadcrumb").textContent=t("nav_"+page);
  if(page==="dictionary"&&!dictResult)dictionarySearch(0);
}));
$("locale").addEventListener("change",()=>{lang=$("locale").value;translate()});
function invalidate(){changeId++;snapshot=null;lastResult=null;show("result",false);error("export-error","")}
function setMode(next){mode=next;show("paste-mode",mode==="text");show("file-mode",mode==="file");document.querySelectorAll(".tab").forEach(b=>b.classList.toggle("active",b.dataset.mode===mode));invalidate();error("input-error","")}
document.querySelectorAll(".tab").forEach(b=>b.addEventListener("click",()=>setMode(b.dataset.mode)));
["input-text","nfc","spaces","drop-duplicates","drop-empty","drop-conflicting","text-column","compare-fields","newlines","fix-homoglyphs","skip-invalid","language-filter","language-filter-strict","strip-html","mask-pii","min-chars","max-chars","min-words","near-duplicates"].forEach(id=>$(id).addEventListener(id==="input-text"?"input":"change",invalidate));
$("drop-duplicates").addEventListener("change",()=>{$("drop-conflicting").disabled=!$("drop-duplicates").checked;if(!$("drop-duplicates").checked)$("drop-conflicting").checked=false;});
$("example").addEventListener("click",()=>{
  setMode("text");$("input-text").value="  Мен   кыргыз тилин үйрөнөм.  \nМен кыргыз тилин үйрөнөм.\nKыргызстан — менин мекеним.\nБишкек — борбор шаар.\n\nСалам, дүйнө!";
  $("input-text").focus();invalidate();
});
async function request(url,payload,blob=false){
  const response=await fetch(url,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
  if(!response.ok){let body;try{body=await response.json()}catch{body={error:response.statusText}}throw Error(body.error||"Request failed")}
  return blob?response.blob():response.json();
}
async function readBase64(file){
  if(file.size>10*1024*1024)throw Error(t("too_large"));
  const buffer=new Uint8Array(await file.arrayBuffer());let str="";
  for(let i=0;i<buffer.length;i+=32768)str+=String.fromCharCode(...buffer.subarray(i,i+32768));
  return btoa(str);
}
function sourcePayload(){
  if(mode==="text")return {format:"txt",text:$("input-text").value,text_column:"text"};
  if(!fileData)throw Error(t("choose_file"));
  return {format:fileName.split(".").pop().toLowerCase(),base64:fileData,delimiter:$("delimiter").value,encoding:$("encoding").value,text_column:$("text-column").value};
}
async function inspectFile(){
  try{const p=sourcePayload();const stamp=changeId;const d=await request("/api/inspect",{...p,options:{skip_invalid:$("skip-invalid").checked}});if(stamp!==changeId)return;
    const sel=$("text-column");const prior=sel.value;sel.replaceChildren();for(const field of d.fields){const o=elem("option",field);o.value=field;sel.append(o)}if(d.fields.includes(prior))sel.value=prior;else if(d.fields.includes("text"))sel.value="text";
    $("file-info").textContent=fileName+" · "+d.records+" "+t("file_ready");error("input-error","");
  }catch(e){error("input-error",e.message)}
}
$("input-file").addEventListener("change",async()=>{invalidate();const stamp=changeId;fileData=null;fileName="";error("input-error","");const file=$("input-file").files[0];if(!file)return;try{const data=await readBase64(file);if(stamp!==changeId)return;fileData=data;fileName=file.name;await inspectFile()}catch(e){error("input-error",e.message)}});
for(const id of ["delimiter","encoding","skip-invalid"])$(id).addEventListener("change",()=>{invalidate();if(fileData)inspectFile()});
Object.assign(strings.ru,{language_uz:"Узбекский",keep_pii:"Разрешить сохранение исходных персональных данных",pii_warning:"Внимание: исходные персональные данные останутся в выгрузке!",pii_notice:"При маскировании по умолчанию экспортируется очищенный текст; проверьте результат перед публикацией.",split:"Скачать train / val / test (ZIP, 80/10/10)",form_of:"Грамматическая форма",loanword_gloss:"Совпадающее с заголовком значение",differing_fields:"Различающиеся поля",definition_count:"значений",form_count:"форм"});
Object.assign(strings.en,{language_uz:"Uzbek",keep_pii:"Allow retaining original personal data",pii_warning:"Warning: personal data remains in this export!",pii_notice:"Masking defaults to clean export; review the result before sharing.",split:"Download train / val / test (ZIP, 80/10/10)",form_of:"Grammatical form",loanword_gloss:"Headword-equivalent gloss",differing_fields:"Differing fields",definition_count:"definitions",form_count:"forms"});
Object.assign(strings.ky,{language_uz:"Өзбекче",keep_pii:"Баштапкы жеке маалыматтарды сактоого уруксат берүү",pii_warning:"Эскертүү: жеке маалыматтар экспортто калат!",pii_notice:"Жашыруу режиминде тазаланган текст экспорттолот; бөлүшүүдөн мурун текшериңиз.",split:"Train / val / test жүктөө (ZIP, 80/10/10)",form_of:"Грамматикалык форма",loanword_gloss:"Баш сөзгө дал келген маани",differing_fields:"Айырмаланган талаалар",definition_count:"маани",form_count:"форма"});
function renderResults(data){
  const r=data.report;
  const metrics=$("metrics");metrics.replaceChildren();for(const k of ["input_rows","changed_rows","flagged_rows","duplicate_candidates","output_rows"]){
    const card=elem("div",undefined,"metric");card.append(elem("small",t(k)),elem("strong",String(r[k])));metrics.append(card);
  }
  $("preview-count").textContent=data.preview.length+" / "+r.input_rows;
  $("result-summary").textContent=t("summary").replace("{input}",r.input_rows).replace("{output}",r.output_rows).replace("{removed}",r.removed_rows).replace("{protected}",r.protected_duplicates||0);
  const selected=data.preview.slice(0,6);
  $("before-text").textContent=selected.map(row=>row.original).join("\n").slice(0,1500);
  $("after-text").textContent=selected.filter(row=>!row.excluded).map(row=>row.normalized).join("\n").slice(0,1500);
  if(data.preview.length>6||selected.some(x=>x.original.length>1500)){for(const id of ["before-text","after-text"])$(id).textContent+="\n…"}
  const body=$("preview");body.replaceChildren();
  for(const row of data.preview){
    const tr=elem("tr");tr.append(elem("td",row.row),elem("td",row.original),elem("td",row.normalized));
    const status=elem("td");status.append(elem("span",t(row.excluded?"excluded":row.changed?"changed":"unchanged"),"state"+(row.excluded?" excluded":"")));
    if(row.protected)status.append(elem("div",t("protected")+": "+(row.differing_fields||[]).join(", "),"state warn"));
    if(row.duplicate_of!==null)status.append(elem("div",t("duplicate")+" "+row.duplicate_of,"state warn"));
    status.append(elem("div",t("language_"+row.language)+(row.ky_score===null?"":" · KY "+Math.round(row.ky_score*100)+"%"),"small muted"));
    const flags=row.flags.filter(f=>f.severity!=="info"||$("show-info").checked);
    if(flags.length)status.append(elem("span",flags.map(f=>t(f.kind)+" ["+f.start+"–"+f.end+"]"+(f.codepoint?" "+f.codepoint:"")+(f.suggestion?" → "+f.suggestion:"")).join("\n"),"flags"));
    tr.append(status);body.append(tr);
  }
  show("no-rows",!data.preview.length);show("result",true);
  show("identifiers-panel",!!(r.identifier_candidates||[]).length||Object.keys(r.protected_by_field||{}).length>0);
  $("identifier-details").textContent=(r.identifier_candidates||[]).map(f=>f+" · "+((r.ignored_identifier_fields||[]).includes(f)?t("identifier_ignored"):t("identifier_protected"))).join("; ")+" "+Object.entries(r.protected_by_field||{}).map(([k,v])=>k+": "+v).join("; ");
  show("near-panel",!!r.settings.near_duplicates);
  $("near-groups").textContent=String(r.near_duplicate_groups)+" · "+(data.near_groups||[]).map(g=>g.rows.join(", ")).join("\n");
  show("invalid-panel",!!r.invalid_rows);
  $("invalid-details").textContent=String(r.invalid_rows)+" · "+(data.invalid||[]).map(x=>x.row+": "+x.reason).join("\n");
}
$("show-info").addEventListener("change",()=>{if(lastResult)renderResults(lastResult)});
$("process").addEventListener("click",async()=>{
  error("input-error","");invalidate();const stamp=changeId;
  busy=true;$("process").disabled=true;$("process").textContent=t("processing");
  try{
    const p={...sourcePayload(),options:{normalize_nfc:$("nfc").checked,collapse_spaces:$("spaces").checked,drop_duplicates:$("drop-duplicates").checked,drop_conflicting_duplicates:$("drop-conflicting").checked,drop_empty:$("drop-empty").checked,
      infer_identifier_fields:$("infer-identifiers").checked,compare_fields:!$("compare-fields").value.trim()||$("compare-fields").value.trim().toLowerCase()==="auto"?null:$("compare-fields").value.trim().toLowerCase()==="none"?[]:$("compare-fields").value.split(",").map(x=>x.trim()),
      normalize_newlines:$("newlines").checked,fix_homoglyphs:$("fix-homoglyphs").checked,skip_invalid:$("skip-invalid").checked,language_filter:$("language-filter").value||null,language_filter_strict:$("language-filter-strict").checked,
      strip_html:$("strip-html").checked,mask_pii:$("mask-pii").checked,near_duplicates:$("near-duplicates").checked,
      min_chars:$("min-chars").value===""?null:Number($("min-chars").value),max_chars:$("max-chars").value===""?null:Number($("max-chars").value),min_words:$("min-words").value===""?null:Number($("min-words").value)}};
    const d=await request("/api/process",p);
    if(stamp!==changeId)return;
    snapshot=p;lastResult=d;$("keep-original-pii").checked=false;$("export-mode").value=p.options.mask_pii?"clean":"annotated";renderResults(d);updateExport();
  }catch(e){if(stamp===changeId)error("input-error",e.message)}
  finally{busy=false;$("process").disabled=false;$("process").textContent=t("process")}
});
function updateExport(){
  const masked=!!snapshot?.options.mask_pii,keep=$("keep-original-pii").checked;
  show("keep-pii-option",masked);$("export-mode").querySelector('[value="annotated"]').disabled=masked&&!keep;
  if(masked&&!keep)$("export-mode").value="clean";
  show("pii-warning",masked&&$("export-mode").value==="annotated");
  const fmt=$("export-format").value;show("safe-option",fmt==="csv");show("bom-option",fmt==="csv");$("export-mode").disabled=fmt==="txt";error("export-error",fmt==="txt"?t("txt_note"):"");
}
for(const id of ["export-format","export-mode","keep-original-pii"])$(id).addEventListener("change",updateExport);
async function download(fmt){
  if(!snapshot)return;error("export-error","");
  try{
    const p={...snapshot,export_format:fmt,spreadsheet_safe:fmt==="csv"&&$("spreadsheet-safe").checked,export_mode:$("export-mode").value,bom:$("bom").checked,keep_original_pii:$("keep-original-pii").checked};
    const blob=await request(fmt==="split"?"/api/split":"/api/export",p,true);const url=URL.createObjectURL(blob);const a=elem("a");a.href=url;a.download=fmt==="split"?"tilkit-split.zip":fmt==="report"?"tilkit-report.json":"tilkit-clean."+fmt;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }catch(e){error("export-error",e.message)}
}
$("split-download").addEventListener("click",()=>download("split"));
$("download").addEventListener("click",()=>download($("export-format").value));$("report-download").addEventListener("click",()=>download("report"));
Object.assign(strings.ru,{infer_identifiers:"Игнорировать предложенные ID (риск потери метаданных)",identifier_candidates:"Предполагаемые поля ID",definition:"Значение (не буквальный перевод)",lexical_notice:"CLDR + авторские черновики + отдельные значения Wiktionary (Kaikki). Пустая колонка означает, что перевода нет. Данные не проверены TilKit.",lexical_source:"CLDR / Kaikki / TilKit draft",definition_count:"значений Wiktionary"});
Object.assign(strings.en,{infer_identifiers:"Ignore suggested IDs (metadata loss risk)",identifier_candidates:"Suggested identifier fields",definition:"Definition (not a literal translation)",lexical_notice:"CLDR + author drafts + separate Wiktionary senses (Kaikki). A blank column means data is unavailable. Not independently reviewed by TilKit.",lexical_source:"CLDR / Kaikki / TilKit draft",definition_count:"Wiktionary senses"});
Object.assign(strings.ky,{infer_identifiers:"Сунушталган ID талааларын эске албоо (маалымат жоголушу мүмкүн)",identifier_candidates:"Болжолдуу ID талаалары",definition:"Мааниси (түз котормо эмес)",lexical_notice:"CLDR, автордук долбоорлор жана Wiktionary (Kaikki) маанилери. Бош тилкеде маалымат жок. TilKit текшере элек.",lexical_source:"CLDR / Kaikki / TilKit draft",definition_count:"Wiktionary мааниси"});
Object.assign(strings.ru,{noun:"Существительные",verb:"Глаголы",adj:"Прилагательные",adv:"Наречия",name:"Имена собственные",num:"Числительные",character:"Буквы",pron:"Местоимения",suffix:"Суффиксы",particle:"Частицы",phrase:"Фразы",conj:"Союзы",postp:"Послелоги",intj:"Междометия",det:"Определители",abbrev:"Сокращения",unknown:"Не указано",identifier_ignored:"игнорируется",identifier_protected:"защищено"});
Object.assign(strings.en,{noun:"Nouns",verb:"Verbs",adj:"Adjectives",adv:"Adverbs",name:"Proper nouns",num:"Numerals",character:"Characters",pron:"Pronouns",suffix:"Suffixes",particle:"Particles",phrase:"Phrases",conj:"Conjunctions",postp:"Postpositions",intj:"Interjections",det:"Determiners",abbrev:"Abbreviations",unknown:"Unknown",identifier_ignored:"ignored",identifier_protected:"protected"});
Object.assign(strings.ky,{noun:"Зат атооч",verb:"Этиш",adj:"Сын атооч",adv:"Тактооч",name:"Энчилүү ат",num:"Сан атооч",character:"Тамгалар",pron:"Ат атооч",suffix:"Мүчөлөр",particle:"Бөлүкчөлөр",phrase:"Сөз айкаштары",conj:"Байламталар",postp:"Жандоочтор",intj:"Сырдык сөз",det:"Аныктагыч",abbrev:"Кыскартуулар",unknown:"Белгисиз",identifier_ignored:"эске алынбайт",identifier_protected:"корголот"});
Object.assign(strings.ru,{definition_count:"значений Wiktionary",form_count:"форм",loanword_count:"совпадающих глосс",license_desc:"Код MIT; CLDR Unicode-3.0; черновики CC-BY-4.0; Kaikki/Wiktionary и UD CC-BY-SA-4.0."});
Object.assign(strings.en,{definition_count:"Wiktionary definitions",form_count:"forms",loanword_count:"headword-equivalent glosses",license_desc:"MIT code; CLDR Unicode-3.0; drafts CC-BY-4.0; Kaikki/Wiktionary and UD CC-BY-SA-4.0."});
Object.assign(strings.ky,{definition_count:"Wiktionary мааниси",form_count:"форма",loanword_count:"дал келген маани",license_desc:"Код MIT; CLDR Unicode-3.0; долбоор CC-BY-4.0; Kaikki/Wiktionary жана UD CC-BY-SA-4.0."});
for(const locale of Object.values(strings)){locale.dictionary_notice=locale.lexical_notice;locale.licensed=locale.lexical_source}
function renderDictInfo(info){
  $("dict-count").textContent=info.count.toLocaleString(lang==="ky"?"ky-KG":lang)+" "+t("dict_records");$("dict-source").textContent=dictData?t("imported"):t("lexical_source")+" · "+(info.definition_count||0)+" "+t("definition_count")+" · "+(info.form_count||0)+" "+t("form_count")+" · "+(info.loanword_gloss_count||0)+" "+t("loanword_count");
  const sel=$("dict-category"),previous=sel.value;sel.replaceChildren();
  const all=elem("option",t("all_categories")+" · "+(info.count-(info.categories.symbol||0)));all.value="";sel.append(all);
  for(const [key,count] of Object.entries(info.categories).sort((a,b)=>b[1]-a[1])){const op=elem("option",t(key)+" · "+count);op.value=key;sel.append(op)}
  if([...sel.options].some(o=>o.value===previous))sel.value=previous;
}
function renderDictionary(d){
  dictInfo=d.info;renderDictInfo(dictInfo);const body=$("dictionary-results");body.replaceChildren();
  $("match-count").textContent=String(d.total);
  for(const e of d.entries){
    const tr=elem("tr");const ky=elem("td");if(e.symbol)ky.append(elem("span",e.symbol,"symbol"));ky.append(elem("span",e.ky));const val=(l)=>{const cell=elem("td",e[l]||e["definition_"+l]||"—");if(e["definition_"+l])cell.append(elem("small", " · "+t("definition"),"muted"));return cell};tr.append(ky,val("ru"),val("en"));const td=elem("td",undefined,"small");
    td.append(elem("div",e.license),elem("div",e.entry_type==="definition"?"Kaikki / Wiktionary":e.source_version||e.source,"muted dict-source-line"),elem("div",e.verification_status==="draft_unreviewed"?t("draft_unreviewed"):e.verification_status==="human_verified"?t("human_verified"):t("unreviewed"),"muted"));if(e.local_overrides?.length)td.append(elem("div",t("local_override")+": "+e.local_overrides.map(o=>o.field+": "+o.original+" → "+o.value).join("; "),"muted"));if(e.attribution_url){const link=elem("a","Wiktionary ↗");link.title=e.sense_id||"Wiktionary";if(e.attribution_url.startsWith("https://en.wiktionary.org/")||e.attribution_url.startsWith("https://ru.wiktionary.org/")){link.href=e.attribution_url;link.target="_blank";link.rel="noopener noreferrer";td.append(link)}}if(e.meaning_warning)td.append(elem("div",t("emoji_warning"),"muted"));if(e.entry_type==="form_of"||e.entry_type==="loanword_gloss")td.append(elem("div",t(e.entry_type)+(e.lemma?" → "+e.lemma:""),"muted"));if(e.lemma_url&&(e.lemma_url.startsWith("https://en.wiktionary.org/wiki/")||e.lemma_url.startsWith("https://ru.wiktionary.org/wiki/"))){const lemmaLink=elem("a",e.lemma);lemmaLink.href=e.lemma_url;lemmaLink.target="_blank";lemmaLink.rel="noopener noreferrer";td.append(lemmaLink)}if(e.labels){let labels=e.labels;try{const parsed=JSON.parse(labels);if(Array.isArray(parsed))labels=parsed.join(", ")}catch{}if(labels)td.append(elem("div",labels,"muted"))}if(e.script&&e.script!=="Cyrillic")td.append(elem("div",e.script,"muted"));if(e.code)td.append(elem("div",e.code,"muted"));tr.append(td);body.append(tr);
  }
  show("dict-empty",!d.entries.length);$("dict-empty").textContent=t("dict_notfound");
  $("dict-page").textContent=d.total?String(d.offset+1)+"–"+String(Math.min(d.offset+d.entries.length,d.total))+" / "+d.total:"0";
  $("dict-prev").disabled=d.offset<=0;$("dict-next").disabled=d.offset+d.entries.length>=d.total||!d.entries.length;
}
async function dictionarySearch(offset=0){
  const stamp=++dictSeq;dictOffset=offset;error("dict-error","");
  try{const p={query:$("query").value,language:$("search-lang").value,category:$("dict-category").value,offset};if(dictData)p.dictionary_base64=dictData;const d=await request("/api/dictionary",p);if(stamp!==dictSeq)return false;dictResult=d;renderDictionary(d);return true}
  catch(e){if(stamp===dictSeq)error("dict-error",e.message);return false}
}
$("dict-form").addEventListener("submit",event=>{event.preventDefault();dictionarySearch(0)});
$("search-lang").addEventListener("change",()=>dictionarySearch(0));
$("dict-category").addEventListener("change",()=>dictionarySearch(0));
$("dict-prev").addEventListener("click",()=>dictionarySearch(Math.max(0,dictOffset-20)));
$("dict-next").addEventListener("click",()=>dictionarySearch(dictOffset+20));
document.querySelectorAll("[data-query]").forEach(b=>b.addEventListener("click",()=>{$("query").value=b.dataset.query;$("dict-category").value="";$("search-lang").value="auto";dictionarySearch(0)}));
$("dict-file").addEventListener("change",async()=>{const file=$("dict-file").files[0];if(!file)return;try{const data=await readBase64(file);const old=dictData;dictData=data;$("dict-category").value="";$("query").value="";if(await dictionarySearch(0)){show("reset-dict",true)}else{dictData=old}}catch(e){error("dict-error",e.message)}});
$("reset-dict").addEventListener("click",()=>{dictData=null;$("dict-file").value="";$("dict-category").value="";show("reset-dict",false);dictionarySearch(0)});
fetch("/api/info").then(r=>r.json()).then(d=>{dictInfo=d.dictionary;$("studio-version").textContent="Studio / "+d.version;renderDictInfo(dictInfo)}).catch(()=>{});
translate();
$("example").click();$("process").click();
