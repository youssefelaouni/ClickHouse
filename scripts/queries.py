"""Step 3: run some queries, time them, and test a projection.

Run:  python scripts/queries.py
"""
import time

import clickhouse_connect

client = clickhouse_connect.get_client(host="localhost", port=8123,
                                       username="admin", password="admin123")


def run_and_time(name, sql):
    """Run the query 5 times and print the fastest time."""
    times = []
    for i in range(5):
        start = time.time()
        rows = client.query(sql).result_rows
        times.append(time.time() - start)
    print(f"{name}: {min(times) * 1000:.1f} ms (best of 5)")
    return rows


def show_plan(sql):
    """Print how many granules (blocks of 8192 rows) ClickHouse reads."""
    plan = client.query("EXPLAIN indexes = 1 " + sql).result_rows
    for row in plan:
        line = row[0].strip()
        if "ReadFromMergeTree" in line or "Granules" in line:
            print("   ", line)


# 1. Revenue per category: filter on event_type, the 1st column of ORDER BY
revenue_sql = """
    SELECT category, round(sum(price), 2) AS revenue, count() AS orders
    FROM shop.events
    WHERE event_type = 'purchase'
    GROUP BY category
    ORDER BY revenue DESC
"""
rows = run_and_time("Aggregation revenue/category", revenue_sql)
for row in rows:
    print(row)
print("Plan:")
show_plan(revenue_sql)

# 2. Find one user WITHOUT projection (user_id is not in ORDER BY)
user_sql = "SELECT * FROM shop.events WHERE user_id = 4242"
client.command("ALTER TABLE shop.events DROP PROJECTION IF EXISTS by_user")
print("Plan without projection:")
show_plan(user_sql)
run_and_time("Find user_id=4242 (no projection)", user_sql)

# 3. Same query WITH a projection (a copy of the table sorted by user_id)
client.command("ALTER TABLE shop.events ADD PROJECTION by_user (SELECT * ORDER BY user_id)")
client.command("ALTER TABLE shop.events MATERIALIZE PROJECTION by_user SETTINGS mutations_sync = 1")
print("Plan with projection:")
show_plan(user_sql)
run_and_time("Find user_id=4242 (projection)", user_sql)

# 4. How much disk space the projection uses
size = client.command("""
    SELECT formatReadableSize(sum(data_compressed_bytes))
    FROM system.projection_parts
    WHERE database = 'shop' AND table = 'events' AND name = 'by_user' AND active
""")
print("Projection size on disk:", size)
