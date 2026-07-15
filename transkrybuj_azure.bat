@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ============================================================
echo   TRANSKRYPCJA PRZEZ AZURE (MAI-Transcribe-1.5)
echo ============================================================
echo   UWAGA: ten tryb WYSYLA nagranie do chmury Microsoft (Azure).
echo   Do pracy w pelni offline uzyj 'transkrybuj.bat'.
echo.

REM Wymaga srodowiska .venv utworzonego przez 'transkrybuj.bat'
if not exist ".venv\Scripts\python.exe" (
    echo BLAD: brak srodowiska .venv.
    echo Uruchom najpierw raz 'transkrybuj.bat' (utworzy srodowisko),
    echo albo zainstaluj recznie: .venv\Scripts\python -m pip install httpx av
    pause
    exit /b 1
)

REM httpx bywa juz zainstalowane (zaleznosc faster-whisper); dla pewnosci:
".venv\Scripts\python.exe" -c "import httpx" 2>nul || ".venv\Scripts\python.exe" -m pip install httpx

".venv\Scripts\python.exe" transkrybuj_azure.py %*

endlocal
