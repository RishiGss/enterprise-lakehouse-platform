# Can Airflow load every DAG file? Start it with:  bash tests/dags/run.sh
from pathlib import Path

from airflow.models import DagBag

DAGS = Path(__file__).parents[2] / "airflow/dags"


def test_every_dag_file_loads():
    # DagBag loads all DAG files, as Airflow itself does.
    # safe_mode=False: by default it silently skips files without the word "dag"
    bag = DagBag(dag_folder=str(DAGS), include_examples=False, safe_mode=False)
    assert bag.import_errors == {}  # wrong imports, wrong code, circles between tasks
    assert bag.dags, "no DAG found"  # otherwise an empty folder would pass
