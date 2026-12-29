#!/bin/bash
# bash tools/apk.sh: собирает «../Знамёна Севера <версия>.apk». Инструменты лежат в папке ZnamenaTools пользователя (движок, шаблоны, Java, Android SDK, ключ)
cd "$(dirname "$0")/.."; Z="$(cygpath -m "$USERPROFILE")/ZnamenaTools"; O=$Z/out.apk; rm -f $O
"$Z/godot/godot.exe" --headless --path . --export-release Android $O 2>&1 | grep -i "error\|warn\|fail" | grep -v "Thread\|Unref\|RID\|ObjectDB\|Pages" | head -20
[ -f $O ] || { echo "APK не собрался"; exit 1; }
export JAVA_HOME="$Z/jdk/jdk-17.0.21.1+2"; "$JAVA_HOME/bin/java.exe" -jar $Z/Sdk/build-tools/36.1.0/lib/apksigner.jar verify --verbose $O | head -6
$Z/Sdk/build-tools/36.1.0/aapt.exe dump badging $O | grep -a "^package\|sdkVersion\|targetSdk\|native-code\|application-label:\|uses-permission"
V="$(sed -n 's/^config\/version="\(.*\)".*/\1/p' project.godot)"; [ -n "$V" ] || { echo "не нашёл номер версии"; exit 1; }
cp $O "../Знамёна Севера $V.apk"; ls -la "../Знамёна Севера $V.apk"
