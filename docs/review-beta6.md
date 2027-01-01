# TilKit 0.1.0b6 — разбор независимого аудита

Статус: локальный beta-кандидат, НЕ стабильный релиз. Исходный файл 13 тестов
аудитора не предоставлен; `tests/test_audit_regressions.py` содержит 13 новых
воспроизводимых регрессий, написанных по указанным требованиям, а не копию
независимого тестового набора.

## Проблема → исправление

| Приоритет / пункт | Реализация | Файлы |
|---|---|---|
| P0.1 PII | При mask_pii режим по умолчанию clean. Исходник разрешён только явным keep_original_pii, предупреждение CLI/Studio. Маскируются распознаваемые PII в остальных полях/ключах и экспортируемых отчётах; preview также маскируется. Changes для PII хранит kind/type/start/end, для других шагов нет снимков before/after в этом режиме. | transforms.py, dataset.py, streaming.py, cli.py, studio.py, static/app.js, static/index.html |
| P0.2 Гомоглифы | Атомарная замена по слову; если осталась латиница, не менять ничего. Латинский префикс ≥2 + допустимый кыргызский аффикс — потенциальный бренд, сохраняется. | ky_quality.py, audit.py |
| P1.3 UD | После NFC/casefold числовые фрагменты заменяются на <NUM>, сравниваются множества токенов; Жаккар ≥0.7 или вложение ≥25 символов, а также прежний near_key. Полный список исключающих пар ниже. Исходные части сохранены. | scripts/build_ud_candidates.py, scripts/import_beta5.py, datasets/ud/*, docs/source-manifest-beta6.json |
| P1.4–6 ID | Вложенные пути; значения только n≥100, UUID distinct либо ≥90% уникальные целые и ≥90% строгих монотонных переходов. Кандидаты остаются защищёнными до явного выбора. Различия полей, protected_by_field, подсказки. | processing.py, cli.py, static/app.js |
| P1.7 uz | Новые кириллические маркеры ў/ҳ, латинские апострофы, sh/ch и частые слова. 15 новых локальных примеров не распознаны как ky. Фильтр остаётся экспериментальным. | ky_quality.py, models.py, cli.py, static/app.js, static/index.html |
| P1.8 Kaikki | Типы form_of / loanword_gloss / definition, лемма + URL, labels отдельно, original_gloss сохранён, 11 объединённых идентичных представлений с атрибуцией. | scripts/import_beta5.py, dictionary.py, resources/dictionary_kaikki.csv |
| P1.9 Лицензия | SPDX composite, license-files с тремя документами. MIT для кода, права данных не меняются. | pyproject.toml, resources/DATA_LICENSE.md |
| P1.10 Скорость | Кэш token scores / profiles и вкладов фрагментов текста; аффиксы regex, Unicode ranges, backend по размеру до чтения. SQLite 64 MiB page cache и быстрый unique-key path; clean-only CLI stores minimal export projection, отчёт и группировка те же. Целевые цифры см. ниже. | ky_quality.py, audit.py, normalization.py, dataset.py, processing.py, streaming.py, cli.py, scripts/benchmark_beta6.py |
| P1.11 Browser | Перенесён выбор режима после обработки, проверка маскирования и ZIP, CI Chrome channel. | scripts/browser_smoke.py, .github/workflows/ci.yml |
| P2 | Поиск без ударения, ZWSP-only пустая, nullable uncertain, логическая строка 1-based и физическая отдельно, локализация режимов, favicon 204, script, объединение 11 записей, удаление dedup.py / _short_digest, split в общем ядре и Studio ZIP. | dictionary.py, processing.py, dataset.py, split.py, __init__.py, cli.py, studio.py, static/*, tests/test_audit_regressions.py |

## Гомоглифы до/после (fix_homoglyphs=True)

| Ввод | Beta 5 | Beta 6 |
|---|---|---|
| TikTokто | ТiкТокто | TikTokто |
| Claudeду | Сlаudеду | Claudeду |
| Zoomдо | Zоомдо | Zoomдо |
| Wordко | Wоrdко | Wordко |
| OKка | ОКка | OKка |
| СOVID | СОVID | СOVID |
| Kыргызстан | Кыргызстан | Кыргызстан |
| кѳл | көл | көл |

Окончания брендов обрабатываются как список допустимых алломорфов; произношение
латинского бренда не угадывается. Частичные замены запрещены даже если
символ распознан как гомоглиф. Флаги аудита могут оставаться.

## UD

| Метрика | Значение |
|---|---:|
| Исходные train/test | 1308 / 1222 |
| Кандидаты train/test | 1158 / 1211 |
| Исключено train из-за пересечения с test | 142 |
| Внутренние near-key дубли train/test | 8 / 11 |
| Всего исключённых записей | 161 |
| Все найденные cross-split пары | 227 |
| Оставшиеся совпадения по заданным критериям | 0 |

Все 227 пар: `datasets/ud/cross-split-excluded-pairs.jsonl`. Все 161 запись:
`datasets/ud/candidate-exclusions.jsonl`. Требуемые train-1584/test-1391
(Jaccard 1.0) и train-1836/test-596 (0.818182) присутствуют в журнале; обе
train-записи исключены из candidate. Не доказана семантическая независимость.

## Kaikki — фактические данные, не целевые числа

Исходники содержат 8704 записей смыслов. 11 повторных отображений
англоязычных записей объединены с сохранением alternative sense ID,
attribution URL, исходного заголовка, меток и глоссы в alternate_senses.
Осталось 8693 записей: 6349 definition, 1250 form_of (1247 английское издание,
3 русское), 1094 loanword_gloss. Число 941 из задания не совпало с
явными upstream form_of в фактически переданных файлах; 1250 — результат
сохранения их метаданных без подгонки. 1249 различных заголовков форм.
loanword_gloss — механическая классификация совпадения глоссы с заголовком,
а не доказательство заимствования. 43 заголовка не имеют script=Cyrillic
(40 Other, 2 Latin, 1 Mixed). Словарь всего 11482 записей: 2489 CLDR,
300 авторских черновиков и 8693 Kaikki. human_verified = 0.

## Изменения девяти прежних регрессий

155 исходных тестовых методов сохранены; обновлены ожидаемые значения
в следующих девяти тестах:
- test_beta2.test_count_and_source, test_beta3.test_sources_and_symbols:
  11 объединённых представлений, новые значения счётчиков.
- test_beta3.test_unique_arbitrary_field_and_repeated_field: вход ≥100
  вместо 4 для демонстрации допустимого вывода ID.
- test_beta4.test_99_percent_inference (переименован в test_90_percent_monotonic_inference),
  test_uuid_inference: новые правила 90%/100 записей.
- test_beta5.test_conservative_metadata: маленький difficulty защищён
  даже при включении inference; test_reimport_definition_csv, test_sense_counts:
  новый объём и разбиение Kaikki.
- test_studio.test_beta5_dictionary_and_identifier_suggestions:
  обновлён счётчик и маленький difficulty не считается ID.
Новые тесты по функциям в test_audit_regressions.py. Старые классы и
исторические beta-файлы оставлены, чтобы сохранить прослеживаемость.

## Языковой контроль

Фиксированный прежний набор из 200: accuracy 98%, ky recall 97%, ky→ru 0/100,
при нестрогом ky-фильтре 100/100 кыргызских сохранены. Это регрессия
на известном наборе, НЕ новый слепой тест. 15 узбекских локально составленных
примера: 0 → ky. См. language-eval-beta6-regression.json.

## Бенчмарк (фактический)

| Workload | Rows/s | Seconds | Peak RSS MiB | Goal |
|---|---:|---:|---:|---|
| UD recombined / RAM | 9,616 | 31.20 | 421.6 | ≥ 15,000 — NOT MET |
| UD recombined / SQLite | 7,317 | 41.00 | 108.1 | ≥ 8,000 — NOT MET |
| Repeated demo / RAM | 32,866 | 9.13 | 220.0 | not comparable |

Full clean CLI export, exact dedup and JSON report, 300,000 rows per run. Recombined workload concatenates two complete deterministic UD train-candidate sentences, 90,636,561 input bytes and 300,000 retained rows. Repeated demo workload has 24,755,890 input bytes and only 1,000 retained unique rows; it is not evidence of unique-data throughput. Linux, Python 3.12.16. Timing excludes fixture generation; peak RSS includes process memory. Explicit backend selection used. No claim that these speeds generalize to other computers. Both recombined throughput goals remain open.

Финальные JSON: benchmark-beta6-final-memory.json,
benchmark-beta6-final-sqlite.json, benchmark-beta6-final-repeated.json.
Предыдущий промежуточный замер RAM: 4605 строк/с; итоговая оптимизация
ускорила эту задачу, но не достигла цели. Уменьшена память в режиме clean:
финальный RAM RSS ~421.6 MiB, SQLite ~108.1 MiB. Не обещание для всех файлов.
При auto выбор до чтения консервативен: верхняя граница количества строк
по размеру и явному max_records. В CLI можно принудительно выбрать RAM/SQLite.
## Что не завершено

- Порог скорости 15000 / 8000 строк/с на новом наборе не достигнут.
- Оригинальный независимый файл 13 тестов не передан, новые тесты — реконструкция.
- Число 941 форм не подтверждено upstream; сохранено 1250 записей.
- Google Chrome отсутствовал; локальный Chromium также не запустился, так как
  его бинарный файл отсутствовал. CI Chrome добавлен, но здесь не запускался.
- Все три обязательные человеческие проверки открыты: 300 слепых примеров
  двумя независимыми проверяющими, Windows/телефон, 100 терминов двумя носителями.
  Никаких human_verified не присвоено.
- Маскирование — ограниченные regex, не гарантированная анонимизация.
  Опция keep_original_pii намеренно разрешает опасный экспорт; Python Result
  содержит исходные строки для локальной работы. Дедупликация при одновременно
  включённом mask_pii сравнивает очищенные тексты; учитывайте это при выборе полей.
- Публичный репозиторий: https://github.com/RenaT0s-pixel/TilKit (предварительный релиз; стабильная версия не заявляется). Tatoeba/Manas
  не включены в архив (только историческая статистика и сведения о лицензиях).
