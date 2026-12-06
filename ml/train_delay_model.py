from pyspark.sql import SparkSession, functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator

spark = SparkSession.builder.getOrCreate()
BUCKET = "s3://mis467-flights-ab-sv"

# 1. Completed flights only, features known BEFORE departure (no delay or cause columns = no leakage)
df = spark.read.parquet(f"{BUCKET}/curated/flights/")
df = (df.filter((F.col("status") == "completed") & (F.col("dep_hour") < 24))
        .select(F.col("ArrDel15").cast("double").alias("label"),
                F.col("Reporting_Airline").alias("airline"),
                F.col("Origin").alias("origin"),
                F.col("Dest").alias("dest"),
                F.col("Month").cast("int").alias("month"),
                F.col("DayOfWeek").cast("string").alias("day_of_week"),
                F.col("dep_hour").cast("string").alias("dep_hour"),
                F.col("Distance").cast("double").alias("distance"))
        .dropna())

# 2. Time-based split: train on Jan-Sep, test on Oct-Dec
train = df.filter("month <= 9")
test = df.filter("month >= 10")
late_rate = train.agg(F.avg("label")).first()[0]
print("TRAIN ROWS:", train.count(), "TEST ROWS:", test.count(), "TRAIN LATE RATE:", round(late_rate, 4))

# Late flights are the minority, so weight them up to balance the classes
train = train.withColumn("weight", F.when(F.col("label") == 1, 1 - late_rate).otherwise(late_rate))

# 3. Pipeline: encode categories, assemble features, logistic regression
cats = ["airline", "origin", "dest", "day_of_week", "dep_hour"]
indexers = [StringIndexer(inputCol=c, outputCol=c + "_idx", handleInvalid="keep") for c in cats]
encoder = OneHotEncoder(inputCols=[c + "_idx" for c in cats], outputCols=[c + "_vec" for c in cats], handleInvalid="keep")
assembler = VectorAssembler(inputCols=[c + "_vec" for c in cats] + ["distance"], outputCol="features")
lr = LogisticRegression(featuresCol="features", labelCol="label", weightCol="weight", maxIter=20, regParam=0.01)

model = Pipeline(stages=indexers + [encoder, assembler, lr]).fit(train)

# 4. Evaluate on Oct-Dec
pred = model.transform(test)
auc = BinaryClassificationEvaluator(labelCol="label", metricName="areaUnderROC").evaluate(pred)
c = pred.groupBy("label", "prediction").count().collect()
cnt = {(r["label"], r["prediction"]): r["count"] for r in c}
tp, fp = cnt.get((1.0, 1.0), 0), cnt.get((0.0, 1.0), 0)
fn, tn = cnt.get((1.0, 0.0), 0), cnt.get((0.0, 0.0), 0)
total = tp + fp + fn + tn
precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0
f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
accuracy = (tp + tn) / total
baseline = (tn + fp) / total   # accuracy if we always guessed "on time"

metrics = {"test_rows": total, "auc": round(auc, 4), "accuracy": round(accuracy, 4),
           "baseline_accuracy_always_on_time": round(baseline, 4),
           "precision_late": round(precision, 4), "recall_late": round(recall, 4), "f1_late": round(f1, 4),
           "true_pos": tp, "false_pos": fp, "false_neg": fn, "true_neg": tn}
print("MODEL METRICS:", metrics)

# 5. Save metrics, predicted vs actual late rate by hour, and the model to S3
spark.createDataFrame([metrics]).coalesce(1).write.mode("overwrite").json(f"{BUCKET}/ml/metrics/")
by_hour = (pred.groupBy("dep_hour")
               .agg(F.count("*").alias("flights"),
                    F.round(F.avg("label") * 100, 1).alias("actual_late_pct"),
                    F.round(F.avg("prediction") * 100, 1).alias("predicted_late_pct"))
               .orderBy(F.col("dep_hour").cast("int")))
by_hour.show(24)
by_hour.coalesce(1).write.mode("overwrite").option("header", True).csv(f"{BUCKET}/ml/by_hour/")
model.write().overwrite().save(f"{BUCKET}/ml/model/")
print("DONE")
