# Окружение для сборки «Знамёна Севера». Использование:  source env.sh
# Полный JDK 21 (Temurin): в системном openjdk-21 нет javac, а Gradle он нужен
export JAVA_HOME="$HOME/Android/jdk/current"
export ANDROID_HOME="$HOME/Android/Sdk"
export ANDROID_SDK_ROOT="$ANDROID_HOME"
# build-tools 36.0.0 — версия по умолчанию для AGP 9.4 (Gradle сам её подтягивает)
export PATH="$JAVA_HOME/bin:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/build-tools/36.0.0:$PATH"
# Статический ffmpeg из npm-пакета ffmpeg-static
SEVERA_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
export FFMPEG="$SEVERA_ROOT/node_modules/ffmpeg-static/ffmpeg"
alias ffmpeg="\"$FFMPEG\""
