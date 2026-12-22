# Звук «Знамён Севера V»: разбор текущей системы и план нового аудио-менеджера

Дата: 2026-12-18. Исходник для разбора: `game/index.html` (версия 5.22, только чтение).
Номера строк ниже указаны по `game/index.html`. Соответствие файлам `src/js/...` см. в
`docs/analysis/architecture.md`: синтез в `src/js/audio/050-synth.js`, сэмплы, звери и
окружение в `src/js/audio/080-samples-beasts.js`, звук боевой сцены в `src/js/map/090-orbit-march.js`,
спрайт в `src/js/audio/100-sprite-data.js` + `data/audio/`.

Рабочие файлы этого разбора лежат в `work/audio/`:

| Путь | Что там |
|---|---|
| `work/audio/extracted/sprite_pcm21.mp3` / `.wav` | MP3-спрайт `pcm21`, извлечённый из base64 (строка 4584) |
| `work/audio/extracted/sprite_cues/*.wav` | 38 звуков спрайта, нарезанных по `cues21` |
| `work/audio/extracted/synth/*.wav` | 28 синтезированных звуков `northSound21`, 7 зверей `beastAudio22`, ветер/вода/птицы `wildsound22`, все варианты `chime()`. Отрендерены офлайн тем же кодом игры (node, `scripts/render_synth.cjs`) |
| `work/audio/scripts/` | скрипты извлечения и замеров (python + ffmpeg) |
| `work/audio/tools/ffmpeg`, `ffprobe` | статическая сборка ffmpeg 7.0.2 |
| `work/audio/packs/` | скачанные CC0-наборы (230 МБ), `LICENSES.md`, `INVENTORY_sfx.csv` (замеры 946 файлов) |
| `work/audio/proposed/music/` | музыка CC0, перекодированная в Opus 80 кбит/с, громкость -20 LUFS (9.7 МБ) |

Готовые наборы звуков, которые должен воспроизводить новый менеджер, сделаны другими агентами:
`work/audio-final/ui/manifest.json` (47 событий интерфейса, наград и карты),
`work/audio-final/battle/manifest.json` (38 боевых событий), `work/audio-final/music/` и
`work/audio-final/ambience/` (в работе). Этот документ их не дублирует. Он описывает, как
менеджер их читает.

---

## 1. Кратко

* Музыки в игре нет совсем.
* Почти весь звук синтезируется в JavaScript при запуске: синусы, FM и фильтрованный шум
  на 24 кГц. Это пять независимых движков на одном `AudioContext`.
* Поверх синтеза наложен MP3-спрайт на 43 с. Это CC0-звуки SpritePilot, ужатые из 48 кГц
  192 кбит/с до **24 кГц, моно, 80 кбит/с** и встроенные в HTML как base64 (577 КБ текста).
* Почему звучит плохо, коротко:
  1. каждое событие звучит дважды: синтез и сэмпл одновременно, тембры конфликтуют;
  2. до 98 % энергии многих звуков лежит ниже 150 Гц. Это пушки, взрывы, огонь, шаги по траве.
     Динамик телефона такие частоты не воспроизводит, и слышно только «пустой хлопок» или ничего;
  3. частота 24 кГц срезает всё выше 11 кГц, поэтому звук глухой и «пластиковый»;
  4. сэмплы обрезаны жёстко без затухания, отсюда щелчки в конце (взрыв, призрак, проклятие, рёв);
  5. клик интерфейса — это голый треугольный тон 420 Гц. Он не попадает в строй с другими
     сигналами (392/523 Гц) и вместе с ними даёт диссонанс;
  6. на карте шаг звучит каждые 191 мс всё время пути, и это суббасовый «тук»;
  7. нет общих шин громкости, есть только «Звук вкл/выкл».
* Новый звук уже собран (UI 47 событий, бой 38 событий, источники CC0 и собственный синтез
  офлайн). Нужен один небольшой менеджер на WebAudio с шинами master/music/sfx/ambient/ui,
  лимитом голосов, кулдаунами, приглушением музыки и разблокировкой по первому касанию.
  Его API: `sfx(name, opts)`, `music(state, opts)`, `applyAudioSettings(SETTINGS)`. Раздел 6.

---

## 2. Карта текущей аудиосистемы

### 2.1 Движки и граф WebAudio

| Движок | Строки | Что делает | Куда подключён |
|---|---|---|---|
| `northSound21` → `audio21(kind, vol, delay)` | 3212–3568 | Синтез 28 звуков (24 кГц, стерео) при первом вызове. Кэш в `Map`. Прогрев по одному звуку через `requestIdleCallback` после первого касания | `bus` (gain 0.81) → `DynamicsCompressor` (порог -10 дБ, ratio 8, атака 3 мс, release 145 мс) → `destination` |
| `sample21(name, gain, delay, speed)` | 4019–4044 | Играет кусок MP3-спрайта `pcm21` по `cues21` | в тот же `bus` |
| `beastAudio22` → `audio22(kind)` | 4045–4286 | Синтез 7 голосов зверей и боссов (24 кГц, стерео) | в тот же `bus` |
| `wildsound22(now, x, y)` | 4288–4431 | Окружение карты: ветер, вода, 6 птиц, синтез на 16 кГц. Вызывается из каждого кадра карты (`animate()` 5186). Собственная шина с огибающей 0.27 с, которую кадр должен продлевать | `bus` окружения → `bus` `northSound21` |
| `chime(...freqs)` | 8030 | Треугольные осцилляторы, громкость 0.043, затухание 0.19 с, шаг нот 88 мс | **напрямую в `ac.destination`**, мимо шины и компрессора |

Общий контекст — глобальная `ac` (строка 7408). Флаг `sound` хранится в сохранении:
`localStorage['zn_severa_campaign_5'] = {S, B, sound}`.

### 2.2 Все звуковые события

| Событие игры | Где (функция:строка) | Что звучит | Громкость |
|---|---|---|---|
| Нажатие любой кнопки вне боя | перехватчик click в фазе capture, 9272 | `chime(420)` | 0.043 |
| Наём бойца | `buy` 6140 | `audio21('step')` + `sample21('coin-bag')` | .43 / .22 |
| Снаряжение предмета | `setGear` 6199, `endGearDrag` 6303 | `chime(392,523)` | 0.043 |
| Карта отряда поставлена в слот | `placeCard` 6221 | `chime(392,523)` при успехе, при ошибке только тост | 0.043 |
| Удержание карты бойца | `rosterHold` 6236 | `navigator.vibrate(32)`. Единственная вибрация в игре | — |
| Повышение бойца | `upgrade` 7268 | `audio21('holy')` + `sample21('level-up')` | .42 / .22 |
| Лечение в лазарете | `treat` 7291 | `chime(294,392,494)` | 0.043 |
| Выпить зелье | `drinkBrew` 7341 | `audio21('heal')` + `sample21('potion')` | .45 / .28 |
| Купить зелье | `buyBrew` 7357 | `chime(330,440)` | 0.043 |
| Выступить в путь | `go` 7525 | `chime(330,392)` | 0.043 |
| Новый день | `nextDay` 7975 | `chime(392,523,659)` | 0.043 |
| Начало похода | `start` 8191 | `chime(262,392,523)` | 0.043 |
| Выбор сопровождения | `chooseEscort22` 8223 | `sample21('coin-bag')` | .22 |
| Починка моста | `rebuild20` 8256 | `audio21('impact')` + `sample21('heavy-thud')` + `chime(330,440,523)` | .47 / .18 |
| Поражение в кампании | `finish` 8413 | `audio21('defeat')` | 1 |
| Победа в бою | `finish` 8431 | `audio21('victory', .78)`, при боссе или лорде ещё `sample21('victory')` | .78 / .24 |
| Найден клад | `finish` 8432 | `sample21('chest-open')` | .22 |
| Начало боя с боссом | `showBattle` 8884 | `audio22('boss')` | .82 |
| Отступление из боя | `withdraw` 9210 | `chime(280,185)` | 0.043 |
| Звук вкл/выкл | `toggleSound` 8132 | `chime(330,523)`. При выключении `quiet21()` | 0.043 |
| Шаги героя на карте | `march21` 4575 | каждые 191.5 мс: `audio21('step'|'gallop', .48)` + `sample21('steps-wood'|'steps-snow'|'steps-grass', .117)`, тон через шаг .87 | — |
| Ход бойца в бою | `soundScene21` 4545–4547 | шаг или галоп каждые 163 мс пути. Призраки: `sample21('wind-spell')` | 1 / .12 |
| Атака в бою | `soundScene21` 4550–4552 | `audio21(kind)` + `sample21(accents21[kind])`. Звери: `audio22(kind)` | 1 / .23 |
| Попадание | 4553–4556 | `audio21('impact', .68)` (кроме заклинаний) + `explosion-big` / `sword-clash` / `arrow-hit` | .68 / .24 |
| Блок (урон 0) | 4557–4558 | `audio21('block')` + `sample21('shield-block')` | .7 / .16 |
| Гибель | 4560–4562 | `audio21('death'|'soul')` + `sample21('body-fall'|'ghost')` | .9 / .21 |
| Окружение карты | `wildsound22` из `animate` 5186 | ветер всегда, вода у реки и озёр (`waterAt`), птицы раз в 3.9–9 с (днём 4 вида, в сумерках 2 «совиных») | .035–.113 |

Вид атаки `kind` выбирает `style21()` (3599): `sword` (все бойцы ближнего боя), `bow`/`crossbow`,
`cannon` (пушкарь), `throw` (пращник), `fire` (маг, послушник, огненный змей, феникс), `holy`
(прелат, лекарь, аббат, травница), `shadow` (призраки, ведьма, чернокнижник, оракул, гидра),
`arcane` (прочие маги), а также умения `volley`/`volleyMagic`, `rush`, `strike`, `curse`, `drain`,
`purge`, `cover`, `poison`, `venom`, `heal`. Звери: `boss, inferno, blizzard, miasma, quake, rebirth, talon`.

**Каких звуков нет совсем:** музыка, промах, критический удар, получение урона своим бойцом,
начало хода, открытие и закрытие окон, ошибка или отказ, монеты при доходе, лут по редкости,
квесты, захват замка, ночь, вторжение. Восемь звуков спрайта вшиты, но нигде не вызываются:
`armor-hit, parry, item-equip, purchase, steps-stone, steps-sand, splash, boss-roar` (5.8 с из 43).

### 2.3 Музыка

Нет. Ни одного музыкального файла и ни одного генератора музыки. Победа и поражение
озвучены синтезированным аккордом на 2.8 с (`victory`/`defeat`, 3456–3469).

### 2.4 Окружение

`wildsound22` синтезирует текстуру ветра 3.1 с и воды 2.36 с (16 кГц, стерео) и шесть птиц
по 1.88 с (моно). Ветер перезапускается каждые 0.64 длительности с новым темпом и панорамой.
Вода — это шум плюс 51 синусовый «бульк» 420–2140 Гц с подъёмом тона.

Особенности:
* Шина окружения живёт 0.27 с и продлевается кадром карты. Любой диалог
  (`!overlay.hidden`) или бой глушит окружение за 59 мс. После закрытия окна оно
  стартует заново с другими случайными текстурами. Каждое меню рвёт фон.
* Громкость очень низкая: около -44 дБ RMS у ветра и до -35 дБ у воды.
* Днём и в сумерках разные птицы. Ночного фона (сверчки и т. п.) нет.

### 2.5 Настройки и выключение звука

* Только булев `sound` (меню, `toggleSound` 8132). Ползунков громкости и вибрации нет.
* `sound` читается из сохранения как `data.sound` (8010). В старом сохранении без этого
  поля получится `undefined`, и звук молча окажется выключен.
* Выключение вызывает `quiet21()`: останавливает голоса синтеза и отключает шину.
  `chime()` проверяет только `sound`.

### 2.6 Разблокировка на мобильных и жизненный цикл

* `pointerdown` и `pointerup` на `document` (3561–3562) создают `AudioContext` и вызывают
  `resume()`. Второй слушатель `pointerdown` (4032) запускает `atob` 577 КБ и `decodeAudioData`
  спрайта. `chime()` может сам создать контекст.
* Пока спрайт не декодирован, `sample21` молча ничего не играет. Первые звуки после запуска
  слышны только синтезом.
* При `visibilitychange → hidden` вызывается `quiet()`: голоса останавливаются, `bus = null`.
  **Сам `AudioContext` не приостанавливается.** На Android аудиопоток работает в фоне и тратит батарею.
* **Ошибка:** после возврата из фона `init()` видит `!bus`, делает `bank.clear()` и выбрасывает
  весь кэш синтеза. Флаг `prepared` остаётся `true`, поэтому прогрев не повторяется.
  Дальше каждый звук синтезируется синхронно в момент первого вызова, прямо посреди боя.
* `requestIdleCallback` нет в Safari/WKWebView. На iOS прогрева не было бы совсем.

### 2.7 Производительность и память

Синтез замерен офлайн тем же кодом игры (node 24, настольный процессор, JIT):

| Что | Время синтеза на ПК | Длина | Память (float32) |
|---|---|---|---|
| 28 звуков `northSound21` | 811 мс всего | 0.24–2.8 с | 7.2 МБ |
| из них `victory` / `defeat` | 145 мс каждый | 2.8 с | — |
| `holy` / `heal` / `soul` | 72 / 53 / 52 мс | ≈1.9 с | — |
| 7 зверей `beastAudio22` | 270 мс всего, `boss` 158 мс | 1.16–2.54 с | 2.2 МБ |
| окружение `wildsound22` | ≈47 мс | — | ≈0.6 МБ |
| MP3-спрайт после `decodeAudioData` | асинхронно | 43.2 с моно | ≈8.3 МБ при 48 кГц |
| строка base64 `pcm21` в куче JS | — | — | ≈1.2 МБ (UTF-16) + копия `atob` |

На телефоне средней руки JS медленнее в 4–8 раз. Синтез `victory` займёт 0.6–1.2 с главного
потока. Если кэш сброшен (см. 2.6), это заметный фриз в момент победы. Сам звук вступает с
опозданием. Компрессор и до 18 одновременных голосов в автобое x1.88 дешёвые. Дорог именно синтез.

---

## 3. Экспертиза извлечённого звука

### 3.1 MP3-спрайт `pcm21`

* Формат: MPEG-1 Layer III, **24 кГц, моно, 80 кбит/с**, LAVF 61.7, 43.25 с, 432 764 байт.
  Комментарий в коде (4019–4020): SpritePilot, CC0 1.0. Страница SpritePilot отдаёт оригиналы
  в WAV 48 кГц и MP3 192 кбит/с. Игра хранит копию, ужатую вдвое по частоте и битрейту.
* Спектр: 99.9 % энергии ниже 11.1 кГц, выше ничего нет. 26 % энергии всего спрайта ниже 150 Гц.
* Клиппинга нет, пик -1.5 дБFS. 31 звук нормализован на RMS ≈ -18…-20 дБFS. Это видно по
  повторяющемуся значению -18.2.
* Пауза между звуками 50 мс. У MP3 задержка энкодера 46 мс (start_time 0.046). Если WebView
  не учтёт её при декодировании, каждый звук сдвинется на 46 мс. Он захватит хвост соседа
  и потеряет свой конец. Для `arrow-hit` длиной 0.17 с это четверть звука.

Замеры по звукам (`scripts/analyze_sprite.py`, `analyze_dir.py`). «Слышно на телефоне» —
доля энергии в полосе 400–8000 Гц, которую воспроизводит динамик смартфона.
«Хвост» — уровень последних 20 мс относительно пика. Выше -40 дБ означает обрыв со щелчком.

| Звук | Длина | <150 Гц | Слышно на телефоне | >6 кГц | Хвост, дБ | Вывод |
|---|---|---|---|---|---|---|
| cannon | 1.70 | **97.7 %** | 0.2 % | 0 | -59 | на телефоне не слышно |
| explosion-big | 1.70 | **93.4 %** | 1.2 % | 0 | **-17** | не слышно, обрыв |
| fireball | 1.41 | **87.4 %** | 8 % | 1.3 | -36 | глухо, обрыв |
| steps-grass | 0.22 | **97 %** | 0.3 % | 0 | -46 | суббас вместо шороха травы |
| steps-sand / snow | 0.22 | 89 / 77 % | 9 / 20 % | 3 | **-25** | обрыв |
| ghost | 1.70 | 0 | 0.5 % | 0 | **-17** | вся энергия 150–400 Гц: гул, обрыв |
| curse | 1.70 | 68 % | 25 % | 3 | **-21** | обрыв |
| boss-roar (не используется) | 1.70 | 16 % | 18 % | 0 | **-22** | обрыв |
| buff | 1.41 | 0 | 44 % | **85 %** | -34 | шипение |
| magic-shield | 1.70 | 0 | 71 % | **99 %** | -68 | сплошной «песок» сверху |
| coin-bag | 1.03 | 0 | 22 % | **89 %** | -38 | шипит, тихий (-29 дБ RMS) |
| level-up | 1.70 | 0 | 76 % | 35 % | -32 | резкий, обрыв |
| sword-clash | 1.50 | 0 | 100 % | 0 | -53 | длинный звон 1.5 с на каждый удар |
| sword-swing, armor-hit, parry, shield-block | 0.2–0.8 | ≈0 | 70–99 % | 1–19 | ≤-60 | нормальные |

### 3.2 Синтез `northSound21`, `beastAudio22`, `wildsound22`

Все 42 звука отрендерены в `work/audio/extracted/synth/`. Средняя громкость -18…-24 LUFS,
пики -6…-10 дБFS, клиппинга нет. Хвосты у всех плавные (-80 дБ и ниже).
Проблема не в уровнях, а в тембре и спектре:

* Источник звука — синусы, FM-партиалы, резонансный шум, Karplus-Strong. На 24 кГц выше 12 кГц
  ничего нет. Ухо слышит «игрушечный синтезатор», а не мечи и пушки.
* Низ снова уходит туда, где телефон его не воспроизводит: `impact` 98 % ниже 150 Гц
  (1.3 % слышно), `shadow` 75 %, `cannon` 75 %, `defeat` 72 %, `rush` 72 %, `fire` 68 %,
  `death` 63 %, звери `quake` 60 %, `inferno` 54 %. Удар, который должен «ощущаться»,
  на динамике просто пропадает.
* Каждый вызов `audio21` получает случайный сдвиг тона всего ±1.3 % (шаги ±10 %). Вариантов
  нет, один и тот же буфер. Повторы утомляют.
* Ранние отражения и обратная связь в `build()` (задержки 449–1427 сэмплов) дают
  «металлическую» гребёнку на всём.
* `victory`/`defeat`: четыре ноты синусами с обертонами, D мажор / D минор. Звучит как
  дверной звонок, а не как фанфара.

### 3.3 `chime()`

Треугольник 420 Гц, громкость 0.043, пик -27 дБFS, -45 дБ RMS. Звучит при **каждом** нажатии
кнопки вне боя. Когда кнопка сама вызывает `chime(392,523)`, оба звука идут одновременно
(`chime_overlap_420+392_523.wav`). 420 Гц выше G#4 на 20 центов и не совпадает ни с одной
нотой других сигналов. Получается расстроенный аккорд. Звук идёт мимо компрессора и общей
шины, поэтому его громкость не связана с остальным звуком.

### 3.4 Почему «звучит отвратительно»: сводка

1. **Двойное озвучивание.** Каждое боевое событие — синтез плюс сэмпл другого тембра. Сэмпл
   (gain .23, RMS -20 дБ) на 8–10 дБ тише синтеза, поэтому слышен в основном синтез, а сэмпл
   добавляет грязь.
2. **Не для телефона.** Главная энергия ударов, пушек, взрывов, огня и шагов ниже 150 Гц.
   Динамик её не играет, психоакустических обертонов нет. На телефоне бой почти беззвучен,
   кроме шипящих магических звуков.
3. **Узкая полоса.** 24 кГц и MP3 80 кбит/с: нет воздуха и атаки.
4. **Щелчки.** 7 сэмплов обрезаны на 1.7 с или 0.22 с под звук. `sample21` останавливает
   их без затухания.
5. **Монотонность.** Один вариант на событие, почти без случайного тона. Шаг на карте
   звучит 5 раз в секунду весь путь. `sword-clash` звенит 1.5 с на каждом ударе.
6. **Интерфейс.** Голый треугольник 420 Гц, расстроенный относительно остальных сигналов.
   Один и тот же «бип» на всё.
7. **Нет музыки и нормального фона.** Тишину заполняют бипы. Фон рвётся при каждом диалоге.
8. **Нет микса.** Нет шин, нет приглушения, компрессор с порогом -10 дБ и ratio 8 «качает»
   при наложении в автобое, `chime` вообще вне микса.
9. **Нагрузка.** Синтез на главном потоке, сброс кэша после фона, фризы до секунды на телефоне.

---

## 4. Новый звуковой дизайн

### 4.1 Что уже собрано (не дублировать)

| Набор | Манифест | Событий | Файлов | Длина | Формат |
|---|---|---|---|---|---|
| Интерфейс, награды, карта | `work/audio-final/ui/manifest.json` | 47 (ui 16, reward 18, map 13) | 66 | 62.8 с | Ogg Vorbis моно 48 кГц ≈96 кбит/с, 0.85 МБ |
| Бой | `work/audio-final/battle/manifest.json` | 38 | 74 + m4a | 72.4 с | Opus 96 кбит/с, запасной AAC m4a, 0.95 МБ |
| Музыка | `work/audio-final/music/` | в работе | | | |
| Окружение | `work/audio-final/ambience/` | пока пусто | | | |

В каждом событии манифеста уже есть громкость, разброс тона, кулдаун и место вызова в коде
(`trigger` / `replaces`). Тональные стингеры UI выдержаны в ре дорийском, у боя в ре миноре
и ре мажоре. Поэтому сигналы не конфликтуют между собой.

### 4.2 Чего ещё не хватает

Сверка старых видов атак и зверей с боевым манифестом:

| Старый звук | Есть в battle-манифесте | Предложение (CC0 из `work/audio/packs/`) |
|---|---|---|
| `sword`, `strike` | `melee_swing` + `sword_clash` / `flesh_hit` / `armor_hit` | готово |
| `bow`, `crossbow`, `volley` | `bow_draw`, `bow_release` (арбалет на rate 0.8), `arrow_flight`, `arrow_impact` | `volley`: 3–4 `bow_release` со сдвигом 57 мс, как в старом коде |
| `cannon` | `cannon_fire`, `cannonball_impact` | готово |
| `fire`, `arcane`, `volleyMagic`, `poison`/`venom`, `cover`, `heal`, `holy` | `fireball_*`, `lightning_strike`, `ice_blizzard`, `poison`, `shield_up`, `heal`, `buff` | готово |
| `shadow` | `summon` (по заметке battle-агента) | готово |
| `drain`, `soul` | `ghost_undead` | готово |
| **`curse`** | нет | `sfx/oga_rpg_sound_pack/RPG Sound Pack/NPC/shade/shade1..15.wav` с rate 0.8 + `sfx/jaggedstone_magic/magical_4.ogg` |
| **`purge`** | нет | `sfx/jaggedstone_magic/magical_1_0.ogg`, `_3`, `_6_0` + `kenney_interface-sounds/Audio/glass_001..006.ogg` |
| **`throw`** (пращник) | нет | `sfx/oga_swishes/swishes/swish-1..4.wav` (лёгкие) + `kenney_impact-sounds/Audio/impactPunch_medium_000..004.ogg` |
| **`rush`** (натиск) | частично: `blunt_hit` | топот: `sfx/ezduzziteh_horse_trot/Trot.ogg` (нарезать) + `swish-5..13.wav` |
| **`gallop`** (конный герой) | нет; в UI есть `march_loop` | `Trot.ogg`, лучше найти CC0 галоп на freesound |
| **`quake`** (зверь) | нет | `sfx/oga_sfx_breaking_and_falling/bfh1_rock_breaking_01..03.ogg`, `bfh1_rock_falling_*` + `cannonball_impact` с rate 0.7 |
| **`rebirth`** (феникс) | нет | `summon` + `fireball_cast` |
| `boss`, `inferno`, `talon`, `miasma` | `roar_dragon`, `roar_gryphon`, `roar_hydra` | готово |
| шаг по дереву или броду | нет (`step_grass`, `step_snow`, `footstep_road`) | `kenney_impact-sounds/Audio/footstep_wood_000..004.ogg`, всплеск `sfx/oga_water-splash-slime-sfx/splash_01..04.ogg` |

Окружение (кандидаты, лицензии проверены, файлы в `work/audio/packs/ambient/`):

| Слой | Файл | Как использовать |
|---|---|---|
| день, луга и лес | `amb_morning_0.ogg` (идеальная петля, 48 кГц) | основная петля днём |
| птицы поверх | `birds-isaiah658_0.ogg` | нарезать 4–6 одиночных криков, случайно раз в 4–9 с |
| ветер, север и горы (y < 670) | `windy_ambiance_0.ogg` | петля, громкость по высоте, как `high` в старом коде |
| река и озёра | `VistulaShort_0.mp3` (5 мин) | вырезать петлю 20–30 с, громкость по `waterAt(x,y)` |
| ночь (`dusk`) | `crickets_1.mp3` (11 с, петля) | вместо «совиных» синтетических птиц |
| руины, болото, пещера | `dungeon_ambient_1_0.ogg` | петля для `ruin`/`marsh` |

### 4.3 Музыка

Скачаны CC0-треки, проверены по странице, перекодированы в `work/audio/proposed/music/`
(Opus 80 кбит/с, громкость -20 LUFS, истинный пик -1.5 дБ). Окончательный выбор делает
агент музыки в `work/audio-final/music/`.

| Состояние `music(state)` | Трек | Длина | Размер Opus | Петля |
|---|---|---|---|---|
| `menu` | RandomMind, The Bard's Tale (loop) | 57.7 с | 0.69 МБ | есть loop-версия |
| `map` | RandomMind, Exploration | 236 с | 2.8 МБ | конец затухает, петля с кроссфейдом |
| `map` (вариант) | RandomMind, King's Feast (loop) | 80.7 с | 1.0 МБ | loop-версия |
| `town` (замок, лазарет, аптека, отряд) | RandomMind, The Old Tower Inn (loop) | 50 с | 0.57 МБ | loop-версия |
| `battle` | RandomMind, Medieval: Battle | 79 с | 0.80 МБ | конец затухает, нужен кроссфейд |
| `battle` (вариант) | cynicmusic, Battle Theme A | — | 0.96 МБ | — |
| `battle_hard` | Emma_MA, Determined Pursuit (loop) | — | 1.0 МБ | бесшовная |
| `boss` | Juhani Junkala, Epic Boss Battle (бесшовная петля) | 123 с | 1.19 МБ | бесшовная |
| `prebattle` (брифинг, вторжение) | William Hector, Horde War Drums (130 BPM) | — | 0.15 МБ | петля |
| `victory` / `defeat` (стингер) | RandomMind, Victory / Defeat Theme, первые 7 с с затуханием | 7 с | 0.07 МБ | нет |
| экран итогов кампании | Victory / Defeat Theme целиком | 32 / 45 с | 0.33 / 0.44 МБ | нет |

Исходная громкость треков разная: от -6.8 LUFS (босс) до -22 LUFS (Exploration). Без
нормализации переход карта → бой был бы скачком на 15 дБ. Минимальный набор
(menu, map, town, battle, boss, два стингера) весит около 6.9 МБ.

### 4.4 Правила микширования

**Шины.** `master` → лимитер → выход. В `master` идут `music`, `ambient`, `sfx`, `ui`.
Стингеры (`category: stinger`, победа и поражение) идут в шину `sfx`, но приглушают `music`.

**Целевые уровни.** SFX в манифестах нормализованы по максимальной моментальной громкости:
UI -28…-20 LUFS, награды -19…-14, удары около -15…-14. Музыка -20 LUFS integrated,
окружение около -30 LUFS. По умолчанию музыка на 6–8 дБ тише ударов.

**Приглушение (ducking).**

| Что звучит | Что приглушается | Насколько | Атака / восстановление |
|---|---|---|---|
| событие с `duck_music: true` (UI-манифест), `category: stinger` | music и ambient | -6 дБ | 50 мс / длительность звука + 300 мс |
| `crit_hit`, `death_fall`, рёв босса | music | -3 дБ | 30 мс / 400 мс |
| открыт диалог | ambient | -6 дБ (а не обрыв, как сейчас) | 200 мс / 400 мс |
| бой | ambient карты | до тишины | 1 с |

**Вариации.** Мешок без повтора подряд («shuffle bag»). Разброс тона из манифеста
(`pitch_random` / `pitch_range`, обычно ±3…6 %). Тональные события имеют диапазон [1, 1]
и не транспонируются. Громкость ±1.5 дБ (`playback.volume_jitter_db` боевого манифеста).

**Кулдауны.** `cooldown_ms` из манифеста на событие (UI 35–150 мс, удары 40–60 мс,
стингеры 1–5 с). Если вызов пришёл раньше, он отбрасывается. Исключение: вызов с
`opts.delay` (запланированный звук боевой сцены) кулдаун не проверяет. Его время уже
расписано анимацией.

**Голоса.** Всего не больше 24. Одного события не больше 3 (`max_same_sound_voices`).
При переполнении вытесняется самый старый голос с наименьшим приоритетом. Приоритет:
0 стингеры, крит, ход → 1 удары, смерть → 2 замахи, касты → 3 шаги, полёт стрелы.
Звук с приоритетом 3 при полной загрузке не вытесняет никого, а пропускается.

**Враги.** Действия врагов играются через низкочастотный фильтр 9 кГц и тише на 1.5 дБ.
Так в бою слышно, кто бьёт.

**Автобой x1.88.** Громкость ×0.8, тон не выше +3 % (`playback.speed_x2`). Шаги
перемещения в автобое не играются, остаются только атака и попадание.

**Переходы музыки.** Кроссфейд 1.2 с. Карта запоминает позицию и после боя продолжает
с неё. Бой и босс начинаются сначала.

### 4.5 Настройки игрока

Хранятся отдельно от сохранения (правило 5 `docs/AGENTS.md`): ключ `zn_severa_settings_V`,
объект `SETTINGS`, создаёт агент меню. Менеджер читает только аудиополя и терпит их отсутствие.

| Поле | Тип | По умолчанию | Смысл |
|---|---|---|---|
| `master` | 0..1 | 0.8 | общая громкость |
| `music` | 0..1 | 0.6 | музыка |
| `sfx` | 0..1 | 0.9 | бой, награды, карта |
| `ambient` | 0..1 | 0.5 | фон |
| `ui` | 0..1 | 0.8 | интерфейс (если отдельного ползунка нет, берётся `sfx`) |
| `muted` | bool | false | быстрый mute. Для миграции: если `SETTINGS` ещё нет, взять старый `sound` из сохранения (`undefined` считать «включено») |
| `vibration` | bool | true | вибрация через `@capacitor/haptics` (уже в зависимостях), запасной вариант `navigator.vibrate` |

Громкость ползунка переводится в усиление по кривой `gain = v²`. Так середина ползунка
звучит как середина, а не почти как максимум.

---

## 5. Источники и лицензии

Все скачанные материалы — **CC0**. Лицензия проверена на странице каждого набора, подробности
в `work/audio/packs/LICENSES.md`.

| Источник | Что взято | Проверка |
|---|---|---|
| Kenney.nl | UI Audio, Interface Sounds, RPG Audio, Impact Sounds, Casino Audio, Music Jingles (6 архивов, 5.1 МБ) | на странице «CC0 License», `License.txt` в каждом архиве |
| OpenGameArt, rubberduck | 80 CC0 RPG SFX, 80 CC0 creature SFX, 75 CC0 breaking/falling/hit, 100 CC0 SFX, 40 CC0 water/splash/slime, 25 CC0 bang/firework | поле License(s): CC0 |
| OpenGameArt, другие авторы | RPG Sound Pack и Swishes (artisticdude), Tinysized SFX (Vehicle, есть `readme.txt` с CC0), Magic Spell SFX (JaggedStone), Battle at sea (Thimras, пушки), Horse Trotting, Chunky Explosion | поле License(s): CC0 |
| OpenGameArt, музыка | 8 треков RandomMind, Epic Boss Battle (Juhani Junkala), Determined Pursuit (Emma_MA), Battle Theme A (cynicmusic), Horde War Drums (William Hector) | поле License(s): CC0 |
| OpenGameArt, окружение | AMB Morning Sounds, Crickets, Ambient Bird Sounds, Windy ambient noise, Loopable Dungeon Ambience, Vistula river | поле License(s): CC0 |
| Sonniss GDC Bundle | **не скачан** | Royalty-free, без указания авторства, но не CC0. Нельзя распространять звуки как звуки, запрещено обучение ИИ. Архивы по десятку ГБ |
| Freesound | **не скачан** | CC0 смешан с CC-BY/CC-BY-NC, скачивание требует аккаунта. Брать вручную с фильтром CC0 и записывать ID в `LICENSES.md` |

Ловушки, которые обойдены: «Determined Pursuit» есть на OGA ещё и в ремиксе под GPL 3.0.
Скачан оригинал с CC0-страницы. «Battle Sound Effects» (CC-BY 3.0), «Spell sounds» (OGA-BY),
«Spell Sounds Starter Pack» (CC-BY-SA/GPL), «Battle Music» peastman (CC-BY) не брались.

---

## 6. План нового аудио-менеджера

### 6.1 Размещение в проекте

* Код: новый файл `src/js/audio/015-audio-manager.js`. Префикс 015 свободен и меньше любого
  вызывающего файла. По правилу 2 `AGENTS.md` вызовы `sfx()` из поздних файлов во время игры
  разрешены. Запуск разблокировки и чтение `SETTINGS` делать в `main/390-boot.js`.
* Манифесты: скопировать `work/audio-final/{ui,battle,music,ambience}/manifest.json` в
  `data/audio/*.json` и встроить меткой `__INLINE_JSON__('data/audio/ui.json')` и т. д.
* Звуковые файлы: `public/audio/{ui,battle,music,ambience}/`. Сборка копирует их как есть.
  В Capacitor страница грузится с `https://localhost`, и `fetch('audio/...')` работает.
* Удалить после переключения: `src/js/audio/050-synth.js` (синтез), из `080-samples-beasts.js`
  части `prepareSamples21`/`sample21`/`beastAudio22`/`wildsound22`, `100-sprite-data.js`,
  `data/audio/sfx-sprite.mp3` и `sfx-cues.json`, функцию `chime`. Около 750 строк и 423 КБ.
  На первом шаге проще оставить старые имена тонкими обёртками (6.4), чтобы не трогать
  десятки мест вызова.

### 6.2 Нормализация двух схем манифестов

У UI- и боевого манифестов разные имена полей. Менеджер приводит их к одной записи:

| Поле записи | UI-манифест | Battle-манифест |
|---|---|---|
| `files` | `variants` | `files` (`fallback_m4a` — запасной список) |
| `volume` | `volume` | `volume` |
| `pitch` | `pitch_random` | `pitch_range` |
| `cooldown` | `cooldown_ms` | `cooldown_ms` |
| `priority` | по категории: reward 0, ui 0, map 2 | `priority` |
| `bus` | `category === 'ui'` → `ui`, иначе `sfx` | `category === 'ui'` → `ui`, иначе `sfx` |
| `duck` | `duck_music` | `category === 'stinger'` |
| `loop` | `loop` (march, mill, mine) | нет |
| `hitOffset` | нет | `hit_offset_ms`: сдвиг удара внутри файла, чтобы совпасть с кадром попадания |

Имена событий в двух манифестах не пересекаются. Это нужно проверять при сборке
(предупреждение о дубликате). Ожидаемая схема музыки и окружения, если агенты музыки ещё
не определили свою:

```json
{ "states": { "map": { "files": ["map_exploration.ogg"], "fallback_m4a": ["map_exploration.m4a"],
                       "volume": 1, "loop": true, "loop_start": 0, "loop_end": null, "resume": true } } }
{ "beds":   { "day":   { "files": ["day_meadow.ogg"], "volume": 0.6, "loop": true } } }
```

### 6.3 Код менеджера (скелет)

```js
// src/js/audio/015-audio-manager.js
// Один AudioContext, шины, манифесты, лимиты. Внешний API: sfx, music, applyAudioSettings.
const AUDIO = (() => {
  const MANIFESTS = {
    ui: __INLINE_JSON__('data/audio/ui.json'),
    battle: __INLINE_JSON__('data/audio/battle.json'),
    music: __INLINE_JSON__('data/audio/music.json'),
    ambience: __INLINE_JSON__('data/audio/ambience.json'),
  };
  const MAX_VOICES = 24, MAX_SAME = 3, FADE = 0.012;
  const OGG = typeof Audio !== 'undefined' && !!new Audio().canPlayType('audio/ogg; codecs=opus');

  // 1. Нормализация событий (6.2)
  const EV = {};
  for (const group of ['ui', 'battle']) {
    const m = MANIFESTS[group];
    for (const [name, e] of Object.entries(m.events || {})) {
      const files = (!OGG && e.fallback_m4a) || e.variants || e.files || [];
      EV[name] = {
        group, files: files.map((f) => `audio/${group}/${f}`),
        volume: e.volume ?? 1, pitch: e.pitch_random || e.pitch_range || [1, 1],
        cooldown: e.cooldown_ms ?? 50, loop: !!e.loop,
        priority: e.priority ?? ({ reward: 0, ui: 0, map: 2 }[e.category] ?? 1),
        bus: e.category === 'ui' ? 'ui' : 'sfx',
        duck: !!e.duck_music || e.category === 'stinger',
        hitOffset: (e.hit_offset_ms || 0) / 1000,
      };
    }
  }

  // 2. Контекст и шины
  let ctx = null, bus = null, unlocked = false, hidden = false;
  let settings = { master: 0.8, music: 0.6, sfx: 0.9, ambient: 0.5, ui: 0.8, muted: false, vibration: true };
  function ensure() {
    if (ctx) return ctx;
    const C = window.AudioContext || window.webkitAudioContext;
    if (!C) return null;
    ctx = new C({ latencyHint: 'interactive' });
    const g = (to) => { const n = ctx.createGain(); n.connect(to); return n; };
    const limiter = ctx.createDynamicsCompressor();      // только страховка от перегруза
    limiter.threshold.value = -3; limiter.knee.value = 0; limiter.ratio.value = 20;
    limiter.attack.value = 0.002; limiter.release.value = 0.12;
    limiter.connect(ctx.destination);
    bus = { master: g(limiter) };
    bus.musicDuck = g(bus.master); bus.ambDuck = g(bus.master);
    bus.music = g(bus.musicDuck); bus.ambient = g(bus.ambDuck);
    bus.sfx = g(bus.master); bus.ui = g(bus.master);
    ctx.onstatechange = () => { if (ctx.state === 'interrupted') ctx.resume().catch(() => {}); }; // звонок на iOS
    applyAudioSettings(settings);
    return ctx;
  }

  // 3. Разблокировка по первому касанию. pointerup/touchend/click — жесты, которые
  //    разрешают звук и в Android WebView, и в WKWebView. pointerdown на iOS не подходит.
  function unlock() {
    if (!ensure()) return;
    if (ctx.state !== 'running') ctx.resume().catch(() => {});
    if (!unlocked) {
      const b = ctx.createBuffer(1, 1, ctx.sampleRate), s = ctx.createBufferSource();
      s.buffer = b; s.connect(ctx.destination); s.start();   // «пустой» звук завершает разблокировку на iOS
      unlocked = true;
      preload('ui');
    }
    if (pendingMusic) { const p = pendingMusic; pendingMusic = null; music(p.state, p.opts); }
  }
  for (const t of ['pointerup', 'touchend', 'click', 'keydown'])
    document.addEventListener(t, unlock, { capture: true, passive: true });

  // 4. Загрузка и декодирование
  const buffers = new Map(), loading = new Map();
  function load(url) {
    if (buffers.has(url)) return Promise.resolve(buffers.get(url));
    if (!loading.has(url)) loading.set(url, fetch(url).then((r) => r.arrayBuffer())
      .then((a) => new Promise((ok, no) => ctx.decodeAudioData(a, ok, no)))   // форма с колбэками для старого Safari
      .then((b) => { buffers.set(url, b); return b; })
      .catch(() => { loading.delete(url); return null; }));
    return loading.get(url);
  }
  function preload(group) {      // 'ui' при разблокировке, 'battle' при входе в бой
    if (!ensure()) return Promise.resolve();
    return Promise.all(Object.values(EV).filter((e) => e.group === group).flatMap((e) => e.files.map(load)));
  }

  // 5. Голоса, кулдауны, мешок вариантов
  const voices = [], lastAt = new Map(), bags = new Map();
  function pick(name, e) {
    let bag = bags.get(name);
    if (!bag || !bag.length) {
      bag = e.files.map((_, i) => i).sort(() => Math.random() - 0.5);
      const prev = bags.get(name + ':last');
      if (bag.length > 1 && bag[bag.length - 1] === prev) bag.unshift(bag.pop());
      bags.set(name, bag);
    }
    const i = bag.pop(); bags.set(name + ':last', i); return e.files[i];
  }
  function admit(name, e) {
    if (voices.filter((v) => v.name === name).length >= MAX_SAME) {
      kill(voices.find((v) => v.name === name)); }
    if (voices.length >= MAX_VOICES) {
      const victim = voices.filter((v) => v.priority >= e.priority).sort((a, b) => b.priority - a.priority || a.t - b.t)[0];
      if (!victim) return false;
      kill(victim);
    }
    return true;
  }
  function kill(v) {
    if (!v) return;
    const t = ctx.currentTime;
    v.gain.gain.setTargetAtTime(0, t, FADE / 3); try { v.src.stop(t + FADE); } catch (_) {}
    voices.splice(voices.indexOf(v), 1);
  }

  // 6. sfx(name, opts). opts: volume, delay (с), rate, pan (-1..1), enemy, fast, haptic
  function sfx(name, opts = {}) {
    const e = EV[name];
    if (!e || settings.muted || hidden || !ctx || !unlocked) return null;
    const now = ctx.currentTime;
    if (!opts.delay) {
      if (now - (lastAt.get(name) ?? -1) < e.cooldown / 1000) return null;
      lastAt.set(name, now);
    }
    const url = pick(name, e), buf = buffers.get(url);
    if (!buf) { load(url); return null; }          // звук ещё грузится: лучше промолчать, чем опоздать
    if (!admit(name, e)) return null;
    const src = ctx.createBufferSource(), gain = ctx.createGain();
    let tail = gain;
    src.buffer = buf; src.loop = e.loop;
    const [lo, hi] = e.pitch;
    let rate = (lo + Math.random() * (hi - lo)) * (opts.rate || 1);
    let vol = e.volume * (opts.volume ?? 1) * Math.pow(10, (Math.random() * 3 - 1.5) / 20);
    if (opts.fast) { vol *= 0.8; rate = Math.min(rate, 1.03); }
    if (opts.enemy) {
      const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 9000;
      gain.connect(f); tail = f; vol *= 0.84;
    }
    if (opts.pan && ctx.createStereoPanner) {
      const p = ctx.createStereoPanner(); p.pan.value = opts.pan; tail.connect(p); tail = p;
    }
    tail.connect(bus[e.bus]);
    src.playbackRate.value = rate; src.connect(gain);
    const t = now + Math.max(0, (opts.delay || 0) - e.hitOffset / rate);
    gain.gain.setValueAtTime(vol, t);
    src.start(t);
    const v = { name, src, gain, priority: e.priority, t };
    voices.push(v);
    src.onended = () => { const i = voices.indexOf(v); if (i >= 0) voices.splice(i, 1); src.disconnect(); gain.disconnect(); };
    if (e.duck) duck('music', -6, t, buf.duration / rate + 0.3);
    if (opts.haptic) haptic(opts.haptic);
    return { stop: () => kill(v) };
  }

  // 7. Приглушение
  function duck(which, db, at, dur) {
    const p = (which === 'music' ? bus.musicDuck : bus.ambDuck).gain, k = Math.pow(10, db / 20);
    p.cancelScheduledValues(at); p.setTargetAtTime(k, at, 0.02); p.setTargetAtTime(1, at + dur, 0.15);
    if (which === 'music') duck('ambient', db, at, dur);
  }

  // 8. Музыка: потоковое <audio> → MediaElementSource → шина music. В AudioBuffer музыку
  //    не декодировать: минута стерео 48 кГц float32 = 23 МБ.
  let current = null, pendingMusic = null;
  const positions = {};
  function music(state, opts = {}) {
    if (!unlocked) { pendingMusic = { state, opts }; return; }
    if (current && current.state === state) return;
    const fade = opts.fade ?? 1.2, t = ctx.currentTime;
    if (current) {
      const old = current; positions[old.state] = old.el.currentTime;
      old.gain.gain.setTargetAtTime(0, t, fade / 4);
      setTimeout(() => { old.el.pause(); old.node.disconnect(); }, fade * 1000 + 100);
      current = null;
    }
    const s = MANIFESTS.music.states && MANIFESTS.music.states[state];
    if (!s || state === 'none') return;
    const el = new Audio(`audio/music/${(!OGG && s.fallback_m4a ? s.fallback_m4a : s.files)[0]}`);
    el.loop = s.loop !== false; el.preload = 'auto';
    if (s.resume && positions[state]) el.currentTime = positions[state];
    const node = ctx.createMediaElementSource(el), gain = ctx.createGain();
    gain.gain.value = 0; node.connect(gain); gain.connect(bus.music);
    gain.gain.setTargetAtTime(s.volume ?? 1, t, fade / 4);
    el.play().catch(() => { current = null; pendingMusic = { state, opts }; });  // повторит unlock() при следующем касании
    current = { state, el, node, gain };
  }

  // 9. Окружение: те же <audio>-петли в шину ambient. ambience('day'|'night'|'river', level 0..1)
  //    Громкость реки задаёт карта через waterAt(x, y) не чаще 4 раз в секунду.

  // 10. Настройки
  function applyAudioSettings(s) {
    settings = { ...settings, ...(s || {}) };
    if (!ctx) return;
    const t = ctx.currentTime, sq = (x) => Math.max(0, Math.min(1, x)) ** 2;
    bus.master.gain.setTargetAtTime(settings.muted ? 0 : sq(settings.master), t, 0.03);
    bus.music.gain.setTargetAtTime(sq(settings.music), t, 0.03);
    bus.ambient.gain.setTargetAtTime(sq(settings.ambient), t, 0.03);
    bus.sfx.gain.setTargetAtTime(sq(settings.sfx), t, 0.03);
    bus.ui.gain.setTargetAtTime(sq(settings.ui ?? settings.sfx), t, 0.03);
  }

  // 11. Вибрация: Capacitor Haptics, запасной путь navigator.vibrate
  function haptic(kind) {
    if (!settings.vibration) return;
    const H = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.Haptics;
    const style = { light: 'LIGHT', medium: 'MEDIUM', heavy: 'HEAVY' }[kind] || 'LIGHT';
    if (H) H.impact({ style }).catch(() => {});
    else if (navigator.vibrate) navigator.vibrate({ light: 12, medium: 25, heavy: 45 }[kind] || 12);
  }

  // 12. Жизненный цикл: в фоне контекст приостанавливается, а не просто глохнет
  function setHidden(h) {
    hidden = h;
    if (!ctx) return;
    if (h) { voices.slice().forEach(kill); if (current) current.el.pause(); ctx.suspend().catch(() => {}); }
    else { ctx.resume().catch(() => {}); if (current) current.el.play().catch(() => {}); }
  }
  document.addEventListener('visibilitychange', () => setHidden(document.hidden));
  const App = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.App;
  if (App) { App.addListener('pause', () => setHidden(true)); App.addListener('resume', () => setHidden(false)); }

  function stopAll() { if (ctx) voices.slice().forEach(kill); }   // голоса SFX; музыку не трогает

  return { sfx, music, applyAudioSettings, preload, duck, haptic, unlock, stopAll };
})();
function sfx(name, opts) { return AUDIO.sfx(name, opts); }
function music(state, opts) { return AUDIO.music(state, opts); }
function applyAudioSettings(s) { return AUDIO.applyAudioSettings(s); }
```

Замечания к скелету:

* В `battle/380-ui.js:389` есть локальная переменная `sfx` (поле результата `resolve`). Внутри
  этой функции глобальный `sfx()` перекрыт. Там нужно вызывать `AUDIO.sfx(...)` или
  переименовать локальную переменную.
* По правилу 6 `AGENTS.md` до появления API вызовы пишутся как `window.sfx&&sfx('name')`.
  После подключения менеджера эти проверки можно убрать.
* `createMediaElementSource` требует, чтобы файл был с того же источника. В сборке это так
  (`public/audio`). Если игру откроют как `file://`, `fetch` не сработает. На этот случай
  в `load()` нужен запасной путь через `__INLINE_B64MAP__` или просто тишина.
* Петли музыки через `el.loop` в Chrome могут дать паузу в десятки миллисекунд. Для
  бесшовных треков (босс, Determined Pursuit, loop-версии RandomMind) делать два элемента
  и кроссфейд 80 мс за `loop_end - 0.1` с.

### 6.4 Подключение к коду игры

Шаг 1. Тонкие обёртки на месте старых имён. Это переключает весь звук за один коммит:

| Старое | Новое |
|---|---|
| `chime(420)` в перехватчике 9272 | `sfx('ui_tap')` |
| `chime(...)` в остальных местах | по `trigger` UI-манифеста: `ui_confirm`, `ui_drop_ok`, `equip_item`, `spend`, `new_day`, `ui_toggle_on/off`, `retreat`… |
| `audio21(kind, v, delay)` + `sample21(accents21[kind])` в `soundScene21` | одна таблица `kind → [события]`, например `bow → ['bow_release', 'arrow_flight']`, `sword → ['melee_swing']` |
| попадание в `soundScene21` | `flesh_hit` / `armor_hit` / `sword_clash` / `cannonball_impact` / `fireball_impact` с `delay: impact/d` |
| блок, гибель | `shield_block`, `death_fall` / `ghost_undead` |
| `audio22(kind)` | `roar_dragon`, `roar_gryphon`, `roar_hydra`, по таблице 4.2 |
| шаги в `march21` (каждые 191 мс) | `footstep_road` из UI-манифеста не чаще кулдауна 90 мс, или `march_loop` для конных ролей. Шаг не на каждый кадр анимации, а через шаг |
| `wildsound22(now, x, y)` | `ambience(bed, level)` раз в 250 мс. При диалоге `duck('ambient', -6)`, а не обрыв |
| `toggleSound()` | `SETTINGS.muted = !SETTINGS.muted; applyAudioSettings(SETTINGS)` |
| `quiet21()` | `AUDIO.stopAll()` (остановить голоса, музыку не трогать) |

Шаг 2. Новые события, которых раньше не было: промах (`miss_whoosh`), крит (`crit_hit` +
`haptic: 'medium'`), начало хода (`turn_start` / `turn_start_enemy`), начало боя
(`battle_start_horn`), окна (`ui_panel_open/close`), награды и лут, захват замка, вторжение,
ночь. Места вызова уже записаны в поле `trigger` UI-манифеста и `replaces` боевого.

Шаг 3. Музыка по экранам: `music('menu')` на заставке, `music('map')` в кампании,
`music('town')` в замке, отряде и аптеке, `music('battle')` или `music('boss')` в
`showBattle` (8882), стингер победы или поражения в `finish` и затем `music('map')`.

Шаг 4. Удалить синтез, спрайт и `chime` (6.1). Проверить `npm run smoke`: отпечаток
`stateSha1` не должен измениться, звук на логику не влияет.

### 6.5 Предзагрузка, память, размер

* При разблокировке грузятся только `ui` (66 файлов, 0.85 МБ). Бой (0.95 МБ) догружается
  при открытии брифинга или первого боя (`preload('battle')`). Декодирование идёт в фоне
  браузера и не блокирует главный поток, в отличие от нынешнего синтеза.
* Если декодировать всё, SFX займут около 26 МБ (135 с моно при 48 кГц). Сейчас синтез и
  спрайт занимают около 18 МБ. Чтобы уложиться в 18–20 МБ: длинные разовые звуки (> 2 с:
  стингеры, `castle_captured`, `invasion_horn`) декодировать по требованию и выгружать
  после проигрывания.
* Музыка играется потоком и почти не занимает памяти.
* Размер APK: SFX около 1.8 МБ, музыка 6.9–9.7 МБ, окружение около 1–2 МБ после нарезки.
  Взамен уходят 0.42 МБ спрайта и код синтеза.
* Формат: Opus в Ogg для Android WebView. Для iOS у боевых звуков есть m4a. У UI-набора
  только Vorbis. Если понадобится iOS, нужно сделать m4a и для него.

### 6.6 Проверка

1. Прослушать на телефоне через динамик, а не в наушниках. Удары и пушки должны быть
   слышны, музыка не должна заглушать удары.
2. Автобой x1.88 на 2–3 минуты. Не должно быть перегруза, щелчков и пропадания стингера победы.
3. Свернуть приложение во время боя и вернуться. Звук продолжается без фризов,
   контекст в фоне находится в `suspended`.
4. Старое сохранение без поля `sound` должно запускаться со звуком.
5. Открыть и закрыть 10 диалогов подряд на карте. Фон приглушается, но не рвётся.
6. Ползунки громкости меняют звук сразу, без щелчков.
