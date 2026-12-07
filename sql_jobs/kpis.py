"""Compute KPIs with SQL and store them in ClickHouse (kpi_* tables)."""
import time
from dotenv import load_dotenv
import os

import clickhouse_connect

load_dotenv()
client = clickhouse_connect.get_client(
    os.getenv("CLICKHOUSE_HOST"),
    os.getenv("CLICKHOUSE_PORT"),
    os.getenv("CLICKHOUSE_USER"),
    os.getenv("CLICKHOUSE_PASSWORD")
)

# name -> (sorting key, query)
KPIS = {
    # KPI 1: revenue and number of orders per category
    "kpi_revenue_category": ("category", """
        SELECT category, round(sum(price), 2) AS revenue, count() AS orders
        FROM shop.events
        WHERE event_type = 'purchase'
        GROUP BY category"""),
    # KPI 2: events per day and per type
    "kpi_daily_events": ("(day, event_type)", """
        SELECT toDate(event_time) AS day, event_type, count() AS count
        FROM shop.events
        GROUP BY day, event_type"""),
    # KPI 3: conversion funnel (distinct users per event type)
    "kpi_funnel": ("event_type", """
        SELECT event_type, uniqExact(user_id) AS users
        FROM shop.events
        GROUP BY event_type"""),
}

start = time.perf_counter()
for name, (order_by, select) in KPIS.items():
    client.command(f"DROP TABLE IF EXISTS shop.{name}")
    client.command(f"CREATE TABLE shop.{name} ENGINE = MergeTree "
                   f"ORDER BY {order_by} AS {select}")
    rows = client.command(f"SELECT count() FROM shop.{name}")
    print(f">>> {name}: {rows} rows saved")
print(f">>> KPI job finished in {time.perf_counter() - start:.2f} s")