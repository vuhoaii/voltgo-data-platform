@echo off
cd /d "%~dp0..\.."
docker compose -f compose.yaml -f compose.full.yaml -f compose.cdc.yaml down
pause

