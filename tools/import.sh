#!/bin/bash
# bash tools/import.sh: после ui.py, land.py, fields.py. Без этого Godot показывает старые картинки
cd "$(dirname "$0")/.."; timeout 100 "/d/Program Files (x86)/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe" --headless --path . --import 2>&1 | grep -i "error"
