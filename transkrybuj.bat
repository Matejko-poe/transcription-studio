@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ============================================================
echo   AUTOMATYCZNA TRANSKRYPCJA (offline, polski)
echo ============================================================
echo.
echo Mozesz przeciagnac plik .m4a na ten plik .bat,
echo albo uruchomic go dwuklikiem (pojawi sie okno wyboru pliku).
echo.

REM --- Znajdz DZIALAJACEGO Pythona (3.11/3.12/3.10). Pomija zepsute wpisy. ---
set "PYCMD="
call :findpy "py -3.11"
call :findpy "py -3.12"
call :findpy "py -3.10"
call :findpy "python"
call :findpy "py -3"
if not defined PYCMD (
    echo BLAD: Nie znaleziono dzialajacego Pythona 3.10-3.12.
    echo Zainstaluj Python 3.11 z https://www.python.org/downloads/
    echo Podczas instalacji zaznacz "Add Python to PATH".
    pause
    exit /b 1
)
echo Uzywam interpretera: %PYCMD%
echo.

REM --- Utworz srodowisko i zainstaluj biblioteki przy pierwszym uruchomieniu ---
if not exist ".venv\Scripts\python.exe" (
    echo Pierwsze uruchomienie: przygotowuje srodowisko...
    %PYCMD% -m venv .venv
    if not exist ".venv\Scripts\python.exe" ( echo BLAD tworzenia srodowiska. & pause & exit /b 1 )
    echo Instaluje faster-whisper ^(jednorazowo, wymaga internetu^)...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install faster-whisper
    if errorlevel 1 ( echo BLAD instalacji faster-whisper. & pause & exit /b 1 )
    echo Instaluje biblioteki CUDA dla GPU NVIDIA ^(cuBLAS + cuDNN^)...
    ".venv\Scripts\python.exe" -m pip install nvidia-cublas-cu12 nvidia-cudnn-cu12
    if errorlevel 1 ( echo Ostrzezenie: nie zainstalowano bibliotek CUDA - zadziala na CPU. )
)

REM --- Uruchom transkrypcje (plik przekazany jako argument, jesli byl) ---
".venv\Scripts\python.exe" transkrybuj.py %*

endlocal
exit /b 0

REM ================= podprogram: sprawdz czy kandydat dziala =================
:findpy
if defined PYCMD exit /b
cmd /c %~1 -c "import sys" >nul 2>nul
if not errorlevel 1 set "PYCMD=%~1"
exit /b
