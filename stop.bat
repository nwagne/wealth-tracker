@echo off
cd /d "%~dp0"
taskkill /fi "WINDOWTITLE eq Wealth Tracker*" /t /f
docker compose stop
pause
