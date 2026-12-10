#!/bin/sh
# Run the whole pipeline from scratch.
#
# Usage:
#   sh scripts/run_all.sh            # 500 000 events (default)
#   sh scripts/run_all.sh 1000000    # choose the number of events

# Stop at the first error (-e) and on unknown variables (-u).
set -eu

# 1. Start ClickHouse in Docker and wait until it answers.
docker compose up -d
echo ">>> Waiting for ClickHouse..."
until curl -s http://localhost:8123/ping > /dev/null; do sleep 1; done

# 2. Run each step in order.
python scripts/generate_data.py "${1:-500000}"   # make data/events.csv
python scripts/ingest.py                          # load it into shop.events
python scripts/queries.py                         # example queries + benchmark
python sql_jobs/kpis.py                           # build the shop.kpi_* tables

echo ">>> Pipeline done. Start the dashboard with: streamlit run dashboard/app.py"
