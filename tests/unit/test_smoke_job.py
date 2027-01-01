# pytest runs every function that starts with test_. "assert" fails the test if it isn't true
import shutil
from pathlib import Path

# "smoke" is found in spark/jobs, because of pythonpath in pyproject.toml
from smoke.smoke_test import run, total_per_city

SAMPLE = Path(__file__).parents[2] / "spark/jobs/smoke/orders.csv"


def as_dict(df):  # rows have no fixed order in Spark, so compare them as city -> total
    return {row["city"]: row["total"] for row in df.collect()}


# Test 1: only the logic
def test_total_per_city(spark):
    rows = [("Pune", "100"), ("Delhi", "50"), ("Pune", "25")]
    orders = spark.createDataFrame(rows, ["city", "amount"])
    assert as_dict(total_per_city(orders)) == {"Pune": 125.0, "Delhi": 50.0}


# Test 2: the whole job from file to file, twice. This is the test for idempotency:
# Airflow repeats a failed task, and that must not double the numbers.
# tmp_path is an empty folder that pytest creates
def test_whole_job_twice_gives_the_same_result(spark, tmp_path):
    src, dst, day = tmp_path / "raw", tmp_path / "curated", "2026-12-31"
    (src / f"dt={day}").mkdir(parents=True)
    shutil.copy(SAMPLE, src / f"dt={day}")

    for _ in range(2):
        run(spark, day, str(src), str(dst))
        written = spark.read.parquet(f"{dst}/dt={day}")
        assert written.count() == 2
        assert as_dict(written) == {"Pune": 125.0, "Delhi": 50.0}
