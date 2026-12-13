@echo off
echo Installing PyInstaller...
py -m pip install --upgrade pyinstaller
echo Building...
py -m PyInstaller --onefile --noconsole --name CrosshairStudio --icon icon.ico --add-data "icon.ico;." crosshair_studio.py
echo.
echo Done! Your app is at dist\CrosshairStudio.exe
pause
