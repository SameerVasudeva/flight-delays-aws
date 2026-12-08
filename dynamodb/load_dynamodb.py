# AWS Glue Spark job: load_dynamodb
# Builds the route scorecard items from the Athena summary table and saves them to S3 as JSON.
# Our lab's Glue role could not write to DynamoDB directly, so the items are loaded
# with load_ddb.py (boto3) from CloudShell.

from awsglue.context import GlueContext
from pyspark.context import SparkContext
from pyspark.sql import functions as F

sc = SparkContext.getOrCreate()
glueContext = GlueContext(sc)
spark = glueContext.spark_session

# 1. Read the route x airline x month summary table made in Athena (sql/09_route_month_summary.sql)
df = spark.read.parquet("s3://mis467-flights-ab-sv/curated/route_month_summary/")
print("SUMMARY ROWS:", df.count())

# 2. Find the biggest delay cause (by minutes) for each row
causes = {"Airline": "airline_delay_min", "Weather": "weather_delay_min",
          "Air traffic system": "air_traffic_delay_min", "Late aircraft": "late_aircraft_delay_min"}
biggest = F.greatest(*[F.col(c) for c in causes.values()])
top_cause = F.when(biggest == 0, "None")
for name, col in causes.items():
    top_cause = top_cause.when(F.col(col) == biggest, name)

# 3. Build the DynamoDB items: partition key = route, sort key = "airline#month"
out = df.select(
    F.col("route"),
    F.concat_ws("#", F.col("reporting_airline"),
                F.lpad(F.col("month").cast("string"), 2, "0")).alias("carrier_month"),
    F.col("origin"), F.col("dest"), F.col("reporting_airline").alias("airline"),
    F.col("month").cast("int").alias("month"),
    F.col("total_flights").cast("int").alias("total_flights"),
    F.col("on_time_pct").cast("double").alias("on_time_pct"),
    F.col("cancel_pct").cast("double").alias("cancel_pct"),
    F.col("avg_arr_delay_min").cast("double").alias("avg_arr_delay_min"),
    top_cause.alias("top_delay_cause"))

print("ITEMS TO WRITE:", out.count())

# 4. Save the items as JSON in S3 (loaded into DynamoDB with load_ddb.py)
out.coalesce(1).write.mode("overwrite").json("s3://mis467-flights-ab-sv/curated/dynamodb_items/")
print("DONE")
