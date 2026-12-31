import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

run_date, src, dst = sys.argv[1:4]
spark = SparkSession.builder.appName("smoke-test").getOrCreate()

df = spark.read.option("header", True).csv(f"{src}/dt={run_date}/")
out = df.groupBy("city").agg(F.sum(F.col("amount").cast("double")).alias("total"))
out.write.mode("overwrite").parquet(f"{dst}/dt={run_date}/")

print("ROWS_READ", df.count(), "ROWS_WRITTEN", spark.read.parquet(f"{dst}/dt={run_date}/").count())
import json
