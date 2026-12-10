"""Step 1: create fake shop events and save them in data/events.csv.

Run:  python scripts/generate_data.py 500000
"""
import os
import sys

import numpy as np
import pandas as pd

# How many events to create (500 000 if no number is given)
if len(sys.argv) > 1:
    n_events = int(sys.argv[1])
else:
    n_events = 500_000

random = np.random.default_rng(42)  # fixed seed = same data every run

# 1. A catalogue of 2000 products, each with a category and a price
categories = ["electronics", "fashion", "home", "beauty", "sports", "books"]
product_category = random.choice(categories, 2000)
product_price = random.uniform(5, 500, 2000).round(2)

# 2. The events: who did what, on which product, when
product = random.integers(0, 2000, n_events)
seconds = random.integers(0, 90 * 24 * 3600, n_events)  # within 90 days
user = random.integers(1, 20001, n_events)
event_type = random.choice(["view", "cart", "purchase"], n_events,
                           p=[0.80, 0.15, 0.05])
country = random.choice(["MA", "FR", "ES", "US", "DE", "CA"], n_events)

events = pd.DataFrame()
events["event_time"] = pd.Timestamp("2026-01-01") + pd.to_timedelta(seconds, unit="s")
events["user_id"] = user
events["product_id"] = product
events["category"] = product_category[product]
events["price"] = product_price[product]
events["event_type"] = event_type
events["country"] = country

# 3. Save, sorted by time
events = events.sort_values("event_time")
os.makedirs("data", exist_ok=True)
events.to_csv("data/events.csv", index=False)
print(n_events, "events written to data/events.csv")
