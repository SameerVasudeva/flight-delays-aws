from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.getOrCreate()
BUCKET = "s3://mis467-flights-ab-sv"

# 1. Read raw CSVs (all 12 months)
raw = (spark.read
       .option("header", True)
       .option("inferSchema", True)
       .csv(f"{BUCKET}/raw/flights/"))
print("RAW ROWS:", raw.count())

# 2. Keep only the columns we need
cols = ["Year","Month","DayofMonth","DayOfWeek","FlightDate","Reporting_Airline",
        "Origin","Dest","CRSDepTime","DepDelay","DepDel15","ArrDelay","ArrDel15",
        "Cancelled","Diverted","CancellationCode","Distance",
        "CarrierDelay","WeatherDelay","NASDelay","SecurityDelay","LateAircraftDelay"]
df = raw.select(*cols)

# 3. Flight status: keep cancelled and diverted separate from completed flights
df = df.withColumn("status",
        F.when(F.col("Cancelled") == 1, "cancelled")
         .when(F.col("Diverted") == 1, "diverted")
         .otherwise("completed"))

# 4. Drop completed flights with no arrival delay recorded (bad rows)
before = df.count()
df = df.filter(~((F.col("status") == "completed") & F.col("ArrDelay").isNull()))
print("DROPPED BAD COMPLETED ROWS:", before - df.count())

# 5. Cause fields are only filled when a flight ARRIVES 15+ min late.
#    On-time completed flights (ArrDel15 = 0): blank means nothing to explain, so set to 0.
#    Late completed flights (ArrDel15 = 1) with blank causes: leave blank and flag them.
causes = ["CarrierDelay","WeatherDelay","NASDelay","SecurityDelay","LateAircraftDelay"]
for c in causes:
    df = df.withColumn(c, F.when((F.col("status") == "completed") & (F.col("ArrDel15") == 0) & F.col(c).isNull(), 0)
                           .otherwise(F.col(c)))

df = df.withColumn("missing_cause",
        (F.col("status") == "completed") & (F.col("ArrDel15") == 1) & F.col("CarrierDelay").isNull())
print("LATE FLIGHTS MISSING CAUSES:", df.filter("missing_cause").count())

# 6. Extra columns for analysis
df = (df.withColumn("dep_hour", (F.col("CRSDepTime") / 100).cast("int"))
        .withColumn("route", F.concat_ws("-", "Origin", "Dest")))

print("CLEAN ROWS:", df.count())
df.groupBy("status").count().show()

# 7. Write cleaned data as Parquet, partitioned by year and month
(df.write
   .mode("overwrite")
   .partitionBy("Year", "Month")
   .parquet(f"{BUCKET}/curated/flights/"))
print("DONE")
