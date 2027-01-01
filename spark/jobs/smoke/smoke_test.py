# Smoke test job: reads the orders of one day and writes the total per city.
# Called with three values:  run_date  source folder  target folder
import sys

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F


# The logic has its own function without any reading or writing.
# So a test can call it with a few made-up rows
def total_per_city(orders: DataFrame) -> DataFrame:
    return orders.groupBy("city").agg(F.sum(F.col("amount").cast("double")).alias("total"))


# The paths come from outside. So the same code runs on gs:// and on a local test folder
def run(spark: SparkSession, run_date: str, src: str, dst: str) -> None:
    df = spark.read.option("header", True).csv(f"{src}/dt={run_date}/")
    target = f"{dst}/dt={run_date}/"
    # overwrite: a second run of the same day replaces the result instead of adding to it
    total_per_city(df).write.mode("overwrite").parquet(target)

    print("ROWS_READ", df.count(), "ROWS_WRITTEN", spark.read.parquet(target).count())


# Only when the file is started as a job, not when a test imports it
if __name__ == "__main__":
    run(SparkSession.builder.appName("smoke-test").getOrCreate(), *sys.argv[1:4])
