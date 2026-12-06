"""Time the revenue-per-category aggregation in pandas and in ClickHouse."""
import time

import clickhouse_connect
import pandas as pd

t = time.perf_counter()
pdf = pd.read_csv("data/events.csv")
read_csv = time.perf_counter() - t

t = time.perf_counter()
pdf[pdf.event_type == "purchase"].groupby("category").price.sum()
group = time.perf_counter() - t
print(f"pandas: read CSV {read_csv:.2f} s + groupby {group:.3f} s")

client = clickhouse_connect.get_client(
    host="localhost", port=8123, username="admin", password="admin123"
)
t = time.perf_counter()
client.query("""
    SELECT category, sum(price) FROM shop.events
    WHERE event_type = 'purchase' GROUP BY category
""").result_rows
print(f"clickhouse: {time.perf_counter() - t:.3f} s (data already stored)")