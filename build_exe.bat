@echo off
rem ------------------------------------------------------------------
rem  Builds SafeVault.exe (with the SafeVault icon) on Windows.
rem  Double-click this file. Needs Python installed ("Add to PATH").
rem  Keep it in the same folder as safevault_ui.py, password_manager.py
rem  and safevault.ico.
rem
rem  MODE:  --onefile  = a single SafeVault.exe (easy to copy, starts in a few seconds)
rem         --onedir   = a folder with SafeVault.exe inside (starts faster)
rem ------------------------------------------------------------------
set MODE=--onefile

cd /d "%~dp0"
echo Installing build tools...
python -m pip install --upgrade pip pyinstaller PySide6 cryptography
if errorlevel 1 goto :fail

echo.
echo Building SafeVault...
python -m PyInstaller --noconfirm --clean %MODE% --windowed --name SafeVault --icon "safevault.ico" --hidden-import PySide6.QtSvg safevault_ui.py
if errorlevel 1 goto :fail

echo.
if "%MODE%"=="--onedir" (
    echo Done!  Your app is in:  dist\SafeVault\SafeVault.exe
) else (
    echo Done!  Your app is:  dist\SafeVault.exe
)
echo.
echo Tip: run it, then right-click its taskbar icon and choose "Pin to taskbar".
pause
exit /b 0

:fail
echo.
echo Something went wrong. Read the messages above.
pause
exit /b 1
