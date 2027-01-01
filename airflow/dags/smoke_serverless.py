import os
from datetime import datetime, timedelta

from airflow.providers.google.cloud.operators.dataproc import DataprocCreateBatchOperator
from airflow.sdk import dag  # Airflow 2: from airflow.decorators import dag

PROJECT = "learning-dataeng-dev"
REGION = os.environ["GCP_REGION"]
SA = "{}@" + PROJECT + ".iam.gserviceaccount.com"


@dag(
    schedule=None,  # only started by hand
    start_date=datetime(2026, 12, 1),
    catchup=False,
    params={"run_date": "2026-12-31"},
    default_args={"retries": 1, "retry_delay": timedelta(minutes=2)},
    tags=["smoke"],
)
def smoke_serverless():
    DataprocCreateBatchOperator(
        task_id="run_smoke_batch",
        project_id=PROJECT,
        region=REGION,
        batch_id="smoke-{{ macros.uuid.uuid4().hex[:12] }}",  # a new ID for each try
        impersonation_chain=SA.format("airflow-orchestrator-sa"),  # who starts it
        execution_timeout=timedelta(minutes=40),
        batch={
            "pyspark_batch": {
                "main_python_file_uri": f"gs://{PROJECT}-code/smoke/smoke_test.py",
                "args": [
                    "{{ params.run_date }}",
                    f"gs://{PROJECT}-raw/smoke",
                    f"gs://{PROJECT}-curated/smoke",
                ],
            },
            "runtime_config": {
                "version": "4.0",
                # 4.0 uses the Lakehouse catalog by default. 
                # This job has no tables, so it isn't needed
                "properties": {"spark.sql.defaultCatalog": "spark_catalog"},
                },
            "environment_config": {
                "execution_config": {
                    "service_account": SA.format("dataproc-runtime-sa"),  # who runs it
                    "subnetwork_uri": "dev-subnet-asia-south1",
                    "ttl": {"seconds": 1800},
                }
            },
            "labels": {
                "env": "dev",
                "system": "platform",
                "purpose": "smoke-test",
                "managed-by": "airflow",
                "owner": "rishi",
            },
        },
    )


smoke_serverless()
