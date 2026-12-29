#!/bin/bash
# bash tools/run.sh [аргументы игре]: запуск без окна и всегда без звука (проверки не должны шуметь), лишние строки движка убраны
cd "$(dirname "$0")/.."; timeout "${T:-60}" "/d/Program Files (x86)/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe" --audio-driver Dummy ${GD---headless} --path . -- "$@" 2>&1 | grep -v "^WARNING: A Thread\|Please call wait\|BUG: Unref\|RID alloc\|Pages in use\|^Godot Engine\|^$\|ObjectDB"
