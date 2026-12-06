"""Create shop.events in ClickHouse and load data/events.csv into it."""
import time

import clickhouse_connect
import pandas as pd

client = clickhouse_connect.get_client(
    host="localhost", port=8123, username="admin", password="admin123"
)

client.command("CREATE DATABASE IF NOT EXISTS shop")
client.command("DROP TABLE IF EXISTS shop.events")  # start from a clean table
client.command("""
    CREATE TABLE shop.events (
        event_time  DateTime,
        user_id     UInt32,
        product_id  UInt16,
        category    LowCardinality(String),
        price       Float64,
        event_type  LowCardinality(String),
        country     LowCardinality(String)
    )
    ENGINE = MergeTree
    PARTITION BY toYYYYMM(event_time)
    ORDER BY (event_type, category, event_time)
""")

start = time.perf_counter()
total = 0
for chunk in pd.read_csv("data/events.csv", parse_dates=["event_time"],
                         chunksize=100_000):
    client.insert_df("events", chunk, database="shop")
    total += len(chunk)
    print(f"{total} rows inserted")

elapsed = time.perf_counter() - start
count = client.command("SELECT count() FROM shop.events")
print(f">>> {count} rows in {elapsed:.1f} s")
