@echo off
setlocal
cd /d "%~dp0..\.."
if not exist ".venv\Scripts\python.exe" (
  where py >nul 2>&1
  if errorlevel 1 (
    python -m venv .venv
  ) else (
    py -3 -m venv .venv
  )
)
if not exist ".venv\Scripts\python.exe" goto fail
.venv\Scripts\python.exe -m pip install duckdb==1.5.6 || goto fail
.venv\Scripts\python.exe run.py --days 3 || goto fail
start "" "%CD%\output\dashboard.html"
pause
exit /b 0
:fail
echo Kiem tra Python 3.12, ket noi mang va output\run.log
pause
exit /b 1

