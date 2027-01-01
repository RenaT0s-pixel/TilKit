# TilKit 0.1.0b3 — отчёт по независимому тестированию

## P0 → P1 → P2

| ID | Проблема | Исправление / файлы | Результат |
|---|---|---|---|
| P0.1 | Уникальный ID защищал любой дубль | models.py, processing.py, cli.py, static: compare_fields, глобальная уникальность, варианты метаданных; compare_fields_used, ignored_identifier_fields | 5 → 1; различные source → 2 |
| P0.2 | Нет кыргызских диагностик и языка | ky_quality.py, audit.py, transforms.py, processing.py, CLI, Studio: флаги, language, ky_score, opt-in fix_homoglyphs с журналом, language_filter | 9 заданных примеров прошли |
| P0.3 | Символьные ярлыки смешаны с терминами, нет независимых черновиков | dictionary.py, resources/dictionary_overrides.csv, dictionary_curated.csv, DATA_LICENSE.md, dictionary-review.md; исходный CLDR не изменён | 2 489 CLDR + 300 черновиков; 376 symbol, 0 human_verified |
| P0.4 | Лимит памяти/битые строки | dataset.py, processing.py, streaming.py, cli.py: построчный JSONL/TXT, SQLite и SHA-256, skip_invalid, настраиваемые лимиты, инкрементальный отчёт | 1 млн, 35.375 MiB RSS; 999/1 из 1 000 |
| P1.5 | Нет стандартных шагов и split | transforms.py, models.py, processing.py, cli.py, Studio; HTML, PII, фильтры, near_groups, seed/ratios | opt-in, тесты прошли |
| P1.6 | Разные режимы экспорта | dataset.py DEFAULT_EXPORT_MODE, CLI, Studio; annotated / clean | 9 083 890 → 9 083 890 байт |
| P1.7 | Excel, CP1251 и CSV | dataset.py, cli.py, studio.py, static; BOM, Sniffer, список колонок, метаданные в отдельных колонках, signed-number exception | автоматические тесты прошли |
| P1.8 | Ложные Unicode предупреждения | audit.py, ky_quality.py, static: common contextual ZWJ/ZWNJ, severity, info filter | тесты заданных примеров прошли; не полный Unicode Joining_Type |
| P1.9 | Внутренние ошибки options | models.py Options.from_mapping, studio.py | понятная ошибка foo и список допустимых |
| P2 | Таймаут, версия, репозиторий, поиск | studio.py timeout=30; __init__.py, pyproject dynamic; CLI/report/API; dictionary.py code/ё/short query | тесты прошли; repository URL TODO |

Все изменения ядра общие для Python API, CLI и Studio. Интерфейс только
передаёт настройки и визуализирует ответ HTTP; независимый JS-алгоритм beta 2
не входит в этот исходный архив.

## Решения, требующие согласования/понимания

- ТЗ одновременно требует игнорировать все уникальные поля и защищать разные
  source. Поэтому поля происхождения source/sources/provenance/license/url/
  author/source_url/source_id не считаются авто-ID, даже если все значения
  уникальны. Явный compare_fields переопределяет правило.
- При одинаковом тексте и разнообразных метаданных сохраняется один экземпляр
  каждого сравниваемого варианта (если конфликт не разрешён явно).
- Единый режим по умолчанию annotated: безопаснее для аудита. Legacy
  normalized_only оставлен для совместимости с прежним API, а не как основной
  режим. CSV BOM в Studio — вкл., API/CLI по явной опции.
- JSONL пустая физическая строка теперь считается битой записью; обычный
  завершающий LF не создаёт лишней записи.
- CLI лимиты JSONL/TXT по умолчанию 1 GiB/10 млн записей. CSV остаётся
  ограниченным; SQLite хранит временные входные записи и индексы на диске.
  Отчёт собирается поэлементно; список строк отдельной группы материализуется.
- Нормализация NFC/пробелов/переносов сохраняет исторические включённые
  настройки; их можно отключить. Все реальные изменения фиксируются в
  changes; семантические замены и маскировка выключены по умолчанию.
- Групповой hash split детерминирован; пропорции приблизительные, крупные
  группы не разбиваются. Near duplicates не удаляются автоматически.
- 376 классификаций — локальная политика технических символов, не правка
  CLDR; 300 терминов — AI-assisted авторские черновики CC-BY-4.0.
- Для маскировки PII нужен clean, проверка других полей и ручная оценка.

## Миграция существующих тестов

Все 74 исходных случая сохранены. Изменены следующие проверки/fixture:

| Тест | Причина |
|---|---|
| test_beta2.test_keep_different_metadata | source вместо уникального id: ID больше не защищает дубль |
| test_beta2.test_allow_conflict_explicitly | source вместо id, чтобы действительно проверять override конфликтов |
| test_beta2.test_count_and_source | 2 789 всего; annotation 1 590, 376 выделены в symbol |
| test_beta2.test_browse_and_paging | annotation теперь 1 590 |
| test_core.test_mixed | у флагов severity, кроме mixed_script теперь может быть ky_homoglyph |
| test_core.test_cli_matches_api | 1 удаление вместо 0, protected 0 вместо 1 — новый авто-ID |
| test_core.test_conflicting_metadata | source вместо уникального id для проверки защищённого конфликта |
| test_core.test_source_and_license | CLDR Unicode-3.0 и собственный черновик CC-BY-4.0 |
| test_studio.test_dictionary_paging | annotation 1 590 |
| test_studio.test_protected_duplicates | добавлены отличающиеся source при различных ID |

Добавлено 41 новое тестовое дело; всего 115 (unittest, Linux), OK.
Полный вывод: test-beta3.log. Проверка контрольных сумм исходников:
upstream-beta2.sha256. Отдельные измерения: verification.md.

## Языковые примеры

| Ввод | Флаги / язык (результат) |
|---|---|
| кѳл | ky_homoglyph → ө |
| таӊ | ky_homoglyph → ң |
| кɵл | mixed_script, ky_homoglyph → ө |
| ұй | ky_foreign_letter (kk) |
| кοл | mixed_script, ky_homoglyph → о |
| Yй-бүлө | ky_homoglyph → Ү, mixed_script (ky) |
| Мен кыргыз тилин уйроном | ky_missing_special_letters (ky), без автозамены |
| Я изучаю киргизский язык | language: ru; флагов нет |
| I learn Kyrgyz | language: en; флагов нет |

## Незавершённая приёмка
- Браузерный сценарий пытались запустить, Chromium executable отсутствует.
- Windows/macOS, реальный Excel и браузер на телефоне не проверены вручную.
- Нужна проверка двух носителей: словарь, эвристики языков, неоднозначные
  символы и допустимые joiner-контексты. Не все языки и PII-форматы покрыты.
- Не опубликован GitHub; реальная ссылка остаётся TODO.
- Производительность измерена на синтетическом наборе с повторяющимися
  текстами. Реальные разнородные датасеты требуют отдельного benchmark.
