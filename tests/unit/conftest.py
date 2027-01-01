# pytest reads this file by itself. What is defined here can be used in every test in this folder
import pytest
from pyspark.sql import SparkSession


# A fixture prepares something for the tests. A test gets it by naming it as a parameter: "spark".
# scope="session": start Spark once for all tests, because starting it is slow
@pytest.fixture(scope="session")
def spark():
    session = (
        SparkSession.builder.master("local[2]")  # no cluster: 2 threads on this machine
        .config("spark.sql.shuffle.partitions", 2)  # the default of 200 only slows small data down
        .config("spark.ui.enabled", False)  # nobody looks at the web page of Spark here
        .getOrCreate()
    )
    yield session  # the tests run now
    session.stop()  # after the last test
