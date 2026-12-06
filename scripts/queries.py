"""Aggregations, projection creation and a before/after benchmark."""
import time

import clickhouse_connect

client = clickhouse_connect.get_client(
    host="localhost", port=8123, username="admin", password="admin123"
)


def timed(label, sql, runs=5):
    """Run the query several times and print the best time."""
    best = float("inf")
    for _ in range(runs):
        start = time.perf_counter()
        rows = client.query(sql).result_rows
        best = min(best, time.perf_counter() - start)
    print(f"{label}: {best * 1000:.1f} ms (best of {runs})")
    return rows


def plan(sql):
    """Return the table read and how many granules the index keeps."""
    lines = [row[0] for row in client.query("EXPLAIN indexes = 1 " + sql).result_rows]
    source = next(l for l in lines if "ReadFromMergeTree" in l).strip(" │└─")
    granules = [l.strip(" │") for l in lines if "Granules:" in l and "/" in l][-1]
    return f"{source} | {granules}"


# 1. Revenue per category (the filter uses the first column of ORDER BY)
revenue_sql = """
    SELECT category, round(sum(price), 2) AS revenue, count() AS orders
    FROM shop.events
    WHERE event_type = 'purchase'
    GROUP BY category
    ORDER BY revenue DESC
"""
for row in timed("Aggregation revenue/category", revenue_sql):
    print(row)
print("Plan:", plan(revenue_sql))

# 2. Point query on a column that is NOT in ORDER BY, WITHOUT projection
client.command("ALTER TABLE shop.events DROP PROJECTION IF EXISTS by_user")
user_sql = "SELECT * FROM shop.events WHERE user_id = 4242"
print("Plan without projection:", plan(user_sql))
timed("Find user_id=4242 (no projection)", user_sql)

# 3. Same query WITH a projection sorted by user_id
client.command("ALTER TABLE shop.events ADD PROJECTION by_user (SELECT * ORDER BY user_id)")
client.command("ALTER TABLE shop.events MATERIALIZE PROJECTION by_user "
               "SETTINGS mutations_sync = 1")  # wait until it is built
print("Plan with projection:   ", plan(user_sql))
timed("Find user_id=4242 (projection)", user_sql)

# 4. What the projection costs on disk
size = client.command("""
    SELECT formatReadableSize(sum(data_compressed_bytes))
    FROM system.projection_parts
    WHERE database = 'shop' AND table = 'events' AND name = 'by_user' AND active
""")
print("Projection size on disk:", size)
