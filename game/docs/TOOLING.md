# Инструменты сборки и тестирования «Знамёна Севера»

Игра — это один `game/index.html` (canvas 2D + WebAudio) и картинки `*.webp`.
Версия 5.22 была самодельной обёрткой WebView. С версии 6.0.0 обёртку делает
[Capacitor](https://capacitorjs.com/): он сам генерирует Android-проект, кладёт
веб-файлы в APK и даёт нативные плагины (вибрация, кнопка «Назад», хранилище).

## Что установлено и где

| Инструмент | Где лежит | Зачем |
|---|---|---|
| Android SDK command-line tools 24.0 | `~/Android/Sdk/cmdline-tools/latest` | `sdkmanager`, установка остальных пакетов SDK |
| platform-tools 37.0.3 | `~/Android/Sdk/platform-tools` | `adb`: установка APK на телефон, логи |
| platform android-37.0 | `~/Android/Sdk/platforms/android-37.0` | compileSdk/targetSdk 37, его требует Capacitor 9 |
| build-tools 36.0.0 | `~/Android/Sdk/build-tools/36.0.0` | `aapt2`, `apksigner`, `zipalign`; эту версию по умолчанию берёт AGP 9.4 |
| JDK 21 (Eclipse Temurin 21.0.13.1) | `~/Android/jdk/current` (симлинк на `jdk-21.0.13.1+2`) | системный `openjdk-21` — только JRE, без `javac`, а Gradle нужен компилятор |
| Gradle 9.8.2 + кэш зависимостей | `~/.gradle` | скачивается сам через `android/gradlew` |
| Node-пакеты | `node_modules/` (в git не попадают) | см. ниже |
| ffmpeg 7.0.2 (статическая сборка johnvansickle) | `node_modules/ffmpeg-static/ffmpeg` | конвертация звука в ogg/opus и m4a/aac |
| Google Chrome (системный) | `/usr/bin/google-chrome` | браузер для Playwright, отдельный Chromium не скачивали |

Node-пакеты (`package.json`):

* `@capacitor/core`, `@capacitor/android`, `@capacitor/cli` 9.x — сама обёртка.
* `@capacitor/app` — кнопка «Назад», пауза/возврат приложения.
* `@capacitor/haptics` — вибрация.
* `@capacitor/status-bar` — управление статус-баром.
* `@capacitor/splash-screen` — экран запуска (сейчас скрывается сразу).
* `@capacitor/preferences` — надёжное хранилище ключ-значение (SharedPreferences), не теряется при очистке кэша WebView.
* `playwright` — управление браузером для скриншотов и автотестов.
* `ffmpeg-static` — готовый бинарник ffmpeg.

## Переменные окружения

```bash
cd ~/Documents/severa
source env.sh
```

`env.sh` задаёт `JAVA_HOME`, `ANDROID_HOME`, `ANDROID_SDK_ROOT`, `FFMPEG` и добавляет
в `PATH` `sdkmanager`, `adb`, `aapt2`, `apksigner`, `javac`. `~/.bashrc` не трогали.
npm-скрипт `android:apk` подключает `env.sh` сам.

## Структура проекта

```
game/                исходники игры (index.html, atlas.webp, valley.webp, fields/)
scripts/build.mjs    сборка: копирует game/ в dist/
scripts/screenshot.mjs  скриншот в мобильном вьюпорте + сбор ошибок консоли
dist/                результат сборки, webDir для Capacitor (в git не хранится)
capacitor.config.json   appId games.severa.campaign, имя «Знамёна Севера»
android/             нативный проект (генерирован `cap add android`, правки ниже)
env.sh               переменные окружения
work/shots/          скриншоты (в git не хранятся)
original/            оригинальный APK 5.22
```

## Команды

```bash
npm install              # один раз после клонирования
npm run build            # game/ -> dist/
npm run shot             # скриншот dist/ в work/shots/shot-<время>.png
npm run android:sync     # build + cap sync android (копирует dist/ в APK-проект, обновляет плагины)
npm run android:apk      # sync + ./gradlew assembleDebug
npm run ffmpeg --silent  # напечатать путь к ffmpeg
```

Готовый отладочный APK:
`android/app/build/outputs/apk/debug/app-debug.apk`

Установка на телефон (включить «Отладку по USB» в параметрах разработчика):

```bash
source env.sh
adb devices
adb install -r android/app/build/outputs/apk/debug/app-debug.apk
adb logcat | grep -iE 'Capacitor|chromium|Console'
```

Отладка WebView: debug-сборка разрешает удалённую отладку.
Плагины видны как `window.Capacitor.Plugins.*` (нативная часть сама внедряет JS-обёртки). Откройте в Chrome на ПК
`chrome://inspect`, телефон подключён по USB. Видны консоль, сеть, профайлер.

Gradle по умолчанию оставляет фоновый демон (~1 ГБ ОЗУ). Остановить его:
`(cd android && ./gradlew --stop)`.

### Скриншоты

```bash
npm run shot                                  # 412x915, тач, ожидание 3 с
npm run shot -- --dir=game --out=menu.png     # раздавать game/ вместо dist/
npm run shot -- --wait=6000 --tap=206,800     # тапнуть в точку (CSS-пиксели), потом ждать
npm run shot -- --headed                      # с видимым окном
```

Скрипт поднимает свой HTTP-сервер на случайном порту, открывает страницу в
системном Chrome (`channel: 'chrome'`) с `isMobile`, `hasTouch`,
`deviceScaleFactor 2.625` (PNG получается 1082x2402), ждёт, сохраняет PNG и печатает
ошибки консоли, `pageerror`, неудачные запросы и ответы 4xx/5xx. Если ошибки
есть, код выхода 1, это удобно для автопроверок. Запрос `favicon.ico` браузер
делает сам, его 404 игнорируется.

Почему системный Chrome: `npx playwright install chromium` скачал бы ещё ~300 МБ.
Если Chrome обновится и Playwright с ним не заработает, тогда можно поставить
свой браузер: `npx playwright install chromium` и убрать `channel: 'chrome'`
в `scripts/screenshot.mjs`.

### Звук (ffmpeg)

```bash
source env.sh
# Opus в OGG: лучший размер, Chrome/Android WebView играют без проблем
"$FFMPEG" -i in.wav -c:a libopus -b:a 64k out.ogg
# AAC в M4A: запасной формат (нужен, если когда-то будет iOS/Safari)
"$FFMPEG" -i in.wav -c:a aac -b:a 96k out.m4a
# Vorbis в OGG, если нужен старый формат
"$FFMPEG" -i in.wav -c:a libvorbis -q:a 4 out.ogg
# короткий SFX: моно, обрезать тишину в начале
"$FFMPEG" -i in.wav -ac 1 -af silenceremove=start_periods=1:start_threshold=-50dB -c:a libopus -b:a 48k sfx.ogg
```

Проверено: libopus, libvorbis и aac в этой сборке есть.

## Что изменено в сгенерированном Android-проекте

* `android/app/build.gradle`: `versionCode 600`, `versionName "6.0.0"`.
  У оригинала 5.22 `versionCode 28`, новая версия выше.
* `AndroidManifest.xml`: `android:screenOrientation="portrait"` (как в 5.22).
* `MainActivity.java`: полноэкранный immersive-режим. Статус-бар и навигация
  скрыты и появляются по свайпу от края. Режим возвращается при возврате фокуса.
  Отрисовка заходит под вырез камеры (`shortEdges`), поэтому в CSS нужны
  `env(safe-area-inset-*)` (в `index.html` уже стоит `viewport-fit=cover`).
* `gradle-wrapper.properties`: дистрибутив `-bin` вместо `-all` (меньше на ~150 МБ).

Если удалить папку `android/` и выполнить `npx cap add android` заново, эти
правки придётся повторить.

## Плагины из игры без бандлера

Внутри APK Capacitor сам внедряет `window.Capacitor`, поэтому плагины
доступны без `import` (проверять на устройстве, в браузере их нет):

```js
const P = window.Capacitor?.Plugins;
P?.Haptics?.impact({ style: 'MEDIUM' });
P?.App?.addListener('backButton', () => { /* открыть меню или выйти */ });
P?.Preferences?.set({ key: 'save', value: JSON.stringify(state) });
```

Без своего обработчика `backButton` Capacitor делает «назад» в истории WebView,
а если истории нет, закрывает приложение.

## Известные ограничения

* **Подпись.** Debug-APK подписан отладочным ключом
  (`~/.android/debug.keystore`). Поверх установленной 5.22 он не встанет, нужно
  сначала удалить старую версию (сохранения в WebView при этом пропадут). Чтобы
  обновлять 5.22 «поверх», нужен оригинальный ключ, которым подписан
  `original/Severa-5.22.apk`. Release-сборка: `./gradlew assembleRelease` или
  `bundleRelease` с `signingConfigs` в `app/build.gradle`.
* **Иконка и сплэш** пока стандартные от Capacitor. Заменить можно пакетом
  `@capacitor/assets` (`npx @capacitor/assets generate --android`, исходники
  кладутся в `assets/`: `icon-only.png` 1024x1024, `splash.png` 2732x2732)
  или вручную в `android/app/src/main/res/mipmap-*`. В `game/icon.png` есть
  иконка 160x160, но для лаунчера она мелковата.
* Capacitor 9 требует compileSdk 37 и Java 21, поэтому стоит android-37, а не 35/36.
  minSdk 26 (Android 8.0), как у 5.22.

## GUI-программы (не установлены, ставить по желанию)

Пиксель-арт:
* **LibreSprite** — бесплатный форк старого Aseprite, AppImage или Flatpak.
* **Aseprite** — платный (около $20), удобнее, слои, анимация, экспорт спрайт-листов.
  Исходники открыты, собрать самому можно бесплатно.
* Для быстрых правок подойдут Pixelorama (бесплатный, Godot) и GIMP.

Звук:
* **Audacity** — запись, обрезка, нормализация, экспорт в WAV/OGG.
* **sfxr / jsfxr** (sfxr.me) — генератор 8-битных эффектов прямо в браузере.
* **ChipTone** (sfbgames.itch.io/chiptone) — более гибкий генератор SFX в браузере.
* Итоговые файлы потом пережимать через ffmpeg командами выше.

## Объём на диске (декабрь 2026)

* `~/Android/Sdk` — около 500 МБ
* `~/Android/jdk` — 346 МБ
* `~/.gradle` — около 800 МБ (кэш, можно чистить: `rm -rf ~/.gradle/caches`)
* `node_modules` — 133 МБ (из них ffmpeg 80 МБ)
* `android/` с результатами сборки — около 70 МБ

## Восстановление с нуля

```bash
# SDK
mkdir -p ~/Android/Sdk/cmdline-tools && cd /tmp
curl -LO https://dl.google.com/android/repository/commandlinetools-linux-17093898_latest.zip
unzip commandlinetools-linux-17093898_latest.zip -d ~/Android/Sdk/cmdline-tools
mv ~/Android/Sdk/cmdline-tools/cmdline-tools ~/Android/Sdk/cmdline-tools/latest
export ANDROID_HOME=~/Android/Sdk
yes | $ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager --licenses
$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager "platform-tools" "platforms;android-37.0" "build-tools;36.0.0"
# JDK 21 (Temurin), sha256 проверять по api.adoptium.net
mkdir -p ~/Android/jdk && tar xzf OpenJDK21U-jdk_x64_linux_hotspot_21.0.13.1_2.tar.gz -C ~/Android/jdk
ln -sfn jdk-21.0.13.1+2 ~/Android/jdk/current
# проект
cd ~/Documents/severa && npm install && npm run android:apk
```
