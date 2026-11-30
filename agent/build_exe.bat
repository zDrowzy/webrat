@echo off
pip install -r requirements.txt pyinstaller
pyinstaller --onefile --noconsole --name syshelper agent.py
echo Listo: dist\syshelper.exe
