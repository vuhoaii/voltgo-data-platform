#!/bin/bash
set -eu
export PATH="/usr/local/bin:/opt/af/bin:$PATH"
mkdir -p "$AIRFLOW_HOME"
# This lab runs exactly one Airflow container per dedicated state volume.
# PID files from a previous container are not valid in its new PID namespace.
rm -f "$AIRFLOW_HOME/airflow-webserver.pid"
/opt/af/bin/airflow db migrate
if [ ! -f "$AIRFLOW_HOME/.lab-user" ]; then
  /opt/af/bin/airflow users create -u voltgo -f Volt -l Go -r Admin -e lab@example.invalid -p "$LAB_AF_PASSWORD"
  touch "$AIRFLOW_HOME/.lab-user"
fi
/opt/af/bin/airflow scheduler &
SCHED=$!
/opt/af/bin/airflow webserver --port 8080 &
WEB=$!
trap 'kill "$SCHED" "$WEB" 2>/dev/null || true' EXIT
wait -n "$SCHED" "$WEB"
