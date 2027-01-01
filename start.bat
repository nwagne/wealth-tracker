@echo off
cd /d "%~dp0"
docker info >nul 2>&1
if not errorlevel 1 goto db
echo Starte Docker Desktop ...
start "" "%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
set /a tries=0
:wait
ping -n 4 127.0.0.1 >nul
docker info >nul 2>&1
if not errorlevel 1 goto db
set /a tries+=1
if %tries% lss 60 goto wait
echo Docker laeuft nicht. Bitte Docker Desktop manuell starten.
pause
exit /b 1
:db
docker compose up -d
if errorlevel 1 goto fail
:dbwait
ping -n 3 127.0.0.1 >nul
docker compose exec -T db pg_isready -U wealth >nul 2>&1
if errorlevel 1 goto dbwait
cd backend
.venv\Scripts\python.exe -m alembic upgrade head
if errorlevel 1 goto fail
start "Wealth Tracker API" /min cmd /k .venv\Scripts\python.exe -m uvicorn wealth_tracker.api.main:app
cd ..\frontend
start "Wealth Tracker Web" /min cmd /k npm run dev -- --open --strictPort
exit /b 0
:fail
echo Start fehlgeschlagen, siehe Meldung oben.
pause
exit /b 1
