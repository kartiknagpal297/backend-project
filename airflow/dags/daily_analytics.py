from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.postgres.operators.postgres import PostgresOperator

DEFAULT_ARGS = {
    "owner": "you",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="daily_analytics",
    default_args=DEFAULT_ARGS,
    start_date=datetime(2026, 1, 1),
    schedule_interval="@daily",
    catchup=True,   # enables backfill for past dates
    max_active_runs=1,
    tags=["analytics"],
) as dag:

    run_daily_sql = PostgresOperator(
        task_id="run_daily_aggregates",
        postgres_conn_id="events_db",  # you will configure this in Airflow UI
        sql="sql/daily_aggregates.sql",
    )

    run_daily_sql
