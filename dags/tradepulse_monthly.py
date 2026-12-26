"""Optional Airflow 2.10 orchestration (requires installed Airflow and shared project path)."""
from datetime import datetime, timezone, timedelta
import os
from airflow import DAG
from airflow.operators.python import PythonOperator
from tradepulse.acquire import acquire
from tradepulse.pipeline import build

def extract():
    acquire(refresh=True, workers=1)

def transform_load():
    build(postgres_dsn=os.environ.get("TRADEPULSE_DSN"))

with DAG(
    dag_id="tradepulse_monthly",
    description="Refresh bounded trade and WDI snapshots, validate, and rebuild analytics",
    schedule="@monthly",
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=30)},
    tags=["tradepulse","etl","portfolio"],
) as dag:
    extract_task=PythonOperator(task_id="extract_source_snapshots",python_callable=extract)
    load_task=PythonOperator(task_id="validate_load_publish",python_callable=transform_load)
    extract_task >> load_task
