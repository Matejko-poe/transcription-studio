@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ============================================================
echo   POPRAWA JAKOSCI AUDIO (offline)
echo ============================================================
echo Przeciagnij plik audio na ten .bat (albo dwuklik i wskaz plik).
echo Wynik: plik ".oczyszczone.wav" obok oryginalu - do odsluchania
echo i do wgrania w dowolny silnik transkrypcji.
echo.

if not exist ".venv\Scripts\python.exe" (
    echo BLAD: brak srodowiska .venv. Uruchom najpierw raz 'transkrybuj.bat'.
    pause & exit /b 1
)
".venv\Scripts\python.exe" -c "import imageio_ffmpeg" 2>nul || ".venv\Scripts\python.exe" -m pip install imageio-ffmpeg

".venv\Scripts\python.exe" popraw_audio.py %*

endlocal
