@echo off
setlocal
cd /d "%~dp0..\.."
docker compose up -d db minio || goto fail
docker compose build etl || goto fail
docker compose run --rm etl || goto fail
start "" "%CD%\output\dashboard.html"
echo Thanh cong. Dung dich vu bang docker compose down
pause
exit /b 0
:fail
echo Kiem tra Docker Desktop, ket noi mang va output\run.log
pause
exit /b 1

