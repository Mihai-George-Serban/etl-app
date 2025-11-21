#!/usr/bin/env python3
"""
Seed script for Postgres to simulate inserts/updates/deletes on an `orders` table.
Automatically waits for Postgres to be ready before starting.
"""

import time
import random
import uuid
import argparse
from datetime import datetime
import psycopg2
from psycopg2.extras import execute_values

# Default connection parameters (from docker-compose)
DB_HOST = "localhost"       # use 'postgres' if running inside another container
DB_NAME = "postgres"
DB_USER = "postgres"
DB_PASSWORD = "postgres"

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS orders (
  order_id UUID PRIMARY KEY,
  user_id UUID,
  status TEXT,
  amount NUMERIC,
  created_at TIMESTAMP DEFAULT now(),
  updated_at TIMESTAMP DEFAULT now()
);
"""

STATUSES = ["created", "paid", "shipped", "cancelled", "refunded"]

INSERT_SQL = "INSERT INTO orders (order_id, user_id, status, amount) VALUES %s"
UPDATE_SQL = "UPDATE orders SET status = %s, amount = %s, updated_at = now() WHERE order_id = %s"
DELETE_SQL = "DELETE FROM orders WHERE order_id = %s"
SELECT_RANDOM_SQL = "SELECT order_id FROM orders ORDER BY random() LIMIT %s"

def wait_for_postgres(host, dbname, user, password, retry_interval=2):
    while True:
        try:
            conn = psycopg2.connect(host=host, dbname=dbname, user=user, password=password)
            print("✅ Connected to Postgres!")
            return conn
        except psycopg2.OperationalError as e:
            print(f"Postgres not ready, retrying in {retry_interval}s... ({e})")
            time.sleep(retry_interval)

def bootstrap(conn):
    with conn.cursor() as cur:
        cur.execute(CREATE_TABLE_SQL)
        conn.commit()

def seed_loop(conn, rate_per_sec=2):
    try:
        while True:
            op = random.choices(["insert", "update", "delete"], weights=[0.6, 0.3, 0.1])[0]
            with conn.cursor() as cur:
                if op == "insert":
                    batch = []
                    batch_size = random.randint(1,3)
                    for _ in range(batch_size):
                        oid = str(uuid.uuid4())
                        uid = str(uuid.uuid4())
                        amt = round(random.uniform(5, 500), 2)
                        status = random.choice(STATUSES)
                        batch.append((oid, uid, status, amt))
                    execute_values(cur, INSERT_SQL, batch)
                    print(f"[{datetime.utcnow().isoformat()}] Inserted {len(batch)} orders")
                elif op == "update":
                    cur.execute(SELECT_RANDOM_SQL, (1,))
                    row = cur.fetchone()
                    if row:
                        oid = row[0]
                        new_status = random.choice(STATUSES)
                        new_amt = round(random.uniform(5, 500), 2)
                        cur.execute(UPDATE_SQL, (new_status, new_amt, oid))
                        print(f"[{datetime.utcnow().isoformat()}] Updated {oid}")
                else:  # delete
                    cur.execute(SELECT_RANDOM_SQL, (1,))
                    row = cur.fetchone()
                    if row:
                        oid = row[0]
                        cur.execute(DELETE_SQL, (oid,))
                        print(f"[{datetime.utcnow().isoformat()}] Deleted {oid}")
                conn.commit()
            time.sleep(1.0 / rate_per_sec)
    except KeyboardInterrupt:
        print("Stopped by user")
    finally:
        conn.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default=DB_HOST, help="Postgres host")
    parser.add_argument("--dbname", default=DB_NAME, help="Database name")
    parser.add_argument("--user", default=DB_USER, help="Database user")
    parser.add_argument("--password", default=DB_PASSWORD, help="Database password")
    parser.add_argument("--rate", type=float, default=2.0, help="Events per second")
    args = parser.parse_args()

    conn = wait_for_postgres(args.host, args.dbname, args.user, args.password)
    bootstrap(conn)
    seed_loop(conn, rate_per_sec=args.rate)
