#!/bin/sh
# Run the full pipeline from scratch
set -eu

docker compose up -d
echo ">>> Waiting for ClickHouse..."
until curl -s http://localhost:8123/ping > /dev/null; do sleep 1; done

python scripts/generate_data.py "${1:-500000}"
python scripts/ingest.py
python scripts/queries.py
python sql_jobs/kpis.py

echo ">>> Pipeline done. Start the dashboard with: streamlit run dashboard/app.py"
