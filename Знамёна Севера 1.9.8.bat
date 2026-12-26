@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "GODOT=D:\Program Files (x86)\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe"
if not exist "%GODOT%" set "GODOT=%USERPROFILE%\ZnamenaTools\godot\godot.exe"
if not exist "%GODOT%" goto none
start "" "%GODOT%" --path . --resolution 440x948
exit /b
:none
echo Godot не найден. Проверьте путь к редактору.
pause
