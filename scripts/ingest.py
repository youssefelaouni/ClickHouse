"""Step 2: create the table shop.events and load data/events.csv into it.

Run:  python scripts/ingest.py
"""
import time

import clickhouse_connect
import pandas as pd

client = clickhouse_connect.get_client(host="localhost", port=8123,
                                       username="admin", password="admin123")

# 1. Create an empty table (delete the old one first)
client.command("CREATE DATABASE IF NOT EXISTS shop")
client.command("DROP TABLE IF EXISTS shop.events")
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

# 2. Load the CSV 100 000 rows at a time (saves memory)
start = time.time()
done = 0
for part in pd.read_csv("data/events.csv", parse_dates=["event_time"],
                        chunksize=100_000):
    client.insert_df("events", part, database="shop")
    done = done + len(part)
    print(done, "rows inserted")
seconds = time.time() - start

# 3. Check the result
count = client.command("SELECT count() FROM shop.events")
print(f">>> {count} rows in {seconds:.1f} s")
