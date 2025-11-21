from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType

spark = SparkSession.builder \
    .appName("CDCConsumer") \
    .getOrCreate()

# Kafka config
kafka_bootstrap = "localhost:9092"
topic = "dbserver1.public.orders"

# Define schema of Debezium payload
schema = StructType([
    StructField("order_id", StringType()),
    StructField("user_id", StringType()),
    StructField("status", StringType()),
    StructField("amount", DoubleType()),
    StructField("created_at", TimestampType()),
    StructField("updated_at", TimestampType())
])

df = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", kafka_bootstrap) \
    .option("subscribe", topic) \
    .option("startingOffsets", "earliest") \
    .load()

value_df = df.selectExpr("CAST(value AS STRING)")
json_df = value_df.select(from_json(col("value"), schema).alias("data")).select("data.*")

query = json_df.writeStream \
    .format("console") \
    .outputMode("append") \
    .start()

query.awaitTermination()
