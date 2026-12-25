"""Archive daily client IPs, excluding a configurable monitoring address."""

from datetime import datetime, timezone
import os

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

workdir = os.getenv("WEB_LOG_DIR", "/opt/airflow/data/weblogs")

with DAG(
    dag_id="process_web_log",
    description="Extract client IPs, omit monitoring traffic and archive the daily list.",
    default_args={"owner": "softcart"},
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    is_paused_upon_creation=True,
) as dag:
    extract_data = BashOperator(
        task_id="extract_data",
        cwd=workdir,
        bash_command="cut -d ' ' -f 1 accesslog.txt > extracted_data.txt",
    )

    # An empty result is valid on days when only the monitor visited the site.
    transform_data = BashOperator(
        task_id="transform_data",
        cwd=workdir,
        bash_command=(
            'awk -v blocked="${WEB_LOG_EXCLUDE_IP:-192.0.2.10}" '
            "'$0 != blocked' extracted_data.txt > transformed_data.txt"
        ),
    )

    load_data = BashOperator(
        task_id="load_data",
        cwd=workdir,
        bash_command="tar -cf weblog.tar transformed_data.txt",
    )

    extract_data >> transform_data >> load_data
