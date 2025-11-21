# Real-Time ETL Pipeline with CDC

## Overview
This project implements a real-time ETL pipeline using PostgreSQL, Debezium, Kafka, PySpark, and Parquet. It captures change data from `orders` table, streams it through Kafka, transforms it via Spark, and stores it in a warehouse.

## Architecture
1. PostgreSQL source database (orders table)
2. Debezium captures CDC events (insert/update/delete)
3. Kafka topic decouples producer/consumer
4. Spark Structured Streaming processes events
5. Parquet warehouse sink (`data/warehouse/orders`)
6. Demo queries via DuckDB

## Setup Instructions

### 1. Start Docker infrastructure
   npm run start:infra

### 2. Seed database (simulate inserts/updates/deletes):
   npm run seed

### 3. Register Debezium connector:
   npm run register:connector

### 4. Start PySpark CDC consumer:
   cd spark_jobs
   python cdc_consumer.py