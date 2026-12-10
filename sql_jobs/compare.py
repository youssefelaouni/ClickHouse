"""Same calculation (revenue per category) in pandas and in ClickHouse.

Run:  python sql_jobs/compare.py
"""
import time

import clickhouse_connect
import pandas as pd

# pandas: first read the whole CSV, then compute
start = time.time()
events = pd.read_csv("data/events.csv")
read_time = time.time() - start

start = time.time()
purchases = events[events["event_type"] == "purchase"]
purchases.groupby("category")["price"].sum()
group_time = time.time() - start

print(f"pandas: read CSV {read_time:.2f} s + groupby {group_time:.3f} s")

# ClickHouse: the data is already stored, just ask
client = clickhouse_connect.get_client(host="localhost", port=8123,
                                       username="admin", password="admin123")
start = time.time()
client.query("""
    SELECT category, sum(price)
    FROM shop.events
    WHERE event_type = 'purchase'
    GROUP BY category
""")
print(f"clickhouse: {time.time() - start:.3f} s (data already stored)")
