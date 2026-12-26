#!/bin/bash
# bash tools/check.sh файл.gd...: ошибки разбора каждого скрипта
cd "$(dirname "$0")/.."; for f in "$@"; do timeout 40 "/d/Program Files (x86)/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe" --headless --path . --check-only --script res://scripts/$f 2>&1 | grep -A1 "Parse Error" | grep -v "^--\|Identifier not found: \(D\|S\|Snd\)$" | paste - - | grep "/$f\|SCRIPT" | sort -u | head -${N:-25} & done; wait
