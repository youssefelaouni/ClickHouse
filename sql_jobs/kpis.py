"""Step 4: compute the KPIs with SQL and save each one as a table.

Run:  python sql_jobs/kpis.py
"""
import os
import time

import clickhouse_connect
from dotenv import load_dotenv

# Read the connection settings from the .env file (see .env.example)
load_dotenv()
client = clickhouse_connect.get_client(host=os.getenv("CLICKHOUSE_HOST"),
                                       port=int(os.getenv("CLICKHOUSE_PORT")),
                                       username=os.getenv("CLICKHOUSE_USER"),
                                       password=os.getenv("CLICKHOUSE_PASSWORD"))


def save_kpi(table, order_by, sql):
    """Create the table `table` from the result of `sql`."""
    client.command(f"DROP TABLE IF EXISTS shop.{table}")
    client.command(f"CREATE TABLE shop.{table} ENGINE = MergeTree ORDER BY {order_by} AS {sql}")
    count = client.command(f"SELECT count() FROM shop.{table}")
    print(f">>> {table}: {count} rows saved")


start = time.time()

# KPI 1: revenue and number of orders per category
save_kpi("kpi_revenue_category", "category", """
    SELECT category, round(sum(price), 2) AS revenue, count() AS orders
    FROM shop.events
    WHERE event_type = 'purchase'
    GROUP BY category
""")

# KPI 2: number of events per day and per type
save_kpi("kpi_daily_events", "(day, event_type)", """
    SELECT toDate(event_time) AS day, event_type, count() AS count
    FROM shop.events
    GROUP BY day, event_type
""")

# KPI 3: funnel = number of different users per event type
save_kpi("kpi_funnel", "event_type", """
    SELECT event_type, uniqExact(user_id) AS users
    FROM shop.events
    GROUP BY event_type
""")

print(f">>> KPI job finished in {time.time() - start:.2f} s")
