@echo off
setlocal
cd /d "%~dp0..\.."
docker compose -f compose.yaml -f compose.full.yaml up -d --build airflow metrics prometheus grafana || goto error
echo Services are starting. Airflow http://localhost:18081 - Grafana http://localhost:13000
echo See README.md for demo logins. Airflow can automatically run the latest daily job.
pause
exit /b 0
:error
echo Docker reported an error. Check logs above.
pause
exit /b 1

