@echo off
setlocal
cd /d "%~dp0..\.."
set "DC=docker compose -f compose.yaml -f compose.full.yaml -f compose.cdc.yaml"
%DC% up -d connect || goto error
%DC% run --rm full python ops/register_debezium.py || goto error
pause
exit /b 0
:error
echo Run CHAY_FULL.cmd first and check Docker logs.
pause
exit /b 1

