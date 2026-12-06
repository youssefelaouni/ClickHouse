"""Generate a synthetic e-commerce event log (data/events.csv)."""
import os
import sys

import numpy as np
import pandas as pd

N = int(sys.argv[1]) if len(sys.argv) > 1 else 500_000
rng = np.random.default_rng(42)

categories = ["electronics", "fashion", "home", "beauty", "sports", "books"]
countries = ["MA", "FR", "ES", "US", "DE", "CA"]
n_products = 2000
product_category = rng.choice(categories, n_products)
product_price = rng.uniform(5, 500, n_products).round(2)

product_id = rng.integers(0, n_products, N)
start = pd.Timestamp("2026-01-01")
seconds = rng.integers(0, 90 * 24 * 3600, N)

df = pd.DataFrame({
    "event_time": start + pd.to_timedelta(seconds, unit="s"),
    "user_id": rng.integers(1, 20001, N),
    "product_id": product_id,
    "category": product_category[product_id],
    "price": product_price[product_id],
    "event_type": rng.choice(["view", "cart", "purchase"], N, p=[0.80, 0.15, 0.05]),
    "country": rng.choice(countries, N),
})

os.makedirs("data", exist_ok=True)
df.sort_values("event_time").to_csv("data/events.csv", index=False)
print(f"{N} events written to data/events.csv")
