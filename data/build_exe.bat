@echo off
echo Building Dota2TimerSuite.exe...
python -m PyInstaller --onefile --windowed --name Dota2TimerSuite --add-data "src;src" --add-data "data;data" --add-data "sounds;sounds" src/main.py
echo Done.
pause