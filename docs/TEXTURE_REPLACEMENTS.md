# Локализация текстур Peggy’s Post

## Результат

Проведён полный статический визуальный аудит 752 Sprite и 185 Texture2D: декодированы все 752 спрайта и 159 непустых текстур; 26 объектов — пустые (0×0) атласы шрифтов. Из 92 отобранных кандидатов извлечены 92 PNG, подготовлены 69 русских замен (45 ранее, 24 новых). Игра и сохранения не изменялись.

- Исходные PNG: `assets/textures/originals/`.
- Русские PNG: `assets/textures/ru/`.
- Машиночитаемые идентификаторы Sprite и Texture2D: `assets/textures/manifest.json`.
- Скрипт воспроизведения: `python scripts/extract_textures.py --replace --audit-all`.
- В релиз включать русские PNG и подготовленный загрузчиком манифест; исходники и QA-листы предназначены для локального сравнения.

## Визуальный контроль

Для мелких букв используются ручные пиксельные маски, для крупных стилизованных надписей — растеризация с сохранением палитры и силуэта. Названия регионов и городов сверены с переводом игры. Кнопки СОРТ в схемах помещены точно в прежнюю область SORT; размеры схем и технические обозначения сохранены. Справочный рисунок halp_1 локализован непосредственно в растре, включая адрес, карту и таблицу; числовые значения сохранены. Реконструкция бумажного фона приблизительная. Логотип Beaver Built творчески адаптирован как БОБРОСТРОЙ. Discord, KAN POST, Glue 'B' Gone, почтовые монограммы и числовые идентификаторы оставлены как собственные имена и обозначения.

Просмотрены сравнения на контактных листах. Автоматически проверены декодирование всех PNG, исходные размеры, RGBA, непустая прозрачность замен и сохранение наличия прозрачного фона. У 69 замен уникальные имена Sprite. Дополнительные 24 замены прошли проверку всех каналов RGBA вне явно разрешённых масок; исходные хеши и число изменённых пикселей записаны в `assets/textures/audit/additional_mask_checks.json`, маски — в `audit/masks/`. Контактные листы всех ресурсов: `audit/Sprite_00.png`–`Sprite_12.png`, `audit/Texture2D_00.png`–`Texture2D_03.png`; инвентаризации `audit/Sprite.json` и `audit/Texture2D.json`. Реальный игровой рендер всех замен требует проверки интегратором.

## Точные идентификаторы

| Sprite (файл:ID) | Имя Sprite | Texture2D (файл:ID) | Размер | Статус | Надпись или причина |
|---|---|---|---|---|---|
| resources.assets:274 | quit game2 | resources.assets:50 (pp_rule_book_big) | 41×7 | RU | QUIT GAME → ВЫХОД |
| resources.assets:298 | THIS_TOME IS_THE_PROPERTY_OF | resources.assets:50 (pp_rule_book_big) | 51×12 | RU | THIS TOME IS THE PROPERTY OF → ЭТА КНИГА / ПРИНАДЛЕЖИТ: |
| resources.assets:302 | map_regions_overlay | resources.assets:46 (pp_shipping_maps) | 235×134 | RU | 5 названий регионов |
| resources.assets:304 | SQC_merged_title | resources.assets:51 (postage_stamp-packs) | 38×31 | RU | STAMP QUEST VOL. NO. → ОХОТА ЗА МАРКАМИ / ТОМ № |
| resources.assets:323 | thin_expedited | resources.assets:53 (stamps) | 49×21 | RU | EXPEDITED → СРОЧНО |
| resources.assets:326 | disco_note_1-800_sRuleBook | sharedassets0.assets:6 (discord_steam_icons_stickies) | 64×69 | RU | REPORT BUGS HERE, NEW → СООБЩИТЬ ОБ ОШИБКЕ, НОВ. |
| resources.assets:328 | POSTAGE_gilded_note_higher_contrast | resources.assets:51 (postage_stamp-packs) | 34×34 | Оригинал | Декоративная марка, без букв |
| resources.assets:335 | new! | resources.assets:45 (pp_parchment) | 21×15 | RU | NEW → НОВ. |
| resources.assets:338 | starter_pack_lvl2 | resources.assets:51 (postage_stamp-packs) | 54×54 | RU | STARTER STAMP PACK → СТАРТ / НАБОР МАРОК |
| resources.assets:347 | controls | resources.assets:50 (pp_rule_book_big) | 37×6 | RU | CONTROLS → УПРАВЛЕНИЕ |
| resources.assets:393 | hoppla_20_autosorter_manual_algorithm_2_simple | resources.assets:45 (pp_parchment) | 93×116 | RU | ALGORITHM SELECTOR, SORT → ВЫБОР АЛГОРИТМА, СОРТ |
| resources.assets:414 | map_cities_overlay | resources.assets:46 (pp_shipping_maps) | 243×137 | RU | 14 названий городов |
| resources.assets:419 | gilded_postage_note_notNew | sharedassets0.assets:6 (discord_steam_icons_stickies) | 61×62 | RU | GILDED POSTAGE → ЗОЛОТАЯ МАРКА; ТОЧНАЯ ОПЛАТА ВСЕГДА! |
| resources.assets:439 | ISSUED TO | resources.assets:50 (pp_rule_book_big) | 32×7 | RU | ISSUED TO → ВЫДАНО: |
| resources.assets:441 | straight_banner_sold_out | resources.assets:47 (set_dressings) | 125×60 | Оригинал | Пустая лента |
| resources.assets:447 | printed_and_bound_by | resources.assets:50 (pp_rule_book_big) | 67×8 | RU | PRINTED & BOUND BY → ИЗДАНО И СШИТО: |
| resources.assets:460 | newspaper | resources.assets:45 (pp_parchment) | 140×185 | Оригинал | Пустая страница газеты |
| resources.assets:480 | non-mailable_matter_circ | resources.assets:53 (stamps) | 37×30 | RU | NON-MAILABLE MATTER → НЕ ДЛЯ ПОЧТЫ |
| resources.assets:489 | postcard_front_bitten | resources.assets:49 (packages) | 78×52 | Оригинал | Иллюстрация открытки |
| resources.assets:495 | hoppla20_autosorter_manual | resources.assets:45 (pp_parchment) | 93×123 | RU | ALGORITHM SELECTOR, SORT → ВЫБОР АЛГОРИТМА, СОРТ |
| resources.assets:513 | KAN-POST_logo_1colour | resources.assets:50 (pp_rule_book_big) | 13×9 | Оригинал | Пиктограмма конверта |
| resources.assets:536 | SQC_title_ribbon_filled | resources.assets:54 (new_book) | 90×28 | RU | STAMP QUEST, EST. 1825 → ОХОТА ЗА МАРКАМИ, ОСН. 1825 |
| resources.assets:583 | disco_note_1-800 | sharedassets0.assets:6 (discord_steam_icons_stickies) | 61×62 | RU | REPORT BUGS HERE → СООБЩИТЬ ОБ ОШИБКЕ |
| resources.assets:587 | SFX | resources.assets:50 (pp_rule_book_big) | 14×6 | RU | SFX → ЗВУК |
| resources.assets:592 | beaver_built_title | resources.assets:45 (pp_parchment) | 61×37 | RU | BEAVER BUILT → БОБРОСТРОЙ |
| resources.assets:609 | music | resources.assets:50 (pp_rule_book_big) | 24×6 | RU | MUSIC → МУЗЫКА |
| resources.assets:616 | ambiance | resources.assets:50 (pp_rule_book_big) | 39×6 | RU | AMBIANCE → АТМОСФЕРА |
| resources.assets:624 | thick_expedited | resources.assets:53 (stamps) | 63×21 | RU | EXPEDITED → СРОЧНО |
| resources.assets:625 | starter_pack_lvl3 | resources.assets:51 (postage_stamp-packs) | 54×54 | RU | STARTER STAMP PACK → СТАРТ / НАБОР МАРОК |
| resources.assets:643 | SQC_title_ribbon_filled_white_outline_front_dithered | resources.assets:54 (new_book) | 77×26 | RU | STAMP QUEST → ОХОТА ЗА МАРКАМИ |
| resources.assets:651 | glue_b_gone_postage_remover_manual | resources.assets:45 (pp_parchment) | 86×122 | RU | STEAM, SCRAPE → ПАР, СНЯТИЕ; марка производителя сохранена |
| resources.assets:714 | starter_pack | resources.assets:51 (postage_stamp-packs) | 54×54 | RU | STARTER STAMP PACK → СТАРТ / НАБОР МАРОК |
| resources.assets:730 | map_title_outline | resources.assets:45 (pp_parchment) | 76×39 | Оригинал | Пустая рамка заголовка карты |
| resources.assets:733 | hoppla20_autosorter_manual_page1 | resources.assets:45 (pp_parchment) | 89×70 | RU | HOPPER, SORT BUTTON, OUTPUT SLOT, SORT → БУНКЕР, СОРТИРОВКА, ВЫХОД, СОРТ |
| resources.assets:739 | stamp_pack | resources.assets:51 (postage_stamp-packs) | 54×54 | RU | STAMP PACK → НАБОР МАРОК |
| sharedassets0.assets:126 | disco_invite_note_long_flattened | sharedassets0.assets:6 (discord_steam_icons_stickies) | 71×75 | RU | Приглашение Discord, общение, отчёты об ошибках, новости, НОВ. |
| sharedassets0.assets:127 | pp_postcard_title_noise | sharedassets0.assets:49 (pp_postcard_title_noise) | 300×200 | RU | PEGGY’S POST → ПОЧТА ПЕГГИ |
| sharedassets1.assets:7 | completed | resources.assets:45 (pp_parchment) | 68×19 | RU | COMPLETED → ЗАВЕРШЕНО |
| sharedassets3.assets:3 | PC_ver4 | sharedassets3.assets:2 (pp_story) | 315×216 | RU | POSTCARD → ОТКРЫТКА |
| sharedassets3.assets:4 | postcard_front | sharedassets3.assets:2 (pp_story) | 300×200 | Оригинал | Иллюстрация маяка без текста |
| sharedassets4.assets:28 | sorter addition2 | resources.assets:47 (set_dressings) | 20×27 | Оригинал | Геометрия интерфейса или деталь сортировщика без надписи |
| sharedassets4.assets:41 | sort_button_down | resources.assets:47 (set_dressings) | 38×9 | RU | SORT → СОРТ. |
| sharedassets4.assets:50 | sorter_button_round_up_big | resources.assets:47 (set_dressings) | 8×8 | Оригинал | Геометрия интерфейса или деталь сортировщика без надписи |
| sharedassets4.assets:57 | sorter_button_round_hole_down | resources.assets:47 (set_dressings) | 7×7 | Оригинал | Геометрия интерфейса или деталь сортировщика без надписи |
| sharedassets4.assets:62 | sorter addition_wide | resources.assets:47 (set_dressings) | 28×27 | Оригинал | Геометрия интерфейса или деталь сортировщика без надписи |
| sharedassets4.assets:97 | bell_next_sign | resources.assets:47 (set_dressings) | 64×19 | RU | NEXT → ДАЛЕЕ |
| sharedassets4.assets:102 | sorter_1a | resources.assets:47 (set_dressings) | 62×69 | Оригинал | Геометрия интерфейса или деталь сортировщика без надписи |
| sharedassets4.assets:129 | halp_1 | sharedassets4.assets:8 (halp_1) | 1917×1081 | RU | Полная иллюстрация справки: карта, таблица цен, адрес, NEXT, единица веса |
| sharedassets4.assets:140 | saving_outlined_text | resources.assets:45 (pp_parchment) | 36×7 | RU | SAVING → ЗАПИСЬ... |
| sharedassets4.assets:144 | red button up | resources.assets:47 (set_dressings) | 18×19 | Оригинал | Цифра 2 сохранена |
| sharedassets4.assets:146 | sign_end_day | resources.assets:47 (set_dressings) | 118×107 | RU | END DAY → КОНЕЦ ДНЯ |
| sharedassets4.assets:150 | shelf_newspaper4 | resources.assets:47 (set_dressings) | 36×50 | Оригинал | Декоративные псевдостроки газеты, читаемых слов нет |
| sharedassets4.assets:159 | yellow button up | resources.assets:47 (set_dressings) | 18×19 | Оригинал | Цифра 1 сохранена |
| sharedassets4.assets:165 | help_bar_shipping_pull | sharedassets4.assets:3 (pp_main_set) | 48×44 | Оригинал | Геометрия интерфейса или деталь сортировщика без надписи |
| sharedassets4.assets:169 | sorter_1_cutout | resources.assets:47 (set_dressings) | 62×28 | Оригинал | Геометрия интерфейса или деталь сортировщика без надписи |
| sharedassets4.assets:175 | sort_button_up | resources.assets:47 (set_dressings) | 38×9 | RU | SORT → СОРТ. |
| sharedassets4.assets:191 | help_bar_cross_ref | sharedassets4.assets:3 (pp_main_set) | 29×38 | Оригинал | Геометрия интерфейса или деталь сортировщика без надписи |
| sharedassets4.assets:206 | next_button_halp_bar | sharedassets4.assets:3 (pp_main_set) | 90×43 | Оригинал | Геометрия интерфейса или деталь сортировщика без надписи |
| sharedassets4.assets:207 | help_bar_package label to map | sharedassets4.assets:3 (pp_main_set) | 299×187 | Оригинал | Геометрия интерфейса или деталь сортировщика без надписи |
| sharedassets4.assets:217 | sorter_button_round_hole_down_big | resources.assets:47 (set_dressings) | 8×8 | Оригинал | Геометрия интерфейса или деталь сортировщика без надписи |
| sharedassets5.assets:6 | stamp_print_thisWayNotUp | resources.assets:45 (pp_parchment) | 76×77 | Оригинал | Пиктограмма переворота |
| sharedassets5.assets:10 | stamp_print_overpaid | resources.assets:45 (pp_parchment) | 142×43 | RU | OVERPAID → ПЕРЕПЛАТА |
| sharedassets5.assets:31 | stamp_print_404Destination | resources.assets:45 (pp_parchment) | 248×48 | RU | 404 DESTINATION → 404 НЕ ТОТ РЕЙС |
| sharedassets5.assets:32 | stamp_print_underpaid | resources.assets:45 (pp_parchment) | 160×43 | RU | UNDERPAID → НЕДОПЛАТА |
| sharedassets5.assets:34 | stamp_print_missingStamp | resources.assets:45 (pp_parchment) | 176×78 | RU | MISSING STAMP → НЕТ ПЕЧАТИ |
| sharedassets7.assets:2 | PC_ver3 | sharedassets3.assets:2 (pp_story) | 315×216 | RU | POSTCARD → ОТКРЫТКА |
| sharedassets8.assets:2 | PC_ver5 | sharedassets3.assets:2 (pp_story) | 315×216 | RU | POSTCARD, EXPEDITED → ОТКРЫТКА, СРОЧНО |


## Дополнительные кандидаты полного аудита

| Sprite (файл:ID) | Имя Sprite | Texture2D (файл:ID) | Размер | Статус | Надпись или причина |
|---|---|---|---|---|---|
| resources.assets:293 | postcard_back_bitten | resources.assets:49 (packages) | 78×52 | RU | POSTCARD → ОТКРЫТКА (надкусанная) |
| resources.assets:300 | postcard_back1 | resources.assets:49 (packages) | 78×52 | RU | POSTCARD → ОТКРЫТКА |
| resources.assets:329 | mystery_stamp_pack | resources.assets:51 (postage_stamp-packs) | 54×54 | RU | MYSTERY / STAMP PACK → СЮРПРИЗ / НАБОР МАРОК; KAN POST сохранено |
| resources.assets:392 | final notice stamp | resources.assets:45 (pp_parchment) | 35×17 | RU | FINAL NOTICE → ПОСЛ. / УВЕД. |
| resources.assets:394 | SQC_shadow_filled | resources.assets:54 (new_book) | 78×27 | RU | STAMP QUEST, EST. → ОХОТА ЗА МАРКАМИ, ОСН.; тень согласована с лицевым спрайтом |
| resources.assets:402 | label zoom | resources.assets:50 (pp_rule_book_big) | 46×6 | RU | LABEL ZOOM → МАСШТ. НАКЛ. |
| resources.assets:428 | stamp_pack_winterfest | resources.assets:51 (postage_stamp-packs) | 54×54 | RU | COLLECTOR’S / WINTERFEST / STAMP PACK → КОЛЛЕКЦИЯ / ЗИМНИЙ / НАБОР МАРОК |
| resources.assets:429 | BLANK PG DOODLE WATERMARK | resources.assets:45 (pp_parchment) | 44×32 | RU | BLANK PAGE → ПУСТАЯ СТР. |
| resources.assets:433 | POSTAGE_4_bearLake | resources.assets:51 (postage_stamp-packs) | 54×46 | RU | BEAR LAKE → МЕДВ. ОЗ. |
| resources.assets:497 | 75_cent_postage | resources.assets:51 (postage_stamp-packs) | 26×42 | RU | CENTS → ЦЕНТ.; номинал 75 сохранён |
| resources.assets:499 | gilded_postage_note | sharedassets0.assets:6 (discord_steam_icons_stickies) | 61×62 | RU | GILDED POSTAGE, NEW, PERFECT COST EVERYTIME → ЗОЛОТАЯ МАРКА, НОВ., ТОЧНАЯ ОПЛАТА ВСЕГДА! |
| resources.assets:533 | 75_cent_postage_red | resources.assets:51 (postage_stamp-packs) | 26×42 | RU | CENTS → ЦЕНТ.; красная марка, номинал 75 сохранён |
| resources.assets:579 | table | resources.assets:45 (pp_parchment) | 89×66 | Оригинал | Миниатюра таблицы с неразборчивыми 2–3-пиксельными знаками; реальные значения не подменены |
| resources.assets:585 | postcard_back2 | resources.assets:49 (packages) | 78×52 | RU | POST CARD → ОТКРЫТКА |
| resources.assets:596 | folded_map_2_outlined | resources.assets:45 (pp_parchment) | 99×75 | RU | NEW SIMCOE → НЬЮ-СИМКО |
| resources.assets:606 | folded_map_1_outlined | resources.assets:45 (pp_parchment) | 99×75 | RU | NEW SIMCOE → НЬЮ-СИМКО |
| resources.assets:618 | 75_cent_postage_rotated | resources.assets:51 (postage_stamp-packs) | 42×26 | RU | CENTS → ЦЕНТ.; повёрнутая версия марки 497 |
| resources.assets:628 | thick_reject | resources.assets:53 (stamps) | 49×21 | RU | REJECT → ОТКАЗ |
| resources.assets:672 | stamp_pack_bear_lake | resources.assets:51 (postage_stamp-packs) | 54×54 | RU | COLLECTOR’S / BEAR LAKE / STAMP PACK → КОЛЛЕКЦИЯ / МЕДВ. ОЗ. / НАБОР МАРОК |
| resources.assets:677 | stamp_pack_halloween | resources.assets:51 (postage_stamp-packs) | 54×54 | RU | COLLECTOR’S / HALLOWEEN / STAMP PACK → КОЛЛЕКЦИЯ / ХЕЛЛОУИН / НАБОР МАРОК |
| resources.assets:711 | the druid and the gaze | resources.assets:45 (pp_parchment) | 85×60 | RU | THE DRUID & THE GAZE → ДРУИД И ВЗГЛЯД |
| sharedassets1.assets:30 | patch_merged | resources.assets:47 (set_dressings) | 57×57 | RU | WITH LOVE FROM CANADA → С ЛЮБОВЬЮ ИЗ КАНАДЫ |
| sharedassets1.assets:35 | postcard_backside | resources.assets:48 (postcards_choose_mode) | 300×200 | RU | POSTCARD, N. Bus / 21 Beach Ln. / Toronto, ON, I found BIG stick → ОТКРЫТКА, Н. Бас / 21, Бич-лейн / Торонто, Онт., Я нашёл БОЛЬШУЮ палку |
| sharedassets4.assets:81 | steam | resources.assets:47 (set_dressings) | 26×9 | RU | STEAM → ПАР |
| sharedassets4.assets:204 | scrape | resources.assets:47 (set_dressings) | 27×9 | RU | SCRAPE → СНЯТИЕ |

Проверены также декоративные марки с частично закрытыми фрагментами названий рыбных консервов (400, 603), логотипы KAN POST, KAN, Digitarium Inc., Glue B Gone, стилизованные почтовые монограммы PEG PT, знаки Unity, цифры и денежные символы. Эти элементы оставлены исходными как фирменные обозначения, неизменяемые номиналы или обрывки рисунка; неизвестный полный текст не восстановлен догадками. Миниатюрная таблица 579 неразборчива в исходном разрешении; её цифры не заменялись.

Для игрового QA: экран выбора/титры с полной открыткой и нашивкой, оборотные стороны обычных и надкусанных открыток, меню увеличения адреса, штампы отказа и последнего уведомления, четыре коллекционных набора, редкие марки 75 центов (оба цвета и поворот), складные карты, водяной знак пустой страницы, заголовок/тень каталога, постер, две кнопки устройства снятия марок, золотая марка с плашкой НОВ.
