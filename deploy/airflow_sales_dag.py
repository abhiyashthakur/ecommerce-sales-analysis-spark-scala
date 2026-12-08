"""Optional Airflow DAG template for scheduling the fixed sales-analysis job."""

import os
from datetime import datetime, timezone

from airflow import DAG
from airflow.operators.bash import BashOperator


project_dir = os.environ.get(
    "SALES_ANALYSIS_PROJECT_DIR",
    "/opt/ecommerce-sales-analysis-spark-scala",
)

with DAG(
    dag_id="ecommerce_sales_analysis",
    description="Run the local Spark sales-analysis coursework job",
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    schedule_interval=None,
    catchup=False,
    tags=["cab304", "spark"],
) as dag:
    run_sales_analysis = BashOperator(
        task_id="run_sales_analysis",
        bash_command='sbt "run sales"',
        cwd=project_dir,
    )
