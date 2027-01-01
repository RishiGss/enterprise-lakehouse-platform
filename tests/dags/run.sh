#!/usr/bin/env bash
# Loads all DAGs with the same Airflow version as airflow/docker-compose.yaml.
# Airflow gets its own temporary environment, because its many fixed versions
# would conflict with the packages of the jobs in uv.lock.
set -euo pipefail
cd "$(dirname "$0")/../.."

PYTHON=3.12 # the Python of the Airflow image, not the one of the Spark jobs
VERSION=$(sed -nE 's|.*image: apache/airflow:([0-9.]+).*|\1|p' airflow/docker-compose.yaml | head -1)
CONSTRAINTS="https://raw.githubusercontent.com/apache/airflow/constraints-$VERSION/constraints-$PYTHON.txt"
echo "Airflow $VERSION, Python $PYTHON"

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

uv venv --quiet --python "$PYTHON" "$TMP/venv"
uv pip install --quiet --python "$TMP/venv/bin/python" --constraints "$CONSTRAINTS" \
  "apache-airflow==$VERSION" apache-airflow-providers-google pytest

export AIRFLOW_HOME="$TMP/airflow" AIRFLOW__CORE__LOAD_EXAMPLES=false
# The DAGs read these when they load. No call to Google Cloud is made
export GCP_REGION=asia-south1 GOOGLE_CLOUD_PROJECT=ci-placeholder

"$TMP/venv/bin/python" -m pytest tests/dags
