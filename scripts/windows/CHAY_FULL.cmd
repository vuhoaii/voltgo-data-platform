@echo off
setlocal
cd /d "%~dp0..\.."
set "DC=docker compose -f compose.yaml -f compose.full.yaml"
%DC% config -q || goto error
%DC% up -d db minio mqtt kafka || goto error
%DC% build full || goto error
%DC% run --rm full || goto error
start "" "%CD%\output\dashboard.html"
start "" "%CD%\output\finance.html"
echo SUCCESS. Mo output de xem cac bao cao. Chay BAT_DIEU_PHOI.cmd neu muon bat lich.
pause
exit /b 0
:error
echo Kiem tra Docker Desktop, ket noi mang, RAM, output\run.log va log phia tren.
pause
exit /b 1

