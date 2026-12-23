import os
from datetime import timedelta

import pendulum
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    "voltgo_daily",
    start_date=pendulum.datetime(2025, 1, 1, tz="Asia/Ho_Chi_Minh"),
    schedule="0 7 * * *",
    catchup=False,
    max_active_runs=1,
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=1),
        "execution_timeout": timedelta(minutes=40),
    },
    tags=["voltgo", "energy", "dbt"],
) as dag:

    def task(task_id, step):
        return BashOperator(
            task_id=task_id,
            bash_command='cd "$VOLTGO_ROOT" && "$VOLTGO_PYTHON" full.py --step '
            + step
            + ' --date "$DAY"',
            env={
                "VOLTGO_ROOT": os.environ.get("VOLTGO_ROOT", "/app"),
                "VOLTGO_PYTHON": os.environ.get(
                    "VOLTGO_PYTHON", "/usr/local/bin/python"
                ),
                "DAY": "{{ data_interval_end.in_timezone('Asia/Ho_Chi_Minh').subtract(days=1).to_date_string() }}",
            },
            append_env=True,
        )

    (
        task("replay_and_reconcile", "ingest")
        >> task("build_and_test_marts", "model")
        >> task("publish_reports", "publish")
    )
