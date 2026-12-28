@echo off
setlocal DisableDelayedExpansion
set "PYTHONUTF8=1"
set "APP=%~dp0minotaurus.py"
if not exist "%APP%" (
    echo Extract the entire ZIP. Keep minotaurus.py next to run.bat.
    goto failed
)

if exist "%~dp0runtime\bin\python.exe" (
    set "BIN=%~dp0runtime\bin"
    set "PYTHONHOME="
    set "PYTHONPATH="
    set "PYTHONNOUSERSITE=1"
    set "MINOTAURUS_SOFTWARE=1"
    goto launch
)

if not defined MSYS2_ROOT set "MSYS2_ROOT=C:\msys64"
set "BIN=%MSYS2_ROOT%\ucrt64\bin"
set "PATH=%BIN%;%PATH%"
if not "%~1"=="" goto cli

set "MINOTAURUS_SOFTWARE=1"
if not exist "%BIN%\python.exe" goto setup
"%BIN%\python.exe" -c "import sys, gi; gi.require_version('Gtk','3.0'); gi.require_foreign('cairo'); from gi.repository import Gtk, Pango; sys.exit(sys.version_info < (3,10))" 2>nul
if not errorlevel 1 goto launch

:setup
if defined MINOTAURUS_HIDDEN exit /b 1
if not exist "%MSYS2_ROOT%\usr\bin\bash.exe" (
    echo For the GUI, install MSYS2 x86_64 from https://www.msys2.org/
    echo Install to "%MSYS2_ROOT%", then open run.bat again.
    goto failed
)
echo The GUI needs Python, GTK 3 and PyGObject from MSYS2.
choice /C YN /M "Install packages with pacman?"
if not "%errorlevel%"=="1" exit /b 1
set "MSYSTEM=UCRT64"
"%MSYS2_ROOT%\usr\bin\bash.exe" -lc "pacman -S --needed mingw-w64-ucrt-x86_64-python mingw-w64-ucrt-x86_64-gtk3 mingw-w64-ucrt-x86_64-python-gobject mingw-w64-ucrt-x86_64-python-cairo"
if errorlevel 1 goto failed
goto launch

:cli
if exist "%BIN%\python.exe" goto launch
py -3 -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 (
    py -3 "%APP%" %*
    goto done
)
python -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if errorlevel 1 (
    echo Install Python 3.10 or later from https://www.python.org/downloads/windows/
    exit /b 1
)
python "%APP%" %*
goto done

:launch
"%BIN%\python.exe" "%APP%" %*
:done
if not errorlevel 1 exit /b 0
:failed
if not defined MINOTAURUS_HIDDEN if "%~1"=="" pause
exit /b 1
